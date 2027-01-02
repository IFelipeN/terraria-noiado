# roupa que cobre as pernas: buraco dentro da calça (entre a borda esquerda e direita da calça) -> cor da calça; tom azulado/colorido do pano -> cinza
import numpy as np
from PIL import Image
from scipy import ndimage
M='/home/claude/terraria-ficha/manequim/'
def calca(p,corpo,ycinto):
  L=np.asarray(Image.open(p).convert('RGBA')).copy();B=np.asarray(Image.open(M+corpo+'.png').convert('RGBA'));cm=B[...,3]>0
  n=0
  for y in range(ycinto,130):
    la=L[y,:,3]>0
    if not la.any():continue
    # segmento da calça: pedaço contínuo de roupa que passa pelo meio (ou os dois das pernas)
    lb,k=ndimage.label(la)
    segs=[np.where(lb==i)[0] for i in range(1,k+1)]
    segs=[s for s in segs if s.min()<=52 and s.max()>=30]  # pernas ficam no meio; mãos ficam nas pontas
    if not segs:continue
    x0=min(s.min() for s in segs);x1=max(s.max() for s in segs)
    for x in range(x0,x1+1):
      if not la[x] and cm[y,x]:
        vz=[L[yy,xx] for yy in range(y-1,y+2) for xx in range(x-2,x+3) if 0<=yy<130 and 0<=xx<82 and L[yy,xx,3]>0]
        if vz:L[y,x]=sorted(vz,key=lambda v:int(v[:3].sum()))[len(vz)//2];n+=1
  rgb=L[...,:3].astype(int);sat=rgb.max(-1)-rgb.min(-1);la=L[...,3]>0
  marrom=(rgb[...,0]>rgb[...,2]+20)
  # pontinho marrom solto (sobra de pele/cadarço) -> cinza
  pm=np.pad(marrom&la,1);vz=sum(pm[1+a:1+a+130,1+b:1+b+82].astype(int) for a in(-1,0,1) for b in(-1,0,1) if (a,b)!=(0,0))
  marrom=marrom&(vz>=3)
  cz=la&(sat>26)&(sat<=70)&~marrom;m=rgb.mean(-1).round().astype(np.uint8)
  for c in range(3):L[...,c][cz]=m[cz]
  Image.fromarray(L).save(p);return n,int(cz.sum())
