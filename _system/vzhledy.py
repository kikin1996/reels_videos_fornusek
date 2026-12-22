"""Styly a barevne palety. V plan.py: from styl import *; from vzhledy import vzhled; V=vzhled()  -> V.hook, V.slovo, V.titulky, V.scena, V.karta, V.prechod, V.jmenovka
Volba uzivatele ze studia: vzhled.json {styl, paleta nebo barvy{bg,akc,druha,text}, prechod, hustota, broll, poznamka}.
python vzhledy.py nahled <slozka> '<volba json>'  - kratka ukazka z planu   |   python vzhledy.py vse <slozka>  - ukazky vsech stylu a palet"""
import sys,os,json,hashlib,time,subprocess as sp
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from scena import mix,svit
from stav import cti,pis
PALETY={
 'zlata':dict(nazev='Půlnoc a zlatá',bg='#10182b',bg2='#1d2c50',akc='#ffc62e',druha='#5bb8ff',text='#ffffff',naakc='#10182b'),
 'vinova':dict(nazev='Vínová a krémová',bg='#5f0d1c',bg2='#861b31',akc='#f5dfae',druha='#ff8160',text='#fff6e6',naakc='#5a0c19'),
 'lesni':dict(nazev='Lesní a limetka',bg='#0f3b2e',bg2='#185a46',akc='#c3f266',druha='#ffd9a0',text='#ffffff',naakc='#0f3b2e'),
 'koral':dict(nazev='Krémová a korálová',bg='#f4ecdc',bg2='#e6d8bb',akc='#f0523d',druha='#1f5f78',text='#1d1b19',naakc='#ffffff'),
 'fialova':dict(nazev='Fialová a růžová',bg='#23104a',bg2='#3f1d82',akc='#ff6db0',druha='#7ce7ff',text='#ffffff',naakc='#23104a'),
 'cerna':dict(nazev='Černá a červená',bg='#121214',bg2='#2b2b30',akc='#ff4136',druha='#f1efe9',text='#ffffff',naakc='#ffffff')}
STYLY={
 'typo':dict(nazev='Čistá typografie',popis='Velká tučná písmena, plné barvy, klid. Finanční reels.',kresba='plna',pismo='inter',prechody=['pruhy','kruh'],sablona='tracking'),
 'kolaz':dict(nazev='Papírová koláž',popis='Trhaný papír, vystřihovánky, trhaný pohyb jako stop-motion.',kresba='papir',pismo='serif',prechody=['papir'],sablona='slide'),
 'neon':dict(nazev='Neon',popis='Svítící linky, mřížka, tmavé pozadí, světelné přechody.',kresba='neon',pismo='poppins',prechody=['svetlo'],sablona='flicker'),
 'luxe':dict(nazev='Luxusní sklo',popis='Elegantní patkové písmo, lesklé plochy, měkká světla.',kresba='sklo',pismo='serif',prechody=['rozostreni','svetlo'],sablona='shine'),
 'plakat':dict(nazev='Plakát',popis='Obří úzká písmena, černé obrysy, paprsky, komiksová energie.',kresba='blok',pismo='anton',prechody=['bloky','pruhy'],sablona='slide')}
PRECHODY={'auto':'Podle stylu','pruhy':'Pruhy','papir':'Trhaný papír','kruh':'Kruh','bloky':'Bloky','svetlo':'Světlo','rozostreni':'Rozostření','vir':'Vír'}
HUSTOTA={'mene':'Méně','stredne':'Středně','hodne':'Hodně'}
BROLL={'kreslene':'Animované kresby ve zvoleném stylu','skutecne':'Skutečné záběry','oboji':'Obojí'}
VYCHOZI=dict(styl='typo',paleta='zlata',prechod='auto',hustota='stredne',broll='kreslene')
DO_NAHLED=9.0  # ukazka: prvnich 9 s videa
def over(v):
    """jen zname hodnoty (volba chodi ze stranky)"""
    import re
    o=dict(VYCHOZI); v=v or {}
    for k,m in(('styl',STYLY),('paleta',PALETY),('prechod',PRECHODY),('hustota',HUSTOTA),('broll',BROLL)):
        if v.get(k) in m: o[k]=v[k]
    b=v.get('barvy')
    if v.get('paleta')=='vlastni' and isinstance(b,dict):
        if not all(re.fullmatch(r'#[0-9a-fA-F]{6}',str(b.get(k))) for k in('bg','akc','druha')): raise ValueError('neplatná barva')
        o['paleta']='vlastni'; o['barvy']={k:b[k].lower() for k in('bg','akc','druha')}
    if v.get('poznamka'): o['poznamka']=str(v['poznamka'])[:3000]
    return o
