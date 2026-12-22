"""python uloz_styl.py <popis.json> - ulozi snimky stylu z YouTube do ulozene_styly/<id>/ (jen reference pro nas, nepublikovat; v gitu jen v soukromem repozitari)
popis.json: [{id, nazev, popis, video:'YouTube id', casy:[s,...], vyrez:[x,y,s,v] v podilech (nepovinne), rozbor:{barvy,pismo,grafika,pohyb,prechody}, postup}]"""
import sys,os,json,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cesty import ROOT,utf8; from stav import cti,pis; utf8()
def jeden(s):
    D=f"{ROOT}/ulozene_styly/{s['id']}"; u=f"https://www.youtube.com/watch?v={s['video']}"; os.makedirs(D,exist_ok=True)
    r=sp.run(['uvx','yt-dlp','--no-warnings','-f','bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]/b','--print','%(title)s\n%(channel)s\n%(urls)s',u],capture_output=True,text=True); L=r.stdout.strip().splitlines()
    if len(L)<3: return f"{s['id']}: nejde nacist ({r.stderr[-150:]})"
    f=[]; v=s.get('vyrez')
    for i,c in enumerate(s['casy'],1):
        o=f'{D}/{i}.jpg'; vf=(f'crop=iw*{v[2]}:ih*{v[3]}:iw*{v[0]}:ih*{v[1]},' if v else '')+'scale=min(1280\\,iw):-2'
        q=sp.run(['ffmpeg','-v','error','-y','-ss',str(c),'-i',L[2],'-frames:v','1','-vf',vf,'-q:v','3',o],capture_output=True,text=True)
        if q.returncode==0 and os.path.exists(o): f.append(f'{i}.jpg')
    if not f: return f"{s['id']}: zadny snimek ({q.stderr[-120:]})"
    pis(D+'/styl.json',{**s,'titul':L[0],'autor':L[1],'url':u,'snimky':f}); return f"{s['id']}: {len(f)} snimku"
if __name__=='__main__':
    with ThreadPoolExecutor(5) as ex: [print(x,flush=True) for x in ex.map(jeden,json.load(open(sys.argv[1],encoding='utf-8')))]
