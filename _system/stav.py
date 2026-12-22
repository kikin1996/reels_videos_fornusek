"""Stav projektu a zpravy ze studia. stav.json = co uzivatel schvalil; .cache/udalosti.jsonl = co poslal Claudovi."""
import os,json,time
def cti(f,d=None):
    try: return json.load(open(f,encoding='utf-8'))
    except FileNotFoundError: return d
def pis(f,d):
    """zapis pres docasny soubor, aby nikdo necetl pulku"""
    os.makedirs(os.path.dirname(os.path.abspath(f)),exist_ok=True); t=f'{f}.{os.getpid()}.tmp'; json.dump(d,open(t,'w',encoding='utf-8'),ensure_ascii=False,indent=1); os.replace(t,f)
def stav(P): return cti(P+'/stav.json',{})
def nastav(P,**k): s=stav(P); s.update(k); pis(P+'/stav.json',s); return s
def udalost(P,**k):
    os.makedirs(P+'/.cache',exist_ok=True)
    with open(P+'/.cache/udalosti.jsonl','a',encoding='utf-8') as f: f.write(json.dumps({'kdy':time.strftime('%H:%M:%S'),**k},ensure_ascii=False)+'\n')
def cekej(P):
    """ceka na dalsi neprectenou zpravu ze studia, vypise ji a skonci"""
    f,z=P+'/.cache/udalosti.jsonl',P+'/.cache/udalosti_precteno.json'
    while True:
        r=open(f,encoding='utf-8').read().splitlines() if os.path.exists(f) else []; n=cti(z,0)
        if len(r)>n: pis(z,len(r)); print('\n'.join(r[n:])); return
        time.sleep(.5)
