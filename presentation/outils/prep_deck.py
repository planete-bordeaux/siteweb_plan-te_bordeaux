# Prépare les images de la présentation : recadrages (en px CSS sur captures DPR 2) + redimensionnement.
import json,os,sys
from PIL import Image
OUT=sys.argv[1]
S={
 # piste 1 · Pinceau (DA 20)
 'p1_hero':('c20/d_top.jpg',None,1770),'p1_b1':('c20/d_cave.jpg',None,1590),'p1_b2':('c20/d_vins.jpg',None,840),'p1_b3':('c20/d_agenda.jpg',None,840),
 'p1_c1':('c20/d_top.jpg',(880,150,1400,760),None),'p1_c2':('c20/d_recevoir_card.jpg',(796,126,1396,858),None),'p1_c3':('c20/d_ribbon.jpg',(0,230,1440,680),1720),
 'p1_d1':('c20/d_syndicat.jpg',None,1266),'p1_d2':('c20/d_capsules.jpg',None,1266),
 # piste 2 · Cartes postales (DA 07)
 'p2_hero':('c07/d_top.jpg',None,1770),'p2_b1':('c07/d_courrier.jpg',None,1590),'p2_b2':('c07/d_timbres.jpg',None,840),'p2_b3':('c07/d_dest.jpg',None,840),
 'p2_c1':('c07/d_top.jpg',(680,140,1340,660),None),'p2_c2':('c07/d_timbres.jpg',(230,300,1220,880),None),'p2_c3':('c07/d_reponse.jpg',(250,80,1190,545),None),
 'p2_d1':('c07/d_cave.jpg',None,1266),'p2_d2':('c07/d_avenir.jpg',None,1266),
 # piste 3 · Institution (DA 16)
 'p3_hero':('c16/d_top.jpg',None,1770),'p3_b1':('c16/d_horaires.jpg',None,1590),'p3_b2':('c16/d_maisons.jpg',None,840),'p3_b3':('c16/d_publics.jpg',None,840),
 'p3_c1':('c16/d_aujourdhui.jpg',(0,78,1440,330),1720),'p3_c2':('c16/d_horaires.jpg',(640,405,1400,890),None),'p3_c3':('c16/d_agenda.jpg',(40,420,1400,880),1720),
 'p3_d1':('c16/d_cave.jpg',None,1266),'p3_d2':('c16/d_syndicat.jpg',None,1266),
 # piste 4 · Assemblage (DA 15)
 'p4_hero':('c15/d_top.jpg',None,1770),'p4_b1':('c15/d_vins.jpg',None,1590),'p4_b2':('c15/d_cave.jpg',None,840),'p4_b3':('c15/d_maisons.jpg',None,840),
 'p4_c1':('c15/d_vins.jpg',(40,350,960,880),None),'p4_c2':('c15/d_venir.jpg',(720,200,1400,880),None),'p4_c3':('c15/d_top.jpg',(0,772,1440,900),1720),
 'p4_d1':('c15/d_syndicat.jpg',None,1266),'p4_d2':('c15/d_recevoir.jpg',None,1266),
 # téléphone (2 écrans seulement) + vignettes
 'm1':('c20/m_0.jpg',None,560),'m2':('c15/m_0.jpg',None,560),
}
for k in ['p1','p2','p3','p4']: S[k+'_th']=(S[k+'_hero'][0],None,860)
meta={}
for k,(src,box,w) in S.items():
    im=Image.open(src).convert('RGB')
    if box: im=im.crop(tuple(v*2 for v in box))
    if w and im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    elif not w and max(im.size)>1500:
        r=1500/max(im.size); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    f=os.path.join(OUT,k+'.jpg'); im.save(f,'JPEG',quality=84,optimize=True,progressive=True)
    meta[k]={'w':im.width,'h':im.height,'kb':round(os.path.getsize(f)/1024)}
json.dump(meta,open(os.path.join(OUT,'meta.json'),'w'),indent=0)
print(len(meta),'images',sum(v['kb'] for v in meta.values()),'KB')
