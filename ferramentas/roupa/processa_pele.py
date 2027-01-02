# roupa que deixa pele à mostra (ex.: trapos do orc): pele desenhada pelo Gemini vira "buraco" e mostra o corpo da raça
import sys,numpy as np,colorsys
from PIL import Image
from scipy import ndimage
sys.path.insert(0,'/home/claude/gem')
from limpa import conserta
from croma import croma
M='/home/claude/terraria-ficha/manequim/'
def processa_pele(zoom,K,corpo,out,H=124,alt=142,topo=42,oy=8):
  Z=np.asarray(Image.open(zoom).convert('RGB')).astype(int);S=Z[K//2::K,K//2::K][:H,:82]
  B=Image.new('RGBA',(82,alt),(0,0,0,0));B.alpha_composite(Image.open(M+corpo+'.png').convert('RGBA'));B=np.asarray(B).astype(int)[oy:oy+H]
  r,g,b=S[...,0],S[...,1],S[...,2]
  bg=(np.abs(S-[255,0,255]).sum(2)<150);fg=~bg;cm=B[...,3]>0
  pal=np.unique(B[...,:3][cm],axis=0)
  dpal=np.abs(S[:,:,None,:]-pal[None,None]).sum(3).min(2)
  dloc=np.abs(S-B[...,:3]).sum(2)
  clara=S.sum(2)>=420
  pele=fg&cm&(((dloc<=48)&(S.sum(2)>=330))|(dloc<=18)|((dpal<=22)&clara))
  y0=topo-oy
  pfora=fg&~cm&(dpal<=40)&(S.sum(2)>=420)
  pele|=pfora
  lay=fg&~pele;lay[:y0]=False
  # fora do corpo: só roupa de verdade (nada de pele solta)
  buraco=cm&bg;buraco[:y0]=False
  ok=lay.copy();idx=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True)
  C=S.copy()
  for y,x in zip(*np.where(buraco)):C[y,x]=S[idx[0][y,x],idx[1][y,x]]
  fim=lay|buraco
  o=np.zeros((130,82,4),np.uint8);n=min(H,130-oy);sub=o[oy:oy+n];f=fim[:n];sub[...,:3][f]=C[:n][f];sub[...,3][f]=255
  Image.fromarray(o).save(out)
  conserta(out,log=False)
  L=np.asarray(Image.open(out).convert('RGBA')).copy()
  for it in range(3):
    la=L[...,3]>0;rgb=L[...,:3].astype(int);sat=rgb.max(2)-rgb.min(2);cz=la&(sat<=14)
    pc=np.pad(cz,1);pl=np.pad(la,1);sh=la.shape
    vc=sum(pc[1+a:1+a+sh[0],1+b2:1+b2+sh[1]] for a in (-1,0,1) for b2 in (-1,0,1) if (a,b2)!=(0,0))
    vl=sum(pl[1+a:1+a+sh[0],1+b2:1+b2+sh[1]] for a in (-1,0,1) for b2 in (-1,0,1) if (a,b2)!=(0,0))
    al=la&(sat>14)&(sat<75)&(vc>=5)&(vc>=vl*0.7);m=rgb.mean(2).round().astype(np.uint8)
    for c in range(3):L[...,c][al]=m[al]
  Image.fromarray(L).save(out);croma(out)
  L=np.asarray(Image.open(out).convert('RGBA')).copy();la=L[...,3]>0
  R,G,Bb=[L[...,i].astype(int) for i in range(3)];rx=la&(R-G>12)&(Bb-G>12);e=rx&(R+G+Bb<330);L[e,:3]=(44,26,30)
  c2=rx&~e;L[c2,2]=np.minimum(L[c2,2],L[c2,1]+4)
  # saturação mínima nas partes coloridas (o cinza continua tingível)
  a=L.astype(float);rgb=a[...,:3];s=rgb.max(2)-rgb.min(2);alvo=la&(s>14)&(s<30);mm=rgb.mean(2,keepdims=True)
  k=np.where(alvo,30/np.maximum(s,1),1)[...,None];a[...,:3]=np.clip(mm+(rgb-mm)*k,0,255);L=a.round().astype(np.uint8)
  Image.fromarray(L).save(out)
  print(out.split('/')[-1],'pele aberta',int(pele[y0:].sum()),'buracos cobertos',int(buraco.sum()))
