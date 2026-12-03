# -*- coding: utf-8 -*-
"""《债券投资入门》本片的分场景画面。python3 film.py → out/index.html + out/compositions/*.html
主物件：一张雕刻纹债券凭证（借条翻成凭证 → 息票撕下变现金流柱 → 凭证落成面额柱 → 收尾回到凭证）。"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filmkit import *  # noqa

# 场景时间
S0 = (0.0, 12.9)
S1 = (12.9, 36.15)
S1B = (36.15, 49.95)
S2 = (49.95, 88.1)
S3 = (88.1, 120.2)
S4 = (120.2, 154.95)
S5 = (154.95, DUR)

CG_X, CG_Y = 130, 560   # 凭证组（820×580）默认位置


def cert_group(id_, seal_on=False, x=CG_X, y=CG_Y, coup_cls=""):
    s = f'<div id="{id_}" class="ab" style="left:{x}px;top:{y}px;width:820px;height:580px;transform-origin:50% 0%">'
    s += cert_html(f"{id_}-c", 0, 0)
    s += coupons_html(f"{id_}-cp", 0, 440)
    s += "</div>"
    return s


# ======================================================================= S0 标准片头「示例财富 金融小课堂」→ 债券凭证（一句话定义）
def s0():
    sc = Sc("s0", *S0)
    sc.css = MC_CSS + """
