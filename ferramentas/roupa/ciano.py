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
def e_ciano(a):return ((a[...,1]>a[...,0]+40)&(a[...,2]>a[...,0]+40)&(np.abs(a[...,1]-a[...,2])<45))|((a[...,1]>a[...,0]+20)&(a[...,2]>a[...,0]+15)&(np.abs(a[...,1]-a[...,2])<30)&(a[...,:3].mean(-1)<90))  # inclui o ciano bem escuro do contorno
def volta(S,pal):
  # S: pixels ciano (N,3); pal: paleta da pele do corpo (M,3)
  l=S[:,1:].mean(1)/K;lp=lum(pal.astype(float))
  return pal[np.abs(l[:,None]-lp[None,:]).argmin(1)]
def proc(cap,corpo,out,topo=43,clarear=False,fivela=False,alvo=181,sujeira=False,creme=False,fixo=False,leve=False):
  # leve=True: captura já endireitada pela grade.py (sem ruído) -> não roda as limpezas de pontinho, que apagam detalhe de 1 pixel (botão da bolsa)
  # cap: recorte 492x696 da captura (coluna 0 = coluna 0 do corpo, linha 0 = linha 8 do corpo), blocos 6x6
  Z=np.asarray(Image.open(cap).convert('RGB')).astype(int);S=Z[3::6,3::6][:116,:82]
  B=np.asarray(Image.open(corpo).convert('RGBA')).astype(int);pal=np.unique(B[B[...,3]>0][:,:3],axis=0)
  r,g,b=S[...,0],S[...,1],S[...,2]
  fundo=(r>150)&(g<110)&(b>150)&(r-g>80)&(b-g>60)
  # franja arroxeada (fundo magenta misturado no contorno): só some se encostar no fundo; dentro da figura vira cinza escuro do mesmo brilho
  from scipy import ndimage
  roxo=(r>g+35)&(b>g+35)&~fundo
  borda=roxo&ndimage.binary_dilation(fundo)
  fundo=fundo|borda
  den=roxo&~borda
  S=S.copy();S[den]=np.repeat(S[den].mean(1,keepdims=True).astype(int),3,1)
  r,g,b=S[...,0],S[...,1],S[...,2]
  L=np.zeros((130,82,4),np.uint8);A=L[8:124]
  ok=~fundo;ok[:topo-8]=False
  A[ok,:3]=S[ok];A[ok,3]=255
  sk=ok&e_ciano(S)
  # queixo/pescoço logo abaixo do rosto: o Flow às vezes pinta com pele normal (não ciano) -> também é pele
  qx=np.zeros_like(ok);qx[topo-8:topo-8+6]=True
  # só na largura do pescoço do corpo (senão a ombreira de bronze vira pele)
  pc=B[43,:,3]>0;xs=np.nonzero(pc)[0]
  if len(xs):qx[:,:max(0,xs.min()-1)]=False;qx[:,xs.max()+2:]=False
  sk|=ok&qx&(r>g+25)&(r>b+40)
  A[sk,:3]=volta(S[sk],pal);A[sk,3]=254
  # contorno da pele (ciano escuro / verde-azulado escuro na borda da figura): vira contorno preto, igual ao da roupa
  # (pele mapeada no contorno ficava verde-oliva no goblin)
  from scipy import ndimage
  escuro=ok&((e_ciano(S)&(g<80))|((g>r+20)&(b>r+15)&((r+g+b)/3<90)))
  borda=ndimage.binary_dilation(~ok,structure=np.ones((3,3)))
  ct=escuro&borda
  if False:A[ct,:3]=[22,22,24];A[ct,3]=255  # desligado: o Felipe não gostou do contorno preto
  # pontinho solto (ruído do Flow) no meio do pano cinza: vira a cor mediana dos vizinhos
  rgb=A[...,:3].astype(int);sat=rgb.max(-1)-rgb.min(-1);ve=A[...,3]==255
  cinza=ve&(sat<=26)
  for y in range(1,115):
    for x in range(1,81):
      if ve[y,x] and sat[y,x]>26 and not leve:
        viz=cinza[y-1:y+2,x-1:x+2].sum()
        if viz>=5:A[y,x,:3]=np.median(rgb[y-1:y+2,x-1:x+2][cinza[y-1:y+2,x-1:x+2]],0).astype(np.uint8)
  # pontinho claro isolado (ruído branco/acinzentado do Flow) no pano: vira a mediana dos vizinhos
  rgb=A[...,:3].astype(int);lm=rgb.mean(-1);ve=A[...,3]==255
  for y in range(1,115):
    for x in range(1,81):
      if not ve[y,x] or leve:continue
      jan=ve[y-1:y+2,x-1:x+2].copy();jan[1,1]=False
      if jan.sum()<7:continue
      vz=lm[y-1:y+2,x-1:x+2][jan];md=np.median(vz)
      if lm[y,x]-md>40 and (vz>md+30).sum()<=1:A[y,x,:3]=np.median(rgb[y-1:y+2,x-1:x+2][jan],0).astype(np.uint8)
  if fivela:
    # fivela: pedacinho claro no cinto (o Flow pinta bege) vira cinza, pra pegar a cor da roupa como antes
    from scipy import ndimage
    rgb=A[...,:3].astype(int);lm=rgb.mean(-1);ve=A[...,3]==255
    esc=(A[...,3]>0)&(lm<50)
    # cinto: primeira linha (do meio da figura pra baixo) com 10+ pixels pretos seguidos; a fivela fica nessa faixa de 4 linhas, perto do centro
    ys,xs=np.nonzero(A[...,3]>0);y0,y1=ys.min(),ys.max();xc=(xs.min()+xs.max())/2
    def corrida(l):
      m=b=0
      for v in l:b=b+1 if v else 0;m=max(m,b)
      return m
    cand=np.zeros_like(ve)
    for y in range(int(y0+(y1-y0)*0.4),int(y0+(y1-y0)*0.8)):
      if corrida(esc[y])>=10:cand[y:y+4]=True;break
    # fivela bege (o Flow às vezes pinta ela bege/dourada): tom quente claro no meio da cintura
    q=np.zeros_like(ve);q[int(y0+(y1-y0)*0.4):int(y0+(y1-y0)*0.8)]=True
    cand|=q&(rgb[...,0]-rgb[...,2]>25)&(lm>90)
    cand[:,:int(xc-10)]=False;cand[:,int(xc+11):]=False
    cand&=ve&(lm>95)
    cand&=~ndimage.binary_erosion(cand|~ve,iterations=0) if False else cand
    lb,n=ndimage.label(cand)
    for k in range(1,n+1):
      c=lb==k
      if c.sum()>30:continue
      l=lm[c].astype(float)
      A[...,0][c]=A[...,1][c]=A[...,2][c]=np.clip(l,0,255).astype(np.uint8)  # fivela vira cinza: pega a cor da roupa, como antes
  if clarear:
    # cinza da roupa: escala pra o tom claro do pano (75%) ficar em 181, como no aventureiro que já estava bom
    rgb=A[...,:3].astype(float);la=A[...,3]==255;sat=rgb.max(-1)-rgb.min(-1);gz=la&(sat<=26)&(rgb.mean(-1)>40)
    k=alvo/np.percentile(rgb.mean(-1)[gz],75)
    for c in range(3):A[...,c][gz]=np.clip(rgb[...,c][gz]*k,0,255).astype(np.uint8)
  if creme:
    # calça clara (patrulheiro): cinza muito claro pegaria a cor da capa (manchas verdes na calça) -> vira creme, fica com a cor do desenho
    rgb=A[...,:3].astype(int);sat=rgb.max(-1)-rgb.min(-1);cl=(A[...,3]==255)&(sat<=26)&(rgb.mean(-1)>150)
    if leve:cl&=(rgb[...,0]-rgb[...,2]>=18)  # só o que já veio quente (calça creme); cinza neutro da túnica continua pano
    l=rgb.mean(-1)
    A[cl,0]=np.clip(l[cl]+8,0,250);A[cl,1]=np.clip(l[cl]-2,0,240);A[cl,2]=np.clip(l[cl]-30,0,215)
    # cinza claro colado na calça creme também é calça (2 passadas)
    from scipy import ndimage
    for _ in range(0 if leve else 6):
      rgb=A[...,:3].astype(int);sat=rgb.max(-1)-rgb.min(-1);l=rgb.mean(-1)
      cr=(A[...,3]==255)&(sat>26)&(l>140)&(rgb[...,0]>rgb[...,2]+20)
      cz=(A[...,3]==255)&(sat<=26)&(l>110)&ndimage.binary_dilation(cr)
      A[cz,0]=np.clip(l[cz]+8,0,250);A[cz,1]=np.clip(l[cz]-2,0,240);A[cz,2]=np.clip(l[cz]-30,0,215)
  if fixo:
    # acessório fixo (couro, calça, bronze): pedacinho cinza (até 12 px) cercado de acessório colorido não é capa -> pega a cor mediana da volta
    from scipy import ndimage
    rgb=A[...,:3].astype(int);sat=rgb.max(-1)-rgb.min(-1);ve=A[...,3]==255
    cz=ve&(sat<=26)&(rgb.mean(-1)>35);col=ve&(sat>26)
    lb,n=ndimage.label(cz)
    for k in range(1,n+1):
      c=lb==k
      if c.sum()>30:continue
      an=ndimage.binary_dilation(c)&~c
      if an.sum()==0 or (an&col).sum()/an.sum()<0.5:continue
      A[c,:3]=np.median(rgb[an&col],0).astype(np.uint8)
  if sujeira:
    # sujeira verde-azulada que sobrou (não é ciano nem pano): vira contorno bem escuro
    rr,gg,bb=[A[...,c].astype(int) for c in range(3)]
    su=(A[...,3]==255)&(gg>rr+20)&(bb>rr+15)
    A[su,:3]=[20,18,20]
  # contorno arroxeado (magenta do fundo misturado no contorno da roupa): vira o contorno da peça do lado (o vizinho mais escuro que não é roxo)
  for _ in range(2):
    rgb=A[...,:3].astype(int);lm=rgb.mean(-1);ve=A[...,3]>0
    rx=ve&(rgb[...,0]>rgb[...,1]+10)&(rgb[...,2]>rgb[...,1]+10)&(lm<110)
    nv=A.copy()
    for y,x in np.argwhere(rx):
      best=None
      for dy in (-1,0,1):
        for dx in (-1,0,1):
          yy,xx=y+dy,x+dx
          if (dy or dx) and 0<=yy<A.shape[0] and 0<=xx<A.shape[1] and ve[yy,xx] and not rx[yy,xx]:
            if best is None or lm[yy,xx]<lm[best]:best=(yy,xx)
      if best is not None:nv[y,x]=A[best]
      else:v=int(lm[y,x]);nv[y,x,:3]=[v,v,v]
    A[...]=nv
  # pixel solto fora da figura (no máximo 1 vizinho): some
  for _ in range(2):
    op=L[...,3]>0;nb=sum(np.roll(np.roll(op,dy,0),dx,1) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx)
    L[op&(nb<=1)]=0
  Image.fromarray(L).save(out);return int(ok.sum()),int(sk.sum())
