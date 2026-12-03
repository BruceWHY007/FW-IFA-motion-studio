# -*- coding: utf-8 -*-
"""新建一支科普动效片的工程目录。

  python3 new_film.py "<项目目录>" --title "债券投资入门" --style A --lesson 01 --topic "BOND 101"
  --style：A 证券｜A2 证券·数字｜B 蓝图｜C 刊物｜D 雾金｜E 终端｜F 栅格（怎么选见 references/07）

建好：
  <项目目录>/work/scripts/   kp.py filmkit.py styles.py voice.py music.py gen_sfx.py prep_broll.py om.py eleven.py doubao.py pexels.py ＋ film.py（本片脚本模板）
  <项目目录>/work/vo/        lines.json（口播稿模板）voices.json gaps.json
  <项目目录>/work/music/     chapters.json（配乐分段模板）
  <项目目录>/work/om_src/    sfx/（7 个无音高音效）paper_grain.png film_grain.png broll/
  <项目目录>/work/import.json  导入清单（字体、音效、纹理、logo；人声、配乐、B-roll 做好后照格式补上）
  <项目目录>/broll/stock/    素材库下载目录
  <项目目录>/成片/
脚本复制进工程（不引用技能目录）：技能以后改版，旧工程照样能重出。
"""
import argparse, glob, json, os, platform, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
BRAND = os.path.join(SKILL, "assets", "brand")
BR = json.load(open(os.path.join(BRAND, "brand.json"), encoding="utf-8"))
BR_FULL = (BR.get("mark", "") + " " + BR.get("series", "金融小课堂")).strip()
BR_SAY = (BR.get("org", "") + " " + BR_FULL).strip()   # 片头句：机构名 栏目名


