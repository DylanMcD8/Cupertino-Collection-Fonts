import numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=(root/'outlines.js').read_text()
fonts,end=json.JSONDecoder().raw_decode(source.split('const fonts=')[1])
def raw(w,c):
 a,b,g=fonts[w][c]
 return (a+b)/2,[np.array(r,float).reshape(-1,4) for r in g]
def original(w,c):
 a,gs=raw(w,c)
 return a,[(p[:,:2]+p[:,2:])/2 for p in gs]
def angle(p):
 d=np.roll(p,-1,axis=0)-p
 d=d/np.maximum(.01,np.linalg.norm(d,axis=1))[:,None]
 return np.arccos(np.clip((d*np.roll(d,1,axis=0)).sum(axis=1),-1,1))*180/np.pi
def corners(p,th=23):
 return np.where(angle(p)>th)[0]
