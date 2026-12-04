# Transparent PNG holograms (wireframe-extruded, ice-white glow, scanlines, projector rings) in the stage theme.
# battery_frame.png + battery_cells.png (same canvas: cells are revealed with a clip), coin0.png, clock.png
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SS = 2
ICE = (226, 231, 238); WHITE = (250, 251, 253); RED = (229, 39, 29)

class Cam:
    def __init__(s, w, h, yaw, pitch, f=1500, cy=0):
        s.w, s.h, s.f, s.cy = w, h, f, cy
        s.cyaw, s.syaw, s.cp, s.sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def p(s, x, y, z):
        x, z = x * s.cyaw + z * s.syaw, -x * s.syaw + z * s.cyaw
        y, z = y * s.cp - z * s.sp, y * s.sp + z * s.cp
        k = s.f / (s.f + z)
        return ((s.w / 2 + x * k) * SS, (s.h / 2 + s.cy + y * k) * SS)

def rrect(w, h, r, n=10):
    pts = []
    for cx, cy, a0 in ((w/2-r, -h/2+r, -90), (w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def circ(r, n=96, cx=0, cy=0):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]

class Holo:
    def __init__(s, w, h): s.w, s.h = w, h; s.L = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.L)
    def line(s, pts, col=ICE, a=255, wd=3): s.d.line(pts, fill=col + (a,), width=int(wd * SS), joint='curve')
    def poly(s, pts, col=ICE, a=60): s.d.polygon(pts, fill=col + (a,))
    def finish(s, glow=(10, 26), scan=True):
        base = s.L
        g1 = base.filter(ImageFilter.GaussianBlur(glow[0] * SS)); g2 = base.filter(ImageFilter.GaussianBlur(glow[1] * SS))
        out = Image.new('RGBA', base.size, (0, 0, 0, 0))
        for im, k in ((g2, .7), (g1, .8)):
            a = im.split()[3].point(lambda v, k=k: int(min(255, v * k))); t = im.copy(); t.putalpha(a); out = Image.alpha_composite(out, t)
        out = Image.alpha_composite(out, base)
        out = out.resize((s.w, s.h), Image.LANCZOS)
        if scan:
            a = np.array(out); yy = np.arange(a.shape[0])[:, None]; m = 0.80 + 0.20 * (np.sin(yy * 2 * math.pi / 5.0) > -0.2)
            a[..., 3] = (a[..., 3] * m).astype(np.uint8); out = Image.fromarray(a)
        return out

def rings(hl, cam, y, r, n=3):
    for i in range(n):
        rr = r * (1 - i * .22); hl.line([cam.p(rr * math.cos(t), y, rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 100)], ICE, int(150 - i * 40), 3 if i == 0 else 2)
    for k in range(24):
        t = 2 * math.pi * k / 24; hl.line([cam.p(r * 1.04 * math.cos(t), y, r * 1.04 * math.sin(t)), cam.p(r * 1.12 * math.cos(t), y, r * 1.12 * math.sin(t))], ICE, 110, 2)

def beam(hl, cam, y_base, y_top, r):
    for i in range(14):
        f = i / 13; yy = y_base + (y_top - y_base) * f; rr = r * (1 - .25 * f)
        hl.line([cam.p(rr * math.cos(t), yy, rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 64)], ICE, int(26 * (1 - f)), 2)

# ---------- battery ----------
W, H = 1100, 820
cam = Cam(W, H, yaw=-26, pitch=-10, cy=-30)
bw, bh, bd, br = 780, 330, 140, 60
fr, bk = [(x, y) for x, y in rrect(bw, bh, br)], None
F = Holo(W, H); yb = bh / 2 + 150
beam(F, cam, yb, bh / 2 + 10, 420); rings(F, cam, yb, 420)
front = [cam.p(x, y, bd / 2) for x, y in fr]; back = [cam.p(x, y, -bd / 2) for x, y in fr]
F.poly(front, ICE, 22)
F.line(back, ICE, 120, 3)
for i in range(0, len(fr), 5): F.line([front[i], back[i]], ICE, 150, 2)
F.line(front, WHITE, 255, 5)
# terminal nub
nx, nh, nd = bw / 2, 120, 70
nub = [(nx, -nh / 2), (nx + 46, -nh / 2), (nx + 46, nh / 2), (nx, nh / 2)]
for z in (nd / 2, -nd / 2): F.line([cam.p(x, y, z) for x, y in nub + [nub[0]]], WHITE if z > 0 else ICE, 255 if z > 0 else 120, 4 if z > 0 else 3)
for x, y in nub: F.line([cam.p(x, y, nd / 2), cam.p(x, y, -nd / 2)], ICE, 150, 2)
# cell guides
cw = (bw - 120) / 10
for i in range(11): x = -bw / 2 + 60 + i * cw; F.line([cam.p(x, -bh / 2 + 52, bd / 2), cam.p(x, bh / 2 - 52, bd / 2)], ICE, 55, 1.6)
F.line([cam.p(-bw / 2 + 60, -bh / 2 + 52, bd / 2), cam.p(bw / 2 - 60, -bh / 2 + 52, bd / 2)], ICE, 55, 1.6)
F.line([cam.p(-bw / 2 + 60, bh / 2 - 52, bd / 2), cam.p(bw / 2 - 60, bh / 2 - 52, bd / 2)], ICE, 55, 1.6)
F.finish().save('hf/assets/holo/battery_frame.png')
C = Holo(W, H)
for i in range(10):
    x0 = -bw / 2 + 60 + i * cw + 7; x1 = x0 + cw - 14; y0, y1 = -bh / 2 + 62, bh / 2 - 62
    q = [cam.p(x0, y0, bd / 2 - 6), cam.p(x1, y0, bd / 2 - 6), cam.p(x1, y1, bd / 2 - 6), cam.p(x0, y1, bd / 2 - 6)]
    C.poly(q, WHITE, 215); C.line(q + [q[0]], WHITE, 255, 2)
    top = [cam.p(x0, y0, bd / 2 - 6), cam.p(x1, y0, bd / 2 - 6), cam.p(x1, y0, bd / 2 - 40), cam.p(x0, y0, bd / 2 - 40)]; C.poly(top, ICE, 120)
