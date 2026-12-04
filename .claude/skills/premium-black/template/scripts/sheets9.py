#!/usr/bin/env python3
"""9:16 storyboard sheets: scripts/sheets9.py <tag>  -> storyboard/storyboard9_<tag>_N_of_M.jpg (12 frames each, 6x2)"""
import subprocess, sys, os, glob
from PIL import Image, ImageDraw, ImageFont
tag = sys.argv[1]
B = [(0.3,"hook: bubble pops from phone"),(1.2,"bubble types the question"),(3.4,"Claude spark spins in"),(4.9,"'ini antara'"),(5.7,"'salah faham' serif"),(6.8,"chest typing"),
 (10.5,"stage 1: tools + bars"),(12.9,"token / kredit"),(14.1,"'tak ada'"),(15.6,"coin hologram (zero)"),(17.4,"panel: edit video"),(18.4,"panel: website"),
 (19.6,"panel: apps"),(22.3,"hero USAGE"),(24.8,"stage 2: DAILY"),(26.8,"WEEKLY"),(29.7,"battery hologram 100%"),(31.9,"stage 3: battery 100%"),
 (35.7,"-3% / -5%"),(37.9,"'heavy-heavy'"),(40.2,"stage 4: heavy drain"),(42.7,"makan BANYAK usage"),(44.9,"chest typing"),(46.2,"hero KOSONG"),
 (47.9,"stage 5: 5 jam ring"),(49.6,"battery recharged"),(51.6,"stage 6: week list"),(53.3,"ISNIN lights up"),(54.9,"chest typing"),(56.4,"hero TAK ADA MASALAH"),
 (58.9,"clock hologram 1 jam"),(59.8,"2 jam"),(61.9,"hero USAGE?"),(64.5,"stage 7: stalls"),(66.2,"resumes"),(68.5,"chest typing / end build")]
B += [(71.8,"end: Puas hati ke? Biasa-biasa je")]
out = f"build/s9_{tag}"; subprocess.run(["rm","-rf",out])
subprocess.run(["npx","hyperframes","snapshot","--at",",".join(str(t) for t,_ in B),"--no-end","--describe","false","-o","../"+out], cwd="hf9", capture_output=True)
fr = sorted(glob.glob(out+"/frame-*.png"))
assert len(fr)==len(B), (len(fr), len(B))
os.makedirs("storyboard", exist_ok=True)
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
W=340; Hh=int(1920*W/1080); lab=64; cols=6
pages=[B[i:i+12] for i in range(0,len(B),12)]
for pi,pg in enumerate(pages):
    sheet=Image.new("RGB",(cols*W+(cols+1)*10, 2*(Hh+lab)+30),(18,18,20)); d=ImageDraw.Draw(sheet)
    for k,(t,n) in enumerate(pg):
        idx=pi*12+k; im=Image.open(fr[idx]).convert("RGB").resize((W,Hh))
        x=10+(k%cols)*(W+10); y=10+(k//cols)*(Hh+lab+10)
        d.text((x,y+4),f"{idx+1:02d}  {t:5.1f}s",fill=(255,255,255),font=f); d.text((x,y+34),n[:34],fill=(190,190,200),font=f)
        sheet.paste(im,(x,y+lab))
    fn=f"storyboard/storyboard9_{tag}_{pi+1}_of_{len(pages)}.jpg"; sheet.save(fn,quality=88); print(fn)
