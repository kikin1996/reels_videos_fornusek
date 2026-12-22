"""python strih.py <slozka> [--znovu] - hruby strih pro studio: strih_zadani.json -> strih.json + lehka videa a hlasitost pro prehravac
strih_zadani.json: {"useky":[["cast nazvu klipu",od,do,"svih"?],...], "hook":pocet prvnich useku, ktere jsou hook (nepovinne), "hooky":{"2":[[klip,od,do]],"3":[...]}}
Useky = dobre pokusy v poradi ve videu; pauzy a nadechy uvnitr vyreze bez_pauz(). Bez zadani: kazdy klip od prvniho do posledniho slova."""
import sys,os,json,subprocess as sp
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from stav import cti,pis,stav,nastav
P=os.path.abspath(sys.argv[1]); os.chdir(P); import styl
import numpy as np,soundfile as sf
KL=cti('.cache/prepis.json'); assert KL,'nejdriv priprav.py'
if cti('strih.json') and '--znovu' not in sys.argv: print('strih.json uz existuje, nemenim ho (--znovu ho prepise)')
else:
    Z=cti('strih_zadani.json') or {'useky':[[k,max(0,v['slova'][0]['s']-.3),v['slova'][-1]['e']+.3] for k,v in KL.items() if v['slova']]}
    def kusy(us,hook=False):
        o=[]
        for c,a,b,*pr in us:
            jm=[k for k in KL if k==c] or [k for k in KL if c in k]; assert len(jm)==1,f'{c}: odpovida {jm}'
            for i,(_,x,y) in enumerate(styl.bez_pauz(jm[0],a,b)): o.append(dict(klip=jm[0],od=x,do=y,**({'prechod':pr[0]} if pr and i==0 else {}),**({'hook':1} if hook else {})))
        return o
    n=Z.get('hook',0); hooky={k:kusy(v,True) for k,v in (Z.get('hooky') or {}).items()}; assert not hooky or n,'varianty hooku potrebuji "hook": kolik prvnich useku je hook'
    pis('strih.json',dict(kusy=kusy(Z['useky'][:n],True)+kusy(Z['useky'][n:]),hooky=hooky)); nastav(P,strih='ceka')
for k,v in KL.items():  # lehka videa pro prehravac
    o=f'.cache/proxy/{k}.mp4'
    if os.path.exists(o): continue
    os.makedirs('.cache/proxy',exist_ok=True); sp.run(['ffmpeg','-v','error','-y','-i',v['soubor'],'-map','0:v:0','-map','0:a:0?','-vf','scale=-2:960','-c:v','libx264','-preset','veryfast','-crf','24','-g','8','-pix_fmt','yuv420p','-c:a','aac','-ac','1','-b:a','128k','-movflags','+faststart',o+'.tmp.mp4'],check=True); os.replace(o+'.tmp.mp4',o)
    if v['slova']:
        y,sr=sf.read(f'.cache/{k}.wav'); h=sr//50; y=np.abs(y[:len(y)//h*h]).reshape(-1,h).max(1); pis(f'.cache/proxy/{k}.json',[round(float(x),3) for x in y/(y.max()+1e-9)])
J=cti('strih.json'); print(f"strih: {len(J['kusy'])} kusu, {sum(k['do']-k['od'] for k in J['kusy']):.1f} s"+(f", varianty hooku {list(J['hooky'])}" if J['hooky'] else ''))
