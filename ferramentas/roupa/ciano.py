# Referência com pele em ciano: todo pixel de pele (avermelhado) abaixo do queixo vira ciano pelo brilho.
# Volta: pixel ciano da captura -> tom da pele do corpo com brilho mais próximo (alfa 254).
import numpy as np;from PIL import Image
K=1.25;QUEIXO=40-8  # linha do lado (o lado começa na linha 8 do corpo)
def lum(a):return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def pele(a):return (a[...,0]>a[...,1]+20)&(a[...,0]>a[...,2]+15)
def ciano(src,dst,queixo=QUEIXO):
  L=np.asarray(Image.open(src).convert('RGBA')).astype(float)
  m=pele(L)&(L[...,3]>0);m[:queixo]=False
  # pedacinhos soltos (fivela do cinto etc.) não são pele: fica só o que tem mais de 20 pixels ligados
  from scipy import ndimage
  lb,n=ndimage.label(m)
  for k in range(1,n+1):
    if (lb==k).sum()<=20:m[lb==k]=False
  v=np.clip(lum(L)*K,0,255)
  L[m,0]=0;L[m,1]=v[m];L[m,2]=v[m]
  Image.fromarray(L.astype(np.uint8)).save(dst);return int(m.sum())
def e_ciano(a):return (a[...,1]>a[...,0]+40)&(a[...,2]>a[...,0]+40)&(np.abs(a[...,1]-a[...,2])<45)
def volta(S,pal):
  # S: pixels ciano (N,3); pal: paleta da pele do corpo (M,3)
  l=S[:,1:].mean(1)/K;lp=lum(pal.astype(float))
  return pal[np.abs(l[:,None]-lp[None,:]).argmin(1)]
def proc(cap,corpo,out,topo=40,clarear=False):
  # cap: recorte 492x696 da captura (coluna 0 = coluna 0 do corpo, linha 0 = linha 8 do corpo), blocos 6x6
  Z=np.asarray(Image.open(cap).convert('RGB')).astype(int);S=Z[3::6,3::6][:116,:82]
  B=np.asarray(Image.open(corpo).convert('RGBA')).astype(int);pal=np.unique(B[B[...,3]>0][:,:3],axis=0)
  r,g,b=S[...,0],S[...,1],S[...,2]
  fundo=((r>150)&(g<110)&(b>150)&(r-g>80)&(b-g>60))|((r>g+35)&(b>g+35))  # fundo e franja magenta
  L=np.zeros((130,82,4),np.uint8);A=L[8:124]
  ok=~fundo;ok[:topo-8]=False
  A[ok,:3]=S[ok];A[ok,3]=255
  sk=ok&e_ciano(S)
  A[sk,:3]=volta(S[sk],pal);A[sk,3]=254
  if clarear:
    rgb=A[...,:3].astype(float);la=A[...,3]==255;sat=rgb.max(-1)-rgb.min(-1);gz=la&(sat<=26)&(rgb.mean(-1)>40)
    for c in range(3):A[...,c][gz]=np.clip(rgb[...,c][gz]*1.38,0,255).astype(np.uint8)
  Image.fromarray(L).save(out);return int(ok.sum()),int(sk.sum())
