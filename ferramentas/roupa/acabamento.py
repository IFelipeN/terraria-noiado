# acabamento de roupa tingível: manchas coloridas dentro do pano cinza -> cinza; contorno vinho/magenta -> marrom escuro; pontos de pele avermelhada soltos -> vizinho
import numpy as np
from PIL import Image
def _viz(m):
  p=np.pad(m,1);s=m.shape
  return sum(p[1+a:1+a+s[0],1+b:1+b+s[1]].astype(int) for a in(-1,0,1) for b in(-1,0,1) if (a,b)!=(0,0))
def acabamento(p):
  L=np.asarray(Image.open(p).convert('RGBA')).astype(float);la=L[...,3]>0
  for it in range(4):
    rgb=L[...,:3];sat=rgb.max(2)-rgb.min(2);al=la&(sat>26)&(_viz(la&(sat<=26))>=5);m=rgb.mean(2)
    for c in range(3):L[...,c][al]=m[al]
  r,g,b=L[...,0],L[...,1],L[...,2];m=(r+g+b)/3;w=la&(r-g>25)&(b>=g-2)
  L[...,0][w]=np.clip(m[w]*1.35,0,255);L[...,1][w]=m[w]*0.95;L[...,2][w]=m[w]*0.72
  L=L.round().astype(np.uint8);A=L.astype(int);r,g,b=A[...,0],A[...,1],A[...,2]
  bad=la&(r-g>70)&(g-b<20)
  for y,x in zip(*np.where(bad)):
    vz=[A[yy,xx] for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (yy,xx)!=(y,x) and 0<=yy<A.shape[0] and 0<=xx<A.shape[1]]
    op=[v for v in vz if v[3]>0 and not (v[0]-v[1]>70 and v[1]-v[2]<20)]
    L[y,x]=0 if len(op)<4 else sorted(op,key=lambda v:v[:3].sum())[len(op)//2]
  Image.fromarray(L).save(p)
