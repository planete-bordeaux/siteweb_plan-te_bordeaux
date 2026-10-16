# planche contact : sheet.py out.png cols width file1 file2 ...
import sys
from PIL import Image
out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs]
cw=(W-(cols-1)*8)//cols
th=[int(im.height*cw/im.width) for im in ims]
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(th[i*cols:(i+1)*cols]) for i in range(len(rows)))+8*(len(rows)-1)
sh=Image.new('RGB',(W,H),'#888')
y=0
for r,row in enumerate(rows):
    x=0;rh=0
    for k,im in enumerate(row):
        t=th[r*cols+k]; sh.paste(im.resize((cw,t)),(x,y)); x+=cw+8; rh=max(rh,t)
    y+=rh+8
sh.save(out); print(out,sh.size)