C.finish(glow=(8, 22)).save('hf/assets/holo/battery_cells.png')

# ---------- coin with 0 and a red slash ----------
W2, H2 = 780, 900
cam2 = Cam(W2, H2, yaw=-22, pitch=-6, cy=-40)
K = Holo(W2, H2); R = 230; th = 40
yb2 = R + 120
beam(K, cam2, yb2, R - 10, 300); rings(K, cam2, yb2, 300)
def face(z, r): return [cam2.p(x, y, z) for x, y in circ(r)]
fa, ba = face(th / 2, R), face(-th / 2, R)
K.poly(fa, ICE, 20); K.line(ba, ICE, 120, 3)
for i in range(0, 96, 4): K.line([fa[i], ba[i]], ICE, 110, 2)
K.line(fa, WHITE, 255, 5); K.line(face(th / 2, R - 34), ICE, 170, 2.5)
for k in range(48):
    t = 2 * math.pi * k / 48; K.line([cam2.p((R - 34) * math.cos(t), (R - 34) * math.sin(t), th / 2), cam2.p((R - 52) * math.cos(t), (R - 52) * math.sin(t), th / 2)], ICE, 130, 2)
# big zero (stroked ellipse) and slash
K.line([cam2.p(x * 1.0, y * 1.35, th / 2) for x, y in circ(72, 80)], WHITE, 255, 11)
K.line([cam2.p(-150, 150, th / 2 + 2), cam2.p(150, -150, th / 2 + 2)], RED, 255, 14)
K.finish(glow=(10, 28)).save('hf/assets/holo/coin0.png')

# ---------- clock: 2 hours highlighted ----------
W3, H3 = 720, 820
cam3 = Cam(W3, H3, yaw=-20, pitch=-6, cy=-30)
Q = Holo(W3, H3); R3 = 220; yb3 = R3 + 110
beam(Q, cam3, yb3, R3 - 10, 280); rings(Q, cam3, yb3, 280)
fa, ba = [cam3.p(x, y, 24) for x, y in circ(R3)], [cam3.p(x, y, -24) for x, y in circ(R3)]
Q.poly(fa, ICE, 20); Q.line(ba, ICE, 120, 3)
for i in range(0, 96, 6): Q.line([fa[i], ba[i]], ICE, 110, 2)
Q.line(fa, WHITE, 255, 5)
for k in range(60):
    t = math.radians(k * 6 - 90); L = 30 if k % 5 == 0 else 14
    Q.line([cam3.p((R3 - 12) * math.cos(t), (R3 - 12) * math.sin(t), 24), cam3.p((R3 - 12 - L) * math.cos(t), (R3 - 12 - L) * math.sin(t), 24)], WHITE if k % 5 == 0 else ICE, 230 if k % 5 == 0 else 120, 3 if k % 5 == 0 else 2)
arc = [cam3.p((R3 - 64) * math.cos(math.radians(a - 90)), (R3 - 64) * math.sin(math.radians(a - 90)), 24) for a in np.linspace(0, 60, 30)]
Q.line(arc, WHITE, 255, 12)
for a, L, w in ((0, 150, 8), (60, 105, 11)):
    t = math.radians(a - 90); Q.line([cam3.p(0, 0, 26), cam3.p(L * math.cos(t), L * math.sin(t), 26)], WHITE, 255, w)
Q.line([cam3.p(x, y, 26) for x, y in circ(11, 24)], WHITE, 255, 8)
Q.finish(glow=(10, 26)).save('hf/assets/holo/clock.png')
print('ok')
