# pipeline completo de roupa: captura (cor mais comum por bloco) -> camada limpa
import sys,numpy as np,colorsys
from PIL import Image
from scipy import ndimage
sys.path.insert(0,'/home/claude/gem')
from paleta import gera
from limpa import conserta
from croma import croma
M='/home/claude/terraria-ficha/manequim/'
def vizinhos(la,y,x):
  H,W=la.shape;return [(yy,xx) for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (yy,xx)!=(y,x) and 0<=yy<H and 0<=xx<W and la[yy,xx]]
def processa(zoom,K,corpo,out,H,alt,topo=44):
  gera(zoom,K,corpo,out,H=H,oy=8,W=82,ox=0,topo=topo,ncor=0,alt=alt)
  conserta(out,log=False)
  L=np.asarray(Image.open(out).convert('RGBA')).copy()
  # ruído no cinza
  for it in range(3):
    la=L[...,3]>0;rgb=L[...,:3].astype(int);sat=rgb.max(2)-rgb.min(2);cz=la&(sat<=14)
    pc=np.pad(cz,1);pl=np.pad(la,1);sh=la.shape
    vc=sum(pc[1+a:1+a+sh[0],1+b:1+b+sh[1]] for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0))
    vl=sum(pl[1+a:1+a+sh[0],1+b:1+b+sh[1]] for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0))
    al=la&(sat>14)&(sat<75)&(vc>=5)&(vc>=vl*0.7);m=rgb.mean(2).round().astype(np.uint8)
    for c in range(3):L[...,c][al]=m[al]
  Image.fromarray(L).save(out);croma(out)
  L=np.asarray(Image.open(out).convert('RGBA')).copy();la=L[...,3]>0;A=L.astype(float)
  for y,x in zip(*np.where(la)):
    r,g,b=A[y,x,:3];h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255);h*=360
    if s>0.12 and v>0.45 and not (5<=h<=62) and not (160<=h<=205) and not (v>0.8 and 50<=h<=75):
      vz=[A[q][:3] for q in vizinhos(la,y,x)]
      if vz:L[y,x,:3]=np.clip(A[y,x,:3].mean()+np.median([q-q.mean() for q in vz],0),0,255).round()
  # contorno avermelhado/roxo na borda do cinza -> neutro
  rgb=L[...,:3].astype(int);sat=rgb.max(2)-rgb.min(2);s=rgb.sum(2);borda=la&ndimage.binary_dilation(~la)
  for y,x in zip(*np.where(borda)):
    r,g,b=rgb[y,x]
    if s[y,x]<230 and (r>g+8 or b>g+12):
      ys=slice(max(0,y-2),y+3);xs=slice(max(0,x-2),x+3);m=la[ys,xs]&(s[ys,xs]>=150)
      if m.sum()>=3 and (sat[ys,xs][m]<=16).mean()>=0.6:L[y,x,:3]=(22,22,24)
  # roxo restante
  R,G,B=[L[...,i].astype(int) for i in range(3)];rx=la&(R-G>12)&(B-G>12);e=rx&(R+G+B<330);L[e,:3]=(44,26,30)
  # gola fechada: nenhum buraco no corpo abaixo do topo+2
  Bd=np.asarray(Image.open(M+corpo+'.png').convert('RGBA'))[:130,:,3]>0;la=L[...,3]>0
  t=np.where(la.any(1))[0].min();U=Bd&~la;U[:t+2]=False
  idx=ndimage.distance_transform_edt(~la,return_distances=False,return_indices=True)
  for y,x in zip(*np.where(U)):L[y,x]=L[idx[0][y,x],idx[1][y,x]]
  Image.fromarray(L).save(out)
  print(out.split('/')[-1],'topo',t,'buracos fechados',int(U.sum()))
