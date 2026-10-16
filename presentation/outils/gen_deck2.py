# Génère presentation/deck.html (21 slides 1920×1080) à partir de assets/meta.json
import json,re,sys,os
OUT=sys.argv[1]; M=json.load(open(os.path.join(OUT,'assets','meta.json')))
PBLOGO=open('logo_svg.html',encoding='utf-8').read()
NB=' '
def fr(s):
    s=re.sub(r' ([:;?!])',NB+r'\1',s); return s.replace('« ','«'+NB).replace(' »',NB+'»')
def ar(k): return M[k]['w']/M[k]['h']
TOTAL=22
P={
 1:dict(n='Pinceau',tag='Dans la famille de Bordeaux.com',col='#E50041',ink='#FFFFFF',sub='rgba(255,255,255,.86)',
   pitch="L’air de famille du site de l’interprofession, avec des signes propres à Planète Bordeaux : des coups de pinceau aux couleurs des quatre activités, et des horaires en forme d’autocollants qui changent en direct.",
   pal=["#FFFFFF","#140E10","#E50041","#E0C18C","#C2382B","#F2A2A8","#F6D50D"],typo='Schibsted Grotesk',
   bt="Une couleur par activité",bl="Chaque activité habite une section de sa couleur : rouge pour la Cave, beige pour le Syndicat, jaune pour les capsules, rosé pour les salles.",
   bc=["La Cave des Bordeaux, sur son rouge","Les dix vins en nuancier","L’agenda en magazine"],
   ct="Des détails utiles au visiteur",cl=["Les horaires ne se cherchent plus : chaque activité affiche un autocollant « ouvert » ou « fermé », à l’heure de Beychac, avec la prochaine ouverture.","Pour les salles, une fourchette de prix s’affiche dès qu’on choisit l’événement et le nombre de personnes."],
   cc=["Horaires en autocollants","Estimation immédiate","Photos à faire glisser"],cp=['','tr',''],
   dt="Le Syndicat et les capsules, chacun sa couleur",dc=[("Le Syndicat, sur le beige","Missions, pôles et chiffres clés, pour les producteurs adhérents."),("Le service capsules, sur le jaune","Horaires du comptoir, catalogue et accès direct.")]),
 2:dict(n='Cartes postales',tag='Bons baisers de Beychac',col='#EDE1CB',ink='#2A211C',sub='#4A3F37',
   pitch="La piste la plus insolite : le site s’écrit comme du courrier. Une pile de cartes postales à faire glisser, un « courrier du jour » pour les horaires, un carnet de timbres pour les vins, une carte-réponse pour les devis.",
   pal=["#EDE1CB","#FFFDF8","#2A211C","#234C8A","#E50041","#F2A2A8","#F6D50D","#E0C18C"],typo='Alfa Slab One, Caveat (manuscrite), Syne',
   bt="Tout s’écrit comme une correspondance",bl="Un ton chaleureux et personnel : dates manuscrites, cachets, timbres, mots en post-scriptum.",
   bc=["Qui est ouvert aujourd’hui ? Le courrier du jour","Le carnet de timbres : un timbre par vin","Trois publics, trois destinataires"],
   ct="Un site qu’on manipule",cl=["On fait glisser la carte du dessus, on la retourne pour lire le verso.","Les vins se collectionnent comme des timbres, et la demande de devis se remplit comme une carte-réponse."],
   cc=["La pile de cartes, recto et verso","Le carnet de timbres","La carte-réponse pour les devis"],
   dt="La Cave et l’agenda, en cartes",dc=[("La Cave des Bordeaux en carte postale","Offres, carte fidélité, devis mariage : en post-scriptum."),("Cartes à venir","Les prochains événements, et l’inscription aux deux lettres d’information.")]),
 3:dict(n='Institution',tag='La piste officielle',col='#F3F0EB',ink='#140E10',sub='#3B3230',
   pitch="Une page claire qui se lit comme un document bien tenu : le titre et les accès à gauche, une grande photographie à droite, puis les statuts du jour et la grille des horaires de la semaine.",
   pal=["#F3F0EB","#FBFAF7","#140E10","#E50041","#E0C18C","#C2382B","#F2A2A8","#F6D50D"],typo='Syne, Public Sans, Newsreader',
   bt="Les horaires au cœur de la page",bl="Deux entités, quatre activités, quatre horaires : tout tient sur une seule grille, lisible d’un coup d’œil.",
   bc=["La semaine en une grille","Deux entités, quatre activités","Trois publics, trois parcours"],
   ct="L’information du jour, toujours à jour",cl=["Un bandeau donne les quatre statuts du jour, calculés en direct.","L’agenda indique à qui s’adresse chaque rendez-vous, et s’ajoute au calendrier en un clic."],
   cc=["Aujourd’hui à Beychac","L’agenda, public par public"],cp=['above','above'],
   dt="La Cave et le Syndicat, présentés simplement",dc=[("La Cave des Bordeaux","500 références de producteurs adhérents, au prix producteur."),("Le Syndicat","Ses missions et ses pôles, au service des producteurs.")]),
 4:dict(n='Assemblage',tag='La plus proche d’un site fini',col='#140E10',ink='#FFFFFF',sub='rgba(255,255,255,.8)',
   pitch="Une piste photographique : de grandes images plein cadre, des sections sombres et claires qui alternent, et un bandeau d’horaires qui suit le visiteur. Les quatre points du logo s’allument quand l’activité est ouverte.",
   pal=["#140E10","#F3F0EB","#FBFAF7","#E50041","#E0C18C","#C2382B","#F2A2A8","#F6D50D"],typo='Syne, Archivo, Bodoni Moda',
   bt="La photographie porte chaque section",bl="Les photos passent en grand, sans filtre ni voile, et donnent le ton de chaque partie du site.",
   bc=["Dix vins, quatre couleurs","La Cave des Bordeaux","Quatre portes, un seul parking"],
   ct="Du caractère, sans perdre l’essentiel",cl=["Les noms des vins en italique, l’accès depuis Bordeaux sur une carte.","Les horaires des quatre activités restent visibles en haut de page, en direct."],
   cc=["Les dix vins, à faire défiler","Accès : RN 89, sortie 5","Les quatre activités, en direct"],cp=['tr','tl','above'],
   dt="Pour les producteurs comme pour le public",dc=[("Le Syndicat","Au service de ceux qui font le vin : missions, pôles, Confrérie."),("Recevoir à Beychac","Salles à louer, avec une estimation immédiate du budget.")]),
}