def ciano_mascara(src,dst,esq,dir,queixo=40):
  # esq/dir: máscaras de pele no tamanho do corpo (130x82); lado = linhas 8..124, esquerda em x=0, direita em x=85
  L=np.asarray(Image.open(src).convert('RGBA')).astype(float)
  m=np.zeros(L.shape[:2],bool)
  e=esq.copy();e[:queixo]=False;d=dir.copy();d[:queixo]=False
  m[:,:82]|=e[8:124];m[:,85:167]|=d[8:124]
  v=np.clip(lum(L)*K,0,255)
  L[m,0]=0;L[m,1]=v[m];L[m,2]=v[m]
  Image.fromarray(L.astype(np.uint8)).save(dst);return int(m.sum())
def alca(cap,corpo,out,**kw):
  # roupa começa na linha 43 (queixo vem da cabeça), mas o pano que sobe acima disso (alça no ombro) volta:
  # nas linhas 40-42 entra o pano (cinza e o contorno colado nele); o resto dessas linhas vem do corpo (pescoço), marcado como pele
  from scipy import ndimage
  proc(cap,corpo,out,topo=43,**kw);proc(cap,corpo,'/tmp/_t40.png',topo=40,**kw)
  A=np.asarray(Image.open(out).convert('RGBA')).copy();T=np.asarray(Image.open('/tmp/_t40.png').convert('RGBA')).astype(int)
  B=np.asarray(Image.open(corpo).convert('RGBA'))
  f=np.zeros(A.shape[:2],bool);f[40:43]=True
  rgb=T[...,:3];pano=(T[...,3]==255)&(rgb.max(-1)-rgb.min(-1)<=26)&(rgb.mean(-1)>60)&f
  if not pano.any():return 0
  junto=ndimage.binary_dilation(pano)&(T[...,3]==255)&f
  m=pano|junto
  A[m]=T[m].astype(np.uint8)
  resto=f&~m&(B[...,3]>0)
  A[resto,:3]=B[resto,:3];A[resto,3]=254
  Image.fromarray(A).save(out);return int(m.sum())
