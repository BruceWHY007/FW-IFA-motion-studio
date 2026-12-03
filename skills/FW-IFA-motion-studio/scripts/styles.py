# -*- coding: utf-8 -*-
"""七套模板的外壳：背景怎么动、细节件、字幕和章节条的配色、实拍怎么处理。

film.py 开头一行选模板：use_style("F", lesson="03", topic="FCN")
  A 证券  A2 证券·数字（也可写 A′）  B 蓝图  C 刊物  D 雾金  E 终端  F 栅格
外壳只管「底」和「边」。主物件、图表每支片按内容重画，各套物件的画法见 references/07 和 templates/。
"""
import math
from kp import rosette_svg, esc

# ── 字幕阴影（深底用贴字细阴影，浅底用纸色光晕；不压黑带）
CS_DARK = "0 0 2px rgba(0,0,0,.85),0 2px 6px rgba(0,0,0,.55),0 6px 22px rgba(0,0,0,.45)"


def cs_light(rgb):
    return f"0 0 3px rgba({rgb},.95),0 0 14px rgba({rgb},.95),0 0 30px rgba({rgb},.7)"


STYLES = {
    "A": dict(
        name="证券", en="ENGRAVED", ground="dark", main="#0A1222", align="center", orn="rosette",
        title_font="NS", en_font="CG", kicker_font="CG",
        pal=dict(bg="#0F1C31", text="#F3ECDD", mute="rgba(243,236,221,.6)", line="rgba(243,236,221,.18)",
                 paper="#F3ECDD", ink="#22405E", acc="#FF7A2F", acc2="#E85E14", sec="#8FB8D8", sec2="#C9A876", risk="#E5483F"),
        vars={"--fg": "#F3ECDD", "--em": "#FF8A45", "--cs": CS_DARK, "--tkn": "#FF7A2F", "--tkb": "#FF7A2F"},
        vfilt="saturate(.75) brightness(.6)",
        vlayers=['<div style="position:absolute;inset:0;background:#1A3050;mix-blend-mode:multiply;opacity:.55"></div>'],
    ),
    "A2": dict(
        name="证券·数字", en="ENGRAVED · DIGITAL", ground="dark", main="#050B16", align="center", orn=None,
        title_font="NS", en_font="CG", kicker_font="MONO",
        pal=dict(bg="#0F1D36", text="#F3ECDD", mute="rgba(200,220,245,.6)", line="rgba(170,205,245,.2)",
                 paper="#F3ECDD", ink="#22405E", acc="#FF7A2F", acc2="#E85E14", sec="#7FB2E8", sec2="#AFC6E0", risk="#E5483F"),
        vars={"--fg": "#EEF3FA", "--em": "#FF8A45", "--cs": CS_DARK, "--tkn": "#7FB2E8", "--tkb": "#FF7A2F"},
        vfilt="saturate(.6) brightness(.58)",
        vlayers=['<div style="position:absolute;inset:0;background:#10284A;mix-blend-mode:multiply;opacity:.6"></div>'],
    ),
    "B": dict(
        name="蓝图", en="BLUEPRINT", ground="dark", main="#0B3157", align="left", orn="compass",
        title_font="NS", en_font="CG", kicker_font="CG",
        pal=dict(bg="#164E7E", text="#F2F8FF", mute="rgba(222,238,255,.72)", line="rgba(232,244,255,.62)",
                 paper="#F7F0E2", ink="#1A4C78", acc="#FF7A2F", acc2="#E85E14", sec="#F2C878", sec2="#8FC3EE", risk="#FF8A6A"),
        vars={"--fg": "#F2F8FF", "--em": "#FFC56E", "--cs": "0 0 2px rgba(5,25,50,.9),0 2px 8px rgba(5,25,50,.6),0 6px 22px rgba(5,25,50,.5)",
              "--tkn": "#F2C878", "--tkb": "#F2C878"},
        vfilt="grayscale(1) contrast(1.25) brightness(1.05)",
        vlayers=['<div style="position:absolute;inset:0;background:#1A5A92;mix-blend-mode:multiply"></div>',
                 '<div style="position:absolute;inset:0;background:#0E3A63;mix-blend-mode:screen;opacity:.35"></div>'],
    ),
    "C": dict(
        name="刊物", en="EDITORIAL", ground="light", main="#2A2119", align="left", orn=None,
        title_font="NS", en_font="CG", kicker_font="CG",
        pal=dict(bg="#F2EBDD", text="#1A1714", mute="#6B6152", line="rgba(26,23,20,.25)",
                 paper="#FCF9F2", ink="#1A1714", acc="#E0561A", acc2="#C2470F", sec="#24507A", sec2="#DCE5EE", risk="#B8322A"),
        vars={"--fg": "#1C1813", "--em": "#E0570F", "--cs": cs_light("246,240,228"), "--tkn": "#E0561A", "--tkb": "#1A1714"},
        vfilt="grayscale(1) contrast(1.35) brightness(1.08)",
        vlayers=['<div style="position:absolute;inset:0;background:#EFE6D3;mix-blend-mode:multiply"></div>',
                 '<div style="position:absolute;inset:0;background:#3B2416;mix-blend-mode:lighten;opacity:.9"></div>',
                 '<div style="position:absolute;inset:0;background:radial-gradient(circle,rgba(26,23,20,.55) 1.1px,transparent 1.7px) 0 0/6px 6px;mix-blend-mode:multiply;opacity:.55"></div>'],
    ),
    "D": dict(
        name="雾金", en="PRIVATE", ground="dark", main="#0A0705", align="center", orn="arch",
        title_font="NS", en_font="CG", kicker_font="CG",
        pal=dict(bg="#120C08", text="#F6EEDF", mute="rgba(236,214,170,.8)", line="rgba(217,183,122,.45)",
                 paper="#F6EEDF", ink="#3A2A18", acc="#FF7A2F", acc2="#E85E14", sec="#1F6B5C", sec2="#D9B77A", risk="#E5483F"),
        vars={"--fg": "#F6EEDF", "--em": "#FFB066", "--cs": CS_DARK, "--tkn": "#D9B77A", "--tkb": "#D9B77A"},
        vfilt="sepia(.35) saturate(.8) contrast(1.08) brightness(.82)",
        vlayers=['<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,18,8,.1),rgba(30,18,8,.55))"></div>'],
    ),
    "E": dict(
        name="终端", en="MARKETS", ground="dark", main="#020606", align="left", orn=None,
        title_font="NS", en_font="MONO", kicker_font="MONO",
        pal=dict(bg="#04100F", text="#EFFAF6", mute="rgba(170,235,215,.7)", line="rgba(63,224,176,.3)",
                 paper="#EFFAF6", ink="#0B3B36", acc="#FF7A2F", acc2="#E85E14", sec="#3FE0B0", sec2="#FFB547", risk="#FF6A4A"),
        vars={"--fg": "#EFFAF6", "--em": "#FFB547", "--cs": CS_DARK, "--tkn": "#3FE0B0", "--tkb": "#3FE0B0"},
        vfilt="saturate(.55) brightness(.62) contrast(1.05)",
        vlayers=['<div style="position:absolute;inset:0;background:#0B3B36;mix-blend-mode:color;opacity:.7"></div>'],
    ),
    "F": dict(
        name="栅格", en="GRID", ground="light", main="#EEEAE2", align="left", orn="rosette",
        title_font="PH", en_font="MONO", kicker_font="MONO",
        pal=dict(bg="#EEEAE2", text="#15213B", mute="#8A8F9C", line="rgba(21,33,59,.25)",
                 paper="#F7ECD8", ink="#15213B", acc="#FF7A2F", acc2="#E85E14", sec="#7F98B4", sec2="#EAD9B8",
                 sec3="#C9A876", navy="#22365E", night="#0E1830", risk="#E85E14"),
        vars={"--fg": "#15213B", "--em": "#E85E14", "--cs": cs_light("236,234,228"), "--tkn": "#15213B", "--tkb": "#15213B",
              "--hair": "rgba(21,33,59,.06)", "--hair2": "rgba(21,33,59,.03)"},
        dark_vars={"--fg": "#F1EDE5", "--em": "#FF8A45", "--cs": "0 0 3px rgba(14,24,48,.92),0 0 14px rgba(14,24,48,.92),0 0 30px rgba(14,24,48,.7)",
                   "--tkn": "#F1EDE5", "--tkb": "#F1EDE5", "--hair": "rgba(236,234,228,0)", "--hair2": "rgba(236,234,228,0)"},
        vfilt="grayscale(1) contrast(1.3) brightness(1.06)",
        duo=("#1E3158", "#EFD9B4"),
    ),
}
STYLES["A′"] = STYLES["A2"]
STYLES["A'"] = STYLES["A2"]

