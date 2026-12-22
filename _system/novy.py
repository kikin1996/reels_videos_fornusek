"""python novy.py <nazev> - zalozi slozku projektu v koreni agenta"""
import sys,os,shutil
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cesty import ROOT,utf8; utf8()
P=os.path.join(ROOT,sys.argv[1])
for d in('raw footage','reference','broll','fotky'): os.makedirs(f'{P}/{d}',exist_ok=True)
if not os.path.exists(P+'/zadani.txt'): shutil.copy(H+'/zadani_vzor.txt',P+'/zadani.txt')
print(P)
