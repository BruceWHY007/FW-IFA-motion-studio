# -*- coding: utf-8 -*-
"""科普动效片公共库：画布与安全区、配色、字体、证券雕刻纹（guilloché）、凭证、字幕、章节条、场景与 index 写出。

画布 1080×1920、30fps。平台安全区：字和主体在 x 72–1008、y 270–1483 内（视频号／抖音／小红书铺满播放会裁左右、顶部状态栏、底部文案）。
字幕区 y 1318–1460；内容区 y 300–1290。
"""
import html as _html
import json, math, os, re

W, H, FPS = 1080, 1920, 30
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 72, 1008, 270, 1483
CAP_TOP = 1330

PAL = {
    "ink": "#0A1222", "ink2": "#13223B", "ink3": "#1C3150",
    "paper": "#F3ECDD", "paper2": "#E4D8BF", "engrave": "#22405E", "engrave2": "#3B5D80",
    "acc": "#FF7A2F", "acc2": "#E85E14", "steel": "#8FB8D8", "risk": "#E5483F", "mint": "#5CC8B0",
    "mute": "rgba(243,236,221,.55)", "line": "rgba(243,236,221,.18)",
}


def esc(s):
    return _html.escape(str(s), quote=True)


def em(s, cls="em"):
    """*重点* → 强调色"""
    return re.sub(r"\*(.+?)\*", lambda m: f'<span class="{cls}">{m.group(1)}</span>', esc(s))


# ---------------------------------------------------------------- 证券雕刻纹
def _pts_path(pts, close=True):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return d + (" Z" if close else "")


def rosette_paths(cx, cy, R, n=18, k=9, depth=0.16, inner=0.62, steps=420, family=2):
    """圆形花饰：多条相位错开的波浪圈叠成莫尔纹。返回 path d 列表。"""
    out = []
    for f in range(family):
        kk = k + f * 4
        rr = R * (1.0 if f == 0 else inner)
        dp = depth * (1.0 if f == 0 else 1.25)
        for j in range(n):
            ph = 2 * math.pi * j / n
            pts = []
            for s in range(steps + 1):
                t = 2 * math.pi * s / steps
                r = rr * (1 - dp + dp * math.sin(kk * t + ph) * math.cos(t * (f + 1) * 0.5 + ph * 0.5) ** 2)
                pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
            out.append(_pts_path(pts))
    return out


def rosette_svg(size, color, sw=0.8, n=18, k=9, depth=0.16, family=2, opacity=1.0, idp="", cls="rose"):
    c = size / 2
    ps = rosette_paths(c, c, c * 0.96, n=n, k=k, depth=depth, family=family)
    body = "".join(f'<path d="{d}"/>' for d in ps)
    return (f'<svg class="{cls}" {idp} width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
            f'style="opacity:{opacity}"><g fill="none" stroke="{color}" stroke-width="{sw}">{body}</g></svg>')


def rrect_point(s, w, h, r):
    """圆角矩形周长参数化：s∈[0,P)，返回 (x, y, nx, ny)（外法线）。"""
    straight = [w - 2 * r, h - 2 * r, w - 2 * r, h - 2 * r]
    arc = math.pi * r / 2
    P = sum(straight) + 4 * arc
    s %= P
    # 顺序：上边→右上角→右边→右下角→下边→左下角→左边→左上角
    segs = []
    x0, y0 = r, 0
    segs.append(("L", straight[0], (r, 0), (1, 0), (0, -1)))
    segs.append(("A", arc, (w - r, r), -math.pi / 2))
    segs.append(("L", straight[1], (w, r), (0, 1), (1, 0)))
    segs.append(("A", arc, (w - r, h - r), 0))
    segs.append(("L", straight[2], (w - r, h), (-1, 0), (0, 1)))
    segs.append(("A", arc, (r, h - r), math.pi / 2))
    segs.append(("L", straight[3], (0, h - r), (0, -1), (-1, 0)))
    segs.append(("A", arc, (r, r), math.pi))
    for sg in segs:
        L = sg[1]
        if s <= L:
            if sg[0] == "L":
                (px, py), (dx, dy), (nx, ny) = sg[2], sg[3], sg[4]
                return px + dx * s, py + dy * s, nx, ny
            (cx, cy), a0 = sg[2], sg[3]
            a = a0 + (s / r if r else 0)
            return cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)
        s -= L
    return 0, 0, 0, -1


