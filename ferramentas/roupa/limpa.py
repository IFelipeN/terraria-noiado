import numpy as np,colorsys
from PIL import Image
from scipy import ndimage
def hue(c):
  h,s,v=colorsys.rgb_to_hsv(*(np.array(c)/255));return h*360,s,v
def analisa(L,corpo=None):
  la=L[...,3]>0;H,W=la.shape;rgb=L[...,:3].astype(int)
  lab,n=ndimage.label(la,structure=np.ones((3,3)));sz=ndimage.sum(la,lab,range(1,n+1))
  main=np.argmax(sz)+1
  peq=np.isin(lab,[i+1 for i in range(n) if sz[i]<8])
  ilha=la&(lab!=main)&peq
  esp=np.zeros_like(la);cor=np.zeros_like(la)
  for y in range(H):
    for x in range(W):
      if not la[y,x]:continue
      c=rgb[y,x];h,s,v=hue(c)
      # tom estranho: verde, azul ou roxo (a roupa não tem essas cores, só a faixa azul-petróleo da calça)
      if s>0.22 and v>0.12 and ((70<h<165) or (200<h<345)):
        tea=(165<=h<=200)
        if not tea: cor[y,x]=True
      viz=[(yy,xx) for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=yy<H and 0<=xx<W and la[yy,xx]]
      if len(viz)>=3:
        d=[np.abs(rgb[yy,xx]-c).sum() for yy,xx in viz]
        if min(d)>110:
          raro=(np.abs(rgb[la]-c).sum(1)<40).sum()
          if raro<=3: esp[y,x]=True
  return ilha,esp,cor
def conserta(p,log=True):
  L=np.asarray(Image.open(p).convert('RGBA')).copy()
  ilha,esp,cor=analisa(L)
  L[ilha]=0
  ruim=(esp|cor)&(L[...,3]>0)
  ok=(L[...,3]>0)&~ruim
  for y,x in zip(*np.where(ruim)):
    viz=[tuple(L[yy,xx,:3]) for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (yy,xx)!=(y,x) and 0<=yy<L.shape[0] and 0<=xx<L.shape[1] and ok[yy,xx]]
    c0=L[y,x,:3].astype(int)
    if cor[y,x] and c0.max()<95:
      L[y,x,:3]=(44,26,30);continue
    if viz:
      from collections import Counter
      # cor mais comum entre os vizinhos; empate -> a mais escura
      cnt=Counter(viz);m=max(cnt.values());cands=[c for c in cnt if cnt[c]==m];L[y,x,:3]=min(cands,key=lambda c:sum(int(v) for v in c))
    else: L[y,x]=0
  Image.fromarray(L).save(p)
  if log:print(p.split('/')[-1],'ilhas',int(ilha.sum()),'pontos soltos',int(esp.sum()),'cor estranha',int(cor.sum()))
  return ilha.sum(),esp.sum(),cor.sum()
