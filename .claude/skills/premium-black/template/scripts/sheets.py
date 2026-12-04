# snapshot 30 beats and lay them out on 3 storyboard sheets: python3 scripts/sheets.py v3
import subprocess, glob, re, sys, shutil, os
from PIL import Image, ImageDraw, ImageFont
tag = sys.argv[1]
T = [0.9,2.6,3.5,5.6,7.6,10.2,11.6,13.3,14.3,15.6,17.3,18.6,20.0,22.2,24.9,26.9,28.6,29.9,32.5,35.7,37.9,40.5,42.5,45.9,47.8,49.4,51.6,53.4,56.2,59.2,60.0,61.9,64.3,66.2,68.5,71.8]
notes={10.2:"stage 1: tool 1 logo + name",11.6:"tools 2 + 3 logos, token bars",15.6:"hologram coin: 0 token (head right third)",17.3:"hologram screen 1: the footage (edit video)",18.6:"hologram screen 2: akramzuhair.com (website)",20.0:"hologram screen 3: dashboard app (numbers blurred)",28.6:"head left third, hologram battery appears",29.9:"battery 100% fills cell by cell",59.2:"hologram clock: 1 jam, head left third",60.0:"2 jam, clock on the open side",0.9:"hook: BERAPA? behind head",2.6:"caption under chin",3.5:"official Claude mark spins in on 'Claude'",5.6:"serif 'salah faham'",7.6:"chest caption + caret",10.9:"stage 1: tools + token bars",13.3:"bars drain to 0",14.3:"list rotates to side line, 'tak ada' lands",15.5:"speaker",17.8:"stacked words",22.2:"hero USAGE behind head",24.9:"stage 2: dua MODE, DAILY",26.9:"WEEKLY card",32.5:"stage 3: battery 100%",35.7:"drops -3% / -5%",37.9:"serif 'heavy-heavy'",40.5:"stage 4: ANIMATION drains",42.5:"B-ROLL drains, glow dims",45.9:"hero KOSONG behind head",47.8:"stage 5: 5 jam ring",49.4:"battery refills, glow returns",51.6:"stage 6: weekly strip builds",53.4:"ISNIN lights up",56.2:"hero TAK ADA MASALAH",61.9:"hero USAGE?",64.3:"stage 7: timeline stalls, empty battery",66.2:"usage back: battery refills, timeline resumes",68.5:"caret caption 'dah try edit video'",71.8:"clean end"}
out='build/sn_sheets'; shutil.rmtree(out, ignore_errors=True)
subprocess.run(['npx','hyperframes','snapshot','--at',','.join(map(str,T)),'--no-end','--describe','false','-o','../'+out],cwd='hf',check=True,capture_output=True)
fs=sorted(glob.glob(out+'/frame-*.png'))
f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',26); W,H=800,450
n_sheets=(len(fs)+9)//10
for sh in range(n_sheets):
    sub=fs[sh*10:(sh+1)*10]; rows=(len(sub)+1)//2
    img=Image.new('RGB',(2*W+30,rows*(H+50)+10),(24,24,24)); d=ImageDraw.Draw(img)
    for i,p in enumerate(sub):
        t=float(re.search(r'at-([\d.]+)s',p).group(1)); x=10+(i%2)*(W+10); y=10+(i//2)*(H+50)
        img.paste(Image.open(p).convert('RGB').resize((W,H)),(x,y+40)); d.text((x,y+6),f"{sh*10+i+1}. {t}s  {notes.get(t,'')}",font=f,fill=(255,230,0))
    img.save(f'storyboard/storyboard_{tag}_{sh+1}_of_{n_sheets}.jpg',quality=88)
print(n_sheets,'sheets')