def border_paths(w, h, inset=14, r=18, n=7, amp=6.0, wl=26.0, steps=None):
    """凭证边框：沿圆角矩形的相位错开正弦带。"""
    iw, ih = w - 2 * inset, h - 2 * inset
    P = 2 * (iw - 2 * r) + 2 * (ih - 2 * r) + 2 * math.pi * r
    m = max(1, round(P / wl))
    wl = P / m
    steps = steps or int(P / 3.0)
    out = []
    for j in range(n):
        ph = 2 * math.pi * j / n
        pts = []
        for i in range(steps + 1):
            s = P * i / steps
            x, y, nx, ny = rrect_point(s, iw, ih, r)
            o = amp * math.sin(2 * math.pi * s / wl + ph)
            pts.append((inset + x + nx * o, inset + y + ny * o))
        out.append(_pts_path(pts))
    return out


def border_svg(w, h, color, sw=0.7, inset=16, r=16, n=7, amp=6.0, wl=24.0, opacity=1.0, frame=True, cls="bord"):
    ps = border_paths(w, h, inset=inset, r=r, n=n, amp=amp, wl=wl)
    body = "".join(f'<path d="{d}"/>' for d in ps)
    fr = ""
    if frame:
        o = inset + amp + 7
        fr = (f'<rect x="{inset - amp - 6:.1f}" y="{inset - amp - 6:.1f}" width="{w - 2 * (inset - amp - 6):.1f}" height="{h - 2 * (inset - amp - 6):.1f}" rx="{r + 8}" stroke-width="1.4"/>'
              f'<rect x="{o:.1f}" y="{o:.1f}" width="{w - 2 * o:.1f}" height="{h - 2 * o:.1f}" rx="{max(2, r - 8)}" stroke-width="1.1"/>')
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="opacity:{opacity}">'
            f'<g fill="none" stroke="{color}" stroke-width="{sw}">{body}{fr}</g></svg>')


def wave_band(w, h, color, n=9, amp=None, wl=180.0, sw=0.8, opacity=1.0, cls="wband"):
    """横向波纹带（钞票上的扭索纹带）。"""
    amp = amp or h * 0.32
    out = []
    steps = int(w / 4)
    for j in range(n):
        ph = 2 * math.pi * j / n
        pts = [(x, h / 2 + amp * math.sin(2 * math.pi * x / wl + ph) * math.cos(math.pi * x / (wl * 3.1) + ph / 2))
               for x in [w * i / steps for i in range(steps + 1)]]
        out.append(_pts_path(pts, close=False))
    body = "".join(f'<path d="{d}"/>' for d in out)
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="opacity:{opacity}">'
            f'<g fill="none" stroke="{color}" stroke-width="{sw}">{body}</g></svg>')