def img(k): return f'assets/{k}.jpg'
def frame(k,x,y,w,cap=None):
    h=round(w/ar(k)); c=f'<span class="cap">{fr(cap)}</span>' if cap else ''
    return f'<figure class="bw" style="left:{x}px;top:{y}px;width:{w}px"><div class="bar"><i></i><i></i><i></i><span>planete-bordeaux.fr</span></div><div class="sc"><img src="{img(k)}" style="height:{h}px">{c}</div></figure>',h+34
def tile(k,x,y,w,cap=None,pos=''):
    h=round(w/ar(k)); lab=''
    if cap and pos=='above': lab=f'<p class="lbl" style="left:{x}px;top:{y-34}px">{fr(cap)}</p>'; cap=None
    c=f'<span class="cap {pos}">{fr(cap)}</span>' if cap else ''
    return lab+f'<figure class="tl" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{img(k)}">{c}</figure>',h
def trident(side): return f'<svg viewBox="0 0 40 40" aria-hidden="true"><rect x="18" y="5" width="4" height="25" rx="1" fill="#2563EB"/><rect x="10" y="12" width="3" height="15" rx="1" fill="{side}"/><rect x="27" y="12" width="3" height="15" rx="1" fill="{side}"/></svg>'
def tri(dark,cls='tri'): return f'<div class="{cls}{" tri-d" if dark else ""}">{trident("#F8FAFC" if dark else "#0F172A")}<span><b>TRIAINA</b><i>SEO — GEO — Média</i></span></div>'
def foot(i,dark=False): return f'<div class="ft"><div class="ftl">{trident("#F8FAFC" if dark else "#0F172A")}<b>TRIAINA</b><em>Refonte du site de Planète Bordeaux</em></div><span class="pgn">{i:02d} / {TOTAL}</span></div>'
def kick(p): d=P[p]; return f'<div class="k"><i style="background:{d["col"] if d["col"] not in ("#F3F0EB","#EDE1CB") else "#9C8B78"}"></i>Piste {p} · {d["n"]}</div>'
S=[]
# 1 couverture
th=''.join(f'<div class="thumb" style="left:{96+n*442}px;top:640px;width:402px"><figure class="bw sm"><div class="bar"><i></i><i></i><i></i></div><div class="sc"><img src="{img(f"p{p}_th")}"></div></figure><p>Piste {p} · {P[p]["n"]}</p></div>' for n,p in enumerate([1,2,3,4]))
S.append(f'<section class="s navy cover">{tri(True)}<div class="client"><span>Pour</span><div class="pb">{PBLOGO}</div></div><p class="eyebrow">{fr("Refonte du site internet · Présentation aux élus · Septembre 2026")}</p><h1 class="disp"><span>Quatre directions</span><span class="bl">artistiques.</span></h1><p class="sub">{fr("Des pistes pour imaginer le futur site de Planète Bordeaux.")}</p>{th}</section>')
# 2 avant de commencer
cols=[("Sans brief","Nous sommes partis du lieu, de ses quatre activités et du site actuel. Aucune orientation n’avait été fixée : ce sont des pistes ouvertes, à discuter."),
      ("Construit sur mesure","Si nous travaillons ensemble, tout sera construit avec vous, à partir de zéro : structure, contenus, design et fonctions."),
      ("L’objectif","Vous montrer que Triaina peut prendre en charge la refonte de votre site, de la conception à la mise en ligne.")]