def barvy(v):
    if v['paleta']!='vlastni': B={k:x for k,x in PALETY[v['paleta']].items() if k!='nazev'}
    else:
        b=v['barvy']; sv=svit(b['bg'])>.55; B=dict(b,bg2=mix(b['bg'],'#000000' if sv else '#ffffff',.1 if sv else .14),text='#1b1b1d' if sv else '#ffffff',naakc='#141416' if svit(b['akc'])>.55 else '#ffffff')
    if STYLY[v['styl']]['kresba']=='neon':  # neon potrebuje tmave pozadi a svetle linky
        if svit(B['bg'])>.35: B.update(bg=mix(B['druha'],'#05070c',.78),bg2=mix(B['druha'],'#05070c',.6),text='#ffffff')
        for k in('akc','druha'):
            while svit(B[k])<.5: B[k]=mix(B[k],'#ffffff',.15)
        B['naakc']='#ffffff'
    B['list']='#ffffff'; return B
class Vzhled:
    def __init__(s,v):
        import styl; s.S=styl; s.v=v; s.st=STYLY[v['styl']]; s.k=s.st['kresba']; s.B=barvy(v); s.n=s.np=0; s.hust=list(HUSTOTA).index(v['hustota']); styl.KURZIVA=False
        s.na_zaber=s.B['akc']  # barva pres zaber: musi byt svetla
        if svit(s.na_zaber)<.42 and s.k in('plna','sklo'): s.na_zaber=mix(s.na_zaber,'#ffffff',.22)
    def _pismo(s,e,velke=True):
        """prvek(e) pres zaber dostane pismo, barvu a podklad podle stylu"""
        B=s.B; k=s.k
        if k=='papir': e.update(pismo='serif',kurziva=False,barva='plna'+('#1d1b19' if not velke else B['naakc']),stin=0,proklad=-.01,podklad=dict(typ='papir',barva='#fbf7ee' if not velke else B['akc']),rotace=(-2.2,1.8,-1.2)[len(s.S.E)%3] if velke else (1.,-1.)[len(s.S.E)%2])
        elif k=='blok':
            if velke: e.update(pismo='anton',proklad=.005,barva='plna'+B['naakc'],stin=0,podklad=dict(typ='blok',barva=B['akc'],nad=1.1,pod=.16,okraj=.2),rotace=-3); e['text']=e['text'].upper()
            else: e.update(pismo='poppins',vaha='extrabold',barva='bila',stin=1.5); e['vel']*=.95
        elif k=='neon': e.update(pismo='poppins',vaha='bold' if velke else 'semibold',proklad=-.02,**(dict(barva=s.na_zaber,zare=1,stin=1.3) if velke else dict(barva='bila',stin=1.3)))
        elif k=='sklo': e.update(pismo='serif',kurziva=velke,proklad=-.01,**(dict(barva=s.na_zaber,zare=1,stin=1.3) if velke else dict(barva='bila',stin=1.4)))
        else: e.update(pismo='inter',vaha='black' if velke else 'semibold',proklad=-.035,stin=1.3,barva='plna'+s.na_zaber if velke else 'bila')
    def titulky(s,ws,do):
        n=len(s.S.E); s.S.titulky(ws,do)
        for e in s.S.E[n:]: s._pismo(e,False)
    def slovo(s,text,od,do,vel,**k):
        """velke dulezite slovo na hrudi"""
        n=len(s.S.E); s.S.hrud(text,od,do,vel*(.82 if s.k=='papir' else 1),sablona=s.st['sablona'],**{'zvuk':'duraz','in_s':.3,'ven':'strih',**k}); e=s.S.E[n]; s._pismo(e)
    def hook(s,text,do,vel,slovo_t,svetla_zed=False):
        """za hlavou uz na prvnim snimku; svetla_zed = za mluvcim je svetle pozadi, svetla barva by zanikla"""
        n=len(s.S.E); h=s.na_zaber; tm=svetla_zed and s.k!='neon' and svit(h)>.58
        if tm: h=min((s.B['bg'],s.B['druha'],s.B['naakc']),key=svit)
        s.S.hook(text.upper() if s.k in('blok','plna') else text,do,vel,slovo_t,barva='plna'+h if tm or s.k in('papir','blok','plna') else h); e=s.S.E[n]
        e.update(pismo={'blok':'anton','plna':'inter','neon':'poppins'}.get(s.k,'serif'),vaha='black' if s.k=='plna' else 'bold',kurziva=s.k=='sklo',proklad=0 if s.k=='blok' else -.03,stin=.25 if tm else 1.1)
    def _nadpisy(s,nadpisy,B):
        o=[]
        for i,x in enumerate(nadpisy):
            t,od,*r=x if isinstance(x,(list,tuple)) else (x,None); y=r[0] if r else (560 if i==0 else 690); vel=r[1] if len(r)>1 else (124 if i==0 else 64); role=r[2] if len(r)>2 else ('text' if i else 'akc')
            f={'papir':'serif','sklo':'serif','blok':'anton','neon':'poppins'}.get(s.k,'inter'); w={'plna':'black','neon':'bold'}.get(s.k,'bold') if vel>80 else 'semibold'
            if s.k=='blok': t=t.upper(); vel*=1.16
            if s.k=='plna': vel*=.92
            d=dict(pismo=f,vaha=w,barva=B[role],proklad=.01 if s.k=='blok' else -.015 if f=='serif' else -.035,stin=.5 if s.k=='sklo' else 0,**({'zare':1} if s.k=='neon' and vel>80 else {}))
            if s.k=='papir' and vel>80: d.update(barva=B['naakc'],podklad=dict(typ='papir',barva=B['akc']),rotace=-2)
            if s.k=='blok' and vel>80: d.update(barva=B['naakc'],podklad=dict(typ='blok',barva=B['akc'],nad=1.12,pod=.18,okraj=.2),rotace=-2.5)
            o.append(s.S.txt(t,vel,y,od,**d))
        return o
    def _varianta(s):
        """pozadi se stridaji, at dva b-rolly za sebou nevypadaji stejne"""
        B=s.B; s.n+=1
        if s.k in('plna','blok') and s.n%2==0:
            a=B['akc']; return dict(B,bg=a,bg2=mix(a,'#ffffff' if svit(a)<.6 else '#000000',.12),akc=B['bg'] if svit(B['bg'])<.5 else '#1d1b19',naakc='#ffffff',text='#ffffff' if svit(a)<.6 else '#141416',druha=B['druha'] if abs(svit(B['druha'])-svit(a))>.15 else '#ffffff')
        return B
    def scena(s,nazev,od,do,nadpisy=(),prechod=(1,1),hustota=1,**k):
        """kresleny b-roll: nazev ze scena.SCENY; nadpisy [(text, cas, y, vel, role)]; prechod (na zacatku, na konci); hustota = od jake volby se ukaze"""
        if s.hust<hustota: return False
        B=s._varianta(); s.S.E.append(dict(typ='plocha',vrstva='plne',od=od,do=do,kresba=s.k,barvy=B,scena=nazev,pismo={'papir':'serif','sklo':'serif','blok':'anton','neon':'poppins'}.get(s.k,'inter'),texty=s._nadpisy(nadpisy,B),vstup='strih',vystup='strih',efekty={'zrno':.04} if s.k!='papir' else {'vinetace':.18},zvuk='svih',**k))
        if prechod[0]: s.prechod(od)
        if prechod[1]: s.prechod(do)
        return True
    def karta(s,od,do,nadpisy,prechod=(1,1),hustota=1):
        """karta jen s textem"""
        if s.hust<hustota: return False
        B=s._varianta(); s.S.E.append(dict(typ='plocha',vrstva='plne',od=od,do=do,kresba=s.k,barvy=B,texty=s._nadpisy(nadpisy,B),vstup='strih',vystup='strih',efekty={'zrno':.04},zvuk='dopad'))
        if prechod[0]: s.prechod(od)
        if prechod[1]: s.prechod(do)
        return True
    def prechod(s,cas,druh=None):
        if any(abs(e.get('_c',-9)-cas)<.3 for e in s.S.E): return
        d=druh or s.v['prechod']
        if d=='auto': d=s.st['prechody'][s.np%len(s.st['prechody'])]
        s.np+=1; B=s.B if s.np%2 else dict(s.B,akc=s.B['bg2'],druha=s.B['akc'])  # stridat barvu zakryti, at video neblika porad stejne
        if d in('rozostreni','vir'): (s.S.rozostreni(cas,.5,46) if d=='rozostreni' else s.S.vir(cas)); s.S.E.append(dict(typ='blesk',vrstva='plne',od=cas,do=cas+.04,sila=0,_c=cas)); return
        L={'papir':.3,'svetlo':.26}.get(d,.3); s.S.E.append(dict(typ='zakryt',vrstva='plne',druh=d,barvy=B,od=cas-L,do=cas+L,in_s=.6,zvuk='svih',zvuk_db=-13,_c=cas))
    def vrch(s):
        """prechody musi lezet nad b-rolly; volat pred uloz()"""
        E=s.S.E; E.sort(key=lambda e:e.get('typ')=='zakryt')