# ---------------------------------------------------------------- 图标（线稿，1.6 描边）
ICONS = {
    "gov": '<path d="M6 20h36M8 44h32M4 48h40"/><path d="M24 4 6 14h36z"/><path d="M11 20v24M19 20v24M29 20v24M37 20v24"/>',
    "factory": '<path d="M4 46V22l12 8v-8l12 8v-8l12 8V8h6v38z"/><path d="M4 46h42"/><path d="M12 38h4M22 38h4M32 38h4"/>',
    "bank": '<path d="M4 46h40M6 40h36"/><path d="M24 4 4 16h40z"/><path d="M10 18v20M18 18v20M30 18v20M38 18v20"/><circle cx="24" cy="12" r="2.2"/>',
    "stock": '<path d="M6 44h38"/><path d="M12 14v24M10 20h4v12h-4z"/><path d="M24 8v22M22 12h4v12h-4z"/><path d="M36 18v22M34 22h4v12h-4z"/>',
    "globe": '<circle cx="24" cy="24" r="19"/><ellipse cx="24" cy="24" rx="8" ry="19"/><path d="M5 24h38M8 14h32M8 34h32"/>',
    "shield": '<path d="M24 4 7 10v12c0 11 7 19 17 22 10-3 17-11 17-22V10z"/><path d="m16 24 6 6 10-12"/>',
    "scale": '<path d="M24 6v36M14 42h20M8 12h32"/><path d="M8 12 2 26h12zM40 12l-6 14h12z"/>',
    "wave": '<path d="M4 28c6-10 10-10 16 0s10 10 16 0 6-6 8-4"/><path d="M4 38c6-6 10-6 16 0s10 6 16 0"/>',
    "check": '<path d="m10 25 9 9 19-20"/>',
    "cross": '<path d="M13 13l22 22M35 13 13 35"/>',
    "up": '<path d="M24 40V9M12 21 24 9l12 12"/>',
    "down": '<path d="M24 8v31M12 27l12 12 12-12"/>',
    "swap": '<path d="M8 16h30l-7-7M40 32H10l7 7"/>',
    "return": '<path d="M38 30H14l8 8M14 30l8-8"/><path d="M38 30V12H18"/>',
    "dollar": '<path d="M24 4v40"/><path d="M33 13c-2-3-5-4-9-4-5 0-9 3-9 7 0 9 18 5 18 14 0 4-4 8-9 8-4 0-8-2-10-5"/>',
    "scissors": '<circle cx="11" cy="36" r="6"/><circle cx="11" cy="12" r="6"/><path d="M16 15 44 36M16 33 44 12"/>',
    "magnify": '<circle cx="20" cy="20" r="13"/><path d="m30 30 13 13"/>',
    "pie": '<circle cx="24" cy="24" r="19"/><path d="M24 5v19l14 13"/>',
    "spark": '<path d="M24 4v12M24 32v12M4 24h12M32 24h12M10 10l8 8M30 30l8 8M38 10l-8 8M18 30l-8 8"/>',
}


def icon(name, size=48, color="currentColor", sw=2.2, extra=""):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}>{ICONS[name]}</svg>')


# ---------------------------------------------------------------- 凭证（债券）
CERT_CSS = """
.cert{position:absolute;width:820px;height:430px}
.cert .pp{position:absolute;inset:0;border-radius:14px;background:
 radial-gradient(120% 90% at 30% 20%,#FBF6EA 0%,#F3ECDD 45%,#E9DEC7 100%);box-shadow:0 30px 80px rgba(0,0,0,.45),0 2px 0 rgba(255,255,255,.4) inset}
.cert .grainp{position:absolute;inset:0;border-radius:14px;opacity:.5;mix-blend-mode:multiply;background-size:300px 300px}
.cert .bord{position:absolute;left:0;top:0}
.cert .wm{position:absolute;left:470px;top:88px}
.cert .ctop{position:absolute;left:0;right:0;top:46px;text-align:center;font:600 22px/1 CG;letter-spacing:9px;color:#22405E}
.cert .ctit{position:absolute;left:0;right:0;top:80px;text-align:center;font:900 76px/1 NS;letter-spacing:26px;color:#1A3350;padding-left:26px}
.cert .fld{position:absolute;left:84px;width:360px;height:46px;border-bottom:1.5px dotted rgba(34,64,94,.55)}
.cert .fld b{position:absolute;left:0;bottom:8px;font:700 24px/1 NS;color:#22405E}
.cert .fld i{position:absolute;left:112px;bottom:10px;font:italic 500 19px/1 CG;letter-spacing:2px;color:rgba(34,64,94,.7)}
.cert .fld em{position:absolute;right:0;bottom:8px;font:700 24px/1 PH;font-style:normal;color:#E85E14;opacity:0}
.cert .ser{position:absolute;right:58px;top:52px;font:600 18px/1 CG;letter-spacing:3px;color:#B4462A}
.cert .ser2{position:absolute;left:58px;top:52px;font:600 18px/1 CG;letter-spacing:3px;color:#B4462A}
.cert .seal{position:absolute;left:600px;top:250px;width:150px;height:150px;opacity:0}
.coups{position:absolute;width:820px;height:150px}
.coup{position:absolute;top:0;width:156px;height:140px;border-radius:8px;background:linear-gradient(180deg,#F6F0E2,#E9DFC9);
 box-shadow:0 14px 30px rgba(0,0,0,.35)}
.coup .cb{position:absolute;inset:7px;border:1.6px dashed rgba(34,64,94,.55);border-radius:5px}
.coup .cr{position:absolute;left:50%;top:14px;margin-left:-30px}
.coup .cn{position:absolute;left:0;right:0;top:80px;text-align:center;font:700 30px/1 CG;color:#22405E;letter-spacing:2px}
.coup .ct{position:absolute;left:0;right:0;top:112px;text-align:center;font:700 15px/1 PH;letter-spacing:2px;color:rgba(34,64,94,.75);white-space:nowrap}
.perf{position:absolute;height:0;border-top:2.4px dashed rgba(243,236,221,.5)}
"""


