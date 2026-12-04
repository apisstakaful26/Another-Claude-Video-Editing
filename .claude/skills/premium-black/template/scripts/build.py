#!/usr/bin/env python3
"""Berapa Boleh Buat — 16:9 build in the UwMS0J2eTXE editing DNA (speaker / black-stage alternation,
giant words behind the head, caret captions, serif-italic key words). Writes hf/index.html.
Usage: python3 scripts/build.py   (run from Berapa_Boleh_Buat/)"""
import json, os

DUR = 72.8
ACC = "#E5271D"
PIV = (1070, 340)                    # face pivot for camera pushes (1920x1080 source)
HT = None
if os.path.exists("build/headtrack.json"):
    HT = json.load(open("build/headtrack.json"))

# ---- stages (absolute seconds) -------------------------------------------------------------
STAGES = [("st1", 9.0, 14.5), ("st2", 23.2, 27.4), ("st3", 30.5, 36.4), ("st4", 38.9, 43.5),
          ("st5", 46.7, 50.4), ("st6", 50.4, 53.8), ("st7", 62.95, 67.0)]

# ---- hero words behind the head: (id, lines, t0, t1, colour, size) ---------------------------
HEROES = [("h2", ["USAGE"], 21.64, 23.2, "#fff", 360),
          ("h4", ["KOSONG"], 45.6, 46.7, "#fff", 300),
          ("h5", ["TAK ADA", "MASALAH"], 55.45, 57.3, "#fff", 250),
          ("h6", ["USAGE?"], 61.4, 62.95, "#fff", 360)]

# ---- captions ------------------------------------------------------------------------------
# kind: small (Poppins word by word), chest (Poppins with caret), chin (League Gothic, under chin),
#       serif (Playfair italic key word), above (serif italic above head), stack (League Gothic stack, left)
# words = [(text, t)] ; t0/t1 = group window ; y = top px of the line
CAPS = [
 dict(id="c3", kind="small", y=640, size=56, words=[("ini", 4.35), ("antara", 4.93)], t1=5.3),
 dict(id="c4", kind="serif", y=560, size=190, cx=640, words=[("salah faham", 5.34)], t1=6.05),
 dict(id="c5", kind="chest", y=660, size=58, cx=1230, words=[("Claude", 6.14), ("AI", 6.41), ("bukan", 6.59), ("macam", 7.16), ("generate", 7.57), ("content", 8.28)], t1=8.95),
 dict(id="c6a", kind="chin", y=770, size=104, cx=500, words=[("EDIT VIDEO", 16.94)], t1=17.9),
 dict(id="c6b", kind="chin", y=770, size=104, cx=500, words=[("BUAT WEBSITE", 17.88)], t1=19.02),
 dict(id="c6c", kind="chin", y=770, size=104, cx=500, words=[("BUAT APPS", 19.01)], t1=21.1),
 dict(id="c7", kind="small", y=640, size=50, cx=1350, words=[("kita", 19.77), ("panggil", 19.93), ("konsep", 20.61), ("dia", 21.03)], t1=21.6),
 dict(id="c8", kind="small", y=640, size=56, cx=760, words=[("usage", 27.89), ("ni", 27.91), ("konsep", 28.17), ("dia", 28.47), ("macam", 28.47)], t1=28.6),
 dict(id="c9", kind="serif", y=775, size=120, cx=1440, words=[("bateri", 28.83)], t1=29.6),
 dict(id="c10", kind="serif", y=470, size=140, words=[("heavy-heavy", 37.57)], t1=38.5),
 dict(id="c11", kind="chest", y=740, size=58, words=[("terlalu", 38.29), ("banyak", 38.68)], t1=38.85),
 dict(id="c12", kind="chest", y=660, size=58, words=[("bila", 44.44), ("dah", 44.55), ("habis,", 44.69), ("bila", 45.11), ("tinggal", 45.37)], t1=45.6),
 dict(id="c13", kind="chest", y=660, size=58, words=[("berapa", 54.19), ("panjang", 54.44), ("video", 54.66), ("boleh", 54.86), ("buat?", 55.19)], t1=55.45),
 dict(id="c14", kind="serif", y=660, size=150, cx=1400, words=[("1 jam", 58.46), ("2 jam", 59.28)], t1=60.6, stagger=True),
 dict(id="c15", kind="serif", y=560, size=110, words=[("ada ke tak ada?", 61.73)], t1=62.9),
 dict(id="c16", kind="chest", y=660, size=58, words=[("korang", 67.16), ("dah", 67.61), ("try", 67.61), ("edit", 68.36), ("video", 68.36), ("guna", 68.8), ("Claude?", 69.17)], t1=69.6),
 dict(id="c17", kind="chest", y=660, size=58, words=[("komen", 70.11), ("dekat", 70.4), ("bawah", 70.5)], t1=70.78),
 dict(id="c18", kind="serif", y=470, size=130, cx=1400, words=[("Puas hati ke?", 70.82)], t1=DUR),
 dict(id="c19", kind="serif", y=610, size=130, cx=1400, words=[("Biasa-biasa je", 71.35)], t1=DUR),
]

# ---- hook: chat bubble that pops out of the phone and types the question as it is said ----------
BUB = [("Berapa", .22), ("panjang", .45), ("video", .86), ("boleh", 1.95), ("generate", 2.2), ("dengan", 2.56), ("@claude", 2.94), ("AI?", 3.71)]
BUB_T1 = 4.3
PHONE = (940, 890)   # phone position on screen (measured on the render, 0-4 s)

def bubble_html():
    chip = '<span id="chip"><img src="assets/img/brand_mark_white.svg" style="position:static;height:1.05em;width:1.05em"/>Claude</span>'
    ws = "".join(f'<span class="w" id="bw{i}">' + (chip if w == "@claude" else w) + f'</span><span class="caret" id="bk{i}"></span>' for i, (w, t) in enumerate(BUB))
    ticks = '<svg viewBox="0 0 18 11"><path class="tk" d="M1.5 6 L5 9.5 L12 1.5 M7 9.5 L8 10.5 L16.5 1.5"/></svg>'
    return f'<div id="bub"><div id="bubb">{ws}<div id="bts"><span>12:41</span>{ticks}</div></div></div>'

