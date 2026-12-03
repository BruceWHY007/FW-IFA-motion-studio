# -*- coding: utf-8 -*-
"""分段配乐：按章节写作曲计划 → ElevenLabs 生成 → 压到人声下面（避让）→ 量响度。

  python3 music.py plan  --chapters music/chapters.json -o music/plan.json
  python3 music.py gen   music/plan.json -o music/music.mp3
  python3 music.py duck  --music music/music.mp3 --voice om_src/voice.wav --out om_src/bgm.wav --lift-from 162.3

chapters.json：[{"sec": 12.9, "tag": "Intro", "desc": "一句英文：这段的情绪和配器", "moods": ["curious", "sparse"]}, ...]
  sec 合计＝人声总长（timeline.json 的 duration）。每段 desc 不超过 150 字符（接口上限 200，含标签）。
key 只从 ~/.config/elevenlabs/key 或环境变量 ELEVENLABS_API_KEY 读，不打印。
"""
import argparse, json, os, re, subprocess, sys, urllib.request

BASE = ["modern cinematic explainer underscore", "elegant", "premium financial brand", "soft felt piano", "warm airy pads",
        "light plucked strings", "clean and clear", "92 bpm", "continuous", "instrumental"]
NEG = ["vocals", "choir", "rap", "heavy drums", "EDM drop", "dubstep", "rock guitar", "distortion", "silence", "long pauses",
       "fade to silence", "alarm", "harsh"]


def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    p = os.path.expanduser("~/.config/elevenlabs/key")
    if not k and os.path.exists(p):
        k = open(p).read().strip()
    if not k:
        sys.exit("没有 ElevenLabs key（~/.config/elevenlabs/key 或 ELEVENLABS_API_KEY）")
    return k


def cmd_plan(a):
    ch = json.load(open(a.chapters, encoding="utf-8"))
    chunks = []
    for c in ch:
        text = f'[{c.get("tag", "Section")}] {{{c["desc"]}}}'
        if len(text) > 200:
            sys.exit(f"这段描述太长（{len(text)} 字符，上限 200）：{text[:60]}…")
        chunks.append({"text": text, "duration_ms": int(round(c["sec"] * 1000)), "positive_styles": BASE + c.get("moods", []),
                       "negative_styles": NEG, "context_adherence": "high"})
    plan = {"model_id": a.model, "composition_plan": {"chunks": chunks}}
    json.dump(plan, open(a.o, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(chunks)} 段，共 {sum(c['duration_ms'] for c in chunks) / 1000:.2f}s → {a.o}")


def cmd_gen(a):
    body = open(a.plan, "rb").read()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=body, method="POST",
                                 headers={"xi-api-key": key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            open(a.o, "wb").write(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"生成失败 {e.code}：{e.read()[:400].decode('utf-8', 'ignore')}")
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.o], capture_output=True, text=True).stdout.strip()
    print(f"配乐 {d}s → {a.o}")


def lufs(path, ss=None, t=None):
    cmd = ["ffmpeg", "-hide_banner"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + ["-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]
    e = subprocess.run(cmd, capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def cmd_duck(a):
    norm = os.path.splitext(a.out)[0] + "_norm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.music, "-af", f"aresample=48000,loudnorm=I={a.music_lufs}:TP=-2:LRA=14", "-ac", "2", norm], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.voice], capture_output=True, text=True).stdout)
    lift = f"volume='if(gt(t,{a.lift_from}),{a.lift},1)':eval=frame," if a.lift_from else ""
    fc = (f"[0:a]volume={a.gain}[mu];[mu][1:a]sidechaincompress=threshold={a.threshold}:ratio={a.ratio}:attack=30:release=550:makeup=1[bg];"
          f"[bg]{lift}afade=t=out:st={dur - 2.0:.2f}:d=2.0,atrim=0:{dur:.3f}[bgo]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", norm, "-i", a.voice, "-filter_complex", fc, "-map", "[bgo]", "-c:a", "pcm_s16le", a.out], check=True)
    os.remove(norm)
    mix = os.path.splitext(a.out)[0] + "_preview_mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-i", a.out, "-filter_complex", "[0:a][1:a]amix=inputs=2:normalize=0[m]",
                    "-map", "[m]", "-c:a", "pcm_s16le", mix], check=True)
    for name, p in (("人声", a.voice), ("配乐（避让后）", a.out), ("混音预听", mix)):
        i, pk = lufs(p)
        print(f"{name}：{i} LUFS，峰值 {pk} dBFS")
    tl = os.path.join(os.path.dirname(a.voice), "timeline.json")
    if os.path.exists(tl):
        lines = json.load(open(tl, encoding="utf-8"))["lines"]
        sp = lines[len(lines) // 2]
        i, _ = lufs(a.out, sp["start"], sp["end"] - sp["start"])
        print(f"说话时配乐（{sp['id']}）：{i} LUFS（目标 −31～−34，比人声低 15dB 以上）")
        i, _ = lufs(a.out, 0, max(0.5, lines[0]["start"] - 0.1))
        print(f"开头留白配乐：{i} LUFS（目标 −21～−24）")
    print(f"混音预听：{mix}（听完可删）")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("plan"); p.add_argument("--chapters", required=True); p.add_argument("-o", required=True); p.add_argument("--model", default="music_v2_5")
    p = sp.add_parser("gen"); p.add_argument("plan"); p.add_argument("-o", required=True); p.add_argument("--timeout", type=int, default=420)
    p = sp.add_parser("duck"); p.add_argument("--music", required=True); p.add_argument("--voice", required=True); p.add_argument("--out", required=True)
    p.add_argument("--music-lufs", type=float, default=-22); p.add_argument("--gain", type=float, default=1.12)
    p.add_argument("--threshold", type=float, default=0.022); p.add_argument("--ratio", type=float, default=4.5)
    p.add_argument("--lift-from", type=float, help="落版开始秒：之后配乐抬起来（人声已结束）"); p.add_argument("--lift", type=float, default=1.6)
    a = ap.parse_args()
    {"plan": cmd_plan, "gen": cmd_gen, "duck": cmd_duck}[a.cmd](a)


if __name__ == "__main__":
    main()
