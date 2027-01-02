# Referência com pele em ciano: todo pixel de pele (avermelhado) abaixo do queixo vira ciano pelo brilho.
# Volta: pixel ciano da captura -> tom da pele do corpo com brilho mais próximo (alfa 254).
import numpy as np;from PIL import Image
K=1.25;QUEIXO=40-8  # linha do lado (o lado começa na linha 8 do corpo)
def lum(a):return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def pele(a):return (a[...,0]>a[...,1]+20)&(a[...,0]>a[...,2]+15)
def ciano(src,dst,queixo=QUEIXO):
  L=np.asarray(Image.open(src).convert('RGBA')).astype(float)
  m=pele(L)&(L[...,3]>0);m[:queixo]=False
  v=np.clip(lum(L)*K,0,255)
  L[m,0]=0;L[m,1]=v[m];L[m,2]=v[m]
  Image.fromarray(L.astype(np.uint8)).save(dst);return int(m.sum())
def e_ciano(a):return (a[...,1]>a[...,0]+40)&(a[...,2]>a[...,0]+40)&(np.abs(a[...,1]-a[...,2])<45)
def volta(S,pal):
  # S: pixels ciano (N,3); pal: paleta da pele do corpo (M,3)
  l=S[:,1:].mean(1)/K;lp=lum(pal.astype(float))
  return pal[np.abs(l[:,None]-lp[None,:]).argmin(1)]
