#!/usr/bin/env python3
"""Event Recap Vox: cut every shot and grab every burst still listed in edl.json.

usage: python3 prep.py <project_dir> [--force]

For each shot with "src" (a file under input/ or any path) and "in" (source seconds) it writes
assets/video/shNN.mp4: 1080x1920 cover-crop, 30 fps, SDR BT.709, H.264, no audio, with HANDLE s of
extra source before the in-point and 0.6 s after the out-point (transitions need both). HDR (HLG/PQ) is
tone-mapped to SDR. A still image as "src" is cover-cropped to a JPG instead.
For torn / stack shots, "stills" may list {"src": file, "t": seconds} (or {"from": "shNN", "t": offset in that
shot}); each is grabbed to assets/img/<shot>-<k>.jpg. The resolved paths are written back into edl.json
("clip" on the shot, plain strings in "stills"), so build.py can run straight after.
Footage grade is never touched: only scale, crop and (for HDR) tone-mapping.
"""
import json, subprocess, sys
from pathlib import Path

HANDLE, TAILPAD, W, H, FPS = 0.4, 0.6, 1080, 1920, 30

def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=color_transfer,width,height:format=duration", "-of", "json", str(p)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    st = (j.get("streams") or [{}])[0]
    return st.get("color_transfer", ""), float(j.get("format", {}).get("duration", 0) or 0)

def vf_for(p, still=False):
    trc, _ = probe(p)
    chain = []
    if trc in ("arib-std-b67", "smpte2084"):
        chain.append("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                     "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    chain.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1")
    if not still:
        chain.append(f"fps={FPS},format=yuv420p")
    return ",".join(chain)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")

def main():
    proj = Path(sys.argv[1]).resolve()
    force = "--force" in sys.argv
    edl_p = proj / "edl.json"
    edl = json.loads(edl_p.read_text())
    root = proj
    (proj / "assets/video").mkdir(parents=True, exist_ok=True)
    (proj / "assets/img").mkdir(parents=True, exist_ok=True)
    shots = edl["shots"]
    byid = {}
    bites, off, t0 = edl.get("dialog", []), float(edl.get("dialog_offset", 0)), 0.0
    for i, s in enumerate(shots):
        sid = f"sh{i+1:02d}"
        byid[sid] = s
        # a "sync" shot shows the speaker of dialog bite k with lips in sync: its in-point follows the bite
        if "sync" in s:
            b = bites[s["sync"]]
            if "at" not in b:
                sys.exit(f"{sid}: run `audio.py dialog` first so bite {s['sync']} has its timeline position")
            s["src"] = b.get("video", b["src"])
            s["in"] = round(float(b["in"]) + (t0 - (b["at"] + off)), 3)
            if s["in"] < 0:
                sys.exit(f"{sid}: starts {-s['in']:.2f} s before bite {s['sync']}'s source; move the cut")
        t0 += s["dur"]
        src = s.get("src")
        if not src:
            continue
        sp = (root / src) if not Path(src).is_absolute() else Path(src)
        if not sp.exists():
            sp = Path(src).expanduser().resolve()
        if not sp.exists():
            sys.exit(f"{sid}: source not found: {src}")
        if sp.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".heic"):
            out = proj / f"assets/img/{sid}.jpg"
            if force or not out.exists():
                run(["ffmpeg", "-y", "-v", "error", "-i", str(sp), "-vf", vf_for(sp, True), "-q:v", "2", "-frames:v", "1", str(out)])
            s["clip"] = f"assets/img/{sid}.jpg"
            continue
        _, srcdur = probe(sp)
        a = max(0.0, float(s.get("in", 0)) - HANDLE)
        s["handle"] = round(float(s.get("in", 0)) - a, 3)
        length = s["handle"] + s["dur"] + TAILPAD
        if srcdur and a + length > srcdur:
            length = srcdur - a
            if s["handle"] + s["dur"] > length + 0.01:
                print(f"warning {sid}: source ends {s['handle'] + s['dur'] - length:.2f} s before the shot does; last frame holds")
        out = proj / f"assets/video/{sid}.mp4"
        key = f"{src}|{a:.3f}|{length:.3f}"
        if force or not out.exists() or s.get("_cut") != key:
            s["_cut"] = key
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-i", str(sp), "-t", f"{length:.3f}", "-an",
                 "-vf", vf_for(sp), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                 "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", str(out)])
        s["clip"] = f"assets/video/{sid}.mp4"

    for i, s in enumerate(shots):
        sid = f"sh{i+1:02d}"
        if s.get("fx") not in ("torn", "stack"):
            continue
        res, srcs = [], s.get("stills_src") or s.get("stills", [])
        for k, st in enumerate(srcs):
            if isinstance(st, str):
                res.append(st); continue
            if "from" in st:
                o = byid[st["from"]]
                sp = root / o["src"]; t = float(o.get("in", 0)) + float(st.get("t", 0))
            else:
                sp = root / st["src"]; t = float(st.get("t", 0))
            out = proj / f"assets/img/{sid}-{k}.jpg"
            if force or not out.exists():
                if sp.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                    run(["ffmpeg", "-y", "-v", "error", "-i", str(sp), "-vf", vf_for(sp, True), "-q:v", "3", "-frames:v", "1", str(out)])
                else:
                    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(sp), "-vf", vf_for(sp, True), "-q:v", "3", "-frames:v", "1", str(out)])
            res.append(f"assets/img/{sid}-{k}.jpg")
        s["stills_src"] = srcs
        s["stills"] = res

    edl_p.write_text(json.dumps(edl, indent=2, ensure_ascii=False) + "\n")
    print(f"prepared {len(shots)} shots -> {proj/'assets'}")

if __name__ == "__main__":
    main()
