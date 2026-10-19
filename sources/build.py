import json,re,sys,os
SP=os.path.dirname(os.path.abspath(__file__))
IM=json.load(open(os.path.join(SP,'images.json')))
LOGO=open(os.path.join(SP,'logo_svg.html')).read()
GI=json.load(open(os.path.join(SP,'gironde.json')))
SH=open(os.path.join(SP,'shared.js')).read()
BR=json.load(open(os.path.join(SP,'brush.json'))) if os.path.exists(os.path.join(SP,'brush.json')) else {}
# Photos et visuels du client (Drive du 19 octobre 2026), en versions web : clés « c_… »
CI=os.path.join(SP,'images_client.json')
if os.path.exists(CI): IM.update(json.load(open(CI)))
# Police d'accent de la charte (EDO SZ), embarquée en data URI : {{EDO_FONT_FACE}}
EDO=os.path.join(SP,'edo_font_face.css')
EDO_CSS=open(EDO).read() if os.path.exists(EDO) else ''
def build(src,dst):
    s=open(os.path.join(SP,src),encoding='utf-8').read()
    s=s.replace('{{SHARED_JS}}','<script>'+SH+'</script>')
    s=s.replace('{{LOGO_SVG}}',LOGO)
    s=s.replace('{{EDO_FONT_FACE}}',EDO_CSS)
    s=s.replace('{{GIRONDE_PATHS}}',GI['paths']).replace('{{GIRONDE_VB}}',GI['vb'])
    miss=set()
    def img(m):
        k=m.group(1)
        if k in IM: return IM[k]['uri']
        if k in BR: return BR[k]
        miss.add(k); return ''
    s=re.sub(r'\{\{(?:IMG|BRUSH):([a-z_0-9]+)\}\}',img,s)
    if miss: print('MISSING:',sorted(miss))
    open(os.path.join(SP,dst),'w',encoding='utf-8').write(s)
    print(dst,round(len(s)/1024),'KB · placeholders left:',s.count('{{'))
if __name__=='__main__': build(sys.argv[1],sys.argv[2])
