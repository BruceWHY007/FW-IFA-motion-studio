# -*- coding: utf-8 -*-
"""离线自检：不联网、不配音、不用真人素材，把七套模板各合成一遍并截图，确认本机环境能出片。

  python3 selftest.py                 七套都跑，拼图存到 <输出目录>/selftest-全部.jpg
  python3 selftest.py --style F       只跑一套
  python3 selftest.py --out 某目录     输出目录（默认系统临时目录下 ifa-kepu-selftest）

用到：OpenMotion 自带的 HyperFrames（截图）、ffmpeg（造测试画面和静音）、Pillow＋numpy（纸纹颗粒）。
每套截 5 张：片头 logo、栏目名、本课题目、定义段（实拍窗口按模板处理）、落版。
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
ALL = ["A", "A2", "B", "C", "D", "E", "F"]
TIMES = [1.5, 4.5, 7.4, 10.5, 21.5]

_B = json.load(open(os.path.join(os.path.dirname(HERE), "assets", "brand", "brand.json"), encoding="utf-8"))
L01 = " ".join(x for x in (_B.get("org", ""), _B.get("mark", ""), _B.get("series", "金融小课堂")) if x) + "。今天讲：示例课题。"
LINES = [("L01", L01, 0.7, 7.6), ("L02", "示例课题是一种金融工具：先讲清它是什么。", 8.3, 12.0),
         ("L03", "第二句讲它怎么运作。", 12.4, 15.0), ("L04", "最后一句给一个看得懂的建议。", 15.4, 19.0)]
DUR = 24.0

TEST_FILM = r'''
import os, sys
sys.path.insert(0, os.environ["KP_SCRIPTS"])
from filmkit import *  # noqa
K = os.environ["TSTYLE"]
use_style(K, lesson="00", topic="TEST", title="示例课题")
S1 = 12.0
sc = Sc("s0", 0, S1); L = sc.l
t_def = std_intro(sc, "示例课题", "SELF TEST")
sc.add(f'<div id="s0-cd" class="ab" style="left:110px;top:520px;width:860px;height:600px;border-radius:16px;background:{P["paper"]};box-shadow:0 30px 60px -24px rgba(0,0,0,.55);opacity:0;overflow:hidden">'
       + broll("s0-br", "br_test", L(t_def) - 0.2, 4.0, 24, 24, 812, 440)
       + f'<div class="ab" style="left:28px;top:490px;font:700 40px/1 PH;color:{P["ink"]}">主物件放这里 <span style="color:{P["acc"]}">示意</span></div>'
       + f'<div class="ab" style="left:28px;top:550px;width:300px;height:12px;background:{P["sec"]}"></div><div class="ab" style="left:340px;top:550px;width:200px;height:12px;background:{P["sec2"]}"></div></div>')
sc.F("#s0-cd", {"opacity": 0, "y": 80}, {"opacity": 1, "y": 0}, L(t_def) - 0.05, d=0.9)
s1 = Sc("s1", S1, DUR)
std_outro(s1, "示例课题", 19.6)
write_all(title="selftest", chapters=[("01", "第一章", S1), ("02", "第二章", 15.2)], tracker=(S1 + 0.1, 19.2),
          risk=[(15.2, 19.2)] if K != "F" else [], dark=[(15.2, 19.2)] if K == "F" else [],
          plates=[(0, 12.0, "br_test"), (12.0, DUR, "br_test2")] if K == "E" else [])
'''


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def build_assets(root):
    """测试素材：字体、logo、纹理、音效、静音人声和配乐、两段合成画面。返回 assets.json 字典。"""
    import new_film
    ad = os.path.join(root, "assets")
    os.makedirs(os.path.join(ad, "f"), exist_ok=True)
    A = {}

    def put(key, src, sub="f"):
        dst = os.path.join(ad, sub, os.path.basename(src))
        shutil.copy(src, dst)
        A[key] = f"assets/{sub}/{os.path.basename(src)}"

    fd = os.path.join(SKILL, "assets", "fonts")
    for k, f in (("font_ns_black", "NotoSerifSC-Black.otf"), ("font_ns_bold", "NotoSerifSC-Bold.otf"), ("font_cg", "CormorantGaramond.ttf"),
                 ("font_cgi", "CormorantGaramond-Italic.ttf"), ("font_inter", "Inter.ttf"), ("font_mono", "IBMPlexMono-Medium.ttf"), ("font_mono_sb", "IBMPlexMono-SemiBold.ttf")):
        put(k, os.path.join(fd, f))
    miss = []
    for k, w in (("font_ph_bold", "Bold"), ("font_ph_medium", "Medium"), ("font_ph_heavy", "Heavy")):
        p = new_film.find_puhuiti(w)
        if p:
            put(k, p)
        else:
            miss.append(f"Alibaba-PuHuiTi-{w}.otf")
            A[k] = A["font_ns_bold"]
    put("logo", os.path.join(SKILL, "assets", "brand", _B.get("logo", "logo-white.png")))
    put("logo_ink", os.path.join(SKILL, "assets", "brand", _B.get("logo_ink", "logo-ink.png")))
    put("tex_cyan", os.path.join(SKILL, "assets", "textures", "paper_cyan.jpg"))
    put("tex_warm", os.path.join(SKILL, "assets", "textures", "paper_warm.jpg"))
    tx = os.path.join(root, "tx")
    os.makedirs(tx, exist_ok=True)
    new_film.textures(tx)
    put("paper_grain", os.path.join(tx, "paper_grain.png"))
    put("film_grain", os.path.join(tx, "film_grain.png"))
    sd = os.path.join(root, "sfx")
    subprocess.run([sys.executable, os.path.join(HERE, "gen_sfx.py"), sd], check=True, capture_output=True)
    for f in sorted(os.listdir(sd)):
        if f.startswith("sfx_") and f.endswith(".wav"):
            put(f[:-4], os.path.join(sd, f))
    md = os.path.join(root, "media")
    os.makedirs(md, exist_ok=True)
    ff("-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", str(DUR), os.path.join(md, "silence.wav"))
    ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30", "-t", "14", "-pix_fmt", "yuv420p", os.path.join(md, "test1.mp4"))
    ff("-f", "lavfi", "-i", "gradients=s=1280x720:r=30:speed=0.02", "-t", "14", "-pix_fmt", "yuv420p", os.path.join(md, "test2.mp4"))
    put("voice", os.path.join(md, "silence.wav")); A["bgm"] = A["voice"]
    put("br_test", os.path.join(md, "test1.mp4")); put("br_test2", os.path.join(md, "test2.mp4"))
    from om import install
    g = os.path.join(install()["appRoot"], "node_modules", "gsap", "dist", "gsap.min.js")
    shutil.copy(g, os.path.join(ad, "gsap.min.js"))
    return A, miss


def timeline():
    lines, caps = [], []
    for lid, txt, s, e in LINES:
        n = len(txt)
        step = (e - s) / n
        chars = [{"c": c, "s": round(s + i * step, 3), "e": round(s + (i + 1) * step, 3)} for i, c in enumerate(txt)]
        lines.append({"id": lid, "text": txt, "start": s, "end": e, "chars": chars})
        caps.append({"start": s, "end": e, "text": txt.rstrip("。")})
    return {"duration": DUR, "lines": lines}, caps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=ALL)
    ap.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "ifa-kepu-selftest"))
    a = ap.parse_args()
    root = os.path.abspath(a.out)
    shutil.rmtree(root, ignore_errors=True)
    work = os.path.join(root, "work")
    os.makedirs(os.path.join(work, "om_src"), exist_ok=True)
    A, miss = build_assets(root)
    json.dump(A, open(os.path.join(work, "assets.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tl, caps = timeline()
    json.dump(tl, open(os.path.join(work, "om_src", "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(caps, open(os.path.join(work, "om_src", "captions.json"), "w", encoding="utf-8"), ensure_ascii=False)
    tf = os.path.join(work, "tf.py")
    open(tf, "w", encoding="utf-8").write(TEST_FILM)
    from om import hf_cli, node
    hf = hf_cli()
    rows, ok = [], []
    for K in ([a.style] if a.style else ALL):
        out = os.path.join(root, "out_" + K)
        os.makedirs(out, exist_ok=True)
        shutil.copytree(os.path.join(root, "assets"), os.path.join(out, "assets"), dirs_exist_ok=True)
        json.dump({"paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}, open(os.path.join(out, "hyperframes.json"), "w"))
        env = dict(os.environ, KP_WORK=work, KP_OUT=out, TSTYLE=K, KP_SCRIPTS=HERE)
        r = subprocess.run([sys.executable, tf], env=env, capture_output=True, text=True)
        if r.returncode:
            print(f"✗ {K} 生成失败：\n{r.stderr[-1500:]}")
            continue
        sn = os.path.join(root, "snap_" + K)
        subprocess.run([node(), hf, "snapshot", "--at", ",".join(map(str, TIMES)), "--no-end", "-o", sn, "--timeout", "180000"],
                       cwd=out, capture_output=True, text=True)
        frames = sorted(f for f in os.listdir(sn) if f.startswith("frame-")) if os.path.isdir(sn) else []
        if len(frames) != len(TIMES):
            print(f"✗ {K} 截图 {len(frames)}/{len(TIMES)} 张（看 {out}）")
            continue
        row = os.path.join(root, f"row_{K}.jpg")
        ins = sum([["-i", os.path.join(sn, f)] for f in frames], [])  # 不用 glob：Windows 版 ffmpeg 不支持
        fc = "".join(f"[{i}]scale=240:427[v{i}];" for i in range(len(frames))) + "".join(f"[v{i}]" for i in range(len(frames))) + f"hstack={len(frames)}"
        ff(*ins, "-filter_complex", fc, "-frames:v", "1", row)
        rows.append(row)
        ok.append(K)
        print(f"✓ {K}")
    if rows:
        sheet = os.path.join(root, "selftest-全部.jpg")
        if len(rows) == 1:
            shutil.copy(rows[0], sheet)
        else:
            ff(*sum([["-i", r] for r in rows], []), "-filter_complex", f"vstack={len(rows)}", sheet)
        print(f"拼图：{sheet}（每行一套：{' '.join(ok)}）")
    if miss:
        print("缺阿里巴巴普惠体：" + "、".join(miss) + "（自检先用宋体顶替；出片前装好：https://www.alibabafonts.com/ ）")
    if len(ok) < (1 if a.style else len(ALL)):
        sys.exit(1)


if __name__ == "__main__":
    main()