TRK_CSS = {
    "default": """.tki{position:absolute;top:0;height:44px;text-align:center;font:500 23px/40px PH;color:var(--fg);opacity:.38;white-space:nowrap}
.tki b{font:italic 700 24px/40px CG;color:var(--tkn);margin-right:8px}
.tkl{position:absolute;left:0;right:0;top:44px;height:1px;background:var(--fg);opacity:.2}
.tkb{position:absolute;left:12px;top:43px;height:3px;border-radius:2px;background:var(--tkb)}""",
    "mono": """.tki{position:absolute;top:0;height:40px;font:500 22px/36px PH;color:var(--fg);opacity:.4;white-space:nowrap}
.tki b{font:500 15px/36px MONO;letter-spacing:2px;margin-right:10px;color:var(--tkn)}
.tkl{position:absolute;left:0;right:0;top:42px;height:1px;background:var(--fg);opacity:.25}
.tkb{position:absolute;left:0;top:40px;height:5px;background:var(--tkb)}""",
}


def get(key):
    if key not in STYLES:
        raise SystemExit(f"没有模板 {key}：可选 A A2 B C D E F")
    return STYLES[key]


def _vars(d):
    return ";".join(f"{k}:{v}" for k, v in d.items())


def _set_vars(d):
    return "{" + ",".join(f'"{k}":"{v}"' for k, v in d.items()) + "}"


