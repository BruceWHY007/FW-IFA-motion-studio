# -*- coding: utf-8 -*-
"""Pexels 视频素材：搜、看预览、下载（Pexels 许可：免费可商用、无需署名）。只用 Python 标准库＋Pillow。

  python3 pexels.py search "hong kong skyline night" [--n 12] [--portrait] [--out ../../broll/stock]
      列出编号、时长、尺寸、作者，并存一张预览拼图 <out>/search-<词>.jpg（每格左上角是编号），用来挑素材。
  python3 pexels.py get 31755517 [--out ../../broll/stock] [--max 2160]
      下载这个编号里最清晰、长边不超过 --max 的 mp4，另写一份许可说明 <编号>-许可.txt。

key：环境变量 PEXELS_API_KEY，或文件 ~/.config/pexels/key（在 https://www.pexels.com/api/ 免费申请）。脚本不打印 key。
挑素材的规矩见 references/04：不要可辨认的人脸、品牌 logo、文字招牌；同一支片里不重复用同一条。
"""
import argparse, io, json, os, re, sys, urllib.parse, urllib.request

API = "https://api.pexels.com/videos"
UA = "ifa-kepu-motion/2.0"


def key():
    k = os.environ.get("PEXELS_API_KEY", "").strip()
    p = os.path.expanduser("~/.config/pexels/key")
    if not k and os.path.exists(p):
        k = open(p, encoding="utf-8").read().strip()
    if not k:
        sys.exit("没有 Pexels key：在 https://www.pexels.com/api/ 免费申请，写进 ~/.config/pexels/key，或设环境变量 PEXELS_API_KEY")
    return k


def get_json(url):
    req = urllib.request.Request(url, headers={"Authorization": key(), "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def cmd_search(a):
    q = {"query": a.query, "per_page": a.n, "size": "medium"}
    if a.portrait:
        q["orientation"] = "portrait"
    d = get_json(f"{API}/search?{urllib.parse.urlencode(q)}")
    vids = d.get("videos", [])
    if not vids:
        sys.exit("没搜到，换个画面词（用英文、写画面而不是概念：city skyline night 而不是 economy）")
    os.makedirs(a.out, exist_ok=True)
    tiles = []
    for v in vids:
        best = max((f for f in v["video_files"] if f.get("file_type") == "video/mp4"), key=lambda f: max(f.get("width") or 0, f.get("height") or 0), default=None)
        wh = f'{best["width"]}×{best["height"]}' if best else "?"
        print(f'{v["id"]:>10}  {v["duration"]:>3}s  {wh:>10}  {v["user"]["name"]}')
        try:
            tiles.append((v["id"], fetch(v["image"], 20)))
        except Exception:
            pass
    try:
        from PIL import Image, ImageDraw
        cols, tw, th = 4, 400, 225
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
        dr = ImageDraw.Draw(sheet)
        for i, (vid, data) in enumerate(tiles):
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((tw, th))
            x, y = (i % cols) * tw, (i // cols) * th
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
            dr.rectangle([x, y, x + 120, y + 24], fill=(0, 0, 0))
            dr.text((x + 6, y + 5), str(vid), fill=(255, 200, 120))
        name = re.sub(r"[^\w]+", "-", a.query).strip("-")[:40]
        out = os.path.join(a.out, f"search-{name}.jpg")
        sheet.save(out, quality=85)
        print(f"预览拼图：{out}")
    except ImportError:
        print("没装 Pillow，跳过预览拼图（pip install pillow）")


def cmd_get(a):
    v = get_json(f"{API}/videos/{a.id}")
    files = [f for f in v["video_files"] if f.get("file_type") == "video/mp4" and max(f.get("width") or 0, f.get("height") or 0) <= a.max]
    if not files:
        sys.exit("这个编号没有合适的 mp4 文件")
    f = max(files, key=lambda f: max(f["width"], f["height"]))
    os.makedirs(a.out, exist_ok=True)
    dst = os.path.join(a.out, f"{a.id}.mp4")
    open(dst, "wb").write(fetch(f["link"], 300))
    open(os.path.join(a.out, f"{a.id}-许可.txt"), "w", encoding="utf-8").write(
        f'来源：Pexels {v["url"]}\n作者：{v["user"]["name"]}\n规格：{f["width"]}×{f["height"]}，{v["duration"]} 秒\n'
        "许可：Pexels License，免费可商用，无需署名（https://www.pexels.com/license/）\n")
    print(f'{dst}  {f["width"]}×{f["height"]}  {v["duration"]}s')


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--n", type=int, default=12)
    s.add_argument("--portrait", action="store_true"); s.add_argument("--out", default="../../broll/stock")
    g = sub.add_parser("get"); g.add_argument("id"); g.add_argument("--out", default="../../broll/stock"); g.add_argument("--max", type=int, default=2160)
    a = ap.parse_args()
    (cmd_search if a.cmd == "search" else cmd_get)(a)


if __name__ == "__main__":
    main()
