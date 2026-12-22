"""Sablony = overeny styl videa pro dalsi projekty (_system/sablony/<nazev>/).
python sablona.py uloz <slozka> <nazev> ["popis"] | seznam | ukaz <nazev>"""
import sys,os,shutil,glob
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cesty import utf8; from stav import cti,pis; utf8(); D=H+'/sablony'; a=sys.argv[1]
if a=='uloz':
    P=os.path.abspath(sys.argv[2]); o=f'{D}/{sys.argv[3]}'; v=(cti(o+'/sablona.json') or {}).get('verze',0)+1
    if v>1: shutil.copytree(o,f'{D}/.starsi/{sys.argv[3]}_v{v-1}',dirs_exist_ok=True)
    shutil.rmtree(o+'/snimky',ignore_errors=True); os.makedirs(o+'/snimky'); shutil.copy(P+'/plan.py',o+'/plan.py')
    for f in('upravy.json','zvuky_upravy.json'):
        if os.path.exists(f'{P}/{f}'): shutil.copy(f'{P}/{f}',o)
    B=cti(P+'/.cache/storyboard/board.json',[])
    for b in B:
        for i,f in enumerate(b['snimky']): shutil.copy(f'{P}/{f}',f"{o}/snimky/{b['id']}_{i+1}.jpg")
    pis(o+'/sablona.json',dict(nazev=sys.argv[3],verze=v,popis=sys.argv[4] if len(sys.argv)>4 else (cti(o+'/sablona.json') or {}).get('popis',''),z_projektu=os.path.basename(P),beaty=[dict(nazev=b['nazev'],popis=b['popis'],delka=round(b['do']-b['od'],1)) for b in B])); print(f'ulozeno {o} (verze {v})')
elif a=='seznam':
    for f in sorted(glob.glob(D+'/*/sablona.json')): s=cti(f); print(f"{s['nazev']} v{s['verze']}: {s['popis']} ({len(s['beaty'])} beatu)")
else: print(open(f'{D}/{sys.argv[2]}/sablona.json',encoding='utf-8').read()); print(f'plan: {D}/{sys.argv[2]}/plan.py')
