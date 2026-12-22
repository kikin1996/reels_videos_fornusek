"""python storyboard.py <slozka> - staticke snimky ke kazdemu beatu (presne z enginu) -> .cache/storyboard/board.json pro studio
Prepocitaji se jen beaty, ktere se zmenily; odpoved uzivatele u nezmenenych zustava."""
import sys,os,shutil
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from beaty import spust,otisk,PY,FPS; from stav import cti,pis,stav,nastav
P=os.path.abspath(sys.argv[1]); os.chdir(P)
if stav(P).get('strih')!='schvaleno': print('(strih jeste neni schvaleny, snimky se po jeho zmene obnovi)')
print(spust([PY,'plan.py']).strip()); plan=cti('plan.json'); O='.cache/storyboard'; os.makedirs(O,exist_ok=True); B=[]; ch={}
def casy(b):
    """2-6 okamziku, kdy je grafika usazena: po prichodu a pred odchodem"""
    u,v=b['od'],b['do']-.04; c=[]; Z=[(e['od']-.02,e['do']+.02) for e in plan['prvky'] if e.get('typ')=='zakryt']+[(x['cas']-x['delka']/2,x['cas']+x['delka']/2) for x in plan.get('prechody',[])]; volno=lambda x:not any(p<x<q for p,q in Z)  # ne uprostred prechodu
    for e in sorted(plan['prvky'],key=lambda e:e['od']):
        if e.get('typ') in('blesk','zakryt') or e.get('titulek') or e.get('vaha')=='regular': continue
        a=max([max(e['od'],0)+e.get('in_s',.55)+.06]+[(t.get('od') or 0)+.45 for t in e.get('texty') or []]); z=e['do']-(0 if e.get('ven')=='strih' or e.get('typ') else e.get('out_s',.32))-.06
        z=min([z]+[p for p,q in Z if a<q and p>e['od']+.2 and p<z]) if e.get('scena') else z; x=max(e['od'],z-.12) if e.get('scena') else (a+z)/2 if z>a else (max(e['od'],0)+e['do'])/2
        if u<=x<=v and volno(x) and not any(abs(x-y)<.25 for y in c): c.append(x)
    for q in(.5,.15,.85):
        x=u+(v-u)*q
        if len(c)<2 and volno(x) and not any(abs(x-y)<.5 for y in c): c.append(x)
    if not c: c=[(u+v)/2]
    if len(c)>6: c=[c[round(i*(len(c)-1)/5)] for i in range(6)]
    return sorted(round(x*FPS)/FPS for x in c)
for b in plan['beaty']:
    k=otisk(plan,P,b['f0'],b['f1'],'snimek'); cs=casy(b); fs=[f'{O}/{k}_{x:05.2f}.jpg' for x in cs]
    for x,f in zip(cs,fs):
        if not os.path.exists(f): ch[x]=f
    B.append(dict(b,otisk=k,snimky=fs,casy=cs,rec=' '.join(w['w'] for w in plan['slova'] if b['od']-.02<=w['s']<b['do']-.02)))
if ch:
    spust([PY,H+'/reel.py','plan.json','--still',','.join(f'{x:.2f}' for x in sorted(ch)),'--rychle','--kam',O])
    for x,f in ch.items(): shutil.copy(f'{O}/still_{x:05.2f}.jpg',f)
pis(O+'/board.json',B); A=cti('storyboard.json',{}); n=[b['id'] for b in B if (A.get(b['nazev']) or {}).get('otisk')!=b['otisk'] or (A.get(b['nazev']) or {}).get('stav')!='ok']
nastav(P,storyboard='ceka' if n else 'schvaleno'); print(f"{len(B)} beatu, novych snimku {len(ch)}; ceka na odpoved: {', '.join(n) or 'nic'}")
