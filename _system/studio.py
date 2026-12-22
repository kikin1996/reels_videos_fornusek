"""python studio.py <slozka> [--bez-okna] - studio v prohlizeci: 1 Strih, 2 Storyboard, 3 Video a poznamky, 4 Zvuky. Bezi, dokud ho nekdo neukonci.
python studio.py <slozka> --cekej - ceka na dalsi zpravu od uzivatele ze studia, vypise ji (JSON) a skonci. Poustet na pozadi."""
import sys,os,json,re,http.server,urllib.parse,webbrowser,subprocess as sp,threading,time,zlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cesty import PY,utf8; from stav import cti,pis,stav,nastav,udalost,cekej; utf8()
P=os.path.abspath(sys.argv[1]); os.chdir(P); ZAMEK=threading.Lock(); NAVRH={}
if '--cekej' in sys.argv: cekej(P); sys.exit()
MAX_TELO=5_000_000
def vzorky():
    """vzorky z receptu a cela knihovna"""
    src=open(H+'/zvuk.py',encoding='utf-8').read(); src=src[src.index('RECEPTY={'):src.index('_n=int(.9*SR)')]; pou={}
    for m in re.finditer(r"^ '(\w+)':lambda:(.*)$",src,re.M):
        for v in re.findall(r"vz\((?:str\(rng\.choice\(\[([^\]]+)\]\)\)|'([\w-]+)')",m[2]):
            for n in re.findall(r"[\w-]+",v[0] or v[1]): pou.setdefault(n,[]).append(m[1])
    kn=sorted(f[:-4] for f in os.listdir(H+'/sfx') if f.endswith('.wav')) if os.path.isdir(H+'/sfx') else []; return dict(pouzite=pou,knihovna=kn)
def data():
    L=cti('.cache/prepis.json',{}); J=cti('strih.json'); B=cti('.cache/storyboard/board.json',[]); V=cti('.cache/kontrola/info.json'); f='.cache/kontrola/nahled.mp4'
    if os.path.exists('.cache/kontrola/nahled.mp4') and V: V=dict(V,url=f'/soubor/{f}?{os.path.getmtime(f):.0f}',zvuky=cti('.cache/kontrola/zvuky.json',[]),upravy=cti('zvuky_upravy.json',{}),poznamky=cti('poznamky.json',[]))
    else: V=None
    return dict(vzhled=vzhled_data(),ulozene=ulozene(),ulozeny=cti('ulozeny_styl.json'),projekt=os.path.basename(P),stav=stav(P),klipy={k:dict(slova=v['slova'],url='/soubor/'+urllib.parse.quote(f'.cache/proxy/{k}.mp4'),hlas=cti(f'.cache/proxy/{k}.json',[])) for k,v in L.items()},
        strih=J,board=[dict(b,snimky=['/soubor/'+urllib.parse.quote(s) for s in b['snimky']]) for b in B],odpovedi=cti('storyboard.json',{}),video=V,zvuky=dict(vzorky(),vyber={'ne':[],'nahrady':{},**cti(H+'/zvuky_vyber.json',{})}))
US=os.path.dirname(H)+'/ulozene_styly'
def ulozene():
    """styly z internetu: ulozene_styly/<id>/styl.json + snimky (uklada uloz_styl.py)"""
    o=[]
    for d in sorted(os.listdir(US)) if os.path.isdir(US) else []:
        s=cti(f'{US}/{d}/styl.json')
        if s: o.append(dict({k:s.get(k) for k in('nazev','popis','rozbor','postup','titul','autor','url')},id=d,snimky=[f'/ulozene/{d}/{f}' for f in s.get('snimky',[])]))
    return o
def vzhled_data():
    import vzhledy as v
    if not os.path.exists('plan.py') or 'vzhled()' not in open('plan.py',encoding='utf-8').read(): return None
    return dict(styly={k:dict(nazev=x['nazev'],popis=x['popis']) for k,x in v.STYLY.items()},palety=v.PALETY,prechody=v.PRECHODY,hustota=v.HUSTOTA,broll=v.BROLL,volba=cti('vzhled.json') or v.VYCHOZI,ulozeno=os.path.exists('vzhled.json'),nahledy=nahledy())
