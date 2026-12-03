# -*- coding: utf-8 -*-
"""科普动效片的场景工具：读工程素材与配音时间轴，写分场景 compositions 和 index.html。

本片脚本（work/scripts/film.py）这样用：
    from filmkit import *          # 工作目录＝本脚本上一级（或环境变量 KP_WORK）
    def s0():
        sc = Sc("s0", 0.0, 12.9)    # 场景编号、全片起止秒
        sc.add(ttl("s0-t", "标题", 0, 400, size=120, w=1080, align="center"))
        sc.chars_in("#s0-t", sc.l(at("L01", "关键词")))   # at() 取某句某词的开口秒（全片），sc.l() 换成场景内秒
        sfx(at("L01", "关键词"), "sfx_tick", 0.4)          # 音效按全片秒记
        return sc
    s0()
    write_all(title="机构名科普｜题目", chapters=[("01", "章名", 起秒), ...], tracker=(起秒, 止秒),
              keywords=["字幕里要标橙的词"], no_cap={"画面大字已写着、字幕不重复的那句"})

模板（v2）：film.py 开头写 use_style("F", lesson="03", topic="FCN", title="固定派息票据")，
背景、细节件、字幕配色、实拍处理随模板换（styles.py）。P 是当前模板的配色表（P["acc"]、P["sec"]…）。
标准片头 std_intro()、落版 std_outro()、按模板处理的实拍 broll() 每支都用。
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kp import *  # noqa

WORK = os.environ.get("KP_WORK") or os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0])))
A = json.load(open(os.path.join(WORK, "assets.json"), encoding="utf-8"))
TL = json.load(open(os.path.join(WORK, "om_src", "timeline.json"), encoding="utf-8"))
CAPS = json.load(open(os.path.join(WORK, "om_src", "captions.json"), encoding="utf-8"))
DUR = TL["duration"]
LN = {l["id"]: l for l in TL["lines"]}
OUT = os.environ.get("KP_OUT") or os.path.join(WORK, "out")
os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)


def at(lid, word=None, k=0, end=False):
    l = LN[lid]
    if word is None:
        return l["end"] if end else l["start"]
    txt = "".join(c["c"] for c in l["chars"])
    i = -1
    for _ in range(k + 1):
        i = txt.index(word, i + 1)
    return l["chars"][i + len(word) - 1]["e"] if end else l["chars"][i]["s"]


def _fonts():
    F = {"NS": [(A["font_ns_black"], 900, "normal"), (A["font_ns_bold"], 700, "normal")],
         "CG": [(A["font_cg"], "300 700", "normal"), (A["font_cgi"], "300 700", "italic")],
         "PH": [(A["font_ph_bold"], 700, "normal"), (A["font_ph_medium"], 500, "normal")]}
    if "font_ph_heavy" in A:
        F["PH"].append((A["font_ph_heavy"], 900, "normal"))
    if "font_inter" in A:
        F["INT"] = [(A["font_inter"], "100 900", "normal")]
    if "font_mono" in A:
        F["MONO"] = [(A["font_mono"], 500, "normal")] + ([(A["font_mono_sb"], 600, "normal")] if "font_mono_sb" in A else [])
    return fonts_css(F)


FONTS = _fonts()
GRAIN = A["paper_grain"]
SFX = []
SCENES = []


import styles as _styles  # noqa: E402

ST, P, CTX, INTRO = {}, {}, {}, {}


def _brand():
    """机构名、栏目名：先读工程的 work/brand.json（new_film.py 从技能 assets/brand/ 复制），没有就读技能自带的。"""
    d = {"org": "", "org_en": "", "mark": "", "series": "金融小课堂", "series_en": "FINANCE CLASS"}
    for p in (os.path.join(WORK, "brand.json"),
              os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "brand", "brand.json")):
        if os.path.exists(p):
            d.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if not k.startswith("_")})
            break
    d["full"] = (d["mark"] + " " + d["series"]).strip()
    return d


BRAND = _brand()


def use_style(key="A", lesson="01", topic="", title=""):
    """选模板：A 证券｜A2 证券·数字｜B 蓝图｜C 刊物｜D 雾金｜E 终端｜F 栅格。lesson＝第几课（两位），topic＝英文短题（BOND、FCN）。"""
    ST.clear(); ST.update(_styles.get(key)); ST["key"] = key
    P.clear(); P.update(ST["pal"])
    CTX.clear(); CTX.update(lesson=lesson, topic=topic, title=title)


use_style("A")


def sfx(t, key, vol=0.5):
    SFX.append((round(t, 3), key, vol))


def js(d):
    return json.dumps(d, ensure_ascii=False)


class Sc:
    def __init__(s, cid, g0, g1):
        s.cid, s.g0, s.g1 = cid, g0, g1
        s.body, s.js, s.css = [], [], ""
        SCENES.append(s)

    @property
    def d(s):
        return round(s.g1 - s.g0, 3)

    def l(s, g):
        return round(max(0.0, g - s.g0), 3)

    def add(s, h):
        s.body.append(h)

    def F(s, sel, frm, to, t, d=0.6, ease="power3.out", **kw):
        to = dict(to, duration=d, ease=ease, **kw)
        s.js.append(f'tl.fromTo("{sel}",{js(frm)},{js(to)},{t:.3f});')

    def T(s, sel, to, t, d=0.6, ease="power3.out", **kw):
        to = dict(to, duration=d, ease=ease, **kw)
        s.js.append(f'tl.to("{sel}",{js(to)},{t:.3f});')

    def S(s, sel, v, t=0.0):
        s.js.append(f'tl.set("{sel}",{js(v)},{t:.3f});')

    def raw(s, code):
        s.js.append(code)

    def chars_in(s, sel, t, stagger=0.07, d=0.6, y=36, blur=12):
        s.F(f"{sel} .c", {"opacity": 0, "y": y, "filter": f"blur({blur}px)"},
            {"opacity": 1, "y": 0, "filter": "blur(0px)"}, t, d=d, stagger=stagger)

    def out(s, sels, t, d=0.4, y=-20):
        for k, sel in enumerate(sels):
            s.T(sel, {"opacity": 0, "y": y}, t + k * 0.03, d=d, ease="power2.in")

    def draw(s, sel, t, d=1.4, stagger=0.02):
        s.raw(f'document.querySelectorAll("{sel}").forEach(function(p,i){{var L=p.getTotalLength();p.style.strokeDasharray=L+" "+L;'
              f'tl.fromTo(p,{{strokeDashoffset:L}},{{strokeDashoffset:0,duration:{d},ease:"power2.inOut"}},{t:.3f}+i*{stagger});}});')

    def write(s):
        body = "\n".join(s.body)
        script = "\n".join(s.js) + f'\ntl.to({{}},{{duration:{s.d}}},0);'
        html = scene_html(s.cid, body, script, s.css, FONTS, GRAIN)
        open(os.path.join(OUT, "compositions", s.cid + ".html"), "w", encoding="utf-8").write(html)


def ttl(id_, text, x, y, size=88, w=None, align="left", cls="h1", color=None, extra=""):
    w = w or (1080 - 2 * x if align == "center" else 900)
    col = f"color:{color};" if color else ""
    sp = "".join(f'<span class="c" style="display:inline-block">{esc(c) if c != " " else "&nbsp;"}</span>' for c in text)
    return (f'<div id="{id_}" class="ab {cls}" style="left:{x}px;top:{y}px;width:{w}px;text-align:{align};font-size:{size}px;{col}{extra}">{sp}</div>')


def en(id_, text, x, y, size=30, w=900, align="left", color=None):
    col = f"color:{color};" if color else ""
    return f'<div id="{id_}" class="ab enit" style="left:{x}px;top:{y}px;width:{w}px;text-align:{align};font-size:{size}px;{col}opacity:0">{esc(text)}</div>'


def pill(id_, text, x, y, on=False, dot=True, color="#FF7A2F", size=30):
    d = f'<span class="d" style="background:{color}"></span>' if dot else ""
    return (f'<div id="{id_}" class="pill{" on" if on else ""}" style="left:{x}px;top:{y}px;font-size:{size}px;opacity:0">{d}{esc(text)}</div>')


def video(id_, key, t, d, x=0, y=0, w=1080, h=1920, filt="saturate(.8) brightness(.6)", extra=""):
    return (f'<video id="{id_}" class="clip" data-start="{t:.3f}" data-hf-media-start-basis="local" data-duration="{d:.3f}" src="{A[key]}" muted playsinline '
            f'style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:cover;filter:{filt};{extra}"></video>')


def broll(id_, key, t, d, x=0, y=0, w=1080, h=1920, pos="50% 50%", style=""):
    """按当前模板处理的实拍窗口（A 压暗压蓝、B 蓝晒、C 暖调半调、D 暖调、E 压暗偏青、F 墨蓝×沙金双色调）。t、d 为场景内秒。"""
    v = video(id_ + "-v", key, t, d, 0, 0, w, h, filt=ST["vfilt"], extra=f"object-position:{pos}")
    return (f'<div id="{id_}" class="ab" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;{style}">'
            f'{_styles.broll_html(ST["key"], v)}</div>')


def _next_line(lid):
    ids = [l["id"] for l in TL["lines"]]
    i = ids.index(lid)
    return ids[i + 1] if i + 1 < len(ids) else None


def _w(lid, word):
    txt = "".join(c["c"] for c in LN[lid]["chars"])
    return at(lid, word) if word and word in txt else None


def _ornament(p, kind, center):
    """片头装饰：A 花饰、F 钢蓝花饰、B 圆规线、D 金线拱窗；A2、C、E 不加（背景已有网格／刊头／行情）。"""
    if kind == "rosette":
        if center:
            return f'<div id="{p}-or" class="ab" style="left:160px;top:380px;width:760px;height:760px">{rosette_svg(760, P["paper"], sw=0.7, n=22, k=10, depth=0.15, family=2, opacity=0.55)}</div>'
        return f'<div id="{p}-or" class="ab" style="left:400px;top:470px;width:800px;height:800px">{rosette_svg(800, P["sec"], sw=0.6, n=22, k=11, depth=0.17, opacity=0.5)}</div>'
    if kind == "compass":
        c = "rgba(232,244,255,.5)"
        tk = "".join(f'<line x1="{380 + 330 * math.cos(math.radians(a)):.1f}" y1="{380 + 330 * math.sin(math.radians(a)):.1f}" '
                     f'x2="{380 + 312 * math.cos(math.radians(a)):.1f}" y2="{380 + 312 * math.sin(math.radians(a)):.1f}" stroke="{c}" stroke-width="1.2"/>' for a in range(0, 360, 15))
        return (f'<div id="{p}-or" class="ab" style="left:440px;top:420px;width:760px;height:760px"><svg width="760" height="760" viewBox="0 0 760 760" fill="none">'
                f'<circle cx="380" cy="380" r="330" stroke="{c}" stroke-width="1.4"/><circle cx="380" cy="380" r="250" stroke="{c}" stroke-width="1" stroke-dasharray="6 8"/>'
                f'<path d="M20 380 H740 M380 20 V740" stroke="{c}" stroke-width="1"/>{tk}</svg></div>')
    if kind == "arch":
        g = "#D9B77A"
        return (f'<div id="{p}-or" class="ab" style="left:0;top:0;width:1080px;height:1920px"><svg width="1080" height="1920" fill="none">'
                f'<path d="M270 1080 V700 A270 270 0 0 1 810 700 V1080" stroke="{g}" stroke-width="1.6" opacity=".7"/>'
                f'<path d="M290 1080 V704 A250 250 0 0 1 790 704 V1080" stroke="{g}" stroke-width=".8" opacity=".5"/>'
                f'<path d="M230 1080 H850" stroke="{g}" stroke-width="1.2" opacity=".6"/></svg></div>')
    return ""


def _layout():
    center = ST["align"] == "center"
    X0, BW = (0, 1080) if center else (72, 936)
    return center, X0, BW, ("center" if center else "left")


def std_intro(sc, title, en_title="", line="L01", title_word=None, keep_brand=False):
    """标准片头（每支都用）：logo → 栏目名 → 第 NN 课 → 本课题目（机构名、栏目名在 brand.json）。
    口播第一句念「机构名 栏目名。今天讲：题目。」（如「示例财富 金融小课堂。今天讲：债券投资入门。」）；这句不出字幕，片头的字就是字幕。
    时间挂在这句的逐字时间上。返回第二句（一句话直接定义）开口的全片秒，片头元素在它之前收掉；
    keep_brand=True 时品牌块缩在上方，留到本场景结束。"""
    p, L = sc.cid + "-in", sc.l
    dark = ST["ground"] == "dark"
    center, X0, BW, al = _layout()
    les = CTX.get("lesson", "01")
    INTRO.update(line=line, used=True)
    nxt = _next_line(line)
    t_def = at(nxt) if nxt else at(line, end=True) + 0.6
    B = BRAND
    t_fx = _w(line, B["org"][:2]) or at(line)
    t_ifa = _w(line, B["mark"] or B["series"][:2]) or t_fx + 0.9
    t_cls = _w(line, B["series"]) or t_ifa + 0.7
    t_today = _w(line, "今天讲")
    t_ttl = _w(line, title_word or title) or ((t_today + 0.8) if t_today else at(line, end=True) - 1.4)
    t_today = t_today or t_ttl
    tb = min(t_today, t_ttl) - 0.3
    fg, mute = P["text"], P["mute"]
    logo = A["logo"] if (dark or "logo_ink" not in A) else A["logo_ink"]
    nsf = ST["title_font"] == "NS"
    mono_k = ST["kicker_font"] == "MONO"
    kick = "font:500 18px/1 MONO;letter-spacing:4px" if mono_k else "font:700 21px/1 CG;letter-spacing:9px"
    sn = "font:900 112px/1.12 NS;letter-spacing:6px" if nsf else "font:900 118px/1.1 PH;letter-spacing:2px"
    mk = esc(B["mark"])
    ifa = "" if not mk else ((f'<span style="font:700 124px/1 CG;letter-spacing:2px">{mk}</span> ' if nsf
                              else f'<span style="font:900 126px/1 INT;letter-spacing:-.03em">{mk}</span> '))
    kk = " · ".join(x for x in (B["org_en"], B["series_en"]) if x)
    if dark:
        chip = (f"display:inline-block;height:46px;padding:0 26px;border:1.5px solid {P['acc']};border-radius:23px;color:{P['text']};white-space:nowrap;"
                + ("font:500 17px/44px MONO;letter-spacing:3px" if mono_k else "font:700 20px/44px CG;letter-spacing:5px"))
    else:
        chip = f"display:inline-block;height:46px;padding:0 22px;border-radius:23px;background:{P['ink']};color:{P['bg']};font:500 18px/46px MONO;letter-spacing:3px;white-space:nowrap"
    BR = 610
    sc.add(_ornament(p, ST.get("orn"), center))
    sc.add(f'<div id="{p}-br" class="ab" style="left:{X0}px;top:{BR}px;width:{BW}px;height:420px">'
           f'<img id="{p}-lg" src="{logo}" style="position:absolute;left:{390 if center else 0}px;top:0;width:300px;opacity:0">'
           f'<div id="{p}-kk" class="ab" style="left:0;width:{BW}px;top:118px;text-align:{al};{kick};color:{mute};opacity:0;white-space:nowrap">{esc(kk)}</div>'
           f'<div id="{p}-sn" class="ab" style="left:{0 if center else -6}px;width:{BW}px;top:160px;text-align:{al};{sn};color:{fg};white-space:nowrap">{ifa}{esc(B["series"])}</div>'
           f'<div class="ab" style="left:0;width:{BW}px;top:322px;text-align:{al}"><span id="{p}-chip" style="{chip};opacity:0">LESSON {les} · 第 {les} 课</span></div></div>')
    size = min(112, int(BW * 0.94 / max(1, len(title)) - 10))
    ty = 650 if center else 676
    tfam = "NS" if nsf else "PH"
    sc.add(ttl(f"{p}-t", title, X0, ty, size=size, w=BW, align=al,
               extra=f"font-family:{tfam};color:{fg};letter-spacing:10px;white-space:nowrap;" + ("padding-left:10px" if center else "")))
    outs = [f"#{p}-t"]
    if en_title:
        ef = ("font:italic 500 36px/1 CG;letter-spacing:6px" if ST["en_font"] == "CG" else "font:500 22px/1 MONO;letter-spacing:4px")
        sc.add(f'<div id="{p}-te" class="ab" style="left:{X0}px;top:{ty + size + 42}px;width:{BW}px;text-align:{al};{ef};color:{mute};opacity:0;white-space:nowrap">{esc(en_title)}</div>')
        outs.append(f"#{p}-te")
    if not center:
        sc.add(f'<div id="{p}-ru" class="ab" style="left:72px;top:612px;width:936px;height:2px;background:{fg};opacity:.8"></div>')
        sc.add(f'<div id="{p}-td" class="ab" style="left:72px;top:632px;font:500 18px/1 MONO;letter-spacing:3px;color:{P["acc2"]};opacity:0">TODAY · 今天讲</div>')
        sc.F(f"#{p}-ru", {"scaleX": 0, "transformOrigin": "0% 50%"}, {"scaleX": 1}, L(t_today) + 0.05, d=0.8, ease="power3.inOut")
        sc.F(f"#{p}-td", {"opacity": 0, "y": 8}, {"opacity": 1, "y": 0}, L(t_today) + 0.1, d=0.5)
        outs += [f"#{p}-ru", f"#{p}-td"]
    # 装饰描线
    if ST.get("orn"):
        sc.draw(f"#{p}-or path, #{p}-or circle, #{p}-or line", 0.05, d=1.7, stagger=0.02)
        sc.F(f"#{p}-or", {"rotation": -6}, {"rotation": 14}, 0, d=max(1.0, L(t_def)), ease="none") if ST["orn"] in ("rosette", "compass") else None
        sc.T(f"#{p}-or", {"opacity": 0.35}, L(tb), d=0.8)
        sc.T(f"#{p}-or", {"opacity": 0}, L(t_def) - 0.3, d=0.4)
    sfx(max(0.05, at(line) - 0.5), "sfx_air", 0.42)
    sc.F(f"#{p}-lg", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, L(t_fx) - 0.25, d=0.7)
    sc.F(f"#{p}-kk", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t_ifa) - 0.4, d=0.6)
    sc.F(f"#{p}-sn", {"clipPath": "inset(0% 50% 0% 50%)" if center else "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)"}, L(t_ifa) - 0.12, d=0.9)
    sc.F(f"#{p}-chip", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}, L(t_cls) + 0.55, d=0.5)
    sfx(t_ifa - 0.05, "sfx_tick", 0.35)
    sfx(t_cls + 0.55, "sfx_tick", 0.28)
    # 品牌块收到上方，接本课题目
    sc.T(f"#{p}-br", {"y": 318 - BR, "scale": 0.5, "transformOrigin": "50% 0%" if center else "0% 0%"}, L(tb), d=0.8, ease="power3.inOut")
    sc.chars_in(f"#{p}-t", L(t_ttl) - 0.05, stagger=0.07, d=0.6, y=36, blur=14)
    if en_title:
        sc.F(f"#{p}-te", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t_ttl) + 0.4, d=0.6)
    sfx(t_ttl, "sfx_air", 0.32)
    sc.out(outs, L(t_def) - 0.3, d=0.35)
    sc.T(f"#{p}-br", {"opacity": 0}, (sc.d - 0.6) if keep_brand else (L(t_def) - 0.35), d=0.45)
    return t_def


def std_outro(sc, title, t0, note=None):
    """落版（每支都用）：logo、栏目名 · 第 NN 课、题目、投教声明。note 再加一行（如「结构化票据仅供专业投资者参考」）。t0 为全片秒。"""
    p, L = sc.cid + "-out", sc.l
    dark = ST["ground"] == "dark"
    center, X0, BW, al = _layout()
    les = CTX.get("lesson", "01")
    logo = A["logo"] if (dark or "logo_ink" not in A) else A["logo_ink"]
    fg, mute = P["text"], P["mute"]
    tfam = "NS" if ST["title_font"] == "NS" else "PH"
    if ST.get("orn") == "rosette" and center:
        sc.add(f'<div id="{p}-or" class="ab" style="left:200px;top:500px;width:680px;height:680px;opacity:0">{rosette_svg(680, P["paper"], sw=0.6, n=22, k=10, depth=0.15, family=2, opacity=0.5)}</div>')
        sc.F(f"#{p}-or", {"opacity": 0, "scale": 0.85}, {"opacity": 0.42, "scale": 1}, L(t0), d=1.4, ease="power2.out")
    if dark:
        sc.add(f'<div id="{p}-sh" class="ab" style="left:140px;top:600px;width:800px;height:520px;opacity:0;background:radial-gradient(50% 50% at 50% 50%,rgba(0,0,0,.55),rgba(0,0,0,0))"></div>')
        sc.F(f"#{p}-sh", {"opacity": 0}, {"opacity": 1}, L(t0) + 0.1, d=0.8)
    sc.add(f'<img id="{p}-lg" class="ab" src="{logo}" style="left:{290 if center else 72}px;top:690px;width:{500 if center else 420}px;opacity:0">')
    sc.add(f'<div id="{p}-k" class="ab" style="left:{X0}px;width:{BW}px;top:{850 if center else 830}px;text-align:{al};font:500 20px/1 MONO;letter-spacing:4px;color:{P["acc2"] if not dark else P["acc"]};opacity:0">{esc(BRAND["full"])} · LESSON {les}</div>')
    sc.add(f'<div id="{p}-t" class="ab" style="left:{X0}px;width:{BW}px;top:{892 if center else 872}px;text-align:{al};font:900 68px/1.15 {tfam};letter-spacing:6px;color:{fg};opacity:0;white-space:nowrap">{esc(title)}</div>')
    if not center:
        sc.add(f'<div id="{p}-ru" class="ab" style="left:72px;top:990px;width:936px;height:2px;background:{fg};opacity:.8"></div>')
        sc.F(f"#{p}-ru", {"scaleX": 0, "transformOrigin": "0% 50%"}, {"scaleX": 1}, L(t0) + 0.4, d=1.0, ease="power3.inOut")
    dis = "本视频仅作投资者教育之用，不构成任何投资建议。<br>投资涉及风险，请审慎决策。" + (f"<br>{esc(note)}" if note else "")
    sc.add(f'<div id="{p}-d" class="ab" style="left:{X0 + (48 if center else 0)}px;width:{BW - (96 if center else 0)}px;top:1150px;text-align:{al};font:500 22px/1.65 PH;color:{mute};opacity:0;white-space:normal">{dis}</div>')
    sc.F(f"#{p}-lg", {"opacity": 0, "y": 18, "filter": "blur(10px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)"}, L(t0) + 0.25, d=0.9)
    sc.F(f"#{p}-k", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t0) + 0.6, d=0.6)
    sc.F(f"#{p}-t", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}, L(t0) + 0.75, d=0.6)
    sc.F(f"#{p}-d", {"opacity": 0}, {"opacity": 1}, L(t0) + 1.0, d=0.6)
    sfx(t0, "sfx_air", 0.42)


def header(sc, pfx, num, zh, enz, t, color="#FF7A2F"):
    """理由/风险段的统一页眉：大号斜体编号＋标题＋英文。"""
    sc.add(f'<div id="{pfx}-n" class="ab" style="left:72px;top:318px;font:italic 600 190px/1 CG;color:{color};opacity:0">{num}</div>')
    sc.add(ttl(f"{pfx}-t", zh, 300, 360, size=84, w=720))
    sc.add(en(f"{pfx}-e", enz, 304, 470, size=30, w=700))
    sc.F(f"#{pfx}-n", {"opacity": 0, "x": -40}, {"opacity": 0.95, "x": 0}, t, d=0.7)
    sc.chars_in(f"#{pfx}-t", t + 0.08, stagger=0.06)
    sc.F(f"#{pfx}-e", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0}, t + 0.35, d=0.6)


def header_out(sc, pfx, t):
    sc.out([f"#{pfx}-n", f"#{pfx}-t", f"#{pfx}-e"], t)


def mini_cert(id_, x, y, w, h, title, sub, extra_body="", style=""):
    return (f'<div id="{id_}" class="ab mc" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">'
            f'<div class="mcp"></div>{border_svg(w, h, "#22405E", sw=0.6, inset=10, r=8, n=5, amp=3.2, wl=13.0, frame=True)}'
            f'<div class="mct">{esc(title)}</div><div class="mcs">{esc(sub)}</div>{extra_body}</div>')


MC_CSS = """
.mc .mcp{position:absolute;inset:0;border-radius:10px;background:radial-gradient(120% 90% at 30% 20%,#FBF6EA,#F0E7D3 60%,#E3D6BB);box-shadow:0 18px 40px rgba(0,0,0,.4)}
.mc svg{position:absolute;left:0;top:0}
.mc .mct{position:absolute;left:0;right:0;top:26px;text-align:center;font:900 40px/1 NS;color:#1A3350;letter-spacing:6px}
.mc .mcs{position:absolute;left:0;right:0;top:76px;text-align:center;font:600 17px/1 CG;letter-spacing:5px;color:rgba(34,64,94,.7)}
.glass{position:absolute;border-radius:22px;background:rgba(9,16,30,.62);border:1.5px solid rgba(243,236,221,.2);box-shadow:0 30px 70px rgba(0,0,0,.35)}
.badge{position:absolute;width:58px;height:58px;border-radius:50%;border:2px solid #FF7A2F;color:#FF7A2F;font:700 30px/54px CG;text-align:center}
"""


def cap_mark(t, keywords):
    out = esc(t)
    for k in sorted(keywords, key=len, reverse=True):
        out = out.replace(esc(k), f'<span class="em">{esc(k)}</span>')
    return out


def write_index(title, chapters, tracker, keywords=(), no_cap=(), dark=(), risk=(), plates=()):
    """chapters: [(编号, 章名, 起秒)]；tracker: 章节条（出现秒, 消失秒）。
    dark: [(起, 止)] 整屏翻深色（F 栅格的风险章）；risk: [(起, 止)] 底部泛红；plates: [(起, 止, 素材键)] E 终端的背景实拍。"""
    SH = _styles.shell(ST["key"], dict(DUR=DUR, A=A, brand=BRAND, lesson=CTX.get("lesson", "01"), topic=CTX.get("topic", ""), title=CTX.get("title", ""),
                                       dark=dark, risk=risk, plates=plates))
    cap_from = -1.0
    if INTRO.get("used") and _next_line(INTRO["line"]):
        cap_from = at(_next_line(INTRO["line"])) - 0.2
    caps = ""
    cjs = ""
    for i, c in enumerate(CAPS):
        s0, s1 = c["start"], c["end"]
        if s0 < cap_from:
            continue
        if i + 1 < len(CAPS) and CAPS[i + 1]["start"] - s1 < 0.35:
            s1 = CAPS[i + 1]["start"] - 0.02
        txt = c["text"].replace("——", " ")
        if txt in no_cap:
            continue
        caps += f'<div id="cp{i}" class="cap">{cap_mark(txt, keywords)}</div>\n'
        cjs += (f'tl.fromTo("#cp{i}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.14,ease:"power2.out"}},{s0 - 0.04:.3f});'
                f'tl.to("#cp{i}",{{opacity:0,duration:0.1}},{max(s0 + 0.2, s1 - 0.06):.3f});\n')
    # 章节条
    trk = '<div id="trk" style="position:absolute;left:72px;top:284px;width:936px;height:44px;opacity:0">'
    tw = 936 / max(1, len(chapters))
    for k, (n, nm, _) in enumerate(chapters):
        trk += (f'<div id="tk{k}" class="tki" style="left:{k * tw:.0f}px;width:{tw:.0f}px"><b>{n}</b>{nm}</div>')
    trk += f'<div class="tkl"></div><div id="tkbar" class="tkb" style="width:{tw - 24:.0f}px"></div></div>'
    tjs = f'tl.fromTo("#trk",{{opacity:0,y:-10}},{{opacity:1,y:0,duration:0.6}},{tracker[0]:.3f});\n'
    for k, (_, _, t) in enumerate(chapters):
        tjs += f'tl.to(".tki",{{opacity:0.38,duration:0.3}},{t + 0.1:.3f});tl.to("#tk{k}",{{opacity:1,duration:0.4}},{t + 0.15:.3f});'
        tjs += f'tl.to("#tkbar",{{x:{k * tw:.0f},duration:0.6,ease:"power3.inOut"}},{t + 0.1:.3f});\n'
    tjs += f'tl.to("#trk",{{opacity:0,duration:0.5}},{tracker[1]:.3f});\n'
    hosts = ""
    for k, sc in enumerate(SCENES):
        a0 = math.floor(sc.g0 * 1000 + 1e-6) / 1000
        a1 = math.floor(sc.g1 * 1000 + 1e-6) / 1000
        hosts += (f'<div id="{sc.cid}" data-composition-id="{sc.cid}" data-composition-src="compositions/{sc.cid}.html" data-start="{a0:.3f}" '
                  f'data-duration="{a1 - a0:.3f}" data-track-index="{2 + k % 2}" data-width="{W}" data-height="{H}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:5"></div>\n')
    sfx_tags = ""
    for k, (t, key, vol) in enumerate(sorted(SFX)):
        if t < 0 or t > DUR - 0.3:
            continue
        sfx_tags += f'<audio id="fx{k}" class="clip" data-start="{t:.3f}" data-duration="1.0" data-track-index="{30 + k % 4}" data-volume="{vol}" src="{A[key]}"></audio>\n'
    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(title)}</title>
<script src="assets/gsap.min.js"></script>
<style>
{FONTS}
body{{margin:0;background:#000}}
{SH["css"]}
</style></head>
<body>
<div id="main" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{SH["back"]}
{hosts}
<div style="position:absolute;inset:0;z-index:8;pointer-events:none">{SH["front"]}{trk}</div>
<div style="position:absolute;inset:0;z-index:9;pointer-events:none">{caps}</div>
<div id="grain" style="z-index:10"></div>
<audio id="voice" class="clip" data-start="0" data-duration="{DUR}" data-track-index="20" data-volume="1" src="{A['voice']}"></audio>
<audio id="bgm" class="clip" data-start="0" data-duration="{DUR}" data-track-index="21" data-volume="1" src="{A['bgm']}"></audio>
{sfx_tags}</div>
<script>
const tl = gsap.timeline({{paused:true}});
{SH["js"]}{tjs}{cjs}tl.to({{}},{{duration:{DUR}}},0);
window.__timelines = window.__timelines || {{}};
window.__timelines.main = tl;
</script>
</body></html>
"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(stamp_ids(html, "main"))


def write_all(title, chapters, tracker, keywords=(), no_cap=(), dark=(), risk=(), plates=()):
    for sc in SCENES:
        sc.write()
    write_index(title, chapters, tracker, keywords, no_cap, dark, risk, plates)
    print(f"场景 {len(SCENES)} 个、音效 {len(SFX)} 个、字幕 {len(CAPS)} 条 → {OUT}")
