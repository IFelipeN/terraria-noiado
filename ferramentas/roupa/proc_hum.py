# Trapos em corpo humano: captura registrada (82x130, K=6, linha 0 = linha 0 do corpo)
import sys,numpy as np
from PIL import Image
sys.path.insert(0,'/home/claude/gem')
from processa_pele import processa_pele
from acabamento import acabamento
M='/home/claude/terraria-ficha/manequim/'
def _viz(m):
  p=np.pad(m,1);s=m.shape
  return sum(p[1+a:1+a+s[0],1+b:1+b+s[1]].astype(int) for a in(-1,0,1) for b in(-1,0,1) if (a,b)!=(0,0))
def proc(zoom,corpo,out,K=6,topo=36,quadril=70,ya=90,fonte=None):
  Z=np.asarray(Image.open(zoom).convert('RGB')).astype(int);S=Z[K//2::K,K//2::K][:130,:82].copy()
  fonte=fonte or corpo
  B=np.asarray(Image.open(M+fonte+'.png').convert('RGBA')).astype(int);cm=B[...,3]>0
  bg=np.abs(S-[255,0,255]).sum(2)<150
  # alinha braços: por linha, estica/encolhe cada metade pra borda da figura bater com a borda do corpo
  cx=41
  S2=S.copy()
  for y in range(topo,ya):
    fx=np.where(~bg[y])[0];bx=np.where(cm[y])[0]
    if len(fx)<2 or len(bx)<2:continue
    fl,fr,bl,br=fx.min(),fx.max(),bx.min(),bx.max()
    for x in range(82):
      if x<cx and bl<cx: sx=fl+(x-bl)*(cx-fl)/(cx-bl)
      elif x>=cx and br>cx: sx=cx+(x-cx)*(fr-cx)/(br-cx)
      else: continue
      sx=int(round(sx))
      S2[y,x]=S[y,sx] if 0<=sx<82 else (255,0,255)
  S=S2
  if fonte!=corpo:
    # de um corpo pro outro: por linha, borda do corpo-fonte -> borda do corpo-alvo
    Bt=np.asarray(Image.open(M+corpo+'.png').convert('RGBA')).astype(int);ct=Bt[...,3]>0
    S3=S.copy()
    for y in range(130):
      fx=np.where(cm[y])[0];tx=np.where(ct[y])[0]
      if len(fx)<2 or len(tx)<2:continue
      fl,fr,tl,tr=fx.min(),fx.max(),tx.min(),tx.max()
      for x in range(82):
        if x<cx: sx=cx-(cx-x)*(cx-fl)/max(cx-tl,1)
        else: sx=cx+(x-cx)*(fr-cx)/max(tr-cx,1)
        sx=int(round(sx));S3[y,x]=S[y,sx] if 0<=sx<82 else (255,0,255)
    S=S3;B=Bt;cm=ct
  r,g,b=S[...,0],S[...,1],S[...,2];bg=np.abs(S-[255,0,255]).sum(2)<150
  # pano roxo -> cinza (tingível)
  rx=~bg&(b>g+18)&(r>g+12);m=S.mean(2)
  for c in range(3):S[...,c][rx]=m[rx]
  # pele do Gemini: dentro do corpo vira a pele do corpo; fora do corpo vira fundo
  pele=~bg&(r>170)&(r-g>35)&(r-g<140)&(b<g+5)&~((r<200)&(g<120))
  S[pele&cm]=B[...,:3][pele&cm];S[pele&~cm]=(255,0,255)
  T=np.repeat(np.repeat(S,K,0),K,1).astype(np.uint8);tmp='/tmp/it/_reg.png';Image.fromarray(T).save(tmp)
  processa_pele(tmp,K,corpo,out,H=130,alt=130,topo=topo,oy=0)
  # linhas escuras soltas (contorno do corpo do Gemini fora do lugar)
  L=np.asarray(Image.open(out).convert('RGBA')).copy()
  for it in range(3):
    la=L[...,3]>0;rgb=L[...,:3].astype(int);esc=la&(rgb.sum(2)<230)
    so=esc&(_viz(la&~esc)<=1)&(_viz(~la)>=4)
    L[so]=0
  for it in range(3):
    la=L[...,3]>0;rgb=L[...,:3].astype(int);esc=la&cm&(rgb.sum(2)<320)
    so=esc&(_viz(la&~esc)<=1)&(_viz(~la)>=6)
    L[so]=0
  # fora do corpo: só perto do corpo (até 2 px) acima do quadril; saia pode abrir
  from scipy import ndimage
  dist=ndimage.distance_transform_edt(~cm)
  lim=np.where(np.arange(130)[:,None]<quadril,2,14)
  L[(dist>lim)&(L[...,3]>0)]=0
  # contorno avermelhado do corpo do Gemini dentro do corpo -> pele (transparente)
  rgb=L[...,:3].astype(int);la=L[...,3]>0
  borda=cm&(ndimage.binary_erosion(cm,iterations=1)==0)
  ct=la&cm&~borda&(np.abs(rgb-[96,34,35]).sum(2)<30)&(rgb[...,0]-rgb[...,1]>50)
  L[ct]=0
  # ilhas pequenas fora do corpo
  la=L[...,3]>0;lb,n=ndimage.label(la,structure=np.ones((3,3)))
  for i in range(1,n+1):
    q=lb==i
    if q.sum()<6 and not (q&cm).any():L[q]=0
  # cinza do pano mais claro (igual ao do orc) pra cor escolhida ficar viva
  rgb=L[...,:3].astype(float);la=L[...,3]>0;sat=rgb.max(2)-rgb.min(2);v=rgb.mean(2)
  gz=la&(sat<=26)&(v>40)
  for c in range(3):L[...,c][gz]=np.clip(rgb[...,c][gz]*1.38,0,255).astype(np.uint8)
  for it in range(3):
    la=L[...,3]>0;L[la&(_viz(la)<=0)]=0
  # pedaços soltos (não ligados à roupa principal) somem
  la=L[...,3]>0;lb,n=ndimage.label(la,structure=np.ones((3,3)));tam=ndimage.sum(la,lb,range(1,n+1))
  for i,t in enumerate(tam):
    if t<25:L[lb==i+1]=0
  Image.fromarray(L).save(out);acabamento(out)
  L=np.asarray(Image.open(out).convert('RGBA')).copy();la=L[...,3]>0;rgb=L[...,:3].astype(int);sat=rgb.max(2)-rgb.min(2)
  gz=la&(sat<=26)&(rgb.sum(2)>200);L[gz&(_viz(gz)==0)&~cm]=0
  # buraquinhos dentro da roupa (pele/contorno aparecendo em pontinho) -> vizinho
  for it in range(2):
    la=L[...,3]>0;bur=~la&cm&(_viz(la)>=6);bur[:topo]=False
    for y,x in zip(*np.where(bur)):
      vz=[L[yy,xx] for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (yy,xx)!=(y,x) and 0<=yy<130 and 0<=xx<82 and L[yy,xx,3]>0]
      L[y,x]=sorted(vz,key=lambda v:int(v[:3].sum()))[len(vz)//2]
  Image.fromarray(L).save(out)
