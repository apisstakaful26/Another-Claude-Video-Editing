#!/usr/bin/env python3
"""Event Recap Vox: placeholder footage for previewing the template before the student's footage arrives.

usage: python3 placeholders.py <project_dir>

Writes input/demo/*.mp4 (9:16 colour-field clips with a moving pattern and a label such as "HOST - HOOK") so the
template's edl.json can be prepped, built, snapshotted and rendered end to end. Replace every "src" in edl.json
with the real files once they arrive; never deliver a video that still shows a placeholder.
"""
import subprocess, sys
from pathlib import Path

FONT = next((f for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                          "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"] if Path(f).exists()), None)

CLIPS = {  # name: (colour a, colour b, label)
    "host":    ("0x2f6f8f", "0xf2c14e", "HOST"),
    "guest1":  ("0x7a3e65", "0xf4a259", "GUEST 1"),
    "guest2":  ("0x386641", "0xf2e8cf", "GUEST 2"),
    "crowd":   ("0x1d3557", "0xe63946", "CROWD / STAGE"),
    "venue":   ("0x264653", "0xe9c46a", "VENUE WIDE"),
    "booth":   ("0x9c6644", "0xede0d4", "BOOTH / PRODUCT"),
    "product": ("0xbc6c25", "0xfefae0", "PRODUCT CLOSE-UP"),
    "activity":("0x3d405b", "0x81b29a", "ACTIVITY"),
}

def main():
    proj = Path(sys.argv[1]).resolve()
    d = proj / "input/demo"; d.mkdir(parents=True, exist_ok=True)
    for name, (a, b, label) in CLIPS.items():
        out = d / f"{name}.mp4"
        if out.exists():
            continue
        txt = f",drawtext=fontfile='{FONT}':text='{label}':fontsize=96:fontcolor=white@0.92:x=(w-tw)/2:y=h*0.30:box=1:boxcolor=black@0.25:boxborderw=24" if FONT else ""
        tc = f",drawtext=fontfile='{FONT}':text='%{{pts\\:hms}}':fontsize=44:fontcolor=white@0.7:x=(w-tw)/2:y=h*0.30+140" if FONT else ""
        vf = (f"gradients=s=1080x1920:c0={a}:c1={b}:x0=0:y0=0:x1=1080:y1=1920:speed=0.02:d=8:r=30,"
              f"drawgrid=w=135:h=135:t=3:c=white@0.18,scroll=h=0.002:v=0.001{txt}{tc},format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-filter_complex", vf, "-t", "8", "-c:v", "libx264", "-crf", "20",
                        "-preset", "veryfast", str(out)], check=True)
        print("wrote", out.relative_to(proj))

if __name__ == "__main__":
    main()
