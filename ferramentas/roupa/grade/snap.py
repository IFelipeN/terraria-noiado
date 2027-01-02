import numpy as np;from PIL import Image
from scipy import ndimage
from scipy.cluster.vq import kmeans2
G=np.asarray(Image.open('/home/claude/gem/ppa/gem_full.png').convert('RGB')).astype(float)
reg=np.load('reg.npy');T=['magro','medio','forte']
for i in range(3):
  e,s,tx,ty=reg[i];X0=560+i*496;Y0=228
  yy,xx=np.mgrid[0:116,0:82]
  cx=(X0+xx*6+3)*s+tx;cy=(Y0+yy*6+3)*s+ty
  d=6*s*0.28  # amostra no miolo da célula, longe da borda
  P=[]
  for ox in (-d,0,d):
    for oy in (-d,0,d):
      P.append(np.stack([ndimage.map_coordinates(G[...,c],[cy+oy,cx+ox],order=0) for c in range(3)],-1))
  P=np.array(P)  # 9,116,82,3
  # cor da célula = amostra mais perto da mediana (cor real, sem mistura)
  med=np.median(P,0);k=np.abs(P-med).sum(-1).argmin(0)
  S=np.take_along_axis(P,k[None,...,None],0)[0]
  fundo=(S[...,0]>150)&(S[...,1]<110)&(S[...,2]>150)
  # paleta limitada: k-means nas cores da figura, cada pixel vai pra cor da paleta mais próxima
  F=S[~fundo];np.random.seed(0)
  C,_=kmeans2(F,32,minit='++',seed=0)
  idx=np.argmin(((S[...,None,:]-C[None,None])**2).sum(-1),-1)
  Q=C[idx];Q[fundo]=[255,0,255]
  out=np.repeat(np.repeat(Q.astype(np.uint8),6,0),6,1)
  Image.fromarray(out).save(f'snap_f_{T[i]}.png')
  raw=np.repeat(np.repeat(S.astype(np.uint8),6,0),6,1);Image.fromarray(raw).save(f'snapraw_f_{T[i]}.png')
