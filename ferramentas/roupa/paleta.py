import numpy as np
from PIL import Image
from scipy import ndimage
M='/home/claude/terraria-ficha/manequim/'
def gera(zoom,K,corpo,out,H=124,oy=8,W=82,topo=42,ncor=28,alt=142,ox=0):
  Z=np.asarray(Image.open(zoom).convert('RGB')).astype(int)
  S=Z[K//2::K,K//2::K][:H,:W]
  B=Image.new('RGBA',(82,alt),(0,0,0,0));B.alpha_composite(Image.open(M+corpo+'.png').convert('RGBA'))
  B=np.asarray(B).astype(int)[oy:oy+H,ox:ox+W]
  r,g,b=S[...,0],S[...,1],S[...,2]
  bg=(r-g>70)&(b-g>70)
  fg=~bg
  # paleta: quantiza só a frente
  if ncor==0:
    pal=np.zeros((0,3),int);lab=None;P=S.copy()
  else:
   pix=S[fg].astype(np.uint8).reshape(-1,1,3)
   q=Image.fromarray(pix,'RGB').quantize(ncor,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
   pal=np.array(q.getpalette()[:ncor*3]).reshape(-1,3);lab=np.asarray(q).reshape(-1)
   P=S.copy();P[fg]=pal[lab]
  # cores roxas da paleta (mistura com o magenta) viram contorno escuro
  pr,pg,pb=pal[:,0],pal[:,1],pal[:,2]
  roxa=(pr-pg>20)&(pb-pg>20)
  esc=np.array([44,26,30])
  for i in np.where(roxa)[0]:
    m=np.zeros(fg.sum(),bool);m[lab==i]=True;idx=np.where(fg)
    P[idx[0][m],idx[1][m]]=esc if pal[i].sum()<420 else (pal[i][0],pal[i][1],min(pal[i][2],pal[i][1]))
  rr,gg,bb=P[...,0],P[...,1],P[...,2]
  rx=fg&(rr-gg>18)&(bb-gg>18)
  e=rx&(P.sum(2)<420);P[e]=esc;c=rx&~e;P[...,2][c]=np.minimum(bb[c],gg[c]+4)
  corpo_m=B[...,3]>0
  y0=topo-oy
  lay=fg.copy();lay[:y0]=False
  xs=np.where(corpo_m[y0-2])[0];x0,x1=xs.min()-1,xs.max()+2
  zona=np.zeros_like(lay);zona[y0:y0+8,x0:x1]=True
  R,G,Bl=P[...,0],P[...,1],P[...,2]
  sat=P.max(2)-P.min(2)
  ouro=(R>150)&(G*100>R*68)&(Bl*10<G*7)&(Bl<128)
  pelec=((R>G+12)&(G>=Bl-8)&(sat>28))|((R>=180)&(R-G>=35)&(Bl>=90))
  pesc=zona&lay&pelec&~ouro&corpo_m
  lay&=~pesc
  bpal=np.unique(B[...,:3][B[...,3]>0],axis=0);bpal=bpal[(bpal[:,0]>140)&(bpal[:,0]>bpal[:,1]+20)]
  dpel=np.abs(P[:,:,None,:]-bpal[None,None]).sum(3).min(2)
  pele=lay&~zona&(dpel<=12)&~ouro
  ok=lay&~pele
  buraco=corpo_m&~lay&~pesc&~zona;buraco[:y0]=False
  idx=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True)
  C=P.copy()
  for m in (pele,buraco):
    for y,x in zip(*np.where(m)):C[y,x]=P[idx[0][y,x],idx[1][y,x]]
  fim=ok|pele|buraco
  o=np.zeros((130,82,4),np.uint8);n=min(H,130-oy)
  sub=o[oy:oy+n,ox:ox+W];f=fim[:n];sub[...,:3][f]=C[:n][f];sub[...,3][f]=255
  a=o.astype(float);rgb=a[...,:3];al=o[...,3]>0;s=rgb.max(2)-rgb.min(2);alvo=al&(s>12)&(s<30);mm=rgb.mean(2,keepdims=True)
  k=np.where(alvo,30/np.maximum(s,1),1)[...,None];a[...,:3]=np.clip(mm+(rgb-mm)*k,0,255)
  o=a.round().astype(np.uint8);Image.fromarray(o).save(out)
  print(out,'cores',len(np.unique(o[al][:,:3],axis=0)),'roxas',int(roxa.sum()),'pescoço',int(pesc.sum()),'pele',int(pele.sum()),'buracos',int(buraco.sum()))