def vzhled():
    v=os.environ.get('VZHLED'); return Vzhled(over(json.loads(v) if v else cti('vzhled.json')))
# ---------- ukazky pro studio
def klic(P,v):
    v={k:x for k,x in over(v).items() if k not in('poznamka','broll')}; h=hashlib.md5(json.dumps(v,sort_keys=True).encode())
    for f in(P+'/plan.py',P+'/strih.json',P+'/.cache/prepis.json',*[H+'/'+x for x in('reel.py','scena.py','vzhledy.py','styl.py','luxe.py')]): h.update(open(f,'rb').read() if os.path.exists(f) else b'-')
    return h.hexdigest()[:14]
def hotovo(P,v): f=f'.cache/vzhled/{klic(P,v)}.mp4'; return f if os.path.exists(P+'/'+f) else None
def nahled(P,v,n=3):
    """prvnich par sekund planu v dane volbe, obraz + rec"""
    from beaty import spust,PY,FPS,spoj; from concurrent.futures import ThreadPoolExecutor
    import shutil
    os.chdir(P); v=over(v); k=klic(P,v); o=f'.cache/vzhled/{k}.mp4'
    if os.path.exists(o): return o
    d=f'.cache/vzhled/{k}_{os.getpid()}'; os.makedirs(d,exist_ok=True); pf=f'plan_nahled_{k}.json'
    try:
        spust([PY,'plan.py'],{'PLAN':pf,'VYSTUP':d,'VZHLED':json.dumps(v)}); plan=cti(pf); N=min(plan['beaty'][-1]['f1'],round(DO_NAHLED*FPS)); c=[round(N*i/n) for i in range(n+1)]
        spust([PY,H+'/reel.py',pf,'--priprav'])
        def j(i): u=f'{d}/{i}'; os.makedirs(u); spust([PY,H+'/reel.py',pf,'--usek',f'{c[i]},{c[i+1]}','--kam',u,'--rychle','--bez-resolve'],{'REEL_VLAKNA':'3'}); return u+'/v.mp4'
        with ThreadPoolExecutor(n) as ex: fs=list(ex.map(j,range(n)))
        spoj(fs,d+'/v.mp4'); a=[]; m=plan['klipy']
        for x in m: a+=['-ss',str(x['od']),'-t',str(round((x['do']-x['od'])*FPS)/FPS),'-i',x['soubor']]
        sp.run(['ffmpeg','-v','error','-y','-i',d+'/v.mp4',*a,'-filter_complex',''.join(f'[{i+1}:a:0]' for i in range(len(m)))+f'concat=n={len(m)}:v=0:a=1,loudnorm=I=-16[a]','-map','0:v','-map','[a]','-t',str(N/FPS),'-vf','scale=540:-2','-c:v','libx264','-crf','21','-preset','veryfast','-g','10','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',d+'/o.mp4'],check=True)
        sp.run(['ffmpeg','-v','error','-y','-ss','5.6','-i',d+'/o.mp4','-frames:v','1','-vf','scale=270:-2',o[:-4]+'.jpg'],check=True); os.replace(d+'/o.mp4',o); return o
    finally:
        shutil.rmtree(d,ignore_errors=True); os.path.exists(pf) and os.remove(pf)
def vse(P):
    from concurrent.futures import ThreadPoolExecutor
    L=[dict(styl=s,paleta=p) for p in PALETY for s in STYLY]; t=time.time()
    for i,v in enumerate(L): nahled(P,v,4); print(f'{i+1}/{len(L)} {v["styl"]} {v["paleta"]} {time.time()-t:.0f} s',flush=True)
if __name__=='__main__':
    P=os.path.abspath(sys.argv[2]); print(nahled(P,json.loads(sys.argv[3]))) if sys.argv[1]=='nahled' else vse(P)