def nahledy():
    """hotove ukazky: styl|paleta -> video"""
    import vzhledy as v
    o={}
    for s in v.STYLY:
        for p in v.PALETY:
            f=v.hotovo(P,dict(styl=s,paleta=p))
            if f: o[f'{s}|{p}']='/soubor/'+f
    return o
BEZI={}
def udelej_nahled(d):
    """ukazka pro zvolenou kombinaci; kdyz neni hotova, spusti se render a stranka se zepta znovu"""
    import vzhledy as v
    d=v.over(d); f=v.hotovo(P,d); k=v.klic(P,d)
    if f: BEZI.pop(k,None); return dict(url='/soubor/'+f)
    p=BEZI.get(k)
    if p and p.poll() is not None: BEZI.pop(k); raise ValueError('Náhled se nepovedl vyrenderovat. Napiš to Claudovi.')
    if not p:
        for q in BEZI.values(): q.poll() is None and q.terminate()  # plati jen posledni volba
        BEZI.clear(); BEZI[k]=sp.Popen([PY,H+'/vzhledy.py','nahled',P,json.dumps(d)],stdout=sp.DEVNULL,stderr=open('.cache/nahled_chyba.txt','w'))
    return dict(ceka=1)
def verze():
    """otisk souboru, ktere meni Claude: stranka se podle nej sama obnovi"""
    return zlib.crc32(repr([(f,os.path.getmtime(f)) for f in('strih.json','.cache/storyboard/board.json','.cache/kontrola/info.json','.cache/prepis.json','vzhled.json','plan.py','ulozeny_styl.json',US) if os.path.exists(f)]+[stav(P),len([f for f in os.listdir('.cache/vzhled') if f.endswith('.mp4')]) if os.path.isdir('.cache/vzhled') else 0]).encode())
def over_strih(d):
    K=cti('.cache/prepis.json',{}); n=lambda ks:[dict(klip=k['klip'],od=round(float(k['od']),3),do=round(float(k['do']),3),**({'prechod':'svih'} if k.get('prechod') else {}),**({'hook':1} if k.get('hook') else {})) for k in ks]
    J=dict(kusy=n(d['kusy']),hooky={str(int(h)):n(v) for h,v in d.get('hooky',{}).items()})
    for k in J['kusy']+sum(J['hooky'].values(),[]):
        if k['klip'] not in K or not 0<=k['od']<k['do']: raise ValueError('neplatny kus strihu')
    if not J['kusy']: raise ValueError('strih je prazdny')
    return J