def _crosshairs(color="rgba(175,210,250,.42)"):
    s = '<svg id="tx" width="1080" height="1920" style="position:absolute;left:0;top:0">'
    for x in range(108, 1000, 144):
        for y in range(300, 1460, 144):
            s += f'<path d="M{x - 6} {y} h12 M{x} {y - 6} v12" stroke="{color}" stroke-width="1.2"/>'
    return s + "</svg>"


def _dial(size=900, rgb="170,205,245"):
    c = size / 2
    r = c - 4
    s = (f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}"><circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="rgba({rgb},.12)" stroke-width="1.2"/>'
         f'<circle cx="{c}" cy="{c}" r="{r - 42}" fill="none" stroke="rgba({rgb},.07)" stroke-width="1" stroke-dasharray="3 7"/>')
    for i in range(120):
        a = math.radians(i * 3)
        major = i % 10 == 0
        L = 18 if major else 8
        s += (f'<line x1="{c + r * math.cos(a):.1f}" y1="{c + r * math.sin(a):.1f}" x2="{c + (r - L) * math.cos(a):.1f}" y2="{c + (r - L) * math.sin(a):.1f}" '
              f'stroke="rgba({rgb},{.35 if major else .16})" stroke-width="{1.4 if major else 1}"/>')
    return s + "</svg>"


def _corners(rgb, y0=250, y1=1500, inset=56, size=26):
    st = f"position:absolute;width:{size}px;height:{size}px;border-color:rgba({rgb});border-style:solid;border-width:0"
    return (f'<i style="{st};left:{inset}px;top:{y0}px;border-left-width:1.5px;border-top-width:1.5px"></i>'
            f'<i style="{st};right:{inset}px;top:{y0}px;border-right-width:1.5px;border-top-width:1.5px"></i>'
            f'<i style="{st};left:{inset}px;top:{y1}px;border-left-width:1.5px;border-bottom-width:1.5px"></i>'
            f'<i style="{st};right:{inset}px;top:{y1}px;border-right-width:1.5px;border-bottom-width:1.5px"></i>')


def _runs(left, right, y=1500, font="MONO", extra=""):
    ff = "font-family:PH;letter-spacing:2px;" if font == "PH" else ""
    return (f'<div class="run" style="left:72px;top:{y}px;{ff}{extra}">{esc(left)}</div>'
            f'<div class="run" style="left:508px;top:{y}px;width:500px;text-align:right;{extra}">{esc(right)}</div>')