cl=''.join(f'<li><h3>{fr(a)}</h3><p>{fr(b)}</p></li>' for a,b in cols)
S.append(f'<section class="s navy brief"><p class="eyebrow">Avant de commencer</p><h2 class="disp"><span>Des pistes dessinées</span><span class="bl">sans brief.</span></h2><p class="lead">{fr("Ces quatre directions ont été imaginées sans brief, pour vous montrer ce que Triaina peut apporter à la refonte du site de Planète Bordeaux.")}</p><ul class="cols">{cl}</ul>{foot(2,True)}</section>')
# 3 un même site, quatre directions
rows=''.join(f'<li><b style="background:{P[p]["col"]}"></b><div><span class="pn">Piste {p}</span><span class="nm">{P[p]["n"]}</span><span class="tg">{fr(P[p]["tag"])}</span></div></li>' for p in [1,2,3,4])
feats=["Horaires des quatre activités, en direct","Recherche sur tout le site","Demande de devis en ligne pour les salles","Agenda des événements","Accès des producteurs adhérents","Version téléphone"]
fl=''.join(f'<li>{fr(f)}</li>' for f in feats)
S.append(f'<section class="s intro"><div class="k"><i style="background:#2563EB"></i>Les quatre pistes</div><h2 class="t" style="left:96px;top:150px;width:820px">Un même site, quatre directions</h2><p class="lead" style="left:96px;top:340px;width:740px">{fr("Chaque piste présente le même contenu : les quatre activités de Planète Bordeaux, leurs horaires en direct, les vins, l’agenda et l’accès des producteurs.")}</p><p class="lead" style="left:96px;top:510px;width:740px">{fr("Ce qui change d’une piste à l’autre : l’ambiance, les couleurs, la typographie, la mise en page et les animations.")}</p><ul class="plist">{rows}</ul><div class="feat"><p class="lb">Dans les quatre pistes</p><ul>{fl}</ul></div><p class="note">{fr("Maquettes de travail : textes, dates, prix et une partie des photos sont des exemples, à remplacer par les contenus de Planète Bordeaux.")}</p>{foot(3)}</section>')
i=4
for p in [1,2,3,4]:
    d=P[p]; dark=d['ink']=='#FFFFFF'
    sw=''.join(f'<i style="background:{c}"></i>' for c in d['pal'])
    f,_=frame(f'p{p}_hero',800,192,1060)
    S.append(f'<section class="s open"><div class="panel" style="background:{d["col"]};color:{d["ink"]}"><p class="pk" style="color:{d["sub"]}">Piste {p}</p><h2 class="nm">{d["n"]}</h2><p class="tag">{fr(d["tag"])}</p><p class="pitch" style="color:{d["sub"]}">{fr(d["pitch"])}</p><div class="spec" style="color:{d["sub"]}"><p class="lb">Couleurs</p><div class="sw{" swd" if dark else ""}">{sw}</div><p class="lb">Typographie</p><p class="ty" style="color:{d["ink"]}">{d["typo"]}</p></div></div>{f}<div class="ft ftr"><span class="pgn">{i:02d} / {TOTAL}</span></div></section>'); i+=1
    f1,h1=frame(f'p{p}_b1',96,214,1160,d['bc'][0]); f2,h2=frame(f'p{p}_b2',1296,214,528,d['bc'][1]); f3,_=frame(f'p{p}_b3',1296,214+h2+31,528,d['bc'][2])
    S.append(f'<section class="s">{kick(p)}<h2 class="t b" style="left:96px;top:92px;width:1150px">{fr(d["bt"])}</h2><p class="side" style="left:1296px;top:92px;width:528px">{fr(d["bl"])}</p>{f1}{f2}{f3}{foot(i)}</section>'); i+=1
    k1,k2,k3=f'p{p}_c1',f'p{p}_c2',f'p{p}_c3'; G=32; cp=d.get('cp',['','','']); t3=''
    if p in (1,2):   # rangée de deux + une large dessous
        a=ar(k1)+ar(k2); h1=(900-G-G/ar(k3))/(1+a/ar(k3)); W=round(a*h1+G); h1=round(h1)
        x0=640+round((1184-W)/2); y0=90+round((910-(h1+G+W/ar(k3)))/2); w1=round(ar(k1)*h1)
        t1,_=tile(k1,x0,y0,w1,d['cc'][0],cp[0]); t2,_=tile(k2,x0+w1+G,y0,W-w1-G,d['cc'][1],cp[1]); t3,_=tile(k3,x0,y0+h1+G,W,d['cc'][2],cp[2])
    elif p==3:       # deux larges empilées : bandeau du jour + agenda
        L=34; W=1184; hb=round(W/ar(k1)); ha=round(W/ar(k3)); y0=90+round((910-(L+hb+G+L+ha))/2); x0=640
        t1,_=tile(k1,x0,y0+L,W,d['cc'][0],cp[0]); t2,_=tile(k3,x0,y0+L+hb+G+L,W,d['cc'][1],cp[1])
    else:            # deux dessus + une large dessous
        L=34; W=1184; h1=round((W-G)/(ar(k1)+ar(k2))); hb=round(W/ar(k3)); y0=90+round((910-(h1+G+L+hb))/2); x0=640; w1=round(ar(k1)*h1)
        t1,_=tile(k1,x0,y0,w1,d['cc'][0],cp[0]); t2,_=tile(k2,x0+w1+G,y0,W-w1-G,d['cc'][1],cp[1]); t3,_=tile(k3,x0,y0+h1+G+L,W,d['cc'][2],cp[2])
    paras=''.join(f'<p>{fr(x)}</p>' for x in d['cl'])
    S.append(f'<section class="s">{kick(p)}<div class="ccol"><h2 class="t2">{fr(d["ct"])}</h2>{paras}</div>{t1}{t2}{t3}{foot(i)}</section>'); i+=1
    # D : deux écrans
    f1,h1=frame(f'p{p}_d1',96,236,840); f2,_=frame(f'p{p}_d2',984,236,840)
    caps=''.join(f'<div class="dcap" style="left:{x}px;top:{236+h1+26}px"><b>{fr(a)}</b><span>{fr(b)}</span></div>' for x,(a,b) in zip([96,984],d['dc']))
    S.append(f'<section class="s">{kick(p)}<h2 class="t one" style="left:96px;top:92px;width:1728px">{fr(d["dt"])}</h2>{f1}{f2}{caps}{foot(i)}</section>'); i+=1