def pescoco_entidade(out,corpo,y0=43,y1=49):
  # o começo do pescoço tem que ser igual ao esqueleto entidade: pele da roupa nessas linhas vira o pixel do corpo
  O=np.asarray(Image.open(out).convert('RGBA')).copy();B=np.asarray(Image.open(corpo).convert('RGBA'))
  f=np.zeros(O.shape[:2],bool);f[y0:y1]=True
  m=f&(O[...,3]==254)&(B[...,3]>0)
  xs=np.nonzero(B[43,:,3]>0)[0];cx=np.zeros(O.shape[:2],bool);cx[:,max(0,xs.min()-1):xs.max()+2]=True;m&=cx
  rgb=O[...,:3].astype(int);esc=f&(O[...,3]==255)&(rgb.mean(-1)<70)&(B[...,3]>0)
  for y,x in np.argwhere(esc):
    if (O[y-1:y+2,x-1:x+2,3]==254).sum()>=3:m[y,x]=True
  O[m,:3]=B[m,:3];O[m,3]=254;Image.fromarray(O).save(out);return int(m.sum())
def parte3(raw,i,out,y0=332):
  # imagem com 3 corpos (escala 3, começando em x=2, y=338): tira o corpo i (0 magro,1 médio,2 forte) e monta no formato de 6x6 que o proc usa
  Z=np.asarray(Image.open(raw).convert('RGB'))
  S=np.zeros((116,82,3),np.uint8)
  for r in range(116):
    for c in range(82):
      x=2+3*(85+i*85+c)+1;y=338+3*r+1-y0
      S[r,c]=Z[y,x] if 0<=y<Z.shape[0] and x<Z.shape[1] else [255,0,255]
  Image.fromarray(np.kron(S,np.ones((6,6,1),np.uint8))).save(out)