def _rng(seed):
    x = [seed]

    def f():
        x[0] = (x[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return x[0] / 0x7FFFFFFF
    return f


def shell(key, ctx):
    """返回 dict(css, back, front, js)。back 在场景下面，front 在场景上面、字幕下面。
    ctx: DUR, A（素材表）, lesson, topic, dark=[(起,止)]（F 用：整屏翻深色）, risk=[(起,止)]（风险段底部泛红）, plates=[(起,止,素材键)]（E 用：背景实拍）"""
    s = get(key)
    DUR, A = ctx["DUR"], ctx["A"]
    les, topic = ctx.get("lesson", "01"), ctx.get("topic", "")
    right = f"LESSON {les}" + (f" · {topic}" if topic else "")
    b = ctx.get("brand") or {}
    full = b.get("full") or (b.get("mark", "") + " " + b.get("series", "金融小课堂")).strip()
    BR_EN = " · ".join(x for x in (b.get("org_en", ""), full) if x)   # 底部小字：英文机构名 · 栏目名
    BR_ZH = " · ".join(x for x in (b.get("org", ""), full) if x)      # 底部小字：中文机构名 · 栏目名
    SE = b.get("series_en", "FINANCE CLASS")
    css = (f'#main{{position:relative;width:1080px;height:1920px;overflow:hidden;background:{s["main"]};{_vars(s["vars"])}}}\n'
           '.cap{position:absolute;left:72px;width:936px;top:1330px;text-align:center;font:700 52px/1.25 PH;color:var(--fg);letter-spacing:1px;text-shadow:var(--cs);opacity:0;z-index:9}\n'
           '.cap .em{color:var(--em)}\n'
           '.run{position:absolute;font:500 15px/1 MONO;letter-spacing:2.6px;color:var(--fg);opacity:.5;white-space:nowrap}\n'
           f'#grain{{position:absolute;inset:0;background:url("{A["film_grain"]}");background-size:256px 256px;opacity:{.07 if s["ground"] == "light" else .05};mix-blend-mode:{"multiply" if s["ground"] == "light" else "overlay"}}}\n'
           '#risk{position:absolute;inset:0;background:radial-gradient(95% 55% at 50% 100%,rgba(229,72,63,.24),rgba(229,72,63,0));opacity:0}\n')
    css += TRK_CSS["mono" if key == "F" else "default"] + "\n"
    back, front, js = "", "", ""
    tex = lambda k: A.get(k)

    if key == "A":
        css += ("#bg{position:absolute;inset:0;background:radial-gradient(130% 80% at 50% 38%,#18304F 0%,#0F1C31 45%,#070D18 100%)}\n"
                "#bgr{position:absolute;left:-310px;top:110px;width:1700px;height:1700px;opacity:.05}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(120% 75% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)}\n")
        back = f'<div id="bg"></div><div id="bgr">{rosette_svg(1700, "#F3ECDD", sw=1.0, n=26, k=12, depth=0.14, family=2)}</div><div id="vig"></div>'
        js = f'tl.fromTo("#bgr",{{rotation:0}},{{rotation:70,duration:{DUR},ease:"none"}},0);\n'
        front = _runs(BR_EN, right, extra="font-family:CG;font-weight:600;letter-spacing:5px;font-size:17px")

    elif s is STYLES["A2"]:
        css += ("#bg{position:absolute;inset:0;background:radial-gradient(110% 70% at 50% 36%,#0F1D36 0%,#08111F 55%,#03060C 100%)}\n"
                "#tg{position:absolute;inset:-144px;background-image:linear-gradient(rgba(150,190,240,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(150,190,240,.05) 1px,transparent 1px),"
                "linear-gradient(rgba(150,190,240,.11) 1px,transparent 1px),linear-gradient(90deg,rgba(150,190,240,.11) 1px,transparent 1px);"
                "background-size:36px 36px,36px 36px,144px 144px,144px 144px;-webkit-mask-image:radial-gradient(78% 58% at 50% 42%,#000 30%,transparent 100%);mask-image:radial-gradient(78% 58% at 50% 42%,#000 30%,transparent 100%)}\n"
                "#dial{position:absolute;left:90px;top:350px;width:900px;height:900px;opacity:.55}\n"
                "#rul{position:absolute;left:24px;top:300px;width:10px;height:1180px;background:repeating-linear-gradient(180deg,rgba(170,205,245,.32) 0 1px,transparent 1px 24px)}\n"
                "#rul2{position:absolute;right:24px;top:300px;width:22px;height:1180px;background:repeating-linear-gradient(180deg,rgba(170,205,245,.32) 0 1px,transparent 1px 120px)}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(120% 75% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)}\n")
        back = f'<div id="bg"></div><div id="tg"></div>{_crosshairs()}<div id="dial">{_dial()}</div><div id="rul"></div><div id="rul2"></div><div id="vig"></div>'
        js = (f'tl.fromTo("#tg",{{y:0}},{{y:-144,duration:{DUR},ease:"none"}},0);'
              f'tl.fromTo("#dial",{{rotation:0}},{{rotation:24,duration:{DUR},ease:"none"}},0);\n')
        front = f'<div style="position:absolute;inset:0">{_corners("170,205,245,.4")}</div>' + _runs(BR_EN, right + " · 示意", y=1508)

    elif key == "B":
        css += ("#bg{position:absolute;inset:0;background:radial-gradient(70% 40% at 45% 30%,#20649A,#164E7E 55%,#0E3A63 100%)}\n"
                + (f'#tex{{position:absolute;inset:0;background:url("{tex("tex_cyan")}");background-size:1240px 3000px;mix-blend-mode:overlay;opacity:.55}}\n' if tex("tex_cyan") else "")
                + "#bpg{position:absolute;left:0;top:-200px;width:1080px;height:2320px;background:"
                  "linear-gradient(rgba(225,240,255,.15) 1.5px,transparent 1.5px) 0 0/200px 200px,linear-gradient(90deg,rgba(225,240,255,.15) 1.5px,transparent 1.5px) 0 0/200px 200px,"
                  "linear-gradient(rgba(225,240,255,.055) 1px,transparent 1px) 0 0/40px 40px,linear-gradient(90deg,rgba(225,240,255,.055) 1px,transparent 1px) 0 0/40px 40px}\n"
                "#fr1{position:absolute;left:36px;top:150px;width:1008px;height:1620px;border:2.5px solid rgba(232,244,255,.55)}\n"
                "#fr2{position:absolute;left:46px;top:160px;width:988px;height:1600px;border:1px solid rgba(232,244,255,.26)}\n"
                ".zl{position:absolute;font:500 15px/1 MONO;color:rgba(232,244,255,.55)}\n"
                "#tb{position:absolute;left:600px;top:1664px;width:434px;height:94px;border:2px solid rgba(232,244,255,.55);font:500 16px/1 MONO;color:rgba(232,244,255,.8)}\n"
                "#tb div{position:absolute;padding:9px 12px;border-color:rgba(232,244,255,.4)}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(115% 72% at 50% 44%,rgba(0,0,0,0) 55%,rgba(2,16,34,.5))}\n")
        zl = "".join(f'<div class="zl" style="left:16px;top:{300 + i * 280}px">{c}</div><div class="zl" style="left:1054px;top:{300 + i * 280}px">{c}</div>' for i, c in enumerate("ABCDE"))
        zl += "".join(f'<div class="zl" style="left:{150 + i * 200}px;top:124px">{n}</div><div class="zl" style="left:{150 + i * 200}px;top:1782px">{n}</div>' for i, n in enumerate("12345"))
        tb = (f'<div id="tb"><div style="left:0;top:0;width:140px;height:47px;border-right:1px solid;border-bottom:1px solid">DWG-{les}</div>'
              f'<div style="left:140px;top:0;width:290px;height:47px;border-bottom:1px solid;font-family:PH;font-size:18px">{esc(ctx.get("title", ""))} · 示意</div>'
              '<div style="left:0;top:47px;width:140px;height:45px;border-right:1px solid">SCALE 示意</div>'
              f'<div style="left:140px;top:47px;width:290px;height:45px;font-family:PH;font-size:18px">{esc(BR_ZH)}</div></div>')
        texd = '<div id="tex"></div>' if tex("tex_cyan") else ""
        back = f'<div id="bg"></div>{texd}<div id="bpg"></div><div id="fr1"></div><div id="fr2"></div>{zl}{tb}<div id="vig"></div>'
        js = f'tl.fromTo("#bpg",{{y:0}},{{y:200,duration:{DUR},ease:"none"}},0);\n'
        front = _runs(BR_EN, right)

    elif key == "C":
        css += ("#bg{position:absolute;inset:0;background:linear-gradient(90deg,#F6F0E4,#F2EBDD 80%,#E6DCC9)}\n"
                + (f'#tex{{position:absolute;inset:0;background:url("{tex("tex_warm")}");background-size:1400px 2400px;mix-blend-mode:multiply;opacity:.32}}\n' if tex("tex_warm") else "")
                + "#gut{position:absolute;left:1020px;top:0;width:60px;height:1920px;background:linear-gradient(90deg,rgba(60,40,20,0),rgba(60,40,20,.2))}\n"
                ".mh{position:absolute;font:600 20px/1 CG;letter-spacing:7px;color:#3A332B;text-transform:uppercase;white-space:nowrap}\n.mh b{font:500 20px/1 PH;letter-spacing:5px}\n"
                ".rule{position:absolute;height:2px;background:#1A1714}\n"
                "#light{position:absolute;left:-600px;top:-200px;width:2400px;height:2400px;transform:rotate(-24deg);"
                "background:repeating-linear-gradient(90deg,rgba(70,45,20,0) 0,rgba(70,45,20,0) 150px,rgba(70,45,20,.08) 190px,rgba(70,45,20,.08) 280px,rgba(70,45,20,0) 320px);mix-blend-mode:multiply;filter:blur(18px)}\n"
                "#warmth{position:absolute;inset:0;background:radial-gradient(70% 50% at 70% 25%,rgba(255,214,160,.22),transparent 70%);mix-blend-mode:screen}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(115% 72% at 50% 44%,rgba(0,0,0,0) 60%,rgba(40,25,10,.32))}\n")
        mast = (f'<div class="mh" style="left:72px;top:208px"><b>{esc(full)}</b>{(" · " + esc(b.get("org_en", ""))) if b.get("org_en") else ""}</div>'
                f'<div class="mh" style="left:708px;top:208px;width:300px;text-align:right">Nº {les}</div>'
                '<div class="rule" style="left:72px;top:242px;width:936px"></div><div class="rule" style="left:72px;top:249px;width:936px;height:.8px"></div>'
                f'<div class="mh" style="left:0;width:1080px;top:1560px;text-align:center;letter-spacing:9px">— {les} —</div>')
        texd = '<div id="tex"></div>' if tex("tex_warm") else ""
        back = f'<div id="bg"></div>{texd}<div id="gut"></div>{mast}'
        front = '<div id="light"></div><div id="warmth"></div><div id="vig"></div>' + _runs(BR_ZH, right, y=1508, font="PH")

    elif key == "D":
        r = _rng(7)
        dust = "".join(f'<div style="position:absolute;left:{r() * 1080:.0f}px;top:{r() * 2000:.0f}px;width:{2 + r() * 3:.1f}px;height:{2 + r() * 3:.1f}px;border-radius:50%;background:#FFE3B0;opacity:{.12 + r() * .38:.2f}"></div>' for _ in range(42))
        css += ("#bg{position:absolute;inset:0;background:radial-gradient(80% 55% at 50% 42%,#21170F,#120C08 60%,#070504)}\n"
                ".haze{position:absolute;border-radius:50%;filter:blur(60px);mix-blend-mode:screen}\n"
                "#beam{position:absolute;left:-300px;top:-200px;width:1500px;height:2300px;background:linear-gradient(115deg,rgba(255,214,150,0) 30%,rgba(255,214,150,.08) 44%,rgba(255,226,180,.13) 50%,rgba(255,214,150,.06) 56%,rgba(255,214,150,0) 68%);mix-blend-mode:screen}\n"
                "#dust{position:absolute;left:0;top:0;width:1080px;height:2000px}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(110% 70% at 50% 44%,rgba(0,0,0,0) 50%,rgba(0,0,0,.62))}\n")
        g = "rgba(217,183,122,.42)"
        deco = (f'<svg width="1080" height="1920" style="position:absolute;left:0;top:0"><rect x="40" y="160" width="1000" height="1600" fill="none" stroke="{g}" stroke-width="1.4"/>'
                f'<rect x="50" y="170" width="980" height="1580" fill="none" stroke="{g}" stroke-width=".7"/>'
                + "".join(f'<path d="M{x} {y - 9} L{x + 9} {y} L{x} {y + 9} L{x - 9} {y} Z" fill="#D9B77A" opacity=".7"/>' for x, y in [(540, 160), (540, 1760)])
                + "</svg>")
        back = ('<div id="bg"></div><div class="haze" id="h1" style="left:-200px;top:300px;width:900px;height:700px;background:rgba(190,120,50,.22)"></div>'
                '<div class="haze" id="h2" style="left:500px;top:900px;width:800px;height:800px;background:rgba(40,120,100,.20)"></div><div id="beam"></div>')
        front = f'<div id="dust">{dust}</div>{deco}<div id="vig"></div>' + _runs(BR_EN, right, y=1716, extra="font-family:CG;font-weight:600;letter-spacing:5px;font-size:17px;color:#D9B77A")
        js = (f'tl.fromTo("#h1",{{x:0}},{{x:140,duration:{DUR},ease:"none"}},0);tl.fromTo("#h2",{{x:0}},{{x:-140,duration:{DUR},ease:"none"}},0);'
              f'tl.fromTo("#dust",{{y:0}},{{y:-80,duration:{DUR},ease:"none"}},0);\n')

    elif key == "E":
        css += (".plate{position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;object-fit:cover;filter:saturate(.55) brightness(.62) contrast(1.05) blur(3px)}\n"
                "#ebg{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 40%,#0A2724,#04100F 60%,#020606)}\n"
                "#tint{position:absolute;inset:0;background:#0B3B36;mix-blend-mode:color;opacity:.7}\n"
                "#shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(2,6,6,.55),rgba(2,6,6,.2) 30%,rgba(2,6,6,.55) 62%,rgba(2,6,6,.92))}\n"
                "#egrid{position:absolute;inset:0;background:linear-gradient(rgba(63,224,176,.10) 1px,transparent 1px) 0 0/120px 120px,linear-gradient(90deg,rgba(63,224,176,.10) 1px,transparent 1px) 0 0/120px 120px,"
                "linear-gradient(rgba(63,224,176,.04) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(90deg,rgba(63,224,176,.04) 1px,transparent 1px) 0 0/24px 24px;"
                "-webkit-mask-image:radial-gradient(80% 60% at 50% 45%,#000 30%,transparent 100%);mask-image:radial-gradient(80% 60% at 50% 45%,#000 30%,transparent 100%)}\n"
                "#glass{position:absolute;inset:0;background:radial-gradient(60% 40% at 80% 20%,rgba(255,181,71,.10),transparent 70%)}\n"
                "#vig{position:absolute;inset:0;background:radial-gradient(115% 72% at 50% 44%,rgba(0,0,0,0) 55%,rgba(0,0,0,.5))}\n")
        plates = ""
        for k, (t0, t1, pk) in enumerate(ctx.get("plates") or []):
            plates += (f'<video id="pl{k}" class="clip plate" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{12 + k % 2}" '
                       f'src="{A[pk]}" muted playsinline style="opacity:0"></video>')
            js += f'tl.fromTo("#pl{k}",{{opacity:0,scale:1.06}},{{opacity:1,scale:1.12,duration:{t1 - t0:.3f},ease:"none"}},{t0:.3f});tl.to("#pl{k}",{{opacity:0,duration:.8}},{max(t0, t1 - .8):.3f});\n'
        back = f'<div id="ebg"></div>{plates}<div id="tint"></div><div id="shade"></div><div id="egrid"></div><div id="glass"></div>'
        front = (f'<div style="position:absolute;inset:0">{_corners("63,224,176,.6", y0=240, y1=1500, inset=52, size=28)}</div><div id="vig"></div>'
                 f'<div class="run" style="left:92px;top:1512px;color:rgba(170,235,215,.8)">{esc(BR_EN)} · {esc(right)}</div>'
                 '<div id="tc" class="run" style="left:708px;top:1512px;width:280px;text-align:right;color:rgba(170,235,215,.8)">T+00:00.0</div>')
        js += (f'(function(){{var e=document.getElementById("tc"),o={{v:0}};tl.to(o,{{v:{DUR},duration:{DUR},ease:"none",onUpdate:function(){{'
               'var v=o.v,m=Math.floor(v/60),s=(v-m*60).toFixed(1);e.textContent="T+"+(m<10?"0":"")+m+":"+(s<10?"0":"")+s;}},0);})();\n')

    elif key == "F":
        css += ("#bg{position:absolute;inset:0;background:linear-gradient(172deg,#F2EEE7 0%,#EDE8DE 55%,#E7E0D2 100%)}\n"
                "#glA{position:absolute;left:-380px;top:-260px;width:1300px;height:1200px;background:radial-gradient(closest-side,rgba(127,152,180,.34),rgba(127,152,180,0))}\n"
                "#glB{position:absolute;left:260px;top:1080px;width:1300px;height:1200px;background:radial-gradient(closest-side,rgba(214,176,112,.30),rgba(214,176,112,0))}\n"
                "#shade{position:absolute;inset:0;background:radial-gradient(130% 80% at 50% 45%,rgba(0,0,0,0) 60%,rgba(60,50,40,.10))}\n"
                "#night{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 40%,#22365E 0%,#13213F 55%,#0B1428 100%);opacity:0}\n")
        grid = "".join(f'<div style="position:absolute;left:{72 + k * 78}px;top:270px;width:1px;height:1213px;background:var(--hair)"></div>' for k in range(13))
        grid += "".join(f'<div style="position:absolute;left:72px;top:{270 + k * 96}px;width:936px;height:1px;background:var(--hair2)"></div>' for k in range(13))
        marks = ""
        for (x, y) in [(72, 270), (1008, 270), (72, 1483), (1008, 1483)]:
            for (dx, dy, w, h) in [(-22, 0, 14, 1.5), (8, 0, 14, 1.5), (0, -22, 1.5, 14), (0, 8, 1.5, 14)]:
                marks += f'<div style="position:absolute;left:{x + dx}px;top:{y + dy}px;width:{w}px;height:{h}px;background:var(--fg);opacity:.5"></div>'
        back = f'<div id="bg"></div><div id="glA"></div><div id="glB"></div><div id="night"></div><div id="grid" style="position:absolute;inset:0">{grid}</div><div id="shade"></div>'
        front = marks + _runs(BR_ZH, f"{SE} · {les}" + (f" · {topic}" if topic else ""), y=1512, font="PH")
        js = (f'tl.fromTo("#glA",{{x:0,y:0}},{{x:160,y:120,duration:{DUR},ease:"none"}},0);'
              f'tl.fromTo("#glB",{{x:0,y:0}},{{x:-180,y:-140,duration:{DUR},ease:"none"}},0);'
              'tl.fromTo("#grid",{opacity:0},{opacity:1,duration:1.2},0.1);\n')
        for (t0, t1) in ctx.get("dark") or []:
            js += (f'tl.to("#night",{{opacity:1,duration:.5}},{t0 - .2:.3f});tl.set("#main",{_set_vars(s["dark_vars"])},{t0:.3f});'
                   f'tl.to("#night",{{opacity:0,duration:.5}},{t1 - .3:.3f});tl.set("#main",{_set_vars(s["vars"])},{t1:.3f});\n')

    for (t0, t1) in ctx.get("risk") or []:
        js += f'tl.to("#risk",{{opacity:1,duration:.8}},{t0:.3f});tl.to("#risk",{{opacity:0,duration:.8}},{t1 - .8:.3f});\n'
    back += '<div id="risk"></div>'
    return dict(css=css, back=back, front=front, js=js)


def broll_html(key, video_tag):
    """实拍按模板处理：video_tag 是一个铺满容器的 <video>（filter 已按 vfilt 设好）。返回容器里的整套层。"""
    s = get(key)
    if s.get("duo"):
        dark, light = s["duo"]
        return (f'<div style="position:absolute;inset:0;background:{light};isolation:isolate">'
                f'<div style="position:absolute;inset:0;mix-blend-mode:multiply">{video_tag}</div>'
                f'<div style="position:absolute;inset:0;background:{dark};mix-blend-mode:lighten"></div></div>')
    return f'<div style="position:absolute;inset:0;isolation:isolate">{video_tag}{"".join(s.get("vlayers", []))}</div>'
