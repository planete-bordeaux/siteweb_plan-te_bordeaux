# grid.py out.png file1 file2 ... : planche 2 colonnes avec grille tous les 100 px CSS (captures DPR 2)
import sys
from PIL import Image, ImageDraw, ImageFont
out=sys.argv[1]; fs=sys.argv[2:]
cw=700; tiles=[]
try: F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',11)
except: F=ImageFont.load_default()
for f in fs:
    im=Image.open(f).convert('RGB'); css_w=im.width/2; s=cw/css_w
    t=im.resize((cw,int(im.height*cw/im.width))); d=ImageDraw.Draw(t)
    for x in range(100,int(css_w),100):
        d.line([(x*s,0),(x*s,t.height)],fill=(0,160,255),width=1); d.text((x*s+2,2),str(x),fill=(0,90,200),font=F)
    for y in range(100,int(im.height/2),100):
        d.line([(0,y*s),(cw,y*s)],fill=(0,160,255),width=1); d.text((2,y*s+2),str(y),fill=(0,90,200),font=F)
    d.text((6,t.height-16),f.split('/')[-2]+'/'+f.split('/')[-1],fill=(255,0,80),font=F)
    tiles.append(t)
rows=[tiles[i:i+2] for i in range(0,len(tiles),2)]
H=sum(max(x.height for x in r) for r in rows)+6*(len(rows)-1)
sh=Image.new('RGB',(cw*2+6,H),'#333'); y=0
for r in rows:
    for k,t in enumerate(r): sh.paste(t,(k*(cw+6),y))
    y+=max(x.height for x in r)+6
sh.save(out); print(out,sh.size)
