# -*- coding: utf-8 -*-
"""逐句配音 → 一条人声＋逐字时间轴＋字幕。

python3 voice.py --raw vo/raw --lines vo/lines.json --gaps gaps.json --out om_src
  gaps.json: {"lead": 0.6, "default": 0.32, "after": {"L03": 0.9, "L09": 0.75, ...}, "tail": 4.6}
产物：out/voice.wav（48k 立体声，−16 LUFS）、out/timeline.json（每句起止＋逐字时间，全片秒）、out/captions.json
"""
import argparse, json, os, re, subprocess
import numpy as np

SR = 48000
PUNCT = "，。：；、！？——…“”‘’（）《》,.:;!?\"'() "


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def speech_bounds(x, thr_db=-42.0, win=0.02):
    n = int(SR * win)
    m = len(x) // n
    rms = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    idx = np.where(db > thr_db)[0]
    if not len(idx):
        return 0, len(x)
    a = max(0, idx[0] * n - int(0.03 * SR))
    b = min(len(x), (idx[-1] + 1) * n + int(0.12 * SR))
    return a, b


def split_caps(text, chars, max_len=15):
    """按标点切字幕，长句再按长度切；返回 [{text,start,end}]（chars 已是全片秒）。"""
    out, buf, t0 = [], [], None
    def flush(cut):
        nonlocal buf, t0
        s = "".join(c["c"] for c in buf).strip()
        s = s.strip(PUNCT).replace("——", " ")
        if s:
            out.append({"text": s, "start": t0, "end": buf[-1]["e"], "cut": cut})
        buf, t0 = [], None
    for c in chars:
        if t0 is None and c["c"] not in PUNCT:
            t0 = c["s"]
        if t0 is None:
            continue
        buf.append(c)
        body = "".join(x["c"] for x in buf if x["c"] not in PUNCT)
        if c["c"] in "，。：；！？、":
            flush("punct")
        elif len(body) >= max_len:
            flush("len")
    if buf:
        flush("punct")
    # 太短的碎片并到前一条
    merged = []
    for cp in out:
        if merged and len(cp["text"]) <= 3 and len(merged[-1]["text"]) + len(cp["text"]) <= max_len + 3:
            # 标点处断开的用空格接，按长度硬切的直接接回（不拆词）
            merged[-1]["text"] += (" " if merged[-1]["cut"] == "punct" else "") + cp["text"]
            merged[-1]["end"] = cp["end"]
            merged[-1]["cut"] = cp["cut"]
        else:
            merged.append(cp)
    for cp in merged:
        cp.pop("cut", None)
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--lines", required=True)
    ap.add_argument("--gaps", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lufs", type=float, default=-16.0)
    a = ap.parse_args()
    lines = json.load(open(a.lines, encoding="utf-8"))
    gaps = json.load(open(a.gaps, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    t = float(gaps.get("lead", 0.6))
    pieces, tl = [np.zeros(int(t * SR), np.float32)], []
    for ln in lines:
        lid = ln["id"]
        x = decode(os.path.join(a.raw, lid + ".mp3"))
        s0, s1 = speech_bounds(x)
        seg = x[s0:s1].copy()
        fade = int(0.012 * SR)
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        al = json.load(open(os.path.join(a.raw, lid + ".align.json"), encoding="utf-8"))["alignment"]
        cs, ss, es = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
        # 去掉英文语气标签 [..] 和其后空格
        k = 0
        if cs and cs[0] == "[":
            while k < len(cs) and cs[k] != "]":
                k += 1
            k += 1
            while k < len(cs) and cs[k] == " ":
                k += 1
        off = s0 / SR
        chars = [{"c": c, "s": round(t + max(0.0, s - off), 3), "e": round(t + max(0.0, e - off), 3)}
                 for c, s, e in zip(cs[k:], ss[k:], es[k:])]
        d = len(seg) / SR
        tl.append({"id": lid, "text": ln["text"], "start": round(t, 3), "end": round(t + d, 3), "chars": chars})
        pieces.append(seg)
        g = float(gaps.get("after", {}).get(lid, gaps.get("default", 0.32)))
        if lid == lines[-1]["id"]:
            g = float(gaps.get("tail", 4.0))
        pieces.append(np.zeros(int(g * SR), np.float32))
        t += d + g
    y = np.concatenate(pieces)
    tmp = os.path.join(a.out, "_voice_mono.f32")
    y.astype(np.float32).tofile(tmp)
    wav = os.path.join(a.out, "voice.wav")
    # 两遍 loudnorm 到目标响度
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", tmp,
                           "-af", f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rfind("{"): meas.rfind("}") + 1])
    af = (f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", tmp,
                    "-af", af + f",aresample={SR}", "-ac", "2", "-c:a", "pcm_s16le", wav], check=True)
    os.remove(tmp)
    total = round(len(y) / SR, 3)
    caps = []
    for ln in tl:
        caps += split_caps(ln["text"], ln["chars"])
    json.dump({"duration": total, "lines": tl}, open(os.path.join(a.out, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(caps, open(os.path.join(a.out, "captions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"人声 {total}s → {wav}；{len(tl)} 句、{len(caps)} 条字幕")
    for ln in tl:
        print(f'{ln["id"]} {ln["start"]:7.2f}–{ln["end"]:7.2f}  {ln["text"][:24]}')


if __name__ == "__main__":
    main()