def cert_html(cid, x, y, title="债 券", top="BOND CERTIFICATE · 示意", fields=None, serial="No. 000168", seal_text="BOND",
              scale=1.0, extra_style=""):
    fields = fields or [("发行方", "ISSUER"), ("面额", "FACE VALUE"), ("票息", "COUPON"), ("到期", "MATURITY")]
    f_html = ""
    for k, (zh, en) in enumerate(fields):
        f_html += (f'<div class="fld" id="{cid}-f{k}" style="top:{178 + k * 56}px"><b>{zh}</b><i>{en}</i><em id="{cid}-fv{k}"></em></div>')
    seal = (f'<svg id="{cid}-seal" class="seal" viewBox="0 0 150 150"><g fill="none" stroke="#E85E14" stroke-width="3">'
            f'<circle cx="75" cy="75" r="66"/><circle cx="75" cy="75" r="54" stroke-width="1.4"/></g>'
            f'<text x="75" y="86" text-anchor="middle" font-family="CG" font-weight="700" font-size="34" letter-spacing="4" fill="#E85E14">{seal_text}</text>'
            f'<path id="{cid}-sealarc" d="M 23 75 A 52 52 0 0 1 127 75" fill="none"/>'
            f'<text font-family="PH" font-size="12" letter-spacing="3" fill="#E85E14"><textPath href="#{cid}-sealarc" startOffset="50%" text-anchor="middle">示意 SPECIMEN</textPath></text></svg>')
    return (f'<div id="{cid}" class="cert" style="left:{x}px;top:{y}px;transform:scale({scale});{extra_style}">'
            f'<div class="pp"></div><div class="grainp" style="background-image:url(\'GRAIN\')"></div>'
            + border_svg(820, 430, "#22405E", sw=0.75, inset=22, r=14, n=7, amp=6.5, wl=22.0)
            + f'<div class="wm">{rosette_svg(300, "#22405E", sw=0.55, n=16, k=11, depth=0.18, opacity=0.33)}</div>'
            + f'<div class="ser2">SERIES A</div><div class="ser">{serial}</div><div class="ctop">{esc(top)}</div><div class="ctit">{esc(title)}</div>'
            + f_html + seal + '</div>')


def coupons_html(cid, x, y, n=5, labels=None, gap=10, w=156):
    labels = labels or [f"{i + 1:02d}" for i in range(n)]
    tot = n * w + (n - 1) * gap
    x0 = (820 - tot) / 2
    s = f'<div id="{cid}" class="coups" style="left:{x}px;top:{y}px">'
    for i in range(n):
        s += (f'<div id="{cid}-{i}" class="coup" style="left:{x0 + i * (w + gap):.0f}px"><div class="cb"></div>'
              f'<div class="cr">{rosette_svg(60, "#22405E", sw=0.55, n=10, k=7, depth=0.2, family=1, opacity=0.8)}</div>'
              f'<div class="cn">{labels[i]}</div><div class="ct">票息 COUPON</div></div>')
    return s + '</div>'