# téléphone
ph=''.join(f'<figure class="ph" style="left:{x}px;top:112px"><div class="scr"><img src="{img(k)}"></div><figcaption>Piste {p} · {P[p]["n"]}</figcaption></figure>' for x,k,p in [(1010,'m1',1),(1440,'m2',4)])
S.append(f'<section class="s"><div class="k"><i style="background:#2563EB"></i>Sur téléphone</div><h2 class="t" style="left:96px;top:200px;width:760px">Et sur téléphone</h2><p class="lead" style="left:96px;top:330px;width:700px">{fr("Les quatre pistes sont conçues pour le téléphone autant que pour l’ordinateur : même contenu, horaires en direct, menus et boutons faits pour le pouce.")}</p><p class="lead" style="left:96px;top:540px;width:700px">{fr("Ici, deux pistes au format d’un smartphone : la page s’empile, rien n’est coupé.")}</p>{ph}{foot(i)}</section>'); i+=1
# comparatif
C={1:("Famille Bordeaux.com, une couleur par activité","Claire, fond blanc","Vivant : pinceaux, autocollants"),
   2:("Insolite et chaleureux, tout en courrier","Papier crème, écriture manuscrite","Cartes à manipuler, timbres"),
   3:("Officiel et lisible, les horaires au centre","Claire, papier et encre","Discret : la ligne de l’heure avance"),
   4:("Photographique, la plus proche d’un site fini","Sombre et clair en alternance","Soutenu : vins qui défilent, logo vivant")}