.s0chip{position:relative;display:inline-block;height:46px;padding:0 26px;border:1.5px solid rgba(255,122,47,.85);border-radius:23px;font:700 20px/44px CG;letter-spacing:5px;color:#FFB27E;white-space:nowrap}
"""
    t_fx, t_ifa, t_cls, t_ttl = at("L01", "示例"), at("L01", "金融"), at("L01", "金融小课堂"), at("L01", "债券投资入门")
    t2, t_cert = at("L02"), at("L02", "债务凭证")
    sc.add(f'<div id="s0-rose" class="ab" style="left:160px;top:380px;width:760px;height:760px">'
           f'{rosette_svg(760, "#F3ECDD", sw=0.7, n=22, k=10, depth=0.15, family=2, opacity=0.55)}</div>')
    BR = 610
    sc.add(f'<div id="s0-br" class="ab" style="left:0;top:{BR}px;width:1080px;height:420px">'
           f'<img id="s0-lg" src="{A["logo"]}" style="position:absolute;left:390px;top:0;width:300px;opacity:0">'
           f'<div id="s0-kk" class="ab" style="left:0;width:1080px;top:118px;text-align:center;font:700 21px/1 CG;letter-spacing:9px;color:rgba(243,236,221,.6);opacity:0">DEMO WEALTH · FINANCE CLASS</div>'
           f'<div id="s0-sn" class="ab" style="left:0;width:1080px;top:160px;text-align:center;font:900 112px/1.12 NS;color:#F6EEDF;letter-spacing:6px">'
           f'金融小课堂</div>'
           f'<div class="ab" style="left:0;width:1080px;top:322px;text-align:center"><span id="s0-chip" class="s0chip" style="opacity:0">LESSON 01 · 第 01 课</span></div>'
           '</div>')
    sc.add(ttl("s0-t", "债券投资入门", 0, 650, size=112, w=1080, align="center", extra="letter-spacing:10px;padding-left:10px"))
    sc.add(en("s0-te", "B O N D  1 0 1", 0, 800, size=36, w=1080, align="center"))
    sc.add(cert_group("s0-cg"))
    # 花饰描线＋品牌块
    sc.draw("#s0-rose path", 0.05, d=1.7, stagger=0.02)
    sc.T("#s0-rose", {"rotation": 28}, 0, d=S0[1], ease="none")
    sfx(0.08, "sfx_air", 0.45)
    sc.F("#s0-lg", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, t_fx - 0.25, d=0.7)
    sc.F("#s0-kk", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, t_ifa - 0.4, d=0.6)
    sc.F("#s0-sn", {"clipPath": "inset(0% 50% 0% 50%)"}, {"clipPath": "inset(0% 0% 0% 0%)"}, t_ifa - 0.12, d=0.9, ease="power3.out")
    sc.F("#s0-chip", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}, t_cls + 0.55, d=0.5)
    sfx(t_ifa - 0.05, "sfx_tick", 0.35); sfx(t_cls + 0.55, "sfx_tick", 0.28)
    # 品牌块收到上方，接本课标题
    tb = t_ttl - 0.3
    sc.T("#s0-br", {"y": 318 - BR, "scale": 0.5, "transformOrigin": "50% 0%"}, tb, d=0.8, ease="power3.inOut")
    sc.T("#s0-rose", {"opacity": 0.3}, tb, d=0.8)
    sc.chars_in("#s0-t", t_ttl - 0.05, stagger=0.07, d=0.6, y=36, blur=14)
    sc.F("#s0-te", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, t_ttl + 0.4, d=0.6)
    sfx(t_ttl, "sfx_air", 0.32)
    # 一句话定义：凭证升起、盖章、三栏填值
    sc.out(["#s0-t", "#s0-te"], t2 - 0.3, d=0.35)
    sc.F("#s0-cg", {"opacity": 0, "y": 170, "rotation": 2}, {"opacity": 1, "y": 0, "rotation": 0}, t2 - 0.05, d=0.9, ease="power3.out")
    sfx(t2, "sfx_paper_flip", 0.5)
    sc.raw(floaty("#s0-cg", t2 + 1.0, 5.0, amp=5, period=3.8, rot=0.4))
    sc.F("#s0-cg-c-seal", {"opacity": 0, "scale": 2.6, "rotation": -34}, {"opacity": 1, "scale": 1, "rotation": -12}, t_cert + 0.1, d=0.26, ease="power4.in")
    sfx(t_cert + 0.32, "sfx_stamp", 0.75)
    vals = [(0, "借钱的一方", at("L02", "发行方借钱")), (2, "按约定支付", at("L02", "按约定付息")), (3, "归还面额", at("L02", "到期还本"))]
    for k, v, t in vals:
        sc.raw(f'document.getElementById("s0-cg-c-fv{k}").textContent="{v}";')
        sc.F(f"#s0-cg-c-fv{k}", {"opacity": 0, "x": 14}, {"opacity": 1, "x": 0}, t + 0.1, d=0.45)
        sfx(t + 0.12, "sfx_tick", 0.36)
    sc.T("#s0-cg-c-fv0,#s0-cg-c-fv2,#s0-cg-c-fv3", {"opacity": 0}, S0[1] - 0.55, d=0.4)
    sc.T("#s0-br", {"opacity": 0}, S0[1] - 0.6, d=0.45)
    sc.T("#s0-rose", {"opacity": 0}, S0[1] - 0.6, d=0.5)
    return sc


# ======================================================================= S1 什么是债券：发行方 → 票息 → 面额 → 剪息票
def s1():
    sc = Sc("s1", *S1)
    L = sc.l
    sc.css = MC_CSS + """
.med{position:absolute;width:150px;height:150px;border-radius:50%;border:1.6px solid rgba(243,236,221,.5);background:rgba(10,18,34,.5)}
.med .mr{position:absolute;left:4px;top:4px}
.med .mi{position:absolute;left:43px;top:43px}
.medl{position:absolute;width:220px;text-align:center;font:500 28px/1 PH;color:#F3ECDD}
.conn{position:absolute;width:0;height:40px;border-left:2px dashed rgba(255,122,47,.8);transform-origin:50% 0}
.bar{position:absolute;border-radius:6px 6px 0 0;background:linear-gradient(180deg,#FF9A55,#E85E14);box-shadow:0 0 24px rgba(255,122,47,.35);opacity:0}
.fly{position:absolute;width:109px;height:98px;border-radius:6px;background:linear-gradient(180deg,#F6F0E2,#E5D9C0);box-shadow:0 10px 24px rgba(0,0,0,.4);opacity:0}
.fly i{position:absolute;inset:5px;border:1.4px dashed rgba(34,64,94,.6);border-radius:4px}
.fly b{position:absolute;left:0;right:0;top:34px;text-align:center;font:700 26px/1 CG;color:#22405E}
.yl{position:absolute;width:120px;text-align:center;font:500 22px/1 PH;color:rgba(243,236,221,.6);opacity:0}
.fbar{position:absolute;border-radius:8px 8px 0 0;background:linear-gradient(180deg,#FBF6EA,#E6DAC1);transform-origin:50% 100%;overflow:hidden}
.vs{position:absolute;border-radius:10px;background:linear-gradient(180deg,#EEDDB8,#D9C196);box-shadow:0 30px 70px rgba(0,0,0,.5)}
.vc{position:absolute;top:0;height:330px;width:210px}
.vc .vr{position:absolute;left:55px;top:26px}
.vc .vn{position:absolute;left:0;right:0;top:146px;text-align:center;font:700 40px/1 CG;color:#4A3420}
.vc .vt{position:absolute;left:0;right:0;top:204px;text-align:center;font:500 20px/1.5 PH;color:rgba(74,52,32,.85)}
.vperf{position:absolute;top:10px;width:0;height:310px;border-left:2.4px dashed rgba(74,52,32,.55)}
.vstub{position:absolute;top:0;height:330px;width:270px}
"""
    # 凭证组（与 S0 结尾同位、印章已盖）
    sc.add(cert_group("s1-cg"))
    sc.S("#s1-cg-c-seal", {"opacity": 1, "rotation": -12})
    # 发行方三枚徽章
    meds = [("gov", "政府", 270, at("L04", "政府")), ("factory", "企业", 540, at("L04", "企业")), ("bank", "金融机构", 810, at("L04", "金融机构"))]
    for k, (ic, lab, cx, t) in enumerate(meds):
        sc.add(f'<div id="s1-m{k}" class="med" style="left:{cx - 75}px;top:346px;opacity:0">'
               f'<div class="mr">{rosette_svg(142, "#F3ECDD", sw=0.5, n=12, k=8, depth=0.18, family=1, opacity=0.28)}</div>'
               f'<div class="mi">{icon(ic, 64, "#F3ECDD", 2.0)}</div></div>')
        sc.add(f'<div id="s1-ml{k}" class="medl" style="left:{cx - 110}px;top:504px;opacity:0">{lab}</div>')
        sc.add(f'<div id="s1-cn{k}" class="conn" style="left:{cx}px;top:536px"></div>')
        sc.F(f"#s1-m{k}", {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1}, L(t) - 0.05, d=0.5, ease="back.out(1.8)")
        sc.F(f"#s1-ml{k}", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t) + 0.1, d=0.4)
        sfx(t, "sfx_tick", 0.4)
    tfx = at("L04", "发行")
    for k in range(3):
        sc.F(f"#s1-cn{k}", {"scaleY": 0}, {"scaleY": 1}, L(tfx) - 0.1 + k * 0.06, d=0.4, ease="power2.out")
    sc.S("#s1-cg-c-fv0", {"opacity": 0})
    sc.raw(f'document.getElementById("s1-cg-c-fv0").textContent="政府 · 企业 · 金融机构";')
    sc.T("#s1-cg-c-f0 i", {"opacity": 0}, L(tfx) + 0.1, d=0.25)
    sc.F("#s1-cg-c-fv0", {"opacity": 0, "x": 12}, {"opacity": 1, "x": 0}, L(tfx) + 0.25, d=0.5)
    sc.raw(floaty("#s1-cg", 0.2, L(at("L05")) - 0.6, amp=5, period=3.8))
    # —— L05 票息：凭证缩到上方，息票逐张撕下变成现金流柱
    t5 = at("L05")
    for k in range(3):
        sc.out([f"#s1-m{k}", f"#s1-ml{k}", f"#s1-cn{k}"], L(t5) - 0.35 + k * 0.05, d=0.35)
    sc.T("#s1-cg", {"scale": 0.7, "y": -208}, L(t5) - 0.2, d=0.85, ease="power3.inOut")
    X = [200, 320, 440, 560, 680]
    BASE = 1180
    sc.add('<div id="s1-chart" class="ab" style="left:0;top:0;width:1080px;height:1920px">')
    sc.add(f'<div id="s1-ax" class="ab" style="left:120px;top:{BASE}px;width:860px;height:2px;background:rgba(243,236,221,.55);transform-origin:0 50%"></div>')
    for i, x in enumerate(X):
        sc.add(f'<div id="s1-yl{i}" class="yl" style="left:{x - 60}px;top:{BASE + 18}px">第{i + 1}年</div>')
        sc.add(f'<div id="s1-b{i}" class="bar" style="left:{x - 32}px;top:{BASE - 110}px;width:64px;height:110px"></div>')
    sc.add(f'<div id="s1-ylm" class="yl" style="left:790px;top:{BASE + 18}px;color:#FF7A2F;font-weight:700">到期</div>')
    sc.add(f'<div id="s1-fb" class="fbar" style="left:785px;top:{BASE - 470}px;width:130px;height:470px">'
           f'{border_svg(130, 470, "#22405E", sw=0.6, inset=9, r=6, n=5, amp=3.0, wl=12.0, frame=False)}'
           f'<div style="position:absolute;left:0;right:0;top:200px;text-align:center;font:900 34px/1.25 NS;color:#1A3350">面<br>额</div></div>')
    sc.add(f'<div id="s1-fbl" class="ab" style="left:735px;top:{BASE - 540}px;width:230px;text-align:center;opacity:0">'
           f'<div style="font:700 32px/1 NS;color:#F3ECDD">还回面额</div><div style="margin-top:10px;font:italic 600 20px/1 CG;letter-spacing:3px;color:rgba(243,236,221,.6)">FACE VALUE</div></div>')
    sc.add(f'<div id="s1-br" class="ab" style="left:168px;top:{BASE - 150}px;width:544px;height:16px;border:2px solid #FF7A2F;border-bottom:none;opacity:0;transform-origin:50% 100%"></div>')
    sc.add(f'<div id="s1-brl" class="ab" style="left:240px;top:{BASE - 206}px;width:400px;text-align:center;font:700 34px/1 PH;color:#FF7A2F;opacity:0">票息 · 定期支付</div>')
    sc.add(f'<div id="s1-gd" class="ab" style="left:850px;top:600px;width:0;height:{BASE - 600}px;border-left:2px dashed rgba(255,122,47,.6);transform-origin:50% 0"></div>')
    sc.add(ttl("s1-ct", "债券的现金流", 0, 380, size=64, w=1080, align="center", cls="h2"))
    sc.add(en("s1-cte", "CASH FLOWS · 示意", 0, 466, size=26, w=1080, align="center"))
    sc.add('<div id="s1-sum" class="pill on" style="left:290px;top:540px;width:500px;text-align:center;opacity:0">定期付息 ＋ 到期还本</div>')
    sc.add("</div>")
    tax = at("L05", "定期")
    sc.F("#s1-ax", {"scaleX": 0}, {"scaleX": 1}, L(tax) - 0.2, d=0.7, ease="power2.out")
    for i in range(5):
        sc.F(f"#s1-yl{i}", {"opacity": 0, "y": 8}, {"opacity": 1, "y": 0}, L(tax) + i * 0.06, d=0.35)
    sc.F("#s1-ylm", {"opacity": 0, "y": 8}, {"opacity": 1, "y": 0}, L(tax) + 0.35, d=0.35)
    tc = at("L05", "利息") - 0.3
    # 凭证缩放后的息票中心（绝对坐标）
    cx_local = [78, 244, 410, 576, 742]
    for i in range(5):
        ti = L(tc) + i * 0.3
        ax = 540 + (cx_local[i] - 410) * 0.7
        ay = 352 + 510 * 0.7
        sc.add(f'<div id="s1-fl{i}" class="fly" style="left:{ax - 54.5:.1f}px;top:{ay - 49:.1f}px"><i></i><b>{i + 1:02d}</b></div>')
        rot = [-7, 5, -4, 6, -5][i]
        sc.T(f"#s1-cg-cp-{i}", {"opacity": 0, "y": 26, "rotation": rot}, ti, d=0.22, ease="power2.in")
        sc.S(f"#s1-fl{i}", {"opacity": 1}, ti)
        dx, dy = X[i] - ax, (BASE - 55) - ay
        sc.raw(f'tl.to("#s1-fl{i}",{{x:{dx:.1f},duration:0.55,ease:"power1.out"}},{ti:.3f});'
               f'tl.to("#s1-fl{i}",{{y:{dy:.1f},scaleX:0.59,scaleY:1.12,rotation:{rot * 1.5},duration:0.55,ease:"power2.in"}},{ti:.3f});')
        sc.T(f"#s1-fl{i}", {"opacity": 0}, ti + 0.5, d=0.12, ease="none")
        sc.F(f"#s1-b{i}", {"opacity": 0, "scaleY": 0.6, "transformOrigin": "50% 100%"}, {"opacity": 1, "scaleY": 1}, ti + 0.48, d=0.3, ease="back.out(2)")
        sfx(L(tc) + S1[0] + i * 0.3, "sfx_paper_tear", 0.32)
    tpx = at("L05", "票息")
    sc.F("#s1-br", {"opacity": 0, "scaleY": 0}, {"opacity": 1, "scaleY": 1}, L(tpx) - 0.1, d=0.4)
    sc.F("#s1-brl", {"opacity": 0, "y": 12}, {"opacity": 1, "y": 0}, L(tpx), d=0.45)
    # —— L06 到期：凭证本身落成面额柱
    tdq = at("L06", "到期")
    sc.F("#s1-gd", {"scaleY": 0}, {"scaleY": 1}, L(tdq) - 0.1, d=0.6, ease="power2.out")
    sc.raw(f'tl.fromTo("#s1-ylm",{{scale:1}},{{scale:1.35,duration:0.25,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{L(tdq):.3f});')
    tme = at("L06", "面额")
    sc.T("#s1-cg", {"x": 310, "y": 330, "scale": 0.16, "opacity": 0.0}, L(tme) - 0.45, d=0.6, ease="power2.in")
    sc.F("#s1-fb", {"scaleY": 0}, {"scaleY": 1}, L(tme) + 0.05, d=0.6, ease="power3.out")
    sc.F("#s1-fbl", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, L(tme) + 0.4, d=0.45)
    sc.T("#s1-gd", {"opacity": 0}, L(tme) + 0.2, d=0.3)
    sfx(tme + 0.05, "sfx_thud", 0.6)
    thz = at("L06", "还给你")
    sc.chars_in("#s1-ct", L(tme) + 0.45, stagger=0.05, d=0.5, y=24, blur=10)
    sc.F("#s1-cte", {"opacity": 0}, {"opacity": 1}, L(tme) + 0.7, d=0.5)
    sc.F("#s1-sum", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, L(thz) - 0.1, d=0.5)
    # 柱子呼吸
    sc.raw(f'tl.fromTo("#s1-chart .bar",{{boxShadow:"0 0 24px rgba(255,122,47,.35)"}},{{boxShadow:"0 0 44px rgba(255,122,47,.7)",duration:0.5,yoyo:true,repeat:5,stagger:0.08,ease:"sine.inOut",immediateRender:false}},{L(thz) + 0.4:.3f});')
    # —— L07 老式息票：剪下一张
    t7 = at("L07")
    sc.T("#s1-chart", {"opacity": 0, "y": 40}, L(t7) + 0.15, d=0.4, ease="power2.in")
    sc.add(ttl("s1-vh", "老式纸质债券", 0, 404, size=60, w=1080, align="center", cls="h2"))
    sc.add('<div id="s1-vh2" class="ab" style="left:0;top:494px;width:1080px;text-align:center;font:700 32px/1 PH;letter-spacing:6px;color:#FF7A2F;opacity:0">息票 · COUPON</div>')
    vs = '<div id="s1-vs" class="vs" style="left:90px;top:620px;width:900px;height:330px;opacity:0">'
    vs += border_svg(900, 330, "#6B4B2B", sw=0.6, inset=12, r=8, n=5, amp=3.4, wl=16.0, frame=False, opacity=0.8)
    for i in range(3):
        vs += (f'<div id="s1-vc{i}" class="vc" style="left:{i * 210}px">'
               f'<div style="position:absolute;inset:0;border-radius:8px;background:linear-gradient(180deg,#EEDDB8,#D9C196)"></div>'
               f'<div class="vr">{rosette_svg(100, "#6B4B2B", sw=0.55, n=12, k=7, depth=0.2, family=1, opacity=0.75)}</div>'
               f'<div class="vn">No.{i + 1}</div><div class="vt">付息日<br>凭此券领取利息</div></div>')
    for i in range(1, 4):
        vs += f'<div class="vperf" style="left:{i * 210}px"></div>'
    vs += ('<div class="vstub" style="left:630px">'
           f'<div style="position:absolute;left:35px;top:40px">{rosette_svg(200, "#6B4B2B", sw=0.5, n=16, k=11, depth=0.18, opacity=0.55)}</div>'
           '<div style="position:absolute;left:0;right:0;top:250px;text-align:center;font:700 24px/1 CG;letter-spacing:5px;color:#4A3420">BEARER BOND</div></div>')
    vs += '</div>'
    sc.add(vs)
    sc.add(f'<div id="s1-sc" class="ab" style="left:{90 + 210 - 48}px;top:560px;width:96px;height:96px;opacity:0;transform:rotate(90deg)">{icon("scissors", 96, "#F3ECDD", 2.6)}</div>')
    sc.add('<div id="s1-get" class="pill on" style="left:120px;top:1150px;opacity:0"><span class="d"></span>剪下一张 · 领取利息</div>')
    sc.chars_in("#s1-vh", L(t7) + 0.5, stagger=0.05, d=0.5, y=24, blur=10)
    sc.F("#s1-vs", {"opacity": 0, "y": 90, "rotation": -3}, {"opacity": 1, "y": 0, "rotation": -1}, L(t7) + 0.55, d=0.8)
    sfx(t7 + 0.6, "sfx_paper_flip", 0.45)
    txp = at("L07", "息票")
    sc.F("#s1-vh2", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(txp) - 0.1, d=0.45)
    for i in range(3):
        sc.raw(f'tl.fromTo("#s1-vc{i}",{{boxShadow:"0 0 0 rgba(255,122,47,0)"}},{{boxShadow:"0 0 0 4px rgba(255,122,47,.85)",duration:0.3,yoyo:true,repeat:1,ease:"power1.inOut",immediateRender:false}},{L(txp) + i * 0.18:.3f});')
    tjx = at("L07", "剪下")
    sc.F("#s1-sc", {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0}, L(tjx) - 0.45, d=0.3)
    sc.T("#s1-sc", {"y": 380}, L(tjx) - 0.15, d=0.75, ease="none")
    sfx(tjx - 0.1, "sfx_snip", 0.55)
    sfx(tjx + 0.25, "sfx_snip", 0.5)
    sc.T("#s1-sc", {"opacity": 0}, L(tjx) + 0.6, d=0.2)
    sc.T("#s1-vc0", {"x": -40, "y": 300, "rotation": -16, "opacity": 0}, L(tjx) + 0.6, d=0.7, ease="power2.in")
    sfx(tjx + 0.6, "sfx_paper_tear", 0.45)
    sc.F("#s1-get", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0}, L(tjx) + 0.35, d=0.4)
    sc.out(["#s1-vh", "#s1-vh2", "#s1-vs", "#s1-get"], sc.d - 0.4, d=0.35)
    return sc


# ======================================================================= S1B 美元债：两个吸引力
def s1b():
    sc = Sc("s1b", *S1B)
    L = sc.l
    sc.css = MC_CSS + """
#s1b-ov1{background:linear-gradient(180deg,rgba(7,13,24,.92) 0%,rgba(7,13,24,.35) 34%,rgba(7,13,24,.2) 55%,rgba(7,13,24,.92) 100%)}
#s1b-ov2{background:rgba(18,36,70,.45);mix-blend-mode:multiply}
.p1h{position:absolute;left:110px;top:36px;font:700 46px/1.2 NS;color:#F3ECDD}
.p1s{position:absolute;left:110px;top:112px;font:500 30px/1.35 PH;color:rgba(243,236,221,.8);opacity:0}
"""
    sc.add(video("s1b-v", "br_usd_city", 0, sc.d, filt="saturate(.75) brightness(.62) contrast(1.06)"))
    sc.add('<div id="s1b-ov2" class="ab" style="inset:0"></div><div id="s1b-ov1" class="ab" style="inset:0"></div>')
    sc.add('<div id="s1b-k" class="ab k" style="left:0;width:1080px;top:356px;text-align:center;opacity:0">GLOBAL MARKET · 全球市场</div>')
    sc.add(ttl("s1b-t", "美元债券", 0, 400, size=132, w=1080, align="center", extra="letter-spacing:12px;padding-left:12px"))
    sc.add(en("s1b-te", "U S D  ·  B O N D S", 0, 562, size=40, w=1080, align="center"))
    sc.F("#s1b-v", {"opacity": 0}, {"opacity": 1}, 0, d=0.8, ease="power1.out")
    sc.F("#s1b-v", {"scale": 1.0}, {"scale": 1.08}, 0, d=sc.d, ease="none")
    sc.F("#s1b-k", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, 0.3, d=0.6)
    sfx(S1B[0] + 0.02, "sfx_air", 0.4)
    tt = at("L08", "美元债券")
    sc.chars_in("#s1b-t", L(tt) - 0.25, stagger=0.09, d=0.7, y=40, blur=16)
    sc.F("#s1b-te", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tt) + 0.3, d=0.6)
    t9 = at("L09")
    sc.T("#s1b-v", {"filter": "saturate(.6) brightness(.38) contrast(1.05) blur(5px)"}, L(t9) - 0.5, d=0.8, ease="power2.inOut")
    sc.T("#s1b-k", {"opacity": 0}, L(t9) - 0.5, d=0.4)
    sc.T("#s1b-t", {"y": -50, "scale": 0.62, "transformOrigin": "50% 0%"}, L(t9) - 0.5, d=0.7, ease="power3.inOut")
    sc.T("#s1b-te", {"y": -110, "opacity": 0.8}, L(t9) - 0.5, d=0.7, ease="power3.inOut")
    # 面板①
    p1 = ('<div id="s1b-p1" class="glass" style="left:90px;top:620px;width:900px;height:340px;opacity:0">'
          '<div class="badge" style="left:34px;top:30px">1</div>'
          '<div class="p1h">无风险收益率较高</div>'
          '<div id="s1b-p1s" class="p1s">通俗说：美元债收益的<br><b style="color:#FF7A2F">「起步价」</b>更高</div>'
          '<div class="ab" style="left:560px;top:300px;width:300px;height:2px;background:rgba(243,236,221,.45)"></div>'
          '<div id="s1b-blk" class="ab" style="left:620px;top:240px;width:200px;height:60px;border-radius:6px 6px 0 0;background:linear-gradient(180deg,#F3ECDD,#D9CBAE);transform-origin:50% 100%"></div>'
          '<div id="s1b-bar" class="ab" style="left:660px;top:150px;width:120px;height:90px;border-radius:6px 6px 0 0;border:2.5px solid #FF7A2F;background:rgba(255,122,47,.15);text-align:center;font:700 26px/86px PH;color:#FF7A2F">收益</div>'
          '<div id="s1b-lb" class="ab" style="left:486px;top:254px;width:120px;text-align:right;font:500 24px/1 PH;color:rgba(243,236,221,.8)">起步价</div>'
          f'<div id="s1b-up" class="ab" style="left:828px;top:180px;opacity:0">{icon("up", 54, "#FF7A2F", 3.2)}</div>'
          '<div class="ill" style="left:780px;top:312px">示意</div></div>')
    sc.add(p1)
    p2 = ('<div id="s1b-p2" class="glass" style="left:90px;top:990px;width:900px;height:260px;opacity:0">'
          '<div class="badge" style="left:34px;top:30px">2</div>'
          '<div class="p1h">美元的国际货币地位</div>'
          '<div class="ab" style="left:110px;top:118px;font:500 28px/1.4 PH;color:rgba(243,236,221,.7)">国际货币 · 全球投资者广泛关注</div>'
          f'<div id="s1b-dr" class="ab" style="left:700px;top:40px;width:180px;height:180px">{rosette_svg(180, "#F3ECDD", sw=0.55, n=14, k=9, depth=0.18, opacity=0.45)}</div>'
          f'<div class="ab" style="left:752px;top:92px">{icon("dollar", 76, "#FF7A2F", 3.4)}</div></div>')
    sc.add(p2)
    sc.F("#s1b-p1", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0}, L(t9) - 0.1, d=0.7)
    sfx(t9 - 0.05, "sfx_paper_flip", 0.35)
    tq = at("L09", "起步价")
    sc.F("#s1b-p1s", {"opacity": 0, "x": -14}, {"opacity": 1, "x": 0}, L(tq) - 0.6, d=0.5)
    tg = at("L09", "更高")
    sc.F("#s1b-blk", {"scaleY": 1}, {"scaleY": 2.2}, L(tg) - 0.15, d=0.7, ease="power3.inOut")
    sc.F("#s1b-bar", {"y": 0}, {"y": -72}, L(tg) - 0.15, d=0.7, ease="power3.inOut")
    sc.F("#s1b-lb", {"y": 0}, {"y": -36}, L(tg) - 0.15, d=0.7, ease="power3.inOut")
    sc.F("#s1b-up", {"opacity": 0, "y": 20}, {"opacity": 1, "y": -30}, L(tg) + 0.1, d=0.5)
    sfx(tg - 0.1, "sfx_tick", 0.45)
    t2 = at("L09", "二是")
    sc.F("#s1b-p2", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0}, L(t2) - 0.2, d=0.6)
    sc.T("#s1b-dr", {"rotation": 60}, L(t2) - 0.2, d=sc.d - L(t2) + 0.2, ease="none")
    sfx(t2 - 0.15, "sfx_paper_flip", 0.3)
    sc.out(["#s1b-t", "#s1b-te", "#s1b-p1", "#s1b-p2"], sc.d - 0.5, d=0.4)
    sc.T("#s1b-v", {"opacity": 0}, sc.d - 0.5, d=0.45)
    return sc


# ======================================================================= S2 四类债券：窗口实拍＋风险表盘
def s2():
    sc = Sc("s2", *S2)
    L = sc.l
    sc.css = MC_CSS + """
#s2-win{position:absolute;left:90px;top:350px;width:900px;height:440px;border-radius:20px;overflow:hidden;background:#0D1729;box-shadow:0 30px 80px rgba(0,0,0,.45)}
#s2-win video{position:absolute;left:0;top:-580px;width:900px;height:1600px;object-fit:cover}
.wov{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,13,24,.25),rgba(7,13,24,0) 40%,rgba(7,13,24,.55))}
.widx{position:absolute;left:30px;top:24px;font:italic 600 30px/1 CG;letter-spacing:3px;color:#F3ECDD;opacity:0}
.fan{position:absolute;width:300px;height:180px}
.dl{position:absolute;font:500 24px/1 PH;color:rgba(243,236,221,.65)}
#s2-nd{position:absolute;left:807px;top:1080px;width:6px;height:150px;border-radius:3px;background:#F3ECDD;transform-origin:50% 100%;box-shadow:0 0 14px rgba(255,255,255,.35)}
#s2-cap{position:absolute;left:792px;top:1212px;width:36px;height:36px;border-radius:50%;background:#FF7A2F;border:4px solid #0B1424}
.br{position:absolute;height:64px;padding:0 22px;border-radius:14px;border:1.6px solid rgba(243,236,221,.4);background:rgba(10,18,34,.55);font:700 28px/60px PH;color:#F3ECDD;opacity:0;white-space:nowrap}
.br svg{vertical-align:-8px;margin-right:10px}
"""
    vids = [("br_sovereign", at("L11") - 0.4, 8.4), ("br_financial", at("L12") - 0.5, 9.3),
            ("br_corporate", at("L13") - 0.35, 8.9), ("br_convertible", at("L14") - 0.35, S2[1] - (at("L14") - 0.35))]
    win = '<div id="s2-win" style="opacity:0">'
    win += f'<div class="ab" style="left:300px;top:70px;opacity:.25">{rosette_svg(300, "#F3ECDD", sw=0.5, n=16, k=10, depth=0.17)}</div>'
    for k, (key, g, d) in enumerate(vids):
        win += (f'<div id="s2-vw{k}" class="ab" style="inset:0;clip-path:inset(0 0 0 100%)">'
                + video(f"s2-v{k}", key, L(g), d, x=0, y=-580, w=900, h=1600, filt="saturate(.72) brightness(.7) contrast(1.06)")
                + '<div class="ab" style="inset:0;background:rgba(18,36,70,.35);mix-blend-mode:multiply"></div><div class="wov"></div>'
                + f'<div id="s2-wi{k}" class="widx">0{k + 1} / 04</div></div>')
    win += f'<div class="ab" style="left:0;top:0">{border_svg(900, 440, "#F3ECDD", sw=0.6, inset=14, r=12, n=5, amp=3.4, wl=16.0, frame=True, opacity=0.55)}</div>'
    win += '</div>'
    sc.add(win)
    # 扇形四张小凭证
    fans = [("主权", "SOVEREIGN"), ("金融", "FINANCIAL"), ("企业", "CORPORATE"), ("特殊", "SPECIAL")]
    for k, (zh, e) in enumerate(fans):
        sc.add(mini_cert(f"s2-f{k}", 390, 480, 300, 180, zh, e, style="opacity:0"))
    sc.add(ttl("s2-it", "按发行人分", 90, 830, size=76, w=900))
    sc.add(en("s2-ie", "BY ISSUER · 四类", 94, 930, size=30))
    t10 = at("L10")
    sc.F("#s2-win", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, 0.1, d=0.7)
    sfx(S2[0] + 0.05, "sfx_air", 0.4)
    sc.chars_in("#s2-it", L(t10) - 0.05, stagger=0.06)
    sc.F("#s2-ie", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0}, L(t10) + 0.3, d=0.5)
    for k in range(4):
        sc.F(f"#s2-f{k}", {"opacity": 0, "y": 80, "rotation": 0}, {"opacity": 1, "y": 0}, L(t10) + 0.1 + k * 0.08, d=0.5)
    tf = at("L10", "四类")
    for k in range(3):
        sc.F(f"#s2-f{k} .mct, #s2-f{k} .mcs", {"opacity": 0}, {"opacity": 1}, L(tf) - 0.4, d=0.4)
    fx = [-285, -95, 95, 285]
    fr = [-14, -5, 5, 14]
    fy = [26, 0, 0, 26]
    for k in range(4):
        sc.T(f"#s2-f{k}", {"x": fx[k], "y": fy[k], "rotation": fr[k], "scale": 0.92}, L(tf) - 0.55, d=0.75, ease="back.out(1.4)")
    sfx(tf - 0.5, "sfx_paper_flip", 0.5)
    # 表盘
    dial = ('<svg id="s2-dial" class="ab" style="left:630px;top:1040px;opacity:0" width="360" height="200" viewBox="0 0 360 200">'
            '<defs><linearGradient id="s2-dg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#8FB8D8"/><stop offset=".55" stop-color="#FF7A2F"/><stop offset="1" stop-color="#E5483F"/></linearGradient></defs>'
            '<path d="M 20 190 A 160 160 0 0 1 340 190" fill="none" stroke="rgba(243,236,221,.14)" stroke-width="22"/>'
            '<path d="M 20 190 A 160 160 0 0 1 340 190" fill="none" stroke="url(#s2-dg)" stroke-width="6"/>')
    for a in range(0, 181, 15):
        r1, r2 = (130, 146) if a % 45 else (122, 150)
        ra = math.radians(180 - a)
        dial += f'<line x1="{180 + r1 * math.cos(ra):.1f}" y1="{190 - r1 * math.sin(ra):.1f}" x2="{180 + r2 * math.cos(ra):.1f}" y2="{190 - r2 * math.sin(ra):.1f}" stroke="rgba(243,236,221,.5)" stroke-width="{2 if a % 45 == 0 else 1}"/>'

    def sector(a0, a1, r=172):
        p0 = (180 + r * math.cos(math.radians(180 - a0)), 190 - r * math.sin(math.radians(180 - a0)))
        p1 = (180 + r * math.cos(math.radians(180 - a1)), 190 - r * math.sin(math.radians(180 - a1)))
        return f"M 180 190 L {p0[0]:.1f} {p0[1]:.1f} A {r} {r} 0 0 1 {p1[0]:.1f} {p1[1]:.1f} Z"
    dial += f'<path id="s2-wedge" d="{sector(45, 160)}" fill="rgba(255,122,47,.2)" stroke="rgba(255,122,47,.6)" stroke-width="1.5" style="opacity:0"/>'
    dial += '</svg>'
    sc.add(dial)
    sc.add('<div id="s2-nd" style="opacity:0"></div><div id="s2-cap" style="opacity:0"></div>')
    sc.add('<div id="s2-dl0" class="dl" style="left:628px;top:1246px;opacity:0">低</div>'
           '<div id="s2-dl1" class="dl" style="left:966px;top:1246px;opacity:0">高</div>'
           '<div id="s2-dl2" class="dl" style="left:740px;top:1262px;width:140px;text-align:center;font-size:20px;letter-spacing:4px;opacity:0">风险 · RISK</div>')
    DIAL = ["#s2-dial", "#s2-nd", "#s2-cap", "#s2-dl0", "#s2-dl1", "#s2-dl2"]

    types = [
        ("L11", "主权债券", "SOVEREIGN BONDS", [("国家政府发行", "国家", False), ("信誉通常高", "信誉", False), ("风险较低", "风险", False), ("收益率相对保守", "收益率", False)], -60),
        ("L12", "金融类债券", "FINANCIAL BONDS", [("银行等金融机构发行", "银行", False), ("风险适中", "适中", False), ("市场主流品种", "主流", True)], 0),
        ("L13", "企业债券", "CORPORATE BONDS", [("非金融企业发行", "非金融", False), ("看财务状况", "财务", False), ("看行业背景", "行业", False)], None),
        ("L14", "可转债 · 可赎回债", "CONVERTIBLE · CALLABLE", [("特殊品种", "特殊", False), ("多一份灵活性", "灵活性", False), ("潜在收益机会", "潜在", True)], None),
    ]
    for k, (lid, zh, e, chips, ang) in enumerate(types):
        tk = at(lid)
        size = 76 if len(zh) <= 5 else 64
        sc.add(ttl(f"s2-t{k}", zh, 90, 828 if size == 76 else 838, size=size, w=900))
        sc.add(en(f"s2-e{k}", e, 94, 930, size=30))
        if k == 0:
            sc.out(["#s2-it", "#s2-ie"] + [f"#s2-f{j}" for j in range(4)], L(tk) - 0.55, d=0.35)
        else:
            prev = types[k - 1]
            sc.out([f"#s2-t{k - 1}", f"#s2-e{k - 1}"] + [f"#s2-c{k - 1}{j}" for j in range(len(prev[3]))], L(tk) - 0.45, d=0.35)
        g, _ = vids[k][1], vids[k][2]
        sc.T(f"#s2-vw{k}", {"clipPath": "inset(0 0 0 0%)"}, L(g), d=0.7, ease="power3.inOut")
        sc.F(f"#s2-wi{k}", {"opacity": 0, "x": -10}, {"opacity": 1, "x": 0}, L(g) + 0.5, d=0.4)
        sc.F(f"#s2-v{k}", {"scale": 1.0}, {"scale": 1.08}, L(g), d=vids[k][2], ease="none")
        sfx(g + 0.05, "sfx_air", 0.3)
        sc.chars_in(f"#s2-t{k}", L(tk) - 0.05, stagger=0.06)
        sc.F(f"#s2-e{k}", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0}, L(tk) + 0.3, d=0.5)
        rows = len(chips)
        for j, (tx, w_, on) in enumerate(chips):
            tj = at(lid, w_)
            y = 1000 + j * 68
            sc.add(pill(f"s2-c{k}{j}", tx, 90, y, on=on, size=28))
            sc.F(f"#s2-c{k}{j}", {"opacity": 0, "x": -24}, {"opacity": 1, "x": 0}, L(tj) - 0.1, d=0.45)
            sfx(tj - 0.08, "sfx_tick", 0.3)
        if k == 0:
            for j, sel in enumerate(DIAL):
                sc.F(sel, {"opacity": 0}, {"opacity": 1}, L(tk) + 0.3 + j * 0.04, d=0.5)
            sc.S("#s2-nd", {"rotation": -90})
        if ang is not None:
            tw_ = at(lid, "风险") if k == 0 else at(lid, "适中")
            sc.T("#s2-nd", {"rotation": ang}, L(tw_) - 0.1, d=0.9, ease="elastic.out(1,0.55)")
            sfx(tw_, "sfx_thud", 0.35)
        if k == 2:
            tr = at(lid, "风险高低")
            sc.T("#s2-wedge", {"opacity": 1}, L(tr) - 0.1, d=0.4)
            sc.raw(f'tl.fromTo("#s2-nd",{{rotation:-40}},{{rotation:65,duration:0.7,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},{L(tr) - 0.1:.3f});')
            sc.T("#s2-nd", {"rotation": 12}, L(tr) + 2.85, d=0.6, ease="power2.out")
        if k == 3:
            # 表盘退场，换成「转换／赎回」两分支
            sc.out(DIAL, L(tk) - 0.3, d=0.35)
            sc.T("#s2-wedge", {"opacity": 0}, L(tk) - 0.3, d=0.3)
            sc.add(mini_cert("s2-mc", 700, 990, 220, 130, "可转债", "CONVERTIBLE", style="opacity:0;transform:scale(.9)"))
            sc.add('<svg id="s2-bl" class="ab" style="left:640px;top:1120px" width="360" height="90" viewBox="0 0 360 90">'
                   '<path id="s2-bl0" d="M 170 0 C 170 40, 80 40, 75 88" fill="none" stroke="#FF7A2F" stroke-width="3"/>'
                   '<path id="s2-bl1" d="M 170 0 C 170 40, 265 40, 268 88" fill="none" stroke="#8FB8D8" stroke-width="3"/></svg>')
            sc.add(f'<div id="s2-b0" class="br" style="left:616px;top:1212px">{icon("stock", 36, "#FF7A2F", 2.6)}转股票</div>')
            sc.add(f'<div id="s2-b1" class="br" style="left:806px;top:1212px">{icon("return", 36, "#8FB8D8", 2.6)}提前赎回</div>')
            sc.F("#s2-mc", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, L(tk) + 0.2, d=0.5)
            tz = at(lid, "转换")
            th = at(lid, "提前赎回")
            sc.draw("#s2-bl0", L(tz) - 0.2, d=0.55)
            sc.F("#s2-b0", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, L(tz) + 0.2, d=0.45, ease="back.out(1.8)")
            sc.draw("#s2-bl1", L(th) - 0.2, d=0.55)
            sc.F("#s2-b1", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, L(th) + 0.2, d=0.45, ease="back.out(1.8)")
            sfx(tz + 0.2, "sfx_tick", 0.4)
            sfx(th + 0.2, "sfx_tick", 0.4)
            sc.raw(f'tl.fromTo("#s2-mc",{{rotationY:0,transformPerspective:900}},{{rotationY:360,duration:1.0,ease:"power2.inOut",immediateRender:false}},{L(tz) - 0.3:.3f});')
    end = [f"#s2-t3", "#s2-e3", "#s2-mc", "#s2-bl", "#s2-b0", "#s2-b1"] + [f"#s2-c3{j}" for j in range(3)]
    sc.out(end, sc.d - 0.55, d=0.4)
    sc.T("#s2-win", {"opacity": 0, "y": -30}, sc.d - 0.55, d=0.45, ease="power2.in")
    return sc


# ======================================================================= S3 为什么投资美元债：四个理由
def s3():
    sc = Sc("s3", *S3)
    L = sc.l
    sc.css = MC_CSS + """
.rm{position:absolute;width:170px;height:170px;border-radius:50%;border:1.6px solid rgba(243,236,221,.45);background:rgba(10,18,34,.5);opacity:0}
.rm .n{position:absolute;left:0;right:0;top:34px;text-align:center;font:italic 600 62px/1 CG;color:#FF7A2F}
.rm .t{position:absolute;left:0;right:0;top:108px;text-align:center;font:500 24px/1 PH;color:#F3ECDD}
.sb{position:absolute;width:64px;height:200px;border-radius:6px 6px 0 0;background:linear-gradient(180deg,#FF9A55,#E85E14);opacity:0}
.plate{position:absolute;left:330px;width:420px;height:62px;border-radius:10px;border:1.5px solid rgba(243,236,221,.3);text-align:center;font:700 42px/60px CG;letter-spacing:6px;color:#F3ECDD;opacity:0}
.node{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:#FF7A2F;box-shadow:0 0 0 6px rgba(255,122,47,.25),0 0 30px rgba(255,122,47,.8);opacity:0}
"""
    t15 = at("L15")
    sc.add(ttl("s3-t1", "为什么", 0, 470, size=104, w=1080, align="center"))
    sc.add(ttl("s3-t2", "投资美元债？", 0, 600, size=104, w=1080, align="center"))
    sc.add(en("s3-te", "WHY USD BONDS", 0, 752, size=40, w=1080, align="center"))
    sc.chars_in("#s3-t1", L(t15) - 0.1, stagger=0.07)
    sc.chars_in("#s3-t2", L(t15) + 0.25, stagger=0.07)
    sc.F("#s3-te", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t15) + 0.7, d=0.5)
    sfx(S3[0] + 0.05, "sfx_air", 0.4)
    names = ["稳定收益", "分散风险", "全球流动性", "评级透明"]
    t4 = at("L15", "美元债") + 0.1
    for k, nm in enumerate(names):
        x = 75 + k * 237
        sc.add(f'<div id="s3-m{k}" class="rm" style="left:{x}px;top:880px"><div class="n">0{k + 1}</div><div class="t">{nm}</div></div>')
        sc.F(f"#s3-m{k}", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, L(t4) - 0.1 + k * 0.14, d=0.45, ease="back.out(1.8)")
        sfx(t4 - 0.05 + k * 0.14, "sfx_tick", 0.3)
    t16 = at("L16")
    sc.out(["#s3-t1", "#s3-t2", "#s3-te"] + [f"#s3-m{k}" for k in range(4)], L(t16) - 0.32, d=0.3)
    # —— 01 稳定收益
    header(sc, "s3a", "01", "稳定收益", "STEADY INCOME", L(t16) - 0.05)
    BASE = 1120
    sc.add(f'<div id="s3-ax" class="ab" style="left:110px;top:{BASE}px;width:860px;height:2px;background:rgba(243,236,221,.5);transform-origin:0 50%"></div>')
    for i in range(7):
        sc.add(f'<div id="s3-b{i}" class="sb" style="left:{180 + i * 112 - 32}px;top:{BASE - 200}px"></div>')
    sc.add(f'<div id="s3-fl" class="ab" style="left:120px;top:{BASE - 218}px;width:840px;height:0;border-top:2.5px dashed rgba(243,236,221,.8);transform-origin:0 50%"></div>')
    sc.add(f'<div id="s3-fll" class="ab" style="left:120px;top:{BASE - 280}px;font:700 34px/1 PH;color:#F3ECDD;opacity:0">利息固定 · 按期到账</div>')
    sc.add('<div class="ill" id="s3-ill1" style="left:900px;top:1140px;opacity:0">示意</div>')
    sc.F("#s3-ax", {"scaleX": 0}, {"scaleX": 1}, L(t16) + 0.3, d=0.6)
    sc.F("#s3-ill1", {"opacity": 0}, {"opacity": 1}, L(t16) + 0.5, d=0.4)
    for i in range(7):
        ti = L(t16) + 0.6 + i * 0.42
        sc.F(f"#s3-b{i}", {"opacity": 0, "scaleY": 0, "transformOrigin": "50% 100%"}, {"opacity": 1, "scaleY": 1}, ti, d=0.35, ease="back.out(1.6)")
        sfx(S3[0] + ti, "sfx_tick", 0.22)
    tlg = at("L16", "利息固定")
    sc.F("#s3-fl", {"scaleX": 0}, {"scaleX": 1}, L(tlg) - 0.1, d=0.8, ease="power2.inOut")
    sc.F("#s3-fll", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tlg), d=0.5)
    sc.raw(f'tl.fromTo(".sb",{{filter:"brightness(1)"}},{{filter:"brightness(1.45)",duration:0.3,yoyo:true,repeat:1,stagger:0.12,ease:"sine.inOut",immediateRender:false}},{L(tlg) + 0.8:.3f});')
    t17 = at("L17")
    header_out(sc, "s3a", L(t17) - 0.45)
    sc.out(["#s3-ax", "#s3-fl", "#s3-fll", "#s3-ill1"] + [f"#s3-b{i}" for i in range(7)], L(t17) - 0.45, d=0.35)
    # —— 02 分散风险
    header(sc, "s3b", "02", "分散风险", "DIVERSIFICATION", L(t17) - 0.05)

    def slice_path(cx, cy, r, ri, a0, a1):
        def p(rr, a):
            return cx + rr * math.cos(math.radians(a - 90)), cy + rr * math.sin(math.radians(a - 90))
        x0, y0 = p(r, a0); x1, y1 = p(r, a1); x2, y2 = p(ri, a1); x3, y3 = p(ri, a0)
        lg = 1 if a1 - a0 > 180 else 0
        return f"M {x0:.1f} {y0:.1f} A {r} {r} 0 {lg} 1 {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f} A {ri} {ri} 0 {lg} 0 {x3:.1f} {y3:.1f} Z"
    cols = ["#F3ECDD", "#FF7A2F", "#8FB8D8", "#3B5D80"]
    pie = '<svg id="s3-pie" class="ab" style="left:110px;top:700px;opacity:0" width="380" height="380" viewBox="0 0 380 380">'
    pie += '<circle id="s3-one" cx="190" cy="190" r="150" fill="rgba(255,122,47,.18)" stroke="#FF7A2F" stroke-width="3"/>'
    for i in range(4):
        pie += f'<path id="s3-sl{i}" d="{slice_path(190, 190, 150, 70, i * 90 + 3, i * 90 + 87)}" fill="{cols[i]}" style="opacity:0"/>'
    pie += '</svg>'
    sc.add(pie)
    sc.add('<div id="s3-pl" class="ab" style="left:110px;top:1100px;width:380px;text-align:center;font:700 32px/1 PH;color:#F3ECDD;opacity:0">配置更多样</div>')
    wave = '<svg id="s3-wv" class="ab" style="left:540px;top:780px;opacity:0;overflow:visible" width="440" height="240" viewBox="0 0 440 240">'
    pts = []
    import random as _r
    rr = _r.Random(11)
    for i in range(45):
        x = i * 10
        y = 120 + math.sin(i * 0.9) * 60 + rr.uniform(-38, 38)
        pts.append(f"{x},{y:.1f}")
    wave += f'<polyline id="s3-wl" points="{" ".join(pts)}" fill="none" stroke="#FF7A2F" stroke-width="4" stroke-linejoin="round"/>'
    wave += '<line x1="0" y1="120" x2="440" y2="120" stroke="rgba(243,236,221,.25)" stroke-width="1.5" stroke-dasharray="6 8"/></svg>'
    sc.add(wave)
    sc.add('<div id="s3-wt" class="ab" style="left:540px;top:700px;width:440px;font:700 32px/1 PH;color:#F3ECDD;opacity:0">单一市场波动</div>')
    sc.add('<div id="s3-wt2" class="ab" style="left:540px;top:700px;width:440px;font:700 32px/1 PH;color:#8FB8D8;opacity:0">波动影响降低</div>')
    sc.add('<div class="ill" id="s3-ill2" style="left:900px;top:1100px;opacity:0">示意</div>')
    sc.F("#s3-pie", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, L(t17) + 0.3, d=0.6)
    tdy = at("L17", "多样")
    sc.T("#s3-one", {"opacity": 0}, L(tdy) - 0.3, d=0.4)
    for i in range(4):
        a = math.radians(i * 90 + 45 - 90)
        sc.F(f"#s3-sl{i}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": 22 * math.cos(a), "y": 22 * math.sin(a)}, L(tdy) - 0.3 + i * 0.08, d=0.6, ease="back.out(1.6)")
    sc.F("#s3-pl", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tdy), d=0.45)
    sc.raw(f'tl.to("#s3-pie",{{rotation:40,duration:{L(at("L18")) - L(tdy):.2f},ease:"none"}},{L(tdy):.3f});')
    sfx(tdy - 0.25, "sfx_paper_flip", 0.35)
    tdi = at("L17", "让") + 0.35
    sc.F("#s3-wv", {"opacity": 0}, {"opacity": 1}, L(tdi) - 0.2, d=0.3)
    sc.draw("#s3-wl", L(tdi) - 0.2, d=1.0)
    sc.F("#s3-wt", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tdi) - 0.1, d=0.4)
    sc.F("#s3-ill2", {"opacity": 0}, {"opacity": 1}, L(tdi), d=0.4)
    tjd = at("L17", "降低")
    sc.F("#s3-wl", {"scaleY": 1, "transformOrigin": "50% 50%"}, {"scaleY": 0.28}, L(tjd) + 0.05, d=1.2, ease="power2.inOut")
    sc.T("#s3-wl", {"stroke": "#8FB8D8"}, L(tjd) + 0.05, d=1.2)
    sc.T("#s3-wt", {"opacity": 0}, L(tjd) + 0.7, d=0.25)
    sc.F("#s3-wt2", {"opacity": 0}, {"opacity": 1}, L(tjd) + 0.95, d=0.35)
    t18 = at("L18")
    header_out(sc, "s3b", L(t18) - 0.45)
    sc.out(["#s3-pie", "#s3-pl", "#s3-wv", "#s3-wt2", "#s3-ill2"], L(t18) - 0.32, d=0.3)
    # —— 03 全球流动性（夜间地球实拍）
    gv0 = t18 - 0.32
    sc.add(video("s3-ev", "br_earth", L(gv0), 8.9, filt="saturate(.85) brightness(.6) contrast(1.08)", extra="opacity:0"))
    sc.add('<div id="s3-eo" class="ab" style="inset:0;opacity:0;background:linear-gradient(180deg,rgba(7,13,24,.9) 0%,rgba(7,13,24,.2) 30%,rgba(7,13,24,.15) 60%,rgba(7,13,24,.9) 100%)"></div>')
    sc.F("#s3-ev", {"opacity": 0, "scale": 1.12}, {"opacity": 1, "scale": 1.0}, L(gv0), d=1.2, ease="power2.out")
    sc.F("#s3-eo", {"opacity": 0}, {"opacity": 1}, L(gv0), d=0.8)
    sfx(gv0 + 0.1, "sfx_air", 0.4)
    header(sc, "s3c", "03", "全球流动性", "GLOBAL LIQUIDITY", L(t18) - 0.05)
    nodes = [(150, 820), (330, 640), (560, 760), (760, 610), (930, 800), (470, 960), (820, 990)]
    pairs = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 2), (5, 6), (6, 4), (1, 3), (2, 6)]
    arcs = '<svg id="s3-arcs" class="ab" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">'
    for k, (a, b) in enumerate(pairs):
        (x0, y0), (x1, y1) = nodes[a], nodes[b]
        mx, my = (x0 + x1) / 2, min(y0, y1) - 90 - 20 * (k % 3)
        arcs += f'<path class="arc" d="M {x0} {y0} Q {mx:.0f} {my:.0f} {x1} {y1}" fill="none" stroke="rgba(255,122,47,.85)" stroke-width="2.4"/>'
    arcs += '</svg>'
    sc.add(arcs)
    for k, (x, y) in enumerate(nodes):
        sc.add(f'<div id="s3-nd{k}" class="node" style="left:{x}px;top:{y}px"></div>')
    sc.add('<div class="ill" id="s3-ill3" style="left:900px;top:1060px;opacity:0">示意</div>')
    chips = [("美元 · 国际货币", "国际货币", 90, 1110), ("市场深度广", "深度", 520, 1110), ("交易活跃", "交易活跃", 90, 1186), ("容易买卖", "容易买卖", 520, 1186)]
    for k, (tx, w_, x, y) in enumerate(chips):
        sc.add(pill(f"s3-cp{k}", tx, x, y, on=(k == 3), size=28))
        tj = at("L18", w_)
        sc.F(f"#s3-cp{k}", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, L(tj) - 0.1, d=0.4)
        sfx(tj - 0.08, "sfx_tick", 0.28)
    tsd = at("L18", "深度")
    for k in range(len(nodes)):
        sc.F(f"#s3-nd{k}", {"opacity": 0, "scale": 0}, {"opacity": 1, "scale": 1}, L(tsd) - 0.5 + k * 0.05, d=0.4, ease="back.out(2)")
    sc.draw("#s3-arcs .arc", L(tsd) - 0.2, d=0.9, stagger=0.07)
    sc.F("#s3-ill3", {"opacity": 0}, {"opacity": 1}, L(tsd), d=0.4)
    thy = at("L18", "交易活跃")
    sc.raw(f'tl.fromTo(".node",{{scale:1}},{{scale:1.6,duration:0.25,yoyo:true,repeat:3,stagger:0.06,ease:"sine.inOut",immediateRender:false}},{L(thy) - 0.1:.3f});')
    t19 = at("L19")
    header_out(sc, "s3c", L(t19) - 0.45)
    sc.out(["#s3-arcs", "#s3-ill3"] + [f"#s3-nd{k}" for k in range(len(nodes))] + [f"#s3-cp{k}" for k in range(4)], L(t19) - 0.45, d=0.35)
    sc.T("#s3-ev", {"opacity": 0}, L(t19) - 0.45, d=0.45)
    sc.T("#s3-eo", {"opacity": 0}, L(t19) - 0.45, d=0.45)
    # —— 04 评级透明：评级阶梯＋放大镜
    header(sc, "s3d", "04", "评级透明", "TRANSPARENT RATINGS", L(t19) - 0.05)
    grades = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]
    for i, g in enumerate(grades):
        a = 0.95 - i * 0.1
        sc.add(f'<div id="s3-pg{i}" class="plate" style="top:{620 + i * 72}px;background:rgba(243,236,221,{0.04 + 0.14 * (1 - i / 6):.3f});color:rgba(243,236,221,{a:.2f})">{g}</div>')
    sc.add(f'<div id="s3-mg" class="ab" style="left:780px;top:600px;opacity:0">{icon("magnify", 120, "#FF7A2F", 2.6)}</div>')
    sc.add('<div id="s3-hi" class="ab" style="left:250px;top:620px;width:40px;text-align:center;font:500 24px/1 PH;color:#F3ECDD;opacity:0">高</div>'
           '<div id="s3-lo" class="ab" style="left:250px;top:1080px;width:40px;text-align:center;font:500 24px/1 PH;color:#F3ECDD;opacity:0">低</div>'
           '<div id="s3-ar" class="ab" style="left:268px;top:660px;width:4px;height:400px;background:linear-gradient(180deg,#8FB8D8,#E5483F);transform-origin:50% 0"></div>'
           '<div id="s3-ql" class="ab" style="left:150px;top:830px;width:100px;font:700 26px/1.3 PH;color:#F3ECDD;text-align:center;opacity:0">信用<br>质量</div>')
    sc.add(pill("s3-qp", "权威机构评级", 375, 1150, on=True, size=28))
    tpj = at("L19", "评级")
    for i in range(7):
        sc.F(f"#s3-pg{i}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0}, L(tpj) - 0.2 + i * 0.07, d=0.45)
    sfx(tpj - 0.15, "sfx_paper_flip", 0.35)
    tqw = at("L19", "权威")
    sc.F("#s3-qp", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, L(tqw) - 0.1, d=0.45)
    sc.F("#s3-mg", {"opacity": 0, "x": 30}, {"opacity": 1, "x": 0}, L(tqw) - 0.1, d=0.4)
    sc.T("#s3-mg", {"y": 290}, L(tqw) + 0.3, d=1.6, ease="sine.inOut")
    sc.T("#s3-mg", {"y": 0}, L(tqw) + 1.9, d=1.0, ease="sine.inOut")
    tzl = at("L19", "信用质量")
    sc.F("#s3-ar", {"scaleY": 0}, {"scaleY": 1}, L(tzl) - 0.3, d=0.7, ease="power2.out")
    for sel in ("#s3-hi", "#s3-lo", "#s3-ql"):
        sc.F(sel, {"opacity": 0}, {"opacity": 1}, L(tzl) - 0.1, d=0.4)
    sc.out(["#s3d-n", "#s3d-t", "#s3d-e", "#s3-mg", "#s3-hi", "#s3-lo", "#s3-ar", "#s3-ql", "#s3-qp"] + [f"#s3-pg{i}" for i in range(7)], sc.d - 0.5, d=0.4)
    return sc


# ======================================================================= S4 三种风险
def s4():
    sc = Sc("s4", *S4)
    L = sc.l
    R = "#E5483F"
    sc.css = MC_CSS + """
.cbr{position:absolute;bottom:20px;width:44px;border-radius:5px 5px 0 0;background:linear-gradient(180deg,#FF9A55,#E85E14);transform-origin:50% 100%}
.rp{position:absolute;height:58px;padding:0 26px;border-radius:29px;border:1.6px solid rgba(229,72,63,.7);background:rgba(229,72,63,.12);font:700 30px/55px PH;color:#F3ECDD;opacity:0}
.rp .d{display:inline-block;width:12px;height:12px;border-radius:50%;background:#E5483F;margin-right:12px;vertical-align:2px}
.plk{position:absolute;left:100px;width:260px;height:54px;border-radius:9px;border:1.5px solid rgba(243,236,221,.3);text-align:center;font:700 34px/52px CG;letter-spacing:5px;color:#F3ECDD;opacity:0}
.mcb{position:absolute;width:56px;height:90px;border-radius:5px 5px 0 0;background:linear-gradient(180deg,#FF9A55,#E85E14);opacity:0}
.wvw{position:absolute;left:72px;width:936px;height:120px;overflow:hidden}
.wl{position:absolute;font:700 30px/1 PH;color:#F3ECDD;opacity:0}
.wl i{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:12px;vertical-align:3px}
"""
    t20 = at("L20")
    sc.add('<div id="s4-tint" class="ab" style="inset:0;opacity:0;background:radial-gradient(90% 60% at 50% 105%,rgba(229,72,63,.22),rgba(229,72,63,0) 70%)"></div>')
    sc.F("#s4-tint", {"opacity": 0}, {"opacity": 1}, 0.1, d=1.2)
    sc.add(ttl("s4-t", "投资风险", 0, 520, size=130, w=1080, align="center", extra="letter-spacing:10px;padding-left:10px"))
    sc.add(en("s4-te", "R I S K S", 0, 690, size=42, w=1080, align="center"))
    sc.chars_in("#s4-t", L(t20) - 0.05, stagger=0.09, d=0.6)
    sc.F("#s4-te", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(t20) + 0.4, d=0.5)
    sfx(t20 - 0.1, "sfx_thud", 0.45)
    rn = ["利率风险", "信用风险", "市场风险"]
    t3 = at("L20", "三种")
    for k, nm in enumerate(rn):
        x = 100 + k * 300
        sc.add(f'<div id="s4-rp{k}" class="rp" style="left:{x}px;top:820px"><span class="d"></span>{nm}</div>')
        sc.F(f"#s4-rp{k}", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, L(t3) - 0.2 + k * 0.12, d=0.4, ease="back.out(1.8)")
        sfx(t3 - 0.1 + k * 0.15, "sfx_tick", 0.3)
    t21 = at("L21")
    sc.out(["#s4-t", "#s4-te"] + [f"#s4-rp{k}" for k in range(3)], L(t21) - 0.45, d=0.35)
    # —— 01 利率风险
    header(sc, "s4a", "01", "利率风险", "INTEREST RATE RISK", L(t21) - 0.05, color=R)
    sc.add('<div id="s4-th" class="ab" style="left:118px;top:620px;width:44px;height:470px;border-radius:22px;border:2px solid rgba(243,236,221,.45);overflow:hidden;opacity:0">'
           '<div id="s4-thf" class="ab" style="left:4px;right:4px;bottom:4px;height:458px;border-radius:18px;background:linear-gradient(180deg,#E5483F,#FF7A2F);transform-origin:50% 100%"></div></div>')
    sc.add('<div id="s4-thl" class="ab" style="left:72px;top:1110px;width:136px;text-align:center;font:700 26px/1.3 PH;color:#F3ECDD;opacity:0">市场<br>利率</div>')
    sc.add(f'<div id="s4-thu" class="ab" style="left:168px;top:600px;opacity:0">{icon("up", 56, "#FF7A2F", 3.4)}</div>')

    def card_bars(h, n=3):
        return "".join(f'<div class="cbr" style="left:{70 + i * 70}px;height:{h}px"></div>' for i in range(n))
    sc.add(mini_cert("s4-old", 260, 640, 330, 240, "旧债", "OLD BOND · 票息低", extra_body=card_bars(50), style="opacity:0"))
    sc.add(mini_cert("s4-new", 640, 640, 330, 240, "新债", "NEW BOND · 票息高", extra_body=card_bars(96), style="opacity:0"))
    sc.add(f'<div id="s4-tag" class="rp" style="left:300px;top:990px"><span class="d"></span>旧债价格</div>')
    sc.add(f'<div id="s4-dn" class="ab" style="left:520px;top:984px;opacity:0">{icon("down", 64, R, 3.6)}</div>')
    sc.F("#s4-th", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, L(t21) + 0.2, d=0.5)
    sc.F("#s4-thl", {"opacity": 0}, {"opacity": 1}, L(t21) + 0.4, d=0.4)
    sc.F("#s4-old", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, L(t21) + 0.4, d=0.55)
    tss = at("L21", "上升")
    sc.F("#s4-thf", {"scaleY": 0.32}, {"scaleY": 0.82}, L(tss) - 0.3, d=0.9, ease="power2.inOut")
    sc.F("#s4-thu", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, L(tss) - 0.1, d=0.45)
    sfx(tss - 0.2, "sfx_air", 0.3)
    txf = at("L21", "新发")
    sc.F("#s4-new", {"opacity": 0, "x": 220}, {"opacity": 1, "x": 0}, L(txf) - 0.15, d=0.6)
    sfx(txf - 0.1, "sfx_paper_flip", 0.4)
    tgg = at("L21", "更高")
    sc.F("#s4-new .cbr", {"scaleY": 0.5}, {"scaleY": 1}, L(tgg) - 0.2, d=0.55, ease="back.out(1.8)", stagger=0.08)
    tcx = at("L21", "吃香")
    sc.T("#s4-old", {"opacity": 0.55, "filter": "grayscale(.8)"}, L(tcx) - 0.3, d=0.6)
    tjg = at("L21", "价格")
    sc.T("#s4-old", {"y": 80}, L(tjg) - 0.15, d=0.7, ease="power2.in")
    sc.F("#s4-tag", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tjg) + 0.3, d=0.4)
    sc.F("#s4-dn", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0}, L(tjg) + 0.45, d=0.45, ease="bounce.out")
    sfx(tjg + 0.45, "sfx_thud", 0.45)
    t22 = at("L22")
    sc.out(["#s4-th", "#s4-thl", "#s4-thu", "#s4-old", "#s4-new", "#s4-tag", "#s4-dn"], L(t22) - 0.4, d=0.35)
    # —— 跷跷板
    sc.add('<svg id="s4-fu" class="ab" style="left:460px;top:1000px;opacity:0" width="160" height="150" viewBox="0 0 160 150">'
           '<path d="M 80 6 L 150 146 L 10 146 Z" fill="rgba(243,236,221,.12)" stroke="#F3ECDD" stroke-width="2.5"/>'
           '<circle cx="80" cy="10" r="9" fill="#FF7A2F"/></svg>')
    pl = ('<div id="s4-pl" class="ab" style="left:150px;top:990px;width:780px;height:18px;opacity:0;transform-origin:50% 50%">'
          '<div class="ab" style="inset:0;border-radius:9px;background:linear-gradient(180deg,#F3ECDD,#CDBD9E)"></div>'
          '<div class="ab" style="left:0;top:-128px;width:220px;height:128px;border-radius:14px;border:2px solid #FF7A2F;background:rgba(255,122,47,.14);text-align:center">'
          f'<div style="margin-top:22px;font:900 42px/1 NS;color:#F3ECDD">利率</div><div id="s4-pu" style="margin-top:8px;opacity:0">{icon("up", 44, "#FF7A2F", 3.4)}</div></div>'
          '<div class="ab" style="right:0;top:-128px;width:250px;height:128px;border-radius:14px;border:2px solid #E5483F;background:rgba(229,72,63,.14);text-align:center">'
          f'<div style="margin-top:22px;font:900 42px/1 NS;color:#F3ECDD">债券价格</div><div id="s4-pd" style="margin-top:8px;opacity:0">{icon("down", 44, R, 3.4)}</div></div>'
          '</div>')
    sc.add(pl)
    sc.F("#s4-fu", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, L(t22) - 0.2, d=0.45)
    sc.F("#s4-pl", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0}, L(t22) - 0.1, d=0.5)
    tqq = at("L22", "跷跷板")
    sc.T("#s4-pl", {"rotation": 11}, L(tqq) - 0.35, d=0.9, ease="back.out(2.2)")
    sc.F("#s4-pu", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tqq) + 0.1, d=0.35)
    sc.F("#s4-pd", {"opacity": 0, "y": -10}, {"opacity": 1, "y": 0}, L(tqq) + 0.1, d=0.35)
    sfx(tqq - 0.15, "sfx_thud", 0.7)
    sc.raw(f'tl.to("#s4-pl",{{rotation:-11,duration:0.9,ease:"back.out(2.2)"}},{L(tqq) + 1.3:.3f});')
    sc.raw(f'tl.to("#s4-pl",{{rotation:11,duration:0.9,ease:"back.out(2.2)"}},{L(tqq) + 2.3:.3f});')
    sc.raw(f'tl.to("#s4-pu",{{rotation:180,duration:0.3}},{L(tqq) + 1.3:.3f});tl.to("#s4-pd",{{rotation:180,duration:0.3}},{L(tqq) + 1.3:.3f});')
    sc.raw(f'tl.to("#s4-pu",{{rotation:0,duration:0.3}},{L(tqq) + 2.3:.3f});tl.to("#s4-pd",{{rotation:0,duration:0.3}},{L(tqq) + 2.3:.3f});')
    t23 = at("L23")
    header_out(sc, "s4a", L(t23) - 0.45)
    sc.out(["#s4-fu", "#s4-pl"], L(t23) - 0.45, d=0.35)
    # —— 02 信用风险
    header(sc, "s4b", "02", "信用风险", "CREDIT RISK", L(t23) - 0.05, color=R)
    gr = ["AAA", "AA", "A", "BBB", "BB", "B"]
    for i, g in enumerate(gr):
        sc.add(f'<div id="s4-g{i}" class="plk" style="top:{640 + i * 64}px;background:rgba(243,236,221,{0.04 + 0.12 * (1 - i / 5):.3f})">{g}</div>')
    sc.add('<div id="s4-mk" class="ab" style="left:72px;top:653px;width:0;height:0;border-top:14px solid transparent;border-bottom:14px solid transparent;border-left:22px solid #8FB8D8;opacity:0"></div>')
    BASE = 1180
    X = [470, 560, 650, 740, 830]
    sc.add(f'<div id="s4-ax" class="ab" style="left:420px;top:{BASE}px;width:580px;height:2px;background:rgba(243,236,221,.5);opacity:0"></div>')
    for i, x in enumerate(X):
        sc.add(f'<div id="s4-cb{i}" class="mcb" style="left:{x - 28}px;top:{BASE - 90}px"></div>')
    sc.add(f'<div id="s4-cbx" class="ab" style="left:{X[3] - 28}px;top:{BASE - 90}px;width:56px;height:90px;border:2.5px dashed {R};border-bottom:none;border-radius:5px 5px 0 0;opacity:0"></div>')
    sc.add(f'<div id="s4-x" class="ab" style="left:{X[3] - 26}px;top:{BASE - 160}px;opacity:0">{icon("cross", 52, R, 4)}</div>')
    sc.add(f'<div id="s4-fb0" class="ab" style="left:880px;top:{BASE - 216}px;width:100px;height:216px;background:linear-gradient(180deg,#F3ECDD,#D9CBAE);opacity:0"></div>')
    sc.add(f'<div id="s4-fb1" class="ab" style="left:880px;top:{BASE - 360}px;width:100px;height:150px;border-radius:8px 8px 0 0;background:linear-gradient(180deg,#FBF6EA,#EDE3CF);'
           f'clip-path:polygon(0 0,100% 0,100% 88%,78% 100%,60% 90%,40% 100%,18% 92%,0 100%);opacity:0"></div>')
    sc.add(f'<div id="s4-fbl" class="ab" style="left:860px;top:{BASE - 420}px;width:140px;text-align:center;font:700 26px/1 PH;color:#F3ECDD;opacity:0">面额</div>')
    sc.add(f'<div id="s4-loss" class="rp" style="left:700px;top:{BASE - 500}px"><span class="d"></span>本金损失</div>')
    sc.add(f'<div id="s4-dft" class="rp" style="left:430px;top:{BASE - 250}px;font-size:26px"><span class="d"></span>违约 · 利息付不出</div>')
    for i in range(6):
        sc.F(f"#s4-g{i}", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, L(t23) + 0.2 + i * 0.06, d=0.4)
    sc.F("#s4-mk", {"opacity": 0}, {"opacity": 1}, L(t23) + 0.6, d=0.3)
    sc.F("#s4-ax", {"opacity": 0}, {"opacity": 1}, L(t23) + 0.3, d=0.4)
    for i in range(5):
        sc.F(f"#s4-cb{i}", {"opacity": 0, "scaleY": 0, "transformOrigin": "50% 100%"}, {"opacity": 1, "scaleY": 1}, L(t23) + 0.35 + i * 0.07, d=0.4)
    sc.F("#s4-fb0", {"opacity": 0}, {"opacity": 1}, L(t23) + 0.75, d=0.4)
    sc.F("#s4-fb1", {"opacity": 0}, {"opacity": 1}, L(t23) + 0.75, d=0.4)
    sc.F("#s4-fbl", {"opacity": 0}, {"opacity": 1}, L(t23) + 0.85, d=0.4)
    twy = at("L23", "违约")
    sc.T("#s4-cb3", {"opacity": 0}, L(twy) - 0.1, d=0.3)
    sc.F("#s4-cbx", {"opacity": 0}, {"opacity": 1}, L(twy) - 0.1, d=0.3)
    sc.F("#s4-x", {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1}, L(twy), d=0.4, ease="back.out(2.5)")
    sc.F("#s4-dft", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(twy) + 0.2, d=0.4)
    sfx(twy, "sfx_thud", 0.5)
    tpd = at("L23", "评级越低")
    sc.T("#s4-mk", {"y": 5 * 64, "borderLeftColor": R}, L(tpd) - 0.1, d=1.2, ease="power2.inOut")
    for i in range(3, 6):
        sc.T(f"#s4-g{i}", {"borderColor": "rgba(229,72,63,.8)", "color": "#FF9C94"}, L(tpd) + 0.2 + (i - 3) * 0.25, d=0.3)
    sc.T("#s4-dft", {"opacity": 0}, L(tpd) - 0.1, d=0.3)
    tbj = at("L23", "损失本金")
    sc.T("#s4-fb1", {"y": 150, "x": 30, "rotation": 24, "opacity": 0}, L(tbj) - 0.1, d=0.9, ease="power2.in")
    sc.F("#s4-loss", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tbj) + 0.1, d=0.4)
    sfx(tbj, "sfx_paper_tear", 0.6)
    t24 = at("L24")
    header_out(sc, "s4b", L(t24) - 0.45)
    sc.out(["#s4-mk", "#s4-ax", "#s4-cbx", "#s4-x", "#s4-fb0", "#s4-fbl", "#s4-loss"] + [f"#s4-g{i}" for i in range(6)] + [f"#s4-cb{i}" for i in (0, 1, 2, 4)], L(t24) - 0.45, d=0.35)
    # —— 03 市场风险（行情数字墙）
    gv = t24 - 0.4
    sc.add(video("s4-tv", "br_ticker", L(gv), sc.d - L(gv), filt="saturate(.5) brightness(.27) blur(3px)", extra="opacity:0"))
    sc.add('<div id="s4-to" class="ab" style="inset:0;opacity:0;background:linear-gradient(180deg,rgba(7,13,24,.92),rgba(7,13,24,.35) 35%,rgba(7,13,24,.35) 70%,rgba(7,13,24,.92))"></div>')
    sc.F("#s4-tv", {"opacity": 0}, {"opacity": 1}, L(gv), d=0.8)
    sc.F("#s4-to", {"opacity": 0}, {"opacity": 1}, L(gv), d=0.8)
    header(sc, "s4c", "03", "市场风险", "MARKET RISK", L(t24) - 0.05, color=R)

    def wpath(w, h, wl, amp, ph=0.0):
        pts = []
        for i in range(0, int(w) + 1, 6):
            pts.append(f"{i},{h / 2 + amp * math.sin(2 * math.pi * i / wl + ph):.1f}")
        return " ".join(pts)
    waves = [("经济增长", "经济增长", 660, "#8FB8D8", 200, 26), ("货币政策", "货币政策", 790, "#F3ECDD", 150, 22), ("通胀预期", "通胀预期", 920, "#FF9A55", 240, 30)]
    for k, (lab, w_, y, col, wl, amp) in enumerate(waves):
        sc.add(f'<div id="s4-wl{k}" class="wl" style="left:90px;top:{y - 44}px"><i style="background:{col}"></i>{lab}</div>')
        sc.add(f'<div id="s4-ww{k}" class="wvw" style="top:{y}px;opacity:0"><svg id="s4-ws{k}" class="ab" style="left:0;top:0" width="{936 + wl * 3}" height="120">'
               f'<polyline points="{wpath(936 + wl * 3, 120, wl, amp)}" fill="none" stroke="{col}" stroke-width="3"/></svg></div>')
        tj = at("L24", w_)
        sc.F(f"#s4-wl{k}", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0}, L(tj) - 0.1, d=0.4)
        sc.F(f"#s4-ww{k}", {"opacity": 0}, {"opacity": 1}, L(tj) - 0.1, d=0.5)
        sc.raw(f'tl.fromTo("#s4-ws{k}",{{x:0}},{{x:{-wl * 2},duration:{sc.d - L(tj) + 0.1:.2f},ease:"none",immediateRender:false}},{L(tj) - 0.1:.3f});')
        sfx(tj - 0.08, "sfx_tick", 0.3)
    tjg2 = at("L24", "影响") - 0.25
    sc.add(f'<div id="s4-pl2" class="ab" style="left:90px;top:1040px;font:900 40px/1 NS;color:#FF7A2F;opacity:0">债券价格</div>')
    sc.add(f'<div id="s4-pw" class="wvw" style="top:1090px;height:160px;opacity:0"><svg id="s4-pws" class="ab" style="left:0;top:0" width="1700" height="160">'
           f'<polyline points="{" ".join(f"{i},{80 + 34 * math.sin(i / 70) + 22 * math.sin(i / 23 + 1) + 12 * math.sin(i / 9):.1f}" for i in range(0, 1701, 5))}" fill="none" stroke="#FF7A2F" stroke-width="5" stroke-linejoin="round"/></svg></div>')
    sc.F("#s4-pl2", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, L(tjg2) - 0.15, d=0.4)
    sc.F("#s4-pw", {"opacity": 0}, {"opacity": 1}, L(tjg2) - 0.15, d=0.4)
    sc.raw(f'tl.fromTo("#s4-pws",{{x:0}},{{x:-640,duration:{sc.d - L(tjg2) + 1.5:.2f},ease:"none",immediateRender:false}},{L(tjg2) - 1.5:.3f});')
    sfx(tjg2 - 0.1, "sfx_air", 0.35)
    sc.out(["#s4c-n", "#s4c-t", "#s4c-e", "#s4-pl2", "#s4-pw"] + [f"#s4-wl{k}" for k in range(3)] + [f"#s4-ww{k}" for k in range(3)], sc.d - 0.55, d=0.4)
    sc.T("#s4-tv", {"opacity": 0}, sc.d - 0.55, d=0.5)
    sc.T("#s4-to", {"opacity": 0}, sc.d - 0.55, d=0.5)
    sc.T("#s4-tint", {"opacity": 0}, sc.d - 0.8, d=0.8)
    return sc


# ======================================================================= S5 收尾＋落版
def s5():
    sc = Sc("s5", *S5)
    L = sc.l
    sc.css = MC_CSS + """
.sl{position:absolute;left:0;width:1080px;text-align:center;font:700 52px/1 NS;color:#F3ECDD;opacity:0}
.sl b{font-weight:900}
"""
    sc.add(cert_group("s5-cg", x=CG_X, y=330))
    sc.S("#s5-cg", {"scale": 0.62})
    sc.S("#s5-cg-c-seal", {"opacity": 1, "rotation": -12})
    sc.F("#s5-cg", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, 0.05, d=0.7)
    sfx(S5[0] + 0.05, "sfx_paper_flip", 0.4)
    sc.add('<div id="s5-l1" class="sl" style="top:740px">看懂 · <b style="color:#FF7A2F">票息</b>从哪里来</div>')
    sc.add('<div id="s5-l2" class="sl" style="top:826px">看清 · <b style="color:#E5483F">风险</b>在哪里</div>')
    t1 = at("L25", "看懂")
    t2 = at("L25", "看清")
    tp = at("L25", "票息")
    sc.F("#s5-l1", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, L(t1) - 0.1, d=0.5)
    for i in range(5):
        sc.raw(f'tl.fromTo("#s5-cg-cp-{i}",{{boxShadow:"0 14px 30px rgba(0,0,0,.35)"}},{{boxShadow:"0 0 0 5px rgba(255,122,47,.9),0 0 40px rgba(255,122,47,.6)",duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{L(tp) + i * 0.1:.3f});')
    sc.F("#s5-l2", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, L(t2) - 0.1, d=0.5)
    sc.raw(f'tl.fromTo("#s5-cg-c",{{boxShadow:"0 0 0 0 rgba(229,72,63,0)"}},{{boxShadow:"0 0 0 6px rgba(229,72,63,.85)",duration:0.4,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{L(at("L25", "风险")):.3f});')
    # 资产环
    r, sw = 142, 32
    circ = 2 * math.pi * r
    sc.add(f'<svg id="s5-dn" class="ab" style="left:360px;top:915px;opacity:0" width="360" height="360" viewBox="0 0 360 360">'
           f'<circle cx="180" cy="180" r="{r}" fill="none" stroke="rgba(243,236,221,.18)" stroke-width="{sw}"/>'
           f'<circle id="s5-sl" cx="180" cy="180" r="{r}" fill="none" stroke="#FF7A2F" stroke-width="{sw}" stroke-dasharray="0 {circ:.1f}" transform="rotate(-90 180 180)"/></svg>')
    sc.add('<div id="s5-dc" class="ab" style="left:360px;top:1056px;width:360px;text-align:center;opacity:0">'
           '<div style="font:700 28px/1 PH;color:#F3ECDD">你的资产</div><div style="margin-top:12px;font:700 30px/1 PH;color:#FF7A2F">美元债放多少？</div></div>')
    sc.add('<div class="ill" id="s5-ill" style="left:730px;top:1250px;opacity:0">示意</div>')
    tj = at("L25", "再决定")
    sc.F("#s5-dn", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, L(tj) - 0.2, d=0.5)
    sc.F("#s5-dc", {"opacity": 0}, {"opacity": 1}, L(tj) + 0.1, d=0.4)
    sc.F("#s5-ill", {"opacity": 0}, {"opacity": 1}, L(tj) + 0.1, d=0.4)
    tz = at("L25", "资产")
    sc.T("#s5-cg", {"y": 120, "scale": 0.2, "opacity": 0}, L(tz) - 0.3, d=0.6, ease="power2.in")
    sc.F("#s5-sl", {"attr": {"stroke-dasharray": f"0 {circ:.1f}"}}, {"attr": {"stroke-dasharray": f"{circ * 0.22:.1f} {circ:.1f}"}}, L(tz) + 0.4, d=0.9, ease="power2.out")
    sfx(tz + 0.4, "sfx_tick", 0.4)
    tend = at("L25", end=True)
    sc.out(["#s5-l1", "#s5-l2", "#s5-dn", "#s5-dc", "#s5-ill"], L(tend) + 0.15, d=0.5)
    # 落版
    te = L(tend) + 0.55
    sc.add(f'<div id="s5-ro" class="ab" style="left:200px;top:520px;width:680px;height:680px;opacity:0">{rosette_svg(680, "#F3ECDD", sw=0.6, n=22, k=10, depth=0.15, family=2, opacity=0.5)}</div>')
    sc.add('<div id="s5-sh" class="ab" style="left:140px;top:640px;width:800px;height:460px;opacity:0;background:radial-gradient(50% 50% at 50% 50%,rgba(8,15,28,.85),rgba(8,15,28,0))"></div>')
    sc.add(f'<img id="s5-logo" class="ab" src="{A["logo"]}" style="left:290px;top:778px;width:500px;height:122px;opacity:0">')
    sc.add('<div id="s5-hl" class="ab" style="left:420px;top:940px;width:240px;height:1.5px;background:rgba(243,236,221,.5)"></div>')
    sc.add('<div id="s5-sub" class="ab" style="left:0;width:1080px;top:968px;text-align:center;font:500 30px/1 PH;letter-spacing:8px;color:#F3ECDD;opacity:0">金融小课堂 · 债券投资入门</div>')
    sc.add('<div id="s5-dis" class="ab" style="left:120px;width:840px;top:1196px;text-align:center;font:500 22px/1.6 PH;color:rgba(243,236,221,.5);opacity:0">'
           '本视频仅作投资者教育之用，不构成任何投资建议。<br>投资涉及风险，请审慎决策。</div>')
    sc.F("#s5-ro", {"opacity": 0, "scale": 0.85}, {"opacity": 0.42, "scale": 1}, te, d=1.4, ease="power2.out")
    sc.F("#s5-sh", {"opacity": 0}, {"opacity": 1}, te + 0.1, d=0.8)
    sc.T("#s5-ro", {"rotation": 24}, te, d=sc.d - te, ease="none")
    sc.F("#s5-logo", {"opacity": 0, "y": 18, "filter": "blur(10px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)"}, te + 0.25, d=0.9)
    sc.F("#s5-hl", {"scaleX": 0}, {"scaleX": 1}, te + 0.7, d=0.6, ease="power2.out")
    sc.F("#s5-sub", {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, te + 0.85, d=0.6)
    sc.F("#s5-dis", {"opacity": 0}, {"opacity": 1}, te + 0.6, d=0.6)
    sfx(S5[0] + te, "sfx_air", 0.45)
    return sc


# ======================================================================= 写出
if __name__ == "__main__":
    for fn in (s0, s1, s1b, s2, s3, s4, s5):
        fn()
    write_all(
        title="示例财富科普｜债券投资入门",
        chapters=[("01", "什么是债券", S1[0]), ("02", "债券分类", S2[0]), ("03", "为何选美元债", S3[0]), ("04", "投资风险", S4[0])],
        tracker=(S1[0] + 0.2, S5[0] - 0.3),
        keywords=["票息", "面额", "起步价", "无风险收益率", "主权债券", "金融类债券", "企业债券", "可转债", "可赎回债",
                  "稳定收益", "分散风险", "全球流动性", "评级透明", "利率风险", "信用风险", "市场风险", "跷跷板"],
        no_cap={"看懂票息从哪里来", "也看清风险在哪里"},  # 画面大字已经写着，字幕不重复
    )