def akce(p,d):
    if p=='/strih':
        J=over_strih(d); zm=J!=cti('strih.json'); pis('strih.json',J); S=nastav(P,strih='schvaleno' if d.get('schvalit') else 'ceka')
        if d.get('schvalit'): udalost(P,krok='strih',akce='schvaleno',zmeneno=zm,delka=round(sum(k['do']-k['od'] for k in J['kusy']),2))
        return dict(stav=S)
    if p=='/storyboard':
        B={b['nazev']:b for b in cti('.cache/storyboard/board.json',[])}; A={n:dict(stav=a.get('stav') if a.get('stav') in('ok','uprav','jinak') else '',text=str(a.get('text',''))[:2000],otisk=B[n]['otisk']) for n,a in d['odpovedi'].items() if n in B}; pis('storyboard.json',{**cti('storyboard.json',{}),**A})
        if d.get('odeslat'):
            chybi=[b['id'] for n,b in B.items() if not A.get(n,{}).get('stav')]
            if chybi: raise ValueError('bez odpovědi: '+', '.join(chybi))
            ok=bool(B) and all(a['stav']=='ok' for a in A.values()); nastav(P,storyboard='schvaleno' if ok else 'pripominky'); udalost(P,krok='storyboard',akce='schvaleno' if ok else 'pripominky',beaty=[dict(id=B[n]['id'],nazev=n,chce={'uprav':'uprava podle textu','jinak':'uplne jiny napad'}[a['stav']],text=a['text']) for n,a in A.items() if a['stav']!='ok'])
        return dict(stav=stav(P))
    if p=='/vzhled-nahled': return udelej_nahled(d)
    if p=='/vzhled':
        import vzhledy as v
        x=v.over(d); pis('vzhled.json',x); os.path.exists('ulozeny_styl.json') and os.remove('ulozeny_styl.json'); S=nastav(P,styl='schvaleno',storyboard='ceka'); udalost(P,krok='styl',akce='zvoleno',volba=x); return dict(stav=S)
    if p=='/ulozeny-styl':
        s=next((x for x in ulozene() if x['id']==d.get('id')),None)
        if not s: raise ValueError('tenhle styl ve složce není')
        x=dict(id=s['id'],nazev=s['nazev'],poznamka=str(d.get('poznamka') or '')[:3000]); pis('ulozeny_styl.json',x); S=nastav(P,styl='pripominky'); udalost(P,krok='styl',akce='ulozeny styl',slozka=f"ulozene_styly/{s['id']}",**x); return dict(stav=S)
    if p=='/poznamky':
        pis('poznamky.json',d['poznamky'])
        if d.get('odeslat'): nastav(P,video='pripominky'); udalost(P,krok='video',akce='poznamky',poznamky=[x for x in d['poznamky'] if not x.get('hotovo')])
        return dict(stav=stav(P))
    if p=='/video-ok':
        if [x for x in cti('poznamky.json',[]) if not x.get('hotovo')]: raise ValueError('Zbývají nevyřízené poznámky. Označ je jako hotové, nebo je pošli.')
        nastav(P,video='schvaleno'); udalost(P,krok='video',akce='schvaleno'); return dict(stav=stav(P))
    if p=='/zvuk-uprava':
        pis('zvuky_upravy.json',{str(k):{**({'ne':1} if v.get('ne') else {}),**({'db':max(-24,min(12,float(v['db'])))} if v.get('db') else {})} for k,v in d['upravy'].items() if v.get('ne') or v.get('db')}); udalost(P,krok='zvuk',akce='prepocitat') if d.get('odeslat') else None; return {}
    if p=='/zvuk-vyber':
        kn=set(vzorky()['knihovna']); pis(H+'/zvuky_vyber.json',dict(ne=[x for x in d['ne'] if x in kn],nahrady={k:v for k,v in d['nahrady'].items() if v in kn and v!=k})); return {}
    if p=='/texty':  # podrobne ladeni textu: puvodni stranka navrh.py
        with ZAMEK:
            if not NAVRH or NAVRH['p'].poll() is not None:
                if not os.path.exists('plan.json'): raise ValueError('nejdřív musí být storyboard')
                q=sp.Popen([PY,H+'/navrh.py',P],stdout=sp.PIPE,stderr=sp.DEVNULL,text=True,encoding='utf-8',env={**os.environ,'NAVRH_BEZ_OKNA':'1','PYTHONUTF8':'1'}); u=''
                for l in q.stdout:
                    if l.startswith('STRANKA'): u=l.split()[1]; break
                if not u: raise ValueError('stránka s texty se nespustila')
                NAVRH.update(p=q,url=u)
                def hlidej():
                    for l in q.stdout:
                        if l.startswith('ULOZENO'): udalost(P,krok='texty',akce='ulozeno')
                threading.Thread(target=hlidej,daemon=True).start()
        return dict(url=NAVRH['url'])
    raise KeyError(p)