cc=''
for n,p in enumerate([1,2,3,4]):
    x=96+n*(402+40); e,a,m=C[p]
    cc+=f'<div class="cmp" style="left:{x}px"><figure class="bw sm"><div class="bar"><i></i><i></i><i></i></div><div class="sc"><img src="{img(f"p{p}_th")}"></div></figure><p class="pn">Piste {p}</p><h3>{P[p]["n"]}</h3><dl><dt>Esprit</dt><dd>{fr(e)}</dd><dt>Ambiance</dt><dd>{fr(a)}</dd><dt>Mouvement</dt><dd>{fr(m)}</dd><dt>Typographie</dt><dd>{P[p]["typo"]}</dd></dl></div>'
S.append(f'<section class="s"><div class="k"><i style="background:#2563EB"></i>Comparatif</div><h2 class="t one" style="left:96px;top:92px;width:1728px">Les quatre pistes, côte à côte</h2>{cc}{foot(i)}</section>'); i+=1
# conclusion
S.append(f'<section class="s navy close"><p class="eyebrow">La suite</p><h2 class="disp"><span>Ravis de travailler</span><span class="bl">avec vous.</span></h2><p class="lead">{fr("Nous serions ravis de travailler avec vous sur la refonte de votre site internet, en l’alliant à notre expertise SEO et GEO.")}</p>{tri(True)}<p class="url">triaina.fr</p></section>')
assert len(S)==TOTAL,len(S)
CSS=open('deck2.css',encoding='utf-8').read()
html=f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Triaina · Planète Bordeaux · Quatre pistes</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=Manrope:wght@300;400;500;600;700;800&display=swap">
<style>{{CSS}}</style></head><body>{{"".join(S)}}</body></html>"""
html=html.replace('{CSS}',CSS).replace('{"".join(S)}',"".join(S))
open(os.path.join(OUT,'deck.html'),'w',encoding='utf-8').write(html); print('deck.html',len(S),'slides')
