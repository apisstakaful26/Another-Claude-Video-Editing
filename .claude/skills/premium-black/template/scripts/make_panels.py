# Iron-Man style hologram screens (transparent PNG): duotone ice tint, perspective warp, scanlines, HUD frame.
# Inputs: build/shots/{video_frame,website,dashboard_user|dashboard}.png  Output: hf/assets/holo/panel_*.png
import numpy as np, math, os, sys
from PIL import Image, ImageFilter, ImageDraw, ImageOps
sys.path.insert(0, 'scripts')
SS = 2; CW, CH = 760, 520
ICE = (232, 236, 242)

def coeffs(src, dst):
    A = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    B = [c for p in src for c in p]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def panel(srcpath, out, quad, crop=None, title=''):
    im = Image.open(srcpath).convert('RGB')
    if crop: im = im.crop(crop)
    w, h = im.size
    # original colours, glass look: a touch of white lift + diagonal sheen, translucent
    arr0 = np.asarray(im, float); arr0 = arr0 * 0.94 + 14
    yy, xx = np.mgrid[0:h, 0:w]; sheen = np.clip(1 - np.abs((xx / w + yy / h * .6) - .55) / .22, 0, 1) * 34
    arr0 = np.clip(arr0 + sheen[..., None], 0, 255)
    base = Image.fromarray(arr0.astype(np.uint8)).convert('RGBA')
    c = coeffs([(0, 0), (w, 0), (w, h), (0, h)], quad)
    warped = base.transform((CW, CH), Image.PERSPECTIVE, c, Image.BICUBIC)
    mask = Image.new('L', (w, h), 255).transform((CW, CH), Image.PERSPECTIVE, c, Image.BICUBIC)
    arr = np.array(warped); arr[..., 3] = (np.array(mask) * 0.80).astype(np.uint8); warped = Image.fromarray(arr)
    # HUD frame at 2x
    L = Image.new('RGBA', (CW * SS, CH * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    q = [(x * SS, y * SS) for x, y in quad]
    d.line(q + [q[0]], fill=ICE + (255,), width=5, joint='curve')
    def lerp(p, r, t): return (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
    for i in range(4):
        p, nx, pv = q[i], q[(i + 1) % 4], q[(i - 1) % 4]
        o = lerp(p, (p[0] * 2 - (nx[0] + pv[0]) / 2, p[1] * 2 - (nx[1] + pv[1]) / 2), .035)
        a1, a2 = lerp(o, nx, .09), lerp(o, pv, .09)
        d.line([a1, o, a2], fill=(255, 255, 255, 255), width=8, joint='curve')
    for k in range(1, 8):  # tick marks along the top edge
        p = lerp(q[0], q[1], k / 8); n = lerp(q[0], q[3], .02)
        d.line([(p[0], p[1] - 22), (p[0], p[1] - 8 - (10 if k % 2 else 0))], fill=ICE + (150,), width=3)
    glow = L.filter(ImageFilter.GaussianBlur(14 * SS)); glow2 = L.filter(ImageFilter.GaussianBlur(5 * SS))
    frame = Image.alpha_composite(Image.alpha_composite(glow, glow2), L).resize((CW, CH), Image.LANCZOS)
    # soft glow of the screen itself
    sg = warped.filter(ImageFilter.GaussianBlur(22)); sa = np.array(sg); sa[..., 3] = (sa[..., 3] * .45).astype(np.uint8)
    res = Image.alpha_composite(Image.fromarray(sa), warped)
    res = Image.alpha_composite(res, frame)
    a = np.array(res); yy = np.arange(CH)[:, None]; m = 0.82 + 0.18 * (np.sin(yy * 2 * math.pi / 4.0) > -0.2); a[..., 3] = (a[..., 3] * m).astype(np.uint8)
    Image.fromarray(a).save(out)

Q = [(34, 52), (722, 96), (722, 428), (34, 470)]
dash = 'build/shots/dashboard_user.png' if os.path.exists('build/shots/dashboard_user.png') else 'build/shots/dashboard.png'
panel('build/shots/video_frame.png', 'hf/assets/holo/panel_video.png', Q)
panel('build/shots/website.png', 'hf/assets/holo/panel_web.png', Q)
panel(dash, 'hf/assets/holo/panel_app.png', Q, crop=(0, 0, 1365, 790) if 'user' in dash else None)
print('panels ok, dashboard source =', dash)