def find_puhuiti(weight):
    cands = [os.path.expanduser(f"~/Library/Fonts/Alibaba-PuHuiTi-{weight}.otf"), f"/Library/Fonts/Alibaba-PuHuiTi-{weight}.otf"]
    if platform.system() == "Windows":
        cands += [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts", f"Alibaba-PuHuiTi-{weight}.otf"),
                  os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", f"Alibaba-PuHuiTi-{weight}.otf")]
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def textures(out):
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(3)
    n = rng.normal(0, 1, (512, 512))
    paper = np.clip(235 + n * 9, 0, 255)
    fib = np.zeros((512, 512))
    for _ in range(260):  # 纸纤维：细短线
        x, y, L = rng.integers(0, 512), rng.integers(0, 512), rng.integers(8, 40)
        ang = rng.uniform(0, np.pi)
        for t in range(L):
            xx, yy = int(x + t * np.cos(ang)) % 512, int(y + t * np.sin(ang)) % 512
            fib[yy, xx] -= rng.uniform(6, 16)
    img = Image.fromarray(np.clip(paper + fib, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.6))
    rgb = Image.merge("RGB", [img.point(lambda v: min(255, v + 6)), img.point(lambda v: min(255, v + 1)), img.point(lambda v: max(0, v - 10))])
    rgb.save(os.path.join(out, "paper_grain.png"))
    g = np.clip(128 + rng.normal(0, 42, (512, 512)), 0, 255).astype("uint8")
    Image.fromarray(g).save(os.path.join(out, "film_grain.png"))


FILM_TEMPLATE = r'''# -*- coding: utf-8 -*-
"""《{title}》分场景画面。python3 film.py → out/index.html + out/compositions/*.html
模板 {style}（{style_name}）：换模板只改下面 use_style 一行，背景、细节件、字幕配色、实拍处理跟着换。
先在这里写下本片的主物件和它的状态变化（见技能 references/01）：
  主物件：……
  状态：……→……→……
物件画法参照技能 references/07 里本模板那一节，以及 examples/ 两支完整片。"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filmkit import *  # noqa

use_style("{style}", lesson="{lesson}", topic="{topic}", title="{title}")
LAST = TL["lines"][-1]["id"]
# 场景边界放在每章第一句开口前 0.3–0.5 秒。s0＝标准片头（L01）＋一句话定义（L02 起），第一章从哪句开始就改这里。
S0 = (0.0, round(TL["lines"][2]["start"] - 0.4, 2) if len(TL["lines"]) > 2 else DUR)
S_END = (S0[1], DUR)


def s0():
    sc = Sc("s0", *S0)
    L = sc.l
    t_def = std_intro(sc, "{title}", "{topic}")
    # 一句话定义：主物件在这里登场，L02 说到哪个词，哪个部件出现（at("L02", "词")）
    sc.add(f'<div id="s0-obj" class="ab" style="left:150px;top:560px;width:780px;height:520px;border-radius:16px;background:{{P["paper"]}};box-shadow:0 30px 60px -24px rgba(0,0,0,.5);opacity:0"></div>')
    sc.F("#s0-obj", {{"opacity": 0, "y": 120}}, {{"opacity": 1, "y": 0}}, L(t_def) - 0.05, d=0.9)
    sfx(t_def, "sfx_paper_flip", 0.5)
    return sc


def s_end():
    sc = Sc("s_end", *S_END)
    std_outro(sc, "{title}", at(LAST, end=True) + 0.55)
    return sc


if __name__ == "__main__":
    for fn in (s0, s_end):
        fn()
    write_all(
        title="{brand_say}｜{title}",
        chapters=[("01", "第一章", S_END[0])],      # [(编号, 章名, 起秒)]，2–5 章
        tracker=(S0[1] + 0.2, at(LAST, end=True)),  # 章节条出现、消失的秒
        keywords=[],                                # 字幕里标橙的术语
        no_cap=set(),                               # 画面大字已写着、字幕不重复的句子
        risk=[],                                    # 风险章 [(起, 止)]：底部泛红
        dark=[],                                    # F 栅格：风险章整屏翻深 [(起, 止)]
        plates=[],                                  # E 终端：背景实拍 [(起, 止, "br_键")]
    )
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proj"); ap.add_argument("--title", required=True)
    ap.add_argument("--style", default="A", help="A A2 B C D E F")
    ap.add_argument("--lesson", default="01", help="第几课，两位数")
    ap.add_argument("--topic", default="", help="英文短题，如 BOND 101、FCN")
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    import styles
    stl = styles.get(a.style)
    a.lesson = f"{int(a.lesson):02d}" if a.lesson.isdigit() else a.lesson
    P = os.path.abspath(a.proj)
    W = os.path.join(P, "work")
    for d in ("scripts", "vo/raw", "music", "om_src/broll", "om_src/sfx", "review", "fonts"):
        os.makedirs(os.path.join(W, d), exist_ok=True)
    for d in ("broll/stock", "成片"):
        os.makedirs(os.path.join(P, d), exist_ok=True)
    for f in ("kp.py", "filmkit.py", "styles.py", "voice.py", "music.py", "gen_sfx.py", "prep_broll.py", "om.py", "eleven.py", "doubao.py", "pexels.py"):
        shutil.copy(os.path.join(HERE, f), os.path.join(W, "scripts", f))
    if not os.path.exists(os.path.join(W, "brand.json")):   # 机构名、栏目名；这支片要换就改工程里这份
        shutil.copy(os.path.join(BRAND, "brand.json"), os.path.join(W, "brand.json"))
    film = os.path.join(W, "scripts", "film.py")
    if not os.path.exists(film):
        t = FILM_TEMPLATE
        for k, v in (("{title}", a.title), ("{style}", a.style), ("{style_name}", stl["name"]), ("{lesson}", a.lesson), ("{topic}", a.topic), ("{brand_say}", BR_SAY)):
            t = t.replace(k, v)
        open(film, "w", encoding="utf-8").write(t.replace("{{", "{").replace("}}", "}"))
    vo = os.path.join(W, "vo")
    if not os.path.exists(os.path.join(vo, "lines.json")):
        json.dump([{"id": "L01", "text": f"{BR_SAY}。今天讲：{a.title}。"},
                   {"id": "L02", "text": f"一句话直接定义：{a.title}是……（专业、直接、通俗，不讲故事）"},
                   {"id": "L03", "text": "第三句：……"}],
                  open(os.path.join(vo, "lines.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"Sage": {"voice_id": "APSIkVZudNbPAwyPoeVO", "model": "eleven_v4", "stability": 0.55, "similarity": 0.75,
                        "tag": "[calm, clear, warm, confident]"}}, open(os.path.join(vo, "voices.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not os.path.exists(os.path.join(vo, "gaps.json")):
        json.dump({"lead": 0.7, "default": 0.34, "after": {"L01": 0.7}, "tail": 5.0}, open(os.path.join(vo, "gaps.json"), "w", encoding="utf-8"), indent=1)
    ch = os.path.join(W, "music", "chapters.json")
    if not os.path.exists(ch):
        json.dump([{"sec": 12.0, "tag": "Intro", "desc": "opens immediately with a curious soft felt piano motif over airy pads", "moods": ["curious", "sparse"]},
                   {"sec": 30.0, "tag": "Verse", "desc": "steady, clear and friendly, plucked strings and piano in a gentle pulse", "moods": ["steady pulse", "friendly"]},
                   {"sec": 10.0, "tag": "Outro", "desc": "resolves to a warm major key and ends on a sustained chord that rings out", "moods": ["resolution", "natural decay"]}],
                  open(ch, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    om = os.path.join(W, "om_src")
    subprocess.run([sys.executable, os.path.join(HERE, "gen_sfx.py"), os.path.join(om, "sfx")], check=True, capture_output=True)
    textures(om)
    fdir = os.path.join(SKILL, "assets", "fonts")
    items = [
        {"key": "font_ns_black", "path": os.path.join(fdir, "NotoSerifSC-Black.otf"), "license": os.path.join(fdir, "OFL-noto.txt")},
        {"key": "font_ns_bold", "path": os.path.join(fdir, "NotoSerifSC-Bold.otf"), "license": os.path.join(fdir, "OFL-noto.txt")},
        {"key": "font_cg", "path": os.path.join(fdir, "CormorantGaramond.ttf"), "license": os.path.join(fdir, "OFL-cormorant.txt")},
        {"key": "font_cgi", "path": os.path.join(fdir, "CormorantGaramond-Italic.ttf"), "license": os.path.join(fdir, "OFL-cormorant.txt")},
    ]
    miss = []
    items += [{"key": "font_inter", "path": os.path.join(fdir, "Inter.ttf"), "license": os.path.join(fdir, "Inter-OFL.txt")},
              {"key": "font_mono", "path": os.path.join(fdir, "IBMPlexMono-Medium.ttf"), "license": os.path.join(fdir, "OFL-plexmono.txt")},
              {"key": "font_mono_sb", "path": os.path.join(fdir, "IBMPlexMono-SemiBold.ttf"), "license": os.path.join(fdir, "OFL-plexmono.txt")}]
    for k, w in (("font_ph_bold", "Bold"), ("font_ph_medium", "Medium"), ("font_ph_heavy", "Heavy")):
        p = find_puhuiti(w)
        if p:
            items.append({"key": k, "path": p})
        else:
            miss.append(f"Alibaba-PuHuiTi-{w}.otf")
    for f in sorted(glob.glob(os.path.join(om, "sfx", "sfx_*.wav"))):
        k = os.path.splitext(os.path.basename(f))[0]
        items.append({"key": k, "path": f, "name": "音效-" + k[4:]})
    items += [{"key": "paper_grain", "path": os.path.join(om, "paper_grain.png"), "name": "纸纹"},
              {"key": "film_grain", "path": os.path.join(om, "film_grain.png"), "name": "颗粒"}]
    items += [{"key": "logo", "path": os.path.join(BRAND, BR.get("logo", "logo-white.png")), "name": BR.get("org", "") + "logo-反白"},
              {"key": "logo_ink", "path": os.path.join(BRAND, BR.get("logo_ink", "logo-ink.png")), "name": BR.get("org", "") + "logo-墨稿"}]
    tdir = os.path.join(SKILL, "assets", "textures")
    if a.style == "B":
        items.append({"key": "tex_cyan", "path": os.path.join(tdir, "paper_cyan.jpg"), "name": "蓝晒纸纹"})
    if a.style == "C":
        items.append({"key": "tex_warm", "path": os.path.join(tdir, "paper_warm.jpg"), "name": "暖纸纹"})
    items += [{"key": "voice", "path": os.path.join(om, "voice.wav"), "name": "旁白人声"},
              {"key": "bgm", "path": os.path.join(om, "bgm.wav"), "name": "分段配乐（已避让人声）"}]
    json.dump(items, open(os.path.join(W, "import.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"工程目录：{P}（模板 {a.style} {stl['name']}，第 {a.lesson} 课）")
    print("下一步：写 work/vo/lines.json（口播稿）→ 配音 → voice.py → 配乐 → B-roll → om.py create/import → 写 film.py")
    print("import.json 里人声和配乐两项要等 voice.wav、bgm.wav 做好再导入；B-roll 按 {\"key\":\"br_名字\",\"path\":…} 补进去。")
    if miss:
        print("缺：" + "、".join(miss) + "（阿里巴巴普惠体免费商用，装到系统字体后重跑本脚本或手动补进 import.json）")


if __name__ == "__main__":
    main()
