# -*- coding: utf-8 -*-
"""合成不带音高的音效（纸张、撕券、盖章闷响、剪刀、气流）。python3 gen_sfx.py 输出目录"""
import os, subprocess, sys
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # 软边
    m = np.convolve(m, np.hanning(41) / np.hanning(41).sum(), mode="same")
    return np.fft.irfft(X * m, n=len(x))


def env(n, a, d, shape=3.0):
    t = np.arange(n) / SR
    e = np.where(t < a, (t / max(a, 1e-4)), np.exp(-(t - a) / max(d, 1e-4) * shape / 3))
    return e


def norm(x, peak_db):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)


def save(x, path):
    x = np.clip(x, -1, 1).astype(np.float32)
    st = np.stack([x, x], 1)
    tmp = path + ".f32"
    st.tofile(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-c:a", "pcm_s16le", path], check=True)
    os.remove(tmp)


def paper_flip():
    n = int(0.42 * SR)
    x = bp(rng.standard_normal(n), 900, 7000) * env(n, 0.06, 0.16)
    # 两层：一次「刷」＋尾部轻颤
    y = bp(rng.standard_normal(n), 2500, 9000) * env(n, 0.012, 0.05) * 0.5
    return norm(x + y, -6)


def paper_tear():
    n = int(0.32 * SR)
    x = np.zeros(n)
    for k in range(26):
        p = int(rng.uniform(0, 0.24) * SR)
        g = int(rng.uniform(0.004, 0.014) * SR)
        if p + g < n:
            x[p:p + g] += rng.standard_normal(g) * np.hanning(g) * rng.uniform(0.4, 1)
    x = bp(x, 1200, 10000) * env(n, 0.02, 0.2)
    return norm(x, -7)


def stamp():
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    body = bp(rng.standard_normal(n), 40, 220) * np.exp(-t / 0.07)
    hit = bp(rng.standard_normal(n), 600, 4000) * np.exp(-t / 0.012) * 0.35
    return norm(body + hit, -4)


def thud():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    body = bp(rng.standard_normal(n), 30, 160) * np.exp(-t / 0.11)
    return norm(body, -5)


def snip():
    n = int(0.22 * SR)
    x = np.zeros(n)
    for p in (0.0, 0.085):
        i = int(p * SR)
        g = int(0.018 * SR)
        x[i:i + g] += rng.standard_normal(g) * np.exp(-np.arange(g) / (0.004 * SR))
    return norm(bp(x, 2000, 12000), -8)


def air():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    # 带通中心从低扫到中再回落，噪声型，无音高
    out = np.zeros(n)
    seg = 2048
    for i in range(0, n - seg, seg // 2):
        c = 500 + 2200 * np.sin(np.pi * (i / n))
        w = bp(x[i:i + seg] * np.hanning(seg), c * 0.5, c * 2.2)
        out[i:i + seg] += w
    out *= np.sin(np.pi * t / t[-1]) ** 1.5
    return norm(out, -9)


def tick():
    n = int(0.08 * SR)
    x = bp(rng.standard_normal(n), 1500, 9000) * np.exp(-np.arange(n) / (0.006 * SR))
    return norm(x, -10)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in [("paper_flip", paper_flip), ("paper_tear", paper_tear), ("stamp", stamp), ("thud", thud),
                     ("snip", snip), ("air", air), ("tick", tick)]:
        save(fn(), os.path.join(out, f"sfx_{name}.wav"))
        print("✓", name)
