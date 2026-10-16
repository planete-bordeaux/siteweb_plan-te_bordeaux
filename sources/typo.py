# Remplace Syne/Onest dans DA 20 par une famille donnée. usage: typo.py <variante> <sortie_head>
import sys,re
V={
 'schibsted':('family=Schibsted+Grotesk:wght@400;500;600;700;800','"Schibsted Grotesk",system-ui,sans-serif','"Schibsted Grotesk",system-ui,sans-serif'),
 'archivo':('family=Archivo:wght@400;500;600;700;800','"Archivo",system-ui,sans-serif','"Archivo",system-ui,sans-serif'),
 'albert':('family=Albert+Sans:wght@400;500;600;700;800','"Albert Sans",system-ui,sans-serif','"Albert Sans",system-ui,sans-serif'),
}
name,out=sys.argv[1],sys.argv[2]; link,fd,ft=V[name]
h=open('da20_head.ribbon.html',encoding='utf-8').read()
def sub(old,new,n=1):
    global h
    c=h.count(old); assert c==n,(old[:60],c); h=h.replace(old,new)
sub('family=Syne:wght@500;600;700;800&family=Onest:wght@400;500;600',link)
h=h.replace('font-family:"Syne",sans-serif','font-family:var(--fd)')
h=h.replace('font-family:"Onest",system-ui,sans-serif','font-family:var(--ft)').replace('font-family:"Onest",sans-serif','font-family:var(--ft)')
assert 'Syne' not in h and 'Onest' not in h
sub(':root{\n',':root{\n --fd:'+fd+';--ft:'+ft+';\n')
sub('h1,h2,h3,h4{margin:0;font-family:var(--fd);font-weight:700;line-height:.95;letter-spacing:-.02em;','h1,h2,h3,h4{margin:0;font-family:var(--fd);font-weight:700;line-height:1;letter-spacing:-.025em;')
sub('.t2{font-size:clamp(36px,4.7vw,70px);text-transform:uppercase;letter-spacing:-.018em;line-height:.95}','.t2{font-size:clamp(36px,4.6vw,68px);letter-spacing:-.032em;line-height:1}')
sub('.hero h1{font-size:clamp(42px,5.6vw,82px);text-transform:uppercase;letter-spacing:-.022em;line-height:.92}','.hero h1{font-size:clamp(44px,6vw,90px);letter-spacing:-.038em;line-height:.98}')
sub('.mai h3{margin-top:26px;font-size:clamp(21px,1.8vw,26px);text-transform:uppercase;letter-spacing:-.01em;line-height:1}','.mai h3{margin-top:26px;font-size:clamp(22px,1.9vw,28px);letter-spacing:-.02em;line-height:1.08}')
h=re.sub(r'(\.search input\{[^}]*?);text-transform:uppercase',r'\1',h,count=1)
sub('  .hero h1{font-size:clamp(29px,8.8vw,46px);letter-spacing:-.02em}','  .hero h1{font-size:clamp(34px,10vw,50px);letter-spacing:-.034em}')
# SENTENCE : les grands intertitres passent en minuscules, les petites étiquettes restent en capitales
for sel in ['.know h3{font-size:clamp(24px,2vw,30px);text-transform:uppercase}','.dev h3{font-size:clamp(24px,2.3vw,32px);text-transform:uppercase;','.pub h3{margin-top:24px;font-size:clamp(24px,2.2vw,32px);text-transform:uppercase}','.let h3{font-size:clamp(26px,2.5vw,36px);text-transform:uppercase;','.fiche h3{font-size:2.2rem;text-transform:uppercase;']:
    sub(sel,sel.replace('text-transform:uppercase','letter-spacing:-.022em'))
open(out,'w',encoding='utf-8').write(h); print('head',name,'ok')
