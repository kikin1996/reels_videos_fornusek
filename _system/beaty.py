"""python beaty.py <slozka> [--final] [--hook N] [--barvy zluta=#hex,...] [--jmeno nazev] [--soubezne N] [--bez-schvaleni]
Render po beatech. Video se deli na useky do 3 s (nikdy pres hranici beatu), kazdy se uklada podle otisku obsahu: po zmene se prepocitaji jen dotcene useky, soubezne.
Bez --final: rychla kontrolni verze pro studio (.cache/kontrola/nahled.mp4). S --final: plna kvalita + soubory pro CapCut (vystup/)."""
import sys,os,json,hashlib,subprocess as sp,time,shutil,glob
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cesty import PY,utf8; from stav import cti,pis,stav,nastav; utf8()
FPS=25; MAX=75
def arg(n,d=None): return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
def spust(a,env=None):
    r=sp.run(a,capture_output=True,text=True,encoding='utf-8',errors='replace',env={**os.environ,'PYTHONUTF8':'1',**(env or {})})
    if r.returncode: raise SystemExit(f"CHYBA {' '.join(map(str,a[1:4]))}\n{r.stdout[-800:]}\n{r.stderr[-2500:]}")
    return r.stdout
def hw():
    """kolik renderu naraz: podle vykonnych jader a pameti"""
    j=os.cpu_count() or 4; ram=8
    try:
        if sys.platform=='darwin': j=int(sp.run(['sysctl','-n','hw.perflevel0.physicalcpu'],capture_output=True,text=True).stdout or j); ram=int(sp.run(['sysctl','-n','hw.memsize'],capture_output=True,text=True).stdout)/2**30
        elif hasattr(os,'sysconf'): ram=os.sysconf('SC_PAGE_SIZE')*os.sysconf('SC_PHYS_PAGES')/2**30
        else:
            import ctypes
            class M(ctypes.Structure): _fields_=[('d',ctypes.c_ulong),('l',ctypes.c_ulong)]+[(f'x{i}',ctypes.c_ulonglong) for i in range(7)]
            m=M(); m.d=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); ram=m.x0/2**30; j=max(1,j//2)
    except Exception: pass
    return max(1,min(j,int((ram-6)/1.8)))
def useky(plan):
    """[(f0,f1)] po nejvys MAX snimcich, hranice beatu se drzi, samolepka se nedeli"""
    S=[(int(e['od']*FPS)-1,int(e['do']*FPS)+2) for e in plan['prvky'] if e.get('typ')=='samolepka']; out=[]
    for b in plan['beaty']:
        a=b['f0']
        while a<b['f1']:
            z=min(b['f1'],a+MAX)
            if b['f1']-z<12: z=b['f1']
            for s0,s1 in S:
                if s0<z<s1 and z<b['f1']: z=min(b['f1'],s1)
            out.append((a,z)); a=z
    return out
def _mt(root,p):
    p=p if os.path.isabs(p) else os.path.join(root,p); return [p,os.path.getmtime(p),os.path.getsize(p)] if os.path.exists(p) else [p]
def otisk(plan,root,f0,f1,rezim):
    """vse, co ovlivnuje obraz v useku (zvuky ne). Casy absolutne: blikani a prechody barev zavisi na case videa"""
    a,b=f0/FPS-1,f1/FPS+1; el=plan['prvky']; sk={e.get('skupina') for e in el if e.get('skupina') and e['od']<b and e['do']>a}
    vy=[{k:v for k,v in e.items() if not k.startswith(('zvuk','_','pan'))} for e in el if e['od']<b and e['do']>a or e.get('skupina') in sk and e.get('skupina')]
    k=sorted(plan.get('kamera') or []); i0=max([i for i,x in enumerate(k) if x[0]<=a] or [0]); i1=min([i for i,x in enumerate(k) if x[0]>=b] or [len(k)]); kl=[]; t=0
    for c in plan['klipy']:
        n=round((c['do']-c['od'])*FPS)/FPS
        if t<b and t+n>a: kl.append([c,round(t,3),_mt(root,c['soubor'])])
        t+=n
    zb={x:v for x,v in plan.items() if x not in('prvky','klipy','kamera','beaty','slova','zvuky','hudba','vystup','svihy','otresy','prechody')}
    d=[f0,f1,rezim,vy,k[max(0,i0-1):i1+2],kl,zb,[x for x in plan.get('svihy',[]) if a<x<b],[x for x in plan.get('otresy',[]) if a<x[0]<b],[x for x in plan.get('prechody',[]) if a<x['cas']<b],
       [_mt(root,p) for e in vy for p in [e.get('obrazek'),e.get('video'),*(e.get('fotky') or [])] if p],[hashlib.md5(open(f'{H}/{f}','rb').read()).hexdigest() for f in('reel.py','scena.py','luxe.py','luxe.json')]]
    return hashlib.md5(json.dumps(d,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:14]
def spoj(fs,o):
    l=o+'.txt'; open(l,'w',encoding='utf-8').write(''.join("file '"+os.path.abspath(f).replace("'","'\\''")+"'\n" for f in fs))
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-c','copy',*(['-video_track_timescale','12800'] if o.endswith('.mp4') else []),o],check=True); os.remove(l)
def snimku(f): return int(sp.run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout.strip().strip(','))
def main():
    P=os.path.abspath(sys.argv[1]); os.chdir(P); FIN='--final' in sys.argv; hook=arg('--hook'); barvy=arg('--barvy'); var='_'.join(x for x in(f'hook{hook}' if hook else '',arg('--jmeno','barvy') if barvy else '') if x)
    S=stav(P)
    if '--bez-schvaleni' not in sys.argv:
        if S.get('strih')!='schvaleno' or S.get('storyboard')!='schvaleno': raise SystemExit(f"jeste neni schvaleno: strih={S.get('strih')}, storyboard={S.get('storyboard')} (vedome preskoceni: --bez-schvaleni)")
        if FIN and S.get('video')!='schvaleno': raise SystemExit('video ve studiu jeste neni schvalene (vedome preskoceni: --bez-schvaleni)')
    pf=f'plan{"_"+var if var else ""}.json'; vy=('vystup' if FIN else '.cache/kontrola')+(f'_{var}' if var else '')
    print(spust([PY,'plan.py'],{'PLAN':pf,'VYSTUP':vy,**({'HOOK':hook} if hook else {}),**({'BARVY':barvy} if barvy else {})}).strip()); plan=cti(pf); assert plan.get('beaty'),'stary plan.py bez styl.uloz()'
    rezim='final' if FIN else 'kontrola'; U=useky(plan); C='.cache/useky'; os.makedirs(C,exist_ok=True); klic=[otisk(plan,P,a,b,rezim) for a,b in U]; ch=[i for i,k in enumerate(klic) if not os.path.exists(f'{C}/{k}/hotovo')]
    n=max(1,min(len(ch),int(arg('--soubezne',hw())))); t0=time.time(); pr=lambda **k:pis('.cache/prubeh.json',dict(rezim=rezim,celkem=len(ch),**k)); pr(hotovo=0,faze='priprava')
    print(f'{len(U)} useku, prepocitat {len(ch)}, {n} soubezne',flush=True); vo={'REEL_VLAKNA':str(max(1,(os.cpu_count() or 4)//n)),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2'}
    ryc=[] if FIN else ['--rychle','--bez-resolve']; hot=[0]
    if ch: print(spust([PY,H+'/reel.py',pf,'--priprav']).strip()[-300:])
    def jeden(i):
        d=f'{C}/{klic[i]}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); a,b=U[i]; spust([PY,H+'/reel.py',pf,'--usek',f'{a},{b}','--kam',d,*ryc],vo)
        for f in(['v.mp4'] if not FIN else ['v.mp4','zaklad.mov','grafika_alpha.mov']):
            m=snimku(f'{d}/{f}')
            if m!=b-a: raise SystemExit(f'usek {a}-{b}: {f} ma {m} snimku')
        open(d+'/hotovo','w').close(); hot[0]+=1; pr(hotovo=hot[0],faze='obraz'); print(f'  {hot[0]}/{len(ch)}  {a/FPS:.1f}-{b/FPS:.1f} s',flush=True)
    with ThreadPoolExecutor(n) as ex: list(ex.map(jeden,ch))
    pr(hotovo=len(ch),faze='zvuk'); D=[f'{C}/{k}' for k in klic]; os.makedirs(vy+'/capcut',exist_ok=True); spoj([d+'/v.mp4' for d in D],'.cache/v.mp4')
    if FIN:
        for f in('zaklad.mov','grafika_alpha.mov'): spoj([d+'/'+f for d in D],f'{vy}/capcut/{f}')
    print(spust([PY,H+'/reel.py',pf,'--jen-zvuk']).strip()); N=U[-1][1]; assert snimku(vy+'/nahled.mp4')==N,(snimku(vy+'/nahled.mp4'),N)
    zm={U[i] for i in ch}; be=[b for b in plan['beaty'] if any(a<b['f1'] and z>b['f0'] for a,z in zm)]
    for b in be:  # prehled snimku kazdeho zmeneneho beatu pro nezavislou kontrolu
        k=max(1,(b['f1']-b['f0'])//12); sp.run(['ffmpeg','-v','error','-y','-ss',str(b['od']),'-t',str(b['do']-b['od']),'-i',vy+'/nahled.mp4','-vf',f"select='not(mod(n,{k}))',scale=360:-2,tile=6x2",'-frames:v','1','-update','1',f"{vy}/prehled_{b['id']}.jpg"],check=True)
    if not var: pis('.cache/kontrola/info.json' if not FIN else vy+'/info.json',dict(beaty=plan['beaty'],slova=plan['slova'],cas=time.time()))
    for f in glob.glob(C+'/*'):  # stare useky uklidit po 14 dnech
        if os.path.getmtime(f)<time.time()-14*86400 and os.path.basename(f) not in klic: shutil.rmtree(f,ignore_errors=True)
    if FIN and not var: nastav(P,final='hotovo')
    elif not var: nastav(P,video='ceka',final='')
    pr(hotovo=len(ch),faze='hotovo'); print(f"HOTOVO {os.path.abspath(vy)}/nahled.mp4 za {time.time()-t0:.0f} s; zmenene beaty: {', '.join(b['id'] for b in be) or 'zadne'}")
if __name__=='__main__': main()
