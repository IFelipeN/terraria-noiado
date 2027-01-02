import numpy as np
from PIL import Image
def croma(p,lim=22,conc=12):
  L=np.asarray(Image.open(p).convert('RGBA')).copy();la=L[...,3]>0
  rgb=L[...,:3].astype(float);lum=rgb.mean(2,keepdims=True);c=rgb-lum
  H,W=la.shape;out=rgb.copy();n=0
  for y in range(H):
    for x in range(W):
      if not la[y,x]:continue
      vz=[(yy,xx) for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (yy,xx)!=(y,x) and 0<=yy<H and 0<=xx<W and la[yy,xx]]
      if len(vz)<5:continue
      cv=np.array([c[yy,xx] for yy,xx in vz]);med=np.median(cv,0)
      if np.abs(cv-med).sum(1).mean()>conc:continue   # vizinhos não concordam: é detalhe, não ruído
      if np.abs(c[y,x]-med).sum()>lim:
        out[y,x]=np.clip(lum[y,x]+med,0,255);n+=1
  L[...,:3]=out.round().astype(np.uint8);Image.fromarray(L).save(p);return n