# ---------------------------------------------------------------- 公共样式
def fonts_css(F):
    """F: {族名: [(路径, 字重, 样式)]}"""
    css = ""
    for fam, lst in F.items():
        for path, wt, st in lst:
            css += f'@font-face{{font-family:"{fam}";src:url("{path}");font-weight:{wt};font-style:{st};font-display:block}}\n'
    return css


BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
.ab{position:absolute}
.em{color:#FF7A2F}
.k{font:600 22px/1 CG;letter-spacing:8px;color:rgba(243,236,221,.62);text-transform:uppercase}
.h1{font:900 96px/1.08 NS;color:#F3ECDD;letter-spacing:4px}
.h2{font:900 72px/1.1 NS;color:#F3ECDD;letter-spacing:3px}
.h3{font:700 44px/1.2 NS;color:#F3ECDD}
.enit{font:italic 500 34px/1 CG;letter-spacing:5px;color:rgba(243,236,221,.7)}
.pill{position:absolute;height:58px;padding:0 26px;border-radius:29px;border:1.6px solid rgba(243,236,221,.42);
 font:500 30px/55px PH;color:#F3ECDD;white-space:nowrap;background:rgba(10,18,34,.35)}
.pill.on{border-color:#FF7A2F;background:rgba(255,122,47,.14)}
.pill .d{display:inline-block;width:12px;height:12px;border-radius:50%;background:#FF7A2F;margin-right:12px;vertical-align:2px}
.tag{position:absolute;font:500 24px/1 PH;letter-spacing:3px;color:rgba(243,236,221,.62)}
.ill{position:absolute;font:500 18px/1 PH;letter-spacing:3px;color:rgba(243,236,221,.42)}
"""


def scene_html(cid, body, script, css, fonts, grain):
    body = body.replace("GRAIN", grain)
    css = css.replace("GRAIN", grain)
    html = f"""<template>
<style>{fonts}{BASE_CSS}{CERT_CSS}{css}</style>
<div id="{cid}-root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" style="position:relative;width:{W}px;height:{H}px;overflow:hidden">
{body}
</div>
<script>
(function(){{
const tl = gsap.timeline({{paused:true}});
{script}
window.__timelines = window.__timelines || {{}};
window.__timelines["{cid}"] = tl;
}})();
</script>
</template>
"""
    return stamp_ids(html, cid)


def stamp_ids(html, pfx):
    """给每个标签补 data-hf-id（Studio 逐个可选、保存后不被重写）。"""
    n = [0]

    def rep(m):
        tag, rest = m.group(1), m.group(2) or ""
        if tag.lower() in ("template", "style", "script", "html", "head", "meta", "title", "body", "br", "defs", "stop",
                           "path", "g", "circle", "ellipse", "rect", "line", "polyline", "polygon", "text", "textpath",
                           "lineargradient", "radialgradient", "filter", "feturbulence", "fecolormatrix", "tspan", "clippath", "mask") or "data-hf-id" in rest:
            return m.group(0)
        n[0] += 1
        return f'<{tag} data-hf-id="{pfx}-x{n[0]}"{rest}>'

    head, sep, tail = html.partition("<script>")
    return re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)(\s[^<>]*?)?>", rep, head) + sep + tail


def floaty(sel, t0, dur, amp=8, period=3.8, phase=0.0, rot=0.0):
    """持续轻微浮动（yoyo 补间可寻址）。"""
    n = max(0, int(dur / (period / 2)) - 1)  # 总时长 (n+1)·period/2 不超过 dur，免得和后面的位移补间打架
    return (f'tl.fromTo("{sel}",{{y:{-amp * math.cos(phase):.1f},rotation:{-rot:.2f}}},'
            f'{{y:{amp:.1f},rotation:{rot:.2f},duration:{period / 2:.2f},ease:"sine.inOut",repeat:{n},yoyo:true,immediateRender:false}},{t0:.3f});\n')


def chars_split(text, cls="ch"):
    return "".join(f'<span class="{cls}" style="display:inline-block">{esc(c) if c != " " else "&nbsp;"}</span>' for c in text)
