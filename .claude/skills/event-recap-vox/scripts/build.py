#!/usr/bin/env python3
"""Event Recap Vox: build index.html from edl.json.

usage: python3 build.py <project_dir>

Reads <project_dir>/edl.json and writes <project_dir>/index.html (the HyperFrames root composition).
Every shot lies end to end on one picture track. A shot's "fx" is the transition INTO it:
  cut | push (zoom-blur push) | spin (whip-spin) | whip (sideways whip) | torn (torn-paper photo burst) | stack (photo-card pop stack)
torn / stack need "stills": 3-5 image paths (frames grabbed from other shots by prep.py).
Captions are written to the HTML as one track of timed <div>s. Audio is one pre-mixed WAV (audio.py).
"""
import json, math, random, sys, html
from pathlib import Path

HANDLE = 0.4          # prep.py cuts every shot with this much extra source before its in-point

def jag(rng, side, n, amp):
    """Return points of a torn edge along one side of a unit strip (percent coords)."""
    pts = []
    for i in range(n + 1):
        t = 100 * i / n
        d = rng.uniform(-amp, amp) + (rng.uniform(-amp, amp) * 0.5 if i % 3 == 0 else 0)
        pts.append((t, d))
    return pts

def torn_poly(rng, edges="tb", amp=2.2, n=26):
    """clip-path polygon for a horizontal strip whose top/bottom (or left/right) edges are torn."""
    top = [(x, max(0.0, 3 + d)) for x, d in jag(rng, "t", n, amp)]
    bot = [(x, min(100.0, 97 + d)) for x, d in jag(rng, "b", n, amp)][::-1]
    if edges == "lr":  # vertical strip: swap axes
        top = [(max(0.0, 4 + d), y) for y, d in jag(rng, "l", n, amp)]
        bot = [(min(100.0, 96 + d), y) for y, d in jag(rng, "r", n, amp)][::-1]
        pts = top + bot
    else:
        pts = top + bot
    return "polygon(" + ", ".join(f"{x:.2f}% {y:.2f}%" for x, y in pts) + ")"

def esc(s):
    return html.escape(s, quote=True)

