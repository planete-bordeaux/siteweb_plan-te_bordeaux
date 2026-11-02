# Copie complète du site actuel www.planete-bordeaux.fr (ou d'un autre hôte : CRAWL_BASE=https://pro.planete-bordeaux.fr) (HTML brut), pour la recopie iso SEO.
# Part des sitemaps FR + EN, puis suit tous les liens internes.
# Sortie : ressources-client/site-actuel/html/<hash>.html + index.json (url -> fichier, statut, redirection)
import urllib.request, urllib.parse, re, json, os, sys, hashlib, threading, queue, time
BASE=os.environ.get('CRAWL_BASE','https://www.planete-bordeaux.fr')
OUT=sys.argv[1]
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'}
SKIP=re.compile(r'/(wp-content|wp-includes|wp-json|wp-admin|feed|comments/feed|xmlrpc)|\.(jpe?g|png|gif|webp|svg|pdf|zip|docx?|xlsx?|pptx?|mp4|mp3|ico|css|js|xml)$|/\?|\?s=|/page/\d+/?$|replytocom|/embed/?$|#',re.I)
HOSTS=(urllib.parse.urlsplit(BASE).netloc,)+(('planete-bordeaux.fr',) if 'www.' in BASE else ())
idx={}; lock=threading.Lock(); q=queue.Queue(); seen=set()
def norm(u):
    u=urllib.parse.urljoin(BASE+'/',u.strip())
    p=urllib.parse.urlsplit(u)
    if p.netloc not in HOSTS: return None
    path=re.sub(r'/{2,}','/',p.path) or '/'
    if path!='/' and path.endswith('/'): path=path[:-1]
    q=p.query
    # on garde les pages de liste paginées et les filtres d'actualités (ft=)
    if q and not re.match(r'^(ft=\d+(&fs=)?|paged=\d+)$',q): q=''
    return BASE+path+('?'+q if q else '')
def add(u):
    n=norm(u)
    if not n: return
    path=n[len(BASE):]
    if SKIP.search(path.split('?')[0]) and not re.search(r'/page/\d+$',path): return
    with lock:
        if n in seen: return
        seen.add(n)
    q.put(n)
def fetch(u):
    req=urllib.request.Request(u,headers=UA)
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**k): return None
    op=urllib.request.build_opener(NoRedir)
    for t in range(3):
        try:
            r=op.open(req,timeout=40); return r.status,r.read(),None
        except urllib.error.HTTPError as e:
            if e.code in (301,302,303,307,308): return e.code,b'',e.headers.get('Location')
            return e.code,b'',None
        except Exception as e:
            time.sleep(2)
    return 0,b'',None
def worker():
    while True:
        u=q.get()
        try:
            st,body,loc=fetch(u)
            h=hashlib.md5(u.encode()).hexdigest()[:16]
            rec={'status':st}
            if loc: rec['location']=urllib.parse.urljoin(u,loc); add(loc)
            if st==200 and body:
                open(os.path.join(OUT,'html',h+'.html'),'wb').write(body); rec['file']=h+'.html'
                txt=body.decode('utf-8','replace')
                for m in re.finditer(r'href=["\']([^"\'#]+)',txt): add(m.group(1))
                # pagination des listes
                for m in re.finditer(r'href=["\']([^"\']*/page/\d+/?)["\']',txt): add(m.group(1))
            with lock: idx[u]=rec
        finally: q.task_done()
for f in sys.argv[2:]:
    for l in open(f):
        u=l.strip().split('\t')[-1]
        if u.startswith('http'): add(u)
for p in (['/','/en','/actualites','/agenda','/accords-mets-vins','/vies-vignerons','/cepages','/millesimes','/contact','/en/actualites','/en/agenda','/en/accords-mets-vins'] if 'www.' in BASE else ['/']): add(BASE+p)
for i in range(12): threading.Thread(target=worker,daemon=True).start()
last=0
while True:
    time.sleep(5)
    with lock: n=len(idx); s=len(seen)
    print(f'{n}/{s}',flush=True)
    if q.unfinished_tasks==0: break
q.join()
json.dump(idx,open(os.path.join(OUT,'index.json'),'w'),indent=0,ensure_ascii=False)
print('fini',len(idx))