# ---- camera keys: (t, scale, head x on screen). Slow pushes/pull-outs follow the emotion; the head steps to a
# third (X=1230 right, X=700 left, clamped so the 1080p footage always covers) only where an open side is needed.
# Glides between keys are smoothstep; changes inside black stages are invisible. Never above 1.25x (1080p source).
CAMK = [(0, 1.15, 960), (3.0, 1.22, 960), (4.4, 1.22, 960), (6.0, 1.21, 1230), (9.0, 1.24, 1230),
        (14.5, 1.23, 1230), (16.8, 1.17, 1230), (20.0, 1.22, 1230), (21.6, 1.20, 960), (23.2, 1.24, 960),
        (27.4, 1.25, 700), (30.5, 1.25, 700),
        (36.4, 1.17, 960), (38.9, 1.25, 960), (43.5, 1.20, 960), (45.6, 1.25, 960), (46.7, 1.25, 960),
        (53.8, 1.17, 960), (57.0, 1.20, 960), (58.6, 1.25, 700), (60.0, 1.25, 700), (61.35, 1.22, 960), (62.95, 1.25, 960),
        (67.0, 1.22, 960), (69.2, 1.16, 960), (70.8, 1.25, 700), (72.8, 1.25, 700)]

MOT = 0.7   # user: motion/reframe 30% less (dizzy)