def parte16(raw,i,out):
  # captura 1020x348 (amostra 340x116 desenhada a 3x): corpo i (0 magro,1 médio,2 forte) no formato 6x6 do proc
  Z=np.asarray(Image.open(raw).convert('RGB'))[1::3,1::3][:116,:340]
  S=Z[:,85+i*85:85+i*85+82]
  Image.fromarray(np.kron(S,np.ones((6,6,1),np.uint8))).save(out)
def alisa(out,passadas=2,tol=28):
  # pixel solto dentro da roupa (diferente dos 4 vizinhos, e 3+ vizinhos parecidos entre si): vira a cor desses vizinhos
  A=np.asarray(Image.open(out).convert('RGBA')).astype(int)
  for _ in range(passadas):
    N=A.copy()
    for y in range(1,A.shape[0]-1):
      for x in range(1,A.shape[1]-1):
        if A[y,x,3]!=255:continue
        vz=[A[y-1,x],A[y+1,x],A[y,x-1],A[y,x+1]]
        if any(v[3]==0 for v in vz):continue
        c=A[y,x,:3]
        if min(np.abs(v[:3]-c).sum() for v in vz)<=tol:continue
        for v in vz:
          par=[w for w in vz if np.abs(w[:3]-v[:3]).sum()<=tol]
          if len(par)>=3:
            N[y,x,:3]=np.mean([w[:3] for w in par],0).astype(int);N[y,x,3]=max(w[3] for w in par) if v[3]!=254 else 254;break
    A=N
  Image.fromarray(A.astype(np.uint8)).save(out)