def main():
    proj = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    edl = json.loads((proj / "edl.json").read_text())
    W, H = edl.get("width", 1080), edl.get("height", 1920)
    brand = edl.get("brand", {})
    accent = brand.get("caption", "#F4DE18")
    cap_top = edl.get("caption_top", 1330)
    rng = random.Random(edl.get("seed", 7))

    # ---- lay shots end to end
    t = 0.0
    shots = edl["shots"]
    for i, s in enumerate(shots):
        s["_i"] = i
        s["_t"] = round(t, 3)
        t += s["dur"]
    total = round(edl.get("tail", 0) + t, 3)

    media, anim, overlays = [], [], []
    for s in shots:
        i, st, d = s["_i"], s["_t"], s["dur"]
        sid = f"sh{i+1:02d}"
        fx = s.get("fx", "cut")
        # each shot shows from its start (minus a pre-roll for transitions that need the incoming frame early)
        pre = 0.0
        post = 0.25 if i < len(shots) - 1 and shots[i + 1].get("fx", "cut") in ("push", "spin", "whip") else 0.0
        vstart = round(max(0.0, st - pre), 3)
        vdur = round(d + pre + post, 3)
        src = s["clip"]
        is_img = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        mstart = round(s.get("handle", HANDLE) - pre, 3)
        z = 10 + i
        if is_img:
            el = f'<img id="{sid}-m" class="clip" src="{esc(src)}" alt="" data-start="{vstart}" data-duration="{vdur}" data-track-index="1" />'
        else:
            el = (f'<video id="{sid}-m" class="clip" src="{esc(src)}" muted playsinline data-start="{vstart}" '
                  f'data-duration="{vdur}" data-media-start="{mstart}" data-track-index="1"></video>')
        media.append(f'      <div class="shot" id="{sid}" style="z-index:{z}"><div class="cam" id="{sid}-cam">{el}</div></div>')
        # visibility on the untimed wrapper
        anim.append(f'  show("#{sid}", {vstart}, {round(vstart + vdur, 3)});')
        # living camera: slow push (or pull) across the shot
        p = s.get("push", 1.05)
        if p:
            a, b = (1.0, p) if p >= 1 else (1 / p, 1.0)
            anim.append(f'  drift("#{sid}-cam", {st}, {d + post}, {a:.3f}, {b:.3f}, {json.dumps(s.get("drift_x", 0))});')
        # transition into this shot
        if i > 0:
            prev = f"sh{i:02d}"
            if fx in ("push", "spin", "whip"):
                anim.append(f'  {fx}In("#{prev}", "#{sid}", {st});')
            elif fx in ("torn", "stack"):
                stills = s.get("stills", [])
                oid = f"{fx}{i+1:02d}"
                n = len(stills)
                if fx == "torn":
                    T0, step = round(st - 0.12 - 0.1 * n, 3), 0.1
                    parts = []
                    for k, img in enumerate(stills):
                        vertical = (k % 2 == 1) and n > 2
                        if vertical:
                            w = rng.uniform(46, 62); x = rng.uniform(-4, 100 - w + 4); hh, y = 112, -6
                        else:
                            hh = rng.uniform(30, 44); y = (k * (100 - hh) / max(1, n - 1)) + rng.uniform(-6, 6); w, x = 112, -6
                        if k == n - 1:  # the last strip covers most of the frame
                            hh, y, w, x, vertical = 118, -9, 112, -6, False
                        poly = torn_poly(rng, "lr" if vertical else "tb", amp=1.6 if k == n - 1 else 2.4)
                        rot = 0 if k == n - 1 else rng.uniform(-4, 4)
                        parts.append(
                            f'<div class="tear" id="{oid}-{k}" style="left:{x:.1f}%;top:{y:.1f}%;width:{w:.1f}%;height:{hh:.1f}%">'
                            f'<div class="paper" style="clip-path:{poly}"></div>'
                            f'<div class="photo" style="clip-path:{poly};background-image:url(\'{esc(img)}\')"></div></div>')
                        anim.append(f'  slap("#{oid}-{k}", {round(T0 + 0.02 + k * step, 3)}, {1 if k % 2 else -1}, {rot:.2f});')
                    dur = round(st + 0.03 - T0, 3)
                else:  # stack
                    T0, step = round(st - 0.18 - 0.17 * n, 3), 0.17
                    parts = []
                    for k, img in enumerate(stills):
                        f = 0.42 + 0.1 * k
                        w, hh = 100 * f, 100 * f * 0.78
                        x = 50 - w / 2 + rng.uniform(-6, 6); y = 50 - hh / 2 + rng.uniform(-8, 4)
                        parts.append(
                            f'<div class="card" id="{oid}-{k}" style="left:{x:.1f}%;top:{y:.1f}%;width:{w:.1f}%;height:{hh:.1f}%;'
                            f'background-image:url(\'{esc(img)}\')"></div>')
                        anim.append(f'  pop("#{oid}-{k}", {round(T0 + k * step, 3)}, {rng.uniform(-5, 5):.2f});')
                        last = (x, y, w, hh)
                    x, y, w, hh = last
                    sc = max(100 / w, 100 / hh) * 1.03
                    dx, dy = (50 - (x + w / 2)) / 100 * W, (50 - (y + hh / 2)) / 100 * H
                    anim.append(f'  fill("#{oid}-{n-1}", {round(st - 0.16, 3)}, {dx:.1f}, {dy:.1f}, {sc:.3f});')
                    dur = round(st + 0.02 - T0, 3)
                overlays.append(f'      <div class="burst clip" id="{oid}" data-start="{T0}" data-duration="{dur}" data-track-index="3" style="z-index:{200+i}">'
                                + "".join(parts) + "</div>")

    # ---- captions
    caps = []
    for k, c in enumerate(edl.get("captions", [])):
        a, b = round(c["start"], 3), round(c["end"], 3)
        caps.append(f'      <div class="cap clip" id="cap{k+1:03d}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="4">'
                    f'<span>{esc(c["text"])}</span></div>')

    # ---- location / venue tags: a bigger line in the caption colour + a white sub-line, popped in on the beat
    for k, ti in enumerate(edl.get("titles", [])):
        a, b = round(ti["start"], 3), round(ti["end"], 3)
        sub = f'<div class="t-sub">{esc(ti["sub"])}</div>' if ti.get("sub") else ""
        caps.append(f'      <div class="title clip" id="ttl{k+1:02d}" data-start="{a}" data-duration="{round(b - a, 3)}" data-track-index="4" '
                    f'style="top:{ti.get("top", 760)}px"><div class="t-in" id="ttl{k+1:02d}-in"><div class="t-main">{esc(ti["text"])}</div>{sub}</div></div>')
        anim.append(f'  titleIn("#ttl{k+1:02d}-in", {a});')

    # ---- end card (optional)
    end = edl.get("end")
    endhtml = ""
    if end and end.get("enabled", True):
        a = round(total - end.get("dur", 1.6), 3)
        logo = f'<img src="{esc(end["logo"])}" alt="" />' if end.get("logo") else f'<b>{esc(end.get("name", "NAMA BRAND"))}</b>'
        endhtml = (f'      <div id="endcard" class="clip" data-start="{a}" data-duration="{round(total - a, 3)}" data-track-index="5">'
                   f'<div id="end-in"><div id="end-logo">{logo}</div><div id="end-line">{esc(end.get("line", "namabrand.com"))}</div></div></div>')
        anim.append(f'  endIn({a});')

    audio = edl.get("audio")
    audiohtml = (f'      <audio id="mix" src="{esc(audio)}" data-start="0" data-duration="{total}" data-track-index="0" data-volume="1"></audio>'
                 if audio else "")

    tpl = (Path(__file__).parent / "page.html").read_text()
    out = (tpl.replace("{{W}}", str(W)).replace("{{H}}", str(H)).replace("{{DUR}}", str(total))
              .replace("{{ACCENT}}", accent).replace("{{CAPTOP}}", str(cap_top))
              .replace("{{TITLE}}", esc(edl.get("project", "event-recap")))
              .replace("{{SHOTS}}", "\n".join(media)).replace("{{OVERLAYS}}", "\n".join(overlays))
              .replace("{{CAPS}}", "\n".join(caps)).replace("{{END}}", endhtml).replace("{{AUDIO}}", audiohtml)
              .replace("{{ANIM}}", "\n".join(anim)))
    (proj / "index.html").write_text(out)
    print(f"index.html: {len(shots)} shots, {len(overlays)} bursts, {len(caps)} captions, {total:.2f} s")

if __name__ == "__main__":
    main()
