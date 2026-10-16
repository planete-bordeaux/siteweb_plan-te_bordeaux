import random, math, base64, io, json, sys, os
from PIL import Image, ImageDraw, ImageFilter
SP=os.path.dirname(os.path.abspath(__file__))
def stroke(seed, W=1600, H=300, thick=0.72, rise=10, wave=7, tail=0.30, dry=0.55, N=300):
    R=random.Random(seed)
    S=2  # supersample
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    x0,x1=int(W*0.025),int(W*0.975)
    ph=R.uniform(0,6.28); ph2=R.uniform(0,6.28)
    hh=H*thick/2
    def yc(x): return H/2 + wave*math.sin(x/230+ph) + 3*math.sin(x/61+ph2) - rise*(x/W-0.5)
    def half(x):
        t=(x-x0)/(x1-x0)
        a=min(1,0.55+0.45*math.sin(min(1,t/0.06)*math.pi/2))   # rounded loaded start
        b=1-0.18*max(0,(t-0.8)/0.2)                              # slight taper at the end
        return hh*a*b
    for k in range(N):
        u=R.uniform(-1,1); o=math.copysign(abs(u)**0.8,u)
        w=R.uniform(2.0,6.8)
        sx=x0+R.uniform(0,26)+(abs(o)**2.2)*R.uniform(10,60)
        ex=x1-R.uniform(0,40)-(abs(o)**1.5)*R.uniform(40,W*tail)
        if R.random()<0.14: ex-=R.uniform(80,W*tail*1.4)
        jit=0; x=sx; prev=None
        while x<ex:
            jit+=R.uniform(-0.6,0.6); jit*=0.92
            y=yc(x)+o*half(x)+jit
            t=(x-x0)/(x1-x0)
            pskip=max(0,(t-(1-tail-0.05))/(tail+0.05))**2*dry
            if R.random()>pskip:
                if prev: d.line([(prev[0]*S,prev[1]*S),(x*S,y*S)],fill=255,width=int(w*S))
                prev=(x,y)
            else: prev=None
            x+=R.uniform(5,9)
    # fine streaks (dry lines inside the body)
    for k in range(int(N*0.12)):
        u=R.uniform(-0.9,0.9); sx=R.uniform(W*0.35,W*0.8); ex=sx+R.uniform(W*0.1,W*0.35)
        x=sx; prev=None
        while x<min(ex,x1):
            y=yc(x)+u*half(x)
            if prev: d.line([(prev[0]*S,prev[1]*S),(x*S,y*S)],fill=0,width=int(R.uniform(1,2.2)*S))
            prev=(x,y); x+=7
    im=im.filter(ImageFilter.GaussianBlur(1.3*S)).resize((W,H),Image.LANCZOS)
    im=im.point(lambda v: 0 if v<40 else min(255,int((v-40)*1.7)))
    return im
def rgba(mask):
    out=Image.new('RGBA',mask.size,(255,255,255,0)); out.putalpha(mask); return out
def uri(img):
    b=io.BytesIO(); img.save(b,'WEBP',quality=82,alpha_quality=88,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(), len(b.getvalue())
out={}; prev=[]
specs={'swipe_a':dict(seed=11,tail=0.13,dry=0.32),'swipe_b':dict(seed=23,wave=9,rise=14,tail=0.15,dry=0.32),'swipe_c':dict(seed=37,thick=0.68,tail=0.16,dry=0.34),
       'swipe_short':dict(seed=5,W=900,H=260,thick=0.76,tail=0.12,dry=0.3,N=220)}
for k,sp in specs.items():
    m=stroke(**sp); u,n=uri(rgba(m)); out[k]=u; prev.append((k,m)); print(k,m.size,round(n/1024),'KB')
for i,seed in enumerate((101,202,303)):
    m=stroke(seed,W=1300,H=240,thick=0.78,tail=0.22,wave=5,rise=4,N=240).transpose(Image.ROTATE_270)
    u,n=uri(rgba(m)); out['stroke_v%d'%(i+1)]=u; prev.append(('stroke_v%d'%(i+1),m)); print('stroke_v%d'%(i+1),m.size,round(n/1024),'KB')
json.dump(out,open(os.path.join(SP,'brush.json'),'w'))
# preview sheet
cols=[(229,0,65),(194,56,43),(242,162,168),(224,193,140),(246,213,13),(110,20,35),(237,230,184)]
sheet=Image.new('RGB',(1700,1500),'white'); y=20; x=20
for i,(k,m) in enumerate(prev):
    c=Image.new('RGB',m.size,cols[i%len(cols)]); bg=Image.new('RGB',m.size,'white' if i%2==0 else (20,14,16)); bg.paste(c,(0,0),m)
    t=bg.copy(); t.thumbnail((800,300) if m.size[0]>m.size[1] else (200,800))
    if m.size[0]>m.size[1]:
        sheet.paste(t,(x,y)); y+=t.size[1]+20
    else:
        sheet.paste(t,(900+ (i-4)*230, 20))
sheet.save(os.path.join(SP,'brush','sheet.jpg'),quality=80); print('sheet ok')
