# -*- coding: utf-8 -*-
"""B-roll 统一规格：竖版 1080×1920、30fps、bt709 标记、去声音，可放慢、可截时长。

  python3 prep_broll.py 输入.mp4 输出.mp4 [--dur 9] [--slow 1.4] [--ss 0.5] [--landscape]
  --slow 1.4：放慢到 1/1.4（实拍太快、或素材不够长时用；超过 1.5 会顿）
  --landscape：横版素材，按高裁成竖版（默认就是铺满裁切）
处理完抽三帧拼成 输出_check.jpg：开头、中间、结尾，看有没有人走进画面、字、水印。
"""
import argparse, os, subprocess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--dur", type=float); ap.add_argument("--slow", type=float, default=1.0); ap.add_argument("--ss", type=float, default=0.0)
    ap.add_argument("--landscape", action="store_true")
    a = ap.parse_args()
    vf = [f"setpts={a.slow}*PTS"] if a.slow and a.slow != 1.0 else []
    vf += ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920", "fps=30",
           "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709", "format=yuv420p"]
    cmd = ["ffmpeg", "-v", "error", "-y"] + (["-ss", str(a.ss)] if a.ss else []) + ["-i", a.src, "-an", "-vf", ",".join(vf)]
    if a.dur:
        cmd += ["-t", str(a.dur)]  # 放在滤镜之后：按放慢后的时长截
    cmd += ["-c:v", "libx264", "-crf", "20", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-movflags", "+faststart", a.dst]
    subprocess.run(cmd, check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.dst], capture_output=True, text=True).stdout)
    base = os.path.splitext(a.dst)[0]
    shots = []
    for k, t in enumerate((0.3, d / 2, max(0.0, d - 0.4))):
        p = f"{base}_c{k}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", a.dst, "-frames:v", "1", "-vf", "scale=270:480,format=yuvj420p", p], check=True)
        shots.append(p)
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", p] for p in shots], []) + ["-filter_complex", "hstack=inputs=3", base + "_check.jpg"], check=True)
    for p in shots:
        os.remove(p)
    print(f"{a.dst}：{d:.2f}s；三帧检查图 {base}_check.jpg")


if __name__ == "__main__":
    main()