class Hd(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def posli(s,b,typ,kod=200,**h):
        s.send_response(kod); s.send_header('Content-Type',typ); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store')
        for k,v in h.items(): s.send_header(k.replace('_','-'),v)
        s.end_headers(); s.wfile.write(b)
    def js(s,d,kod=200): s.posli(json.dumps(d,ensure_ascii=False).encode(),'application/json; charset=utf-8',kod)
    def muj(s): return s.headers.get('Host') in(f'127.0.0.1:{PORT}',f'localhost:{PORT}')  # jen tahle stranka, ne cizi weby
    def soubor(s,koren,rel):
        f=os.path.realpath(os.path.join(koren,rel)); typ={'.mp4':'video/mp4','.jpg':'image/jpeg','.wav':'audio/wav','.ttf':'font/ttf'}.get(os.path.splitext(f)[1].lower())
        if not typ or not f.startswith(os.path.realpath(koren)+os.sep) or not os.path.isfile(f): return s.js({'chyba':'nenalezeno'},404)
        n=os.path.getsize(f); m=re.match(r'bytes=(\d*)-(\d*)$',s.headers.get('Range') or ''); a,b=0,n-1
        if m and (m[1] or m[2]): a,b=(int(m[1]),int(m[2] or n-1)) if m[1] else (max(0,n-int(m[2])),n-1); b=min(b,n-1)
        if a>b: return s.posli(b'','text/plain',416,Content_Range=f'bytes */{n}')
        s.send_response(206 if m else 200); s.send_header('Content-Type',typ); s.send_header('Accept-Ranges','bytes'); s.send_header('Content-Length',str(b-a+1)); s.send_header('Cache-Control','no-cache')
        if m: s.send_header('Content-Range',f'bytes {a}-{b}/{n}')
        s.end_headers()
        with open(f,'rb') as q:
            q.seek(a); z=b-a+1
            while z>0:
                x=q.read(min(z,1<<18))
                if not x: break
                s.wfile.write(x); z-=len(x)
    def do_GET(s):
        if not s.muj(): return s.js({'chyba':'cizi adresa'},403)
        p=urllib.parse.unquote(s.path.split('?')[0])
        try:
            if p=='/': return s.posli(open(H+'/studio.html','rb').read(),'text/html; charset=utf-8')
            if p=='/favicon.ico': return s.posli(b'','image/x-icon',204)
            if p=='/data': return s.js(dict(data(),verze=verze()))
            if p=='/verze': return s.js(dict(verze=verze(),prubeh=cti('.cache/prubeh.json'),prubeh_stari=time.time()-os.path.getmtime('.cache/prubeh.json') if os.path.exists('.cache/prubeh.json') else None))
            if p.startswith('/soubor/'): return s.soubor(P+'/.cache',p[8:].removeprefix('.cache/'))
            if p.startswith('/ulozene/'): return s.soubor(US,p[9:])
            if p.startswith('/sfx/'): return s.soubor(H+'/sfx',p[5:])
            if p.startswith('/font/'): return s.soubor(H+'/fonty',p[6:])
            s.js({'chyba':'nenalezeno'},404)
        except (BrokenPipeError,ConnectionResetError): pass
    def do_POST(s):
        n=int(s.headers.get('Content-Length') or 0)
        if not s.muj() or 'application/json' not in (s.headers.get('Content-Type') or '') or n>MAX_TELO: s.close_connection=True; return s.js({'chyba':'odmitnuto'},403)
        try:
            d=json.loads(s.rfile.read(n))
            if s.path=='/texty': return s.js(akce(s.path,d))
            with ZAMEK: r=akce(s.path,d)
            s.js(dict(r,verze=verze()))
        except (ValueError,KeyError,TypeError) as x: s.js({'chyba':str(x)},400)
class Srv(http.server.ThreadingHTTPServer): daemon_threads=True; allow_reuse_address=os.name!='nt'
PORT=8700+zlib.crc32(P.encode())%200
for _ in range(50):
    try: srv=Srv(('127.0.0.1',PORT),Hd); break
    except OSError: PORT+=1
url=f'http://127.0.0.1:{PORT}/'; print('STUDIO',url,flush=True)
if '--bez-okna' not in sys.argv: webbrowser.open(url)
try: srv.serve_forever()
except KeyboardInterrupt: pass