def cam_nodes():
    """(t, scale, tx) every 0.25 s: head held at the keyed screen x, tx clamped so the footage covers the frame."""
    def key(t):
        for (a, sa, xa), (b, sb, xb) in zip(CAMK, CAMK[1:]):
            if a <= t <= b:
                u = (t - a) / (b - a) if b > a else 1
                w = u * u * (3 - 2 * u)
                return sa + (sb - sa) * w, xa + (xb - xa) * w
        return CAMK[-1][1], CAMK[-1][2]
    def hx(t):
        if not HT:
            return 1080
        v = sorted(c for tt, _, c in HT if abs(tt - t) <= 1.2)
        return v[len(v) // 2] if v else 1080
    ts = [round(i * .25, 2) for i in range(int(DUR / .25) + 1)] + [DUR]
    out = []
    for t in ts:
        s_, X = key(t)
        s_ = 1.15 + (s_ - 1.15) * MOT          # motion reduced 30%: smaller zoom range
        X = 960 + (X - 960) * MOT              # and smaller left/right third offsets
        tx = X - PIV[0] - s_ * (hx(t) - PIV[0])
        lo = 1920 - (PIV[0] + s_ * (1920 - PIV[0]))
        hi = -(PIV[0] - s_ * PIV[0])
        out.append([t, round(s_, 4), round(max(lo, min(hi, tx)), 1)])
    return out

def css():
    return f"""
:root{{--acc:{ACC};}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#000}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;background:#000}}
#foot,#heads,#pmatw,#oline,#stages,#caps{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
#foot{{z-index:1}} #heads{{z-index:10}} #pmatw{{z-index:20;opacity:0}} #oline{{z-index:30}} #stages{{z-index:40}} #caps{{z-index:50}}
#cam,#camP{{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:{PIV[0]}px {PIV[1]}px}}
#base,#pmat{{position:absolute;left:0;top:0;width:1920px;height:1080px}}
.hero{{position:absolute;left:0;width:1920px;text-align:center;font-family:'Archivo Black',sans-serif;line-height:.9;white-space:nowrap;opacity:0;letter-spacing:-.01em}}
.hero.ol{{color:transparent!important;-webkit-text-stroke:3px #fff;opacity:0}}
.cap{{position:absolute;left:0;width:1920px;text-align:center;white-space:nowrap}}
.cap .w{{display:inline-block;opacity:0;margin:0 .14em}}
.cap.small .w,.cap.chest .w{{font-family:'Poppins',sans-serif;font-weight:600;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.65),0 1px 3px rgba(0,0,0,.6)}}
.cap.chin .w{{font-family:'League Gothic',sans-serif;color:#fff;letter-spacing:.01em;text-shadow:0 4px 18px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.55)}}
.cap.serif .w,.cap.above .w{{font-family:'Playfair Display',serif;font-style:italic;font-weight:400;color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.5)}}
.cap.stack{{text-align:left}}
.cap.stack .w{{font-family:'League Gothic',sans-serif;color:#fff;display:block;margin:0;text-shadow:0 4px 18px rgba(0,0,0,.7),0 2px 4px rgba(0,0,0,.6)}}
#bub{{position:absolute;left:70px;top:96px;width:700px;opacity:0;transform-origin:100% 100%}}
#bubb{{position:relative;background:#D9FDD3;border-radius:34px 0 34px 34px;padding:30px 42px 66px 46px;font-family:'Poppins',sans-serif;font-weight:500;font-size:54px;line-height:1.24;color:#111B21;box-shadow:0 22px 60px rgba(0,0,0,.4),0 1px 1px rgba(11,20,26,.2)}}
#bubb::after{{content:'';position:absolute;right:-18px;top:0;width:20px;height:30px;background:#D9FDD3;clip-path:polygon(0 0,100% 0,0 100%)}}
#bubb .w{{display:inline-block;opacity:0;margin:0 .22em 0 0}}
#bubb .caret{{margin-left:-.18em;margin-right:.1em;border-right:.06em solid #111B21}}
#chip{{display:inline-flex;align-items:center;gap:.22em;margin:0 .1em;background:#D97757;color:#fff;font-weight:700;border-radius:.42em;padding:.02em .36em .06em .26em;box-shadow:0 6px 18px rgba(217,119,87,.55);transform-origin:50% 60%}}
#chip img{{display:block}}
#bts{{position:absolute;right:30px;bottom:14px;display:flex;align-items:center;gap:8px;font-size:30px;font-weight:500;color:#667781;opacity:0}}
#bts svg{{width:40px;height:26px;overflow:visible}} #bts .tk{{stroke:#8696A0;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}}
.caret{{display:inline-block;width:0;height:.95em;border-right:.07em solid #fff;vertical-align:-.12em;margin-left:.06em;opacity:0}}
.stage{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse 85% 75% at 50% 30%,#17181c 0%,#09090b 58%,#020203 100%);overflow:hidden}}
.stage *{{position:absolute}}
.stage .bgl,.stage .bgg{{left:-960px;top:-540px;width:3840px;height:2160px;transform-origin:50% 50%}}
.stage .dim{{left:0;top:0;width:1920px;height:1080px;background:rgba(0,0,0,.3)}}
.stage .grp{{left:0;top:0;width:1920px;height:1080px;transform-origin:50% 50%}}
.stage .ln{{left:0;width:1920px;text-align:center;white-space:nowrap;line-height:1;opacity:0}}
.stage .ln span{{position:static;display:inline-block;opacity:0;margin:0 .13em;line-height:1}}
.stage .ln .ms{{font-family:'Playfair Display',serif;font-style:italic;font-weight:400;color:#fff}}
.stage .ln .mh{{font-family:'Archivo Black',sans-serif;color:#fff;font-size:.82em;letter-spacing:-.01em}}
.stage .ln .mr{{color:var(--acc)}}
.tool{{font-family:'Archivo Black',sans-serif;font-size:128px;color:#fff;white-space:nowrap;opacity:0;line-height:1}}
.ser{{font-family:'Playfair Display',serif;font-style:italic;font-weight:400;color:#fff;white-space:nowrap;opacity:0;line-height:1}}
.hv{{font-family:'Archivo Black',sans-serif;color:#fff;white-space:nowrap;opacity:0;line-height:1}}
.lg{{font-family:'League Gothic',sans-serif;color:#fff;white-space:nowrap;opacity:0;line-height:1}}
svg{{overflow:visible}}
#holo{{position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:35}}
.hw{{position:absolute;opacity:0}} .hin{{position:relative}} .hin img{{display:block;width:100%}} .hin img.ov{{position:absolute;left:0;top:0}}
.hn{{font-family:'Archivo Black',sans-serif;font-size:150px;line-height:1;color:#fff;text-align:center;text-shadow:0 0 34px rgba(150,210,255,.95),0 0 8px #fff}}
"""

def hero_html():
    h, o = [], []
    for hid, lines, t0, t1, col, size in HEROES:
        n = len(lines)
        top = 330 - (n * size * .9) / 2 + (size * .02)
        txt = "<br>".join(lines)
        h.append(f'<div class="hero" id="{hid}" style="top:{top:.0f}px;font-size:{size}px;color:{col}">{txt}</div>')
        o.append(f'<div class="hero ol" id="{hid}o" style="top:{top:.0f}px;font-size:{size}px">{txt}</div>')
    return "\n".join(h), "\n".join(o)

def caps_html():
    out = []
    for c in CAPS:
        k = c["kind"]
        words = c["words"]
        if k == "chest":
            ws = "".join(f'<span class="w" id="{c["id"]}w{i}">{w}</span><span class="caret" id="{c["id"]}k{i}"></span>' for i, (w, t) in enumerate(words))
            out.append(f'<div class="cap {k}" id="{c["id"]}" style="top:{c["y"]}px;font-size:{c["size"]}px;left:{c.get("cx", 960) - 960}px">{ws}</div>')
            continue
        ws = "".join(f'<span class="w" id="{c["id"]}w{i}">' + ('<img src="assets/img/brand_mark.svg" style="position:static;height:1.3em;width:1.3em;vertical-align:-.28em;margin:0 .04em"/>' if w == "@logo" else w) + '</span>' for i, (w, t) in enumerate(words))
        style = f'top:{c["y"]}px;font-size:{c["size"]}px;left:{c.get("cx", 960) - 960}px'
        if k == "stack":
            style += f';left:{c.get("x", 150)}px;width:900px;line-height:1.02'
        if k == "chin":
            style += ';line-height:1'
        out.append(f'<div class="cap {k}" id="{c["id"]}" style="{style}">{ws}</div>')
    return "\n".join(out)

def battery_svg(idp, x, y, w, h, fill=1.0, sw=7):
    """battery outline + clipped fill bar. returns html"""
    nub = h * .28
    return f'''<svg id="{idp}" style="left:{x}px;top:{y}px;width:{w + 40}px;height:{h}px" viewBox="0 0 {w + 40} {h}">
<rect id="{idp}o" x="{sw/2}" y="{sw/2}" width="{w}" height="{h - sw}" rx="38" fill="none" stroke="#fff" stroke-width="{sw}" stroke-linecap="round"/>
<rect id="{idp}n" x="{w + 12}" y="{h/2 - nub/2}" width="22" height="{nub}" rx="8" fill="#fff"/>
<rect id="{idp}f" x="{sw*2.2}" y="{sw*2.2}" width="{w - sw*4.4}" height="{h - sw*4.4 }" rx="26" fill="#fff"/>
</svg>'''

def ln(i, top, size, parts, extra=""):
    sp = "".join(f'<span id="{i}_{k}" class="{c}">{t}</span>' for k, (t, c) in enumerate(parts))
    return f'<div class="ln" id="{i}" style="top:{top}px;font-size:{size}px;{extra}">{sp}</div>'

def wrap_stage(h):
    import re as _re
    m = _re.match(r'(<div id="(st\d)"[^>]*>)(.*)</div>$', h, _re.S)
    o, sid, inner = m.groups()
    return (o + f'<img class="bgg" id="{sid}g" src="assets/img/contour_glow.png"/><img class="bgl" id="{sid}l" src="assets/img/contour_lines.png"/><div class="dim"></div>'
            + f'<div class="grp" id="{sid}x">{inner}</div></div>')

def holo_html():
    def wrap(i, x, y, w, inner): return f'<div class="hw" id="{i}" style="left:{x}px;top:{y}px;width:{w}px"><div class="hin" id="{i}i">{inner}</div></div>'
    h = wrap("hc", 170, 150, 640, '<img src="assets/holo/coin0.png"/>')
    h += wrap("hp1", 60, 100, 880, '<img src="assets/holo/panel_video.png"/>')
    h += wrap("hp2", 60, 100, 880, '<img src="assets/holo/panel_web.png"/>')
    h += wrap("hp3", 60, 100, 880, '<img src="assets/holo/panel_app.png"/>')
    h += wrap("hb", 1060, 170, 760, '<img src="assets/holo/battery_frame.png"/><img class="ov" id="hbc" src="assets/holo/battery_cells.png"/>')
    h += '<div class="hw hn" id="hn" style="left:1060px;top:62px;width:760px">100%</div>'
    h += wrap("hk", 1340, 40, 500, '<img src="assets/holo/clock.png"/>')
    return h

def stages_html():
    s = []
    # ---- st1: other tools have tokens/credits, Claude has none
    s.append('''<div id="st1" class="stage clip" data-start="9.0" data-duration="5.5" data-track-index="5">
<div id="g1l" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 50%"><img id="lg1" src="assets/img/logo_tool1.png" style="left:160px;top:244px;width:120px;height:120px;border-radius:26px;opacity:0"/><div class="tool" id="t1" style="left:320px;top:250px">Tool A</div>
<img id="lg2" src="assets/img/logo_tool2.png" style="left:160px;top:424px;width:120px;height:120px;opacity:0"/><div class="tool" id="t2" style="left:320px;top:430px">Tool B</div>
<img id="lg3" src="assets/img/logo_tool3.png" style="left:160px;top:604px;width:120px;height:120px;border-radius:26px;opacity:0"/><div class="tool" id="t3" style="left:320px;top:610px">Tool C</div>
<div class="ser" id="s1a" style="left:1240px;top:170px;font-size:74px">token</div>
<div class="ser" id="s1b" style="left:1540px;top:170px;font-size:74px">kredit</div>
<div id="b1" style="left:1240px;top:290px;width:520px;height:10px;background:rgba(255,255,255,.25);border-radius:6px;opacity:0"><div id="b1f" style="left:0;top:0;width:520px;height:10px;background:#fff;border-radius:6px;transform-origin:0 0"></div></div>
<div id="b2" style="left:1240px;top:470px;width:520px;height:10px;background:rgba(255,255,255,.25);border-radius:6px;opacity:0"><div id="b2f" style="left:0;top:0;width:520px;height:10px;background:#fff;border-radius:6px;transform-origin:0 0"></div></div>
<div id="b3" style="left:1240px;top:650px;width:520px;height:10px;background:rgba(255,255,255,.25);border-radius:6px;opacity:0"><div id="b3f" style="left:0;top:0;width:520px;height:10px;background:#fff;border-radius:6px;transform-origin:0 0"></div></div>
</div>
<div class="ser" id="s1n" style="left:0;width:1920px;text-align:center;top:350px;font-size:250px">tak ada</div>
<div id="s1u" style="left:690px;top:640px;width:540px;height:7px;background:var(--acc);border-radius:4px"></div>
</div>''')
    # ---- st2: two modes
    s.append('''<div id="st2" class="stage clip" data-start="23.2" data-duration="4.2" data-track-index="5">
''' + ln("s2t",150,104,[("dua","ms"),("MODE","mh")]) + '''
<svg id="s2c1" style="left:220px;top:320px;width:680px;height:380px" viewBox="0 0 680 380"><rect id="s2r1" x="3" y="3" width="674" height="374" rx="36" fill="none" stroke="#fff" stroke-width="5"/></svg>
<svg id="s2c2" style="left:1020px;top:320px;width:680px;height:380px" viewBox="0 0 680 380"><rect id="s2r2" x="3" y="3" width="674" height="374" rx="36" fill="none" stroke="#fff" stroke-width="5"/></svg>
<div class="hv" id="s2a" style="left:220px;width:680px;text-align:center;top:420px;font-size:128px">DAILY</div>
<div class="hv" id="s2b" style="left:1020px;width:680px;text-align:center;top:420px;font-size:128px">WEEKLY</div>
<div class="ser" id="s2a2" style="left:220px;width:680px;text-align:center;top:580px;font-size:64px">usage</div>
<div class="ser" id="s2b2" style="left:1020px;width:680px;text-align:center;top:580px;font-size:64px">usage</div>
</div>''')
    # ---- st3: battery 100% then simple video costs 3-5%
    s.append('<div id="st3" class="stage clip" data-start="30.5" data-duration="5.9" data-track-index="5">'
             + battery_svg("bt3", 460, 360, 960, 360)
             + '''<div class="ser" id="s3p" style="left:0;width:1920px;text-align:center;top:190px;font-size:150px">100%</div>
''' + ln("s3v",780,96,[("video","ms"),("SIMPLE","mh")]) + '''
<div class="hv" id="s3d1" style="left:0;width:1920px;text-align:center;top:205px;font-size:110px;color:var(--acc)">-3%</div>
<div class="hv" id="s3d2" style="left:0;width:1920px;text-align:center;top:205px;font-size:110px;color:var(--acc)">-5%</div>
</div>''')
    # ---- st4: heavy video drains it
    s.append('<div id="st4" class="stage clip" data-start="38.9" data-duration="4.6" data-track-index="5">'
             + battery_svg("bt4", 460, 420, 960, 360, fill=.95)
             + '''<div class="hv" id="s4a" style="left:60px;width:840px;text-align:center;top:190px;font-size:104px">ANIMATION</div>
<div class="hv" id="s4b" style="left:1020px;width:840px;text-align:center;top:190px;font-size:104px">B-ROLL</div>
''' + ln("s4m",840,92,[("makan","ms"),("BANYAK","mh"),("usage","ms")]) + '''
</div>''')
    # ---- st5: 5 hours resets
    s.append('<div id="st5" class="stage clip" data-start="46.7" data-duration="3.7" data-track-index="5">'
             + '''<svg id="s5c" style="left:210px;top:330px;width:420px;height:420px" viewBox="0 0 420 420"><circle id="s5r" cx="210" cy="210" r="196" fill="none" stroke="#fff" stroke-width="7" transform="rotate(-90 210 210)"/></svg>
<div class="hv" id="s5n" style="left:210px;width:420px;text-align:center;top:392px;font-size:190px">5</div>
<div class="ser" id="s5j" style="left:210px;width:420px;text-align:center;top:610px;font-size:70px">jam</div>
<div id="s5l" style="left:670px;top:538px;width:260px;height:6px;background:#fff;border-radius:3px"></div>'''
             + battery_svg("bt5", 950, 390, 720, 300, fill=0.04)
             + '''<div class="ser" id="s5d" style="left:950px;width:760px;text-align:center;top:760px;font-size:72px">daily usage</div>
</div>''')
    # ---- st6: weekly reset on Monday
    days = ["ISNIN", "SELASA", "RABU", "KHAMIS", "JUMAAT", "SABTU", "AHAD"]
    cells = ""
    for i, d in enumerate(days):
        x = 160 + i * 232
        cells += (f'<div id="d{i}" style="left:{x}px;top:430px;width:212px;height:220px;border:5px solid #fff;border-radius:28px;opacity:0"></div>'
                  f'<div class="lg" id="d{i}t" style="left:{x}px;width:212px;text-align:center;top:500px;font-size:78px">{d}</div>')
    s.append('<div id="st6" class="stage clip" data-start="50.4" data-duration="3.4" data-track-index="5">'
             + '' + ln("s6t",190,118,[("weekly","ms"),("USAGE","mh")]) + '' + cells
             + '' + ln("s6r",730,92,[("reset setiap","ms"),("ISNIN","mh mr")]) + '</div>')
    # ---- st7: video timeline stalls at an empty battery, resumes when usage returns
    blocks = ""
    for i in range(8):
        x = 297 + i * 168
        blocks += (f'<div id="s7k{i}" style="left:{x}px;top:660px;width:150px;height:110px;border:4px solid rgba(255,255,255,.55);border-radius:18px;opacity:0">'
                   f'<div id="s7f{i}" style="left:0;top:0;width:142px;height:102px;background:#fff;border-radius:12px;transform-origin:0 50%"></div></div>')
    s.append('<div id="st7" class="stage clip" data-start="62.95" data-duration="4.05" data-track-index="5">'
             + ln("s7a", 120, 100, [("tersangkut", "ms"), ("USAGE 0%", "mh mr")])
             + ln("s7b", 120, 100, [("sambung", "ms"), ("USAGE ADA", "mh")])
             + battery_svg("bt7", 770, 290, 340, 150, sw=6)
             + blocks
             + '<div id="s7p" style="left:297px;top:610px;width:6px;height:210px;background:var(--acc);border-radius:3px;opacity:0"><div style="left:-9px;top:-14px;width:24px;height:24px;border-radius:12px;background:var(--acc)"></div></div>'
             + '<div class="ser" id="s7c" style="left:0;width:1920px;text-align:center;top:850px;font-size:64px">render video</div>'
             + '</div>')
    return "\n".join(wrap_stage(x) for x in s)

JS = r"""
const D = __DATA__;
const MOT = D.mot;
gsap.set(['#s1u', '#s5l', '#s7f', '#b1f', '#b2f', '#b3f'], { scaleX: 0, transformOrigin: '0 0' });
gsap.set(['#b1f', '#b2f', '#b3f'], { scaleX: 1 });
D.bat.forEach(b => gsap.set('#' + b[0] + 'f', { scaleX: b[1], svgOrigin: b[2] + ' ' + b[3] }));
const tl = gsap.timeline({ paused: true });
const S = (sel, t, to) => tl.to(sel, Object.assign({ duration: .35, ease: 'power2.out' }, to), t);
const IN = (sel, t, d = .32, dy = 18, blur = 10) => tl.fromTo(sel, { opacity: 0, y: dy, filter: `blur(${blur}px)` }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: d, ease: 'power3.out' }, t);
const OUT = (sel, t, d = .25) => tl.to(sel, { opacity: 0, filter: 'blur(8px)', duration: d, ease: 'power2.in' }, t);

// ---- camera (both layers) -------------------------------------------------------------
D.cam.forEach((k, i) => {
  if (i === 0) { gsap.set(['#cam', '#camP'], { scale: k[1], x: k[2] }); return; }
  const p = D.cam[i - 1];
  tl.to(['#cam', '#camP'], { scale: k[1], x: k[2], duration: k[0] - p[0], ease: 'none' }, p[0]);
});

// ---- hero words behind the head ---------------------------------------------------------
D.heroes.forEach(h => {
  const [id, , t0, t1] = h;
  const sel = [`#${id}`, `#${id}o`];
  tl.fromTo(sel, { opacity: 0, scale: 1.07, filter: 'blur(14px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: .45, ease: 'power3.out' }, t0);
  tl.to(sel, { opacity: 0, scale: .98, filter: 'blur(10px)', duration: .3, ease: 'power2.in' }, t1 - .3);
  tl.set('#pmatw', { opacity: 1 }, t0 - .1);
  tl.set('#pmatw', { opacity: 0 }, t1 + .05);
});

// ---- hook: WhatsApp-style chat bubble pops out of the phone, the question types in word by word ----
(() => { const el = document.querySelector('#bub'); const w = el.offsetWidth;
  const lh = 54 * 1.24, h1 = 96 + lh;                       // box grows one line at a time as the words arrive
  const ws = D.bub.map((b, i) => document.querySelector('#bw' + i));
  const line = ws.map(x => Math.round((x.offsetTop - ws[0].offsetTop) / lh));
  gsap.set('#bubb', { height: h1 });
  D.bub.forEach(([wd, t], i) => { if (i && line[i] > line[i - 1]) tl.to('#bubb', { height: h1 + lh * line[i], duration: .32, ease: 'power3.out' }, t - .12); });
  const dx = D.phone[0] - (70 + w), dy = D.phone[1] - (96 + h1);
  tl.fromTo(el, { opacity: 0, x: dx, y: dy, scale: .12 }, { opacity: 1, x: 0, y: 0, scale: 1, duration: .62, ease: 'back.out(1.35)' }, .02);
  D.bub.forEach(([wd, t], i) => {
    IN('#bw' + i, t, .16, 10, 6);
    const k = '#bk' + i, end = i < D.bub.length - 1 ? D.bub[i + 1][1] : D.bub1 - .05;
    tl.set(k, { opacity: 1 }, t);
    const reps = Math.max(0, Math.floor((end - t - .1) / .25) - 1);
    if (reps > 0) tl.to(k, { opacity: .1, duration: .25, repeat: reps, yoyo: true, ease: 'none' }, t + .1);
    tl.set(k, { opacity: 0 }, end);
  });
  tl.fromTo('#chip', { scale: .55 }, { scale: 1, duration: .55, ease: 'back.out(2.4)' }, 2.94);
  tl.to('#bts', { opacity: 1, duration: .25 }, 3.86); tl.to('#bubb .tk', { stroke: '#53BDEB', duration: .25 }, 4.02);
  const sp = document.querySelector('#bw6 img');
  tl.fromTo(sp, { rotation: -200, scale: .4 }, { rotation: 0, scale: 1, duration: .7, ease: 'power4.out' }, 2.94);
  tl.to(el, { opacity: 0, y: -26, scale: .96, filter: 'blur(10px)', duration: .32, ease: 'power2.in' }, D.bub1);
})();

// ---- captions ---------------------------------------------------------------------------
D.caps.forEach(c => {
  const n = c.words.length;
  c.words.forEach(([w, t], i) => {
    const sel = `#${c.id}w${i}`;
    if (c.kind === 'stack') IN(sel, t, .3, 22, 8);
    else if (c.kind === 'serif' || c.kind === 'above') IN(sel, t, .5, 14, 14);
    else IN(sel, t, .16, 12, 6);
    if (c.stagger && i < n - 1) OUT(sel, c.words[i + 1][1] - .05, .2);
  });
  const last = c.stagger ? [`#${c.id}w${n - 1}`] : c.words.map((_, i) => `#${c.id}w${i}`);
  OUT(last, Math.min(c.t1, D.dur - .05), c.t1 >= D.dur ? .01 : .22);
  if (c.kind === 'chest') {
    c.words.forEach(([w, t], i) => {
      const k = `#${c.id}k${i}`;
      const end = Math.max(t + .2, i < n - 1 ? c.words[i + 1][1] : c.t1);
      tl.set(k, { opacity: 1 }, t);
      const reps = Math.max(0, Math.floor((end - t - .1) / .25) - 1);
      if (reps > 0) tl.to(k, { opacity: .1, duration: .25, repeat: reps, yoyo: true, ease: 'none' }, t + .1);
      tl.set(k, { opacity: 0 }, end);
    });
  }
});

// ---- helpers for strokes ---------------------------------------------------------------------
const draw = (sel, t, d = .7) => {
  const el = document.querySelector(sel); const L = el.getTotalLength ? el.getTotalLength() : 1000;
  gsap.set(sel, { strokeDasharray: L, strokeDashoffset: L });
  tl.to(sel, { strokeDashoffset: 0, duration: d, ease: 'power2.inOut' }, t);
};

// ---- hologram graphics in the open side (PNG, transparent) ---------------------------------------
const HIN = (sel, t, d = .8, dx = 0) => { tl.fromTo(sel, { opacity: 0, x: dx, scale: .9, filter: 'blur(14px)' }, { opacity: 1, x: 0, scale: 1, filter: 'blur(0px)', duration: d, ease: 'power3.out' }, t); tl.to(sel, { opacity: .45, duration: .05, repeat: 3, yoyo: true, ease: 'none' }, t + d); };
const HOUT = (sel, t, d = .35) => { tl.to(sel, { opacity: .5, duration: .05, repeat: 3, yoyo: true, ease: 'none' }, t); tl.to(sel, { opacity: 0, scale: 1.06, filter: 'blur(12px)', duration: d, ease: 'power2.in' }, t + .2); };
const FLOAT = (sel, t0, t1, amp = 9, per = 1.7) => tl.fromTo(sel, { y: -amp * MOT }, { y: amp * MOT, duration: per, repeat: Math.max(1, Math.ceil((t1 - t0) / per) - 1), yoyo: true, ease: 'sine.inOut' }, t0);
gsap.set('#hbc', { clipPath: 'inset(0 100% 0 0)' });
// zero-token coin on "tak ada"
HIN('#hc', 14.6, .8, -90); FLOAT('#hci', 14.6, 16.8, 8, 1.6); HOUT('#hc', 16.4);
// video -> website -> app, stacked as the three words are said
HIN('#hp1', 16.94, .7, -110); FLOAT('#hp1i', 16.94, 17.9, 6, 1.7); HOUT('#hp1', 17.7);
HIN('#hp2', 17.88, .7, 110); FLOAT('#hp2i', 17.88, 19.1, 6, 1.8); HOUT('#hp2', 18.82);
HIN('#hp3', 19.01, .7, 110); FLOAT('#hp3i', 19.01, 21.2, 6, 2.0); HOUT('#hp3', 20.95);
// battery fills cell by cell on "bateri" / "100%"
HIN('#hb', 28.4, .8, 130); FLOAT('#hbi', 28.4, 30.5, 8, 1.7);
tl.to('#hbc', { clipPath: 'inset(0 0% 0 0)', duration: .9, ease: 'steps(10)' }, 28.95);
HIN('#hn', 29.6, .45, 0); HOUT(['#hb', '#hn'], 30.2, .3);
// clock on "1 jam, 2 jam"
HIN('#hk', 58.5, .8, 130); FLOAT('#hki', 58.5, 60.4, 8, 1.7); HOUT('#hk', 60.1);

// ---- stage motion helpers: slide + directional blur, eased, continuous --------------------------
const SIN = (sel, t, d = .55, dx = -80, dy = 0, blur = 16) => tl.fromTo(sel, { opacity: 0, x: dx, y: dy, filter: `blur(${blur}px)` }, { opacity: 1, x: 0, y: 0, filter: 'blur(0px)', duration: d, ease: 'power4.out' }, t);
const SOUT = (sel, t, d = .4, dx = 90, dy = 0, blur = 14) => tl.to(sel, { opacity: 0, x: dx, y: dy, filter: `blur(${blur}px)`, duration: d, ease: 'power3.in' }, t);
const LN = (id, t, n, dx = -90, gap = .13) => { tl.set('#' + id, { opacity: 1 }, t); for (let i = 0; i < n; i++) SIN(`#${id}_${i}`, t + i * gap, .6, dx, 0, 16); };
const LNOUT = (id, t, n, dx = 90) => { for (let i = 0; i < n; i++) SOUT(`#${id}_${i}`, t + i * .05, .38, dx); };

// ---- continuous background + group drift for every stage (never still) ------------------------
const BG = {
  st1: { lx: [-170, 130], ly: [30, -70], ls: [1.0, 1.13], lr: [-1.5, 1.2], gx: [90, -110], gy: [-40, 40], gs: [1.12, 1.0] },
  st2: { lx: [120, -160], ly: [-50, 60], ls: [1.12, 1.0], lr: [1.2, -1.4], gx: [-100, 90], gy: [40, -40], gs: [1.0, 1.1] },
  st3: { lx: [-140, 150], ly: [60, -40], ls: [1.0, 1.15], lr: [-1.2, 1.5], gx: [120, -80], gy: [-30, 50], gs: [1.1, 1.0] },
  st4: { lx: [160, -140], ly: [-60, 50], ls: [1.15, 1.0], lr: [1.4, -1.0], gx: [-120, 100], gy: [50, -30], gs: [1.0, 1.12] },
  st5: { lx: [-120, 160], ly: [40, -60], ls: [1.0, 1.14], lr: [-1.0, 1.4], gx: [100, -120], gy: [-50, 30], gs: [1.12, 1.0] },
  st6: { lx: [150, -110], ly: [-40, 70], ls: [1.13, 1.0], lr: [1.3, -1.2], gx: [-90, 120], gy: [30, -50], gs: [1.0, 1.1] },
  st7: { lx: [-130, 140], ly: [50, -50], ls: [1.0, 1.12], lr: [-1.4, 1.1], gx: [110, -100], gy: [-30, 40], gs: [1.1, 1.0] }
};
const sc = v => 1 + (v - 1) * MOT;
Object.values(BG).forEach(b => { ['lx', 'ly', 'lr', 'gx', 'gy'].forEach(k => b[k] = b[k].map(v => v * MOT)); ['ls', 'gs'].forEach(k => b[k] = b[k].map(sc)); });
D.stages.forEach(([id, t0, t1]) => {
  const b = BG[id], d = t1 - t0;
  tl.fromTo(`#${id}l`, { x: b.lx[0], y: b.ly[0], scale: b.ls[0], rotation: b.lr[0] }, { x: b.lx[1], y: b.ly[1], scale: b.ls[1], rotation: b.lr[1], duration: d, ease: 'none' }, t0);
  tl.fromTo(`#${id}g`, { x: b.gx[0], y: b.gy[0], scale: b.gs[0], rotation: -b.lr[0] }, { x: b.gx[1], y: b.gy[1], scale: b.gs[1], rotation: -b.lr[1], duration: d, ease: 'none' }, t0);
  tl.fromTo(`#${id}x`, { scale: 1.0, rotation: -.5 * MOT }, { scale: sc(1.045), rotation: .5 * MOT, duration: d, ease: 'none' }, t0);
});

// ---- st1: tools with tokens vs none: list rotates into a side line while "tak ada" lands --------
SIN(['#t1', '#lg1'], 9.15, .55, -140); SIN(['#t2', '#lg2'], 10.3, .55, -140); SIN(['#t3', '#lg3'], 11.28, .55, -140);
['#b1', '#b2', '#b3'].forEach((b, i) => tl.to(b, { opacity: 1, duration: .3 }, [9.4, 10.55, 11.5][i]));
SIN('#s1a', 12.44, .5, 0, -50); SIN('#s1b', 13.37, .5, 0, -50);
tl.to(['#b1f', '#b2f', '#b3f'], { scaleX: .06, backgroundColor: '#E5271D', duration: .5, ease: 'power2.inOut', stagger: .12 }, 13.0);
tl.to('#g1l', { rotation: -90, scale: .42, x: -790, y: 0, opacity: .3, duration: .8, ease: 'power3.inOut' }, 13.75);
SIN('#s1n', 13.95, .6, 220, 0, 18);
tl.to('#s1u', { scaleX: 1, duration: .45, ease: 'power3.out' }, 14.05);

// ---- st2: daily / weekly --------------------------------------------------------------------------
LN('s2t', 23.4, 2, -110);
draw('#s2r1', 24.1, .7); SIN('#s2a', 24.84, .55, -90); SIN('#s2a2', 25.0, .55, 0, 30);
draw('#s2r2', 25.9, .7); SIN('#s2b', 26.65, .55, 90); SIN('#s2b2', 26.85, .55, 0, 30);

// ---- st3: battery 100% -> -3% -> -5% ----------------------------------------------------------------
draw('#bt3o', 30.6, 1.0); tl.fromTo('#bt3n', { opacity: 0 }, { opacity: 1, duration: .3 }, 31.5);
tl.fromTo('#bt3f', { scaleX: 0 }, { scaleX: 1, duration: .8, ease: 'power2.inOut' }, 31.6);
SIN('#s3p', 31.7, .6, 0, -60);
LN('s3v', 33.81, 2, -100);
tl.to('#bt3f', { scaleX: .97, duration: .25, ease: 'power2.out' }, 35.38); SOUT('#s3p', 35.38, .3, 0, 40, 10); SIN('#s3d1', 35.45, .35, 0, -40, 8);
tl.to('#bt3f', { scaleX: .95, duration: .25, ease: 'power2.out' }, 35.95); SOUT('#s3d1', 35.95, .25, 0, 40, 8); SIN('#s3d2', 36.02, .35, 0, -40, 8);
tl.to('#st3g', { opacity: .75, duration: .6 }, 35.4);

// ---- st4: heavy video drains it: glow fades with the charge ----------------------------------------
draw('#bt4o', 38.95, .5); tl.set('#bt4n', { opacity: 1 }, 38.95);
SIN('#s4a', 38.93, .6, 0, -120, 10);
tl.to('#bt4f', { scaleX: .62, duration: .7, ease: 'power2.inOut' }, 39.3);
SIN('#s4b', 41.31, .6, 0, -120, 10);
tl.to('#bt4f', { scaleX: .2, fill: '#E5271D', duration: .9, ease: 'power2.inOut' }, 41.6);
tl.to('#st4g', { opacity: .12, duration: 2.4, ease: 'power1.inOut' }, 39.3);
LN('s4m', 42.08, 3, -90, .12);

// ---- st5: 5 hours: ring fills, battery recharges, glow comes back ---------------------------------
tl.set('#st5g', { opacity: .12 }, 46.7);
draw('#bt5o', 46.75, .5); tl.set('#bt5n', { opacity: 1 }, 46.75);
tl.fromTo('#s5c', { opacity: 0 }, { opacity: 1, duration: .2 }, 46.74);
draw('#s5r', 46.78, .9);
SIN('#s5n', 46.9, .5, 0, 50); SIN('#s5j', 47.2, .5, 0, 40);
tl.to('#s5l', { scaleX: 1, duration: .45, ease: 'power3.out' }, 47.9);
tl.to('#bt5f', { scaleX: 1, duration: 1.0, ease: 'power2.inOut' }, 48.44);
tl.to('#st5g', { opacity: 1, duration: 1.3, ease: 'power1.inOut' }, 48.44);
SIN('#s5d', 49.33, .55, 70);

// ---- st6: week strip ----------------------------------------------------------------------------------
LN('s6t', 50.5, 2, -100);
for (let i = 0; i < 7; i++) {
  const t = 50.7 + i * .22;
  tl.fromTo(`#d${i}`, { opacity: 0, x: 90, filter: 'blur(10px)' }, { opacity: 1, x: 0, filter: 'blur(0px)', duration: .45, ease: 'power4.out' }, t);
  SIN(`#d${i}t`, t + .05, .45, 90, 0, 8);
}
LN('s6r', 52.43, 2, 100);
tl.to('#d0', { backgroundColor: '#fff', duration: .25 }, 53.17); tl.to('#d0t', { color: '#050507', duration: .25 }, 53.17);

// ---- st7: timeline stalls at an empty battery, resumes when usage returns -------------------------
gsap.set('#bt7f', { fill: '#E5271D', opacity: 0 }); tl.set('#bt7f', { opacity: 1 }, 63.5);
tl.set('#st7g', { opacity: .12 }, 62.95);
tl.fromTo('#bt7o', { stroke: '#E5271D' }, { stroke: '#E5271D', duration: .01 }, 62.95);
draw('#bt7o', 63.0, .5); tl.set('#bt7n', { opacity: 1 }, 63.0);
for (let i = 0; i < 8; i++) tl.fromTo(`#s7k${i}`, { opacity: 0, y: 40, filter: 'blur(8px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .45, ease: 'power4.out' }, 63.05 + i * .06);
gsap.set(Array.from({ length: 8 }, (_, i) => `#s7f${i}`), { scaleX: 0 });
tl.set('#s7p', { opacity: 1 }, 63.3);
// playhead rides across blocks 0-2 and half of 3, filling them
tl.to('#s7p', { x: 3 * 168 + 75, duration: .8, ease: 'power1.inOut' }, 63.3);
[0, 1, 2].forEach(i => tl.to(`#s7f${i}`, { scaleX: 1, duration: .24, ease: 'none' }, 63.3 + i * .22));
tl.to('#s7f3', { scaleX: .5, duration: .22, ease: 'none' }, 63.98);
// stall: playhead shivers, the stuck block pulses red, the battery blinks
LN('s7a', 64.0, 2, -100);
tl.to('#s7p', { x: 3 * 168 + 80, duration: .09, repeat: 9, yoyo: true, ease: 'sine.inOut' }, 64.1);
tl.to('#s7k3', { borderColor: '#E5271D', duration: .25, repeat: 3, yoyo: true, ease: 'sine.inOut' }, 64.1);
tl.to('#bt7o', { opacity: .35, duration: .22, repeat: 3, yoyo: true, ease: 'sine.inOut' }, 64.1);
LNOUT('s7a', 64.9, 2, -100);
// resume: battery refills, glow returns, playhead finishes the timeline
LN('s7b', 65.12, 2, 100);
tl.to('#bt7f', { scaleX: 1, fill: '#fff', duration: .7, ease: 'power2.inOut' }, 65.07);
tl.to('#bt7o', { stroke: '#fff', duration: .4 }, 65.2);
tl.to('#st7g', { opacity: 1, duration: 1.2, ease: 'power1.inOut' }, 65.07);
tl.to('#s7k3', { borderColor: 'rgba(255,255,255,.55)', duration: .2 }, 65.1);
tl.to('#s7f3', { scaleX: 1, duration: .25, ease: 'none' }, 65.15);
tl.to('#s7p', { x: 7 * 168 + 75, duration: 1.5, ease: 'power2.inOut' }, 65.2);
[4, 5, 6, 7].forEach((i, k) => tl.to(`#s7f${i}`, { scaleX: 1, duration: .3, ease: 'none' }, 65.4 + k * .33));
SIN('#s7c', 65.4, .5, 0, 40);

window.__timelines['main'] = tl;
tl.seek(0);
"""

def main():
    heroes_h, heroes_o = hero_html()
    html = f"""<!doctype html>
<html lang="ms"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css()}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<div id="foot"><div id="cam"><video id="base" class="clip" src="assets/src/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video></div></div>
<div id="heads">{heroes_h}</div>
<div id="pmatw"><div id="camP"><video id="pmat" class="clip" src="assets/person.webm" data-start="0" data-duration="{DUR}" data-track-index="1" muted playsinline></video></div></div>
<div id="oline">{heroes_o}</div>
<div id="holo">{holo_html()}</div>
<div id="stages">{stages_html()}</div>
<div id="caps">{caps_html()}{bubble_html()}</div>
</div>
<script>{JS.replace('__DATA__', json.dumps(dict(heroes=[list(h) for h in HEROES], mot=MOT, caps=CAPS, bub=BUB, bub1=BUB_T1, phone=PHONE, dur=DUR, stages=[list(x) for x in STAGES], cam=cam_nodes(), bat=[['bt3',1.0,15.4,180],['bt4',.95,15.4,180],['bt5',.04,15.4,150],['bt7',.03,13.2,75]])))}</script>
</body></html>"""
    open("hf/index.html", "w").write(html)
    print("wrote hf/index.html", len(html))

if __name__ == "__main__":
    main()
