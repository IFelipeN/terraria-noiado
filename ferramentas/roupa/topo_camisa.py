# parte de cima da aventureira (acima do cinto) vem do Gemini (com peito); cinto, calça e bota ficam os atuais
import numpy as np
from PIL import Image
M='/home/claude/terraria-ficha/manequim/'
def troca(layer,roupa,out,ycinto):
  O=np.asarray(Image.open(M+roupa).convert('RGBA')).copy();L=np.asarray(Image.open(layer).convert('RGBA')).copy()
  sat=lambda A:A[...,:3].astype(int).max(-1)-A[...,:3].astype(int).min(-1)
  reg=np.zeros(O.shape[:2],bool);reg[:ycinto]=True
  og=reg&(O[...,3]>0)&(sat(O)<=26);lo=O[...,:3].astype(float).mean(-1)
  lg=reg&(L[...,3]>0)&(sat(L)<=40);ll=L[...,:3].astype(float).mean(-1)
  a,b=np.percentile(ll[lg],[2,98]);c,d=np.percentile(lo[og],[2,98])
  N=O.copy();N[reg]=L[reg]
  v=np.clip((ll[lg]-a)/max(b-a,1)*(d-c)+c,lo[og].min(),lo[og].max()).round().astype(np.uint8)
  for k in range(3):N[...,k][lg]=v
  # outra cor (marrom/azulado do Gemini) na camisa -> cinza também
  out_=reg&(N[...,3]>0)&(sat(N)>26)&~(np.abs(N[...,:3].astype(int)-[96,34,35]).sum(-1)<60)
  m=N[...,:3].astype(float).mean(-1);vv=np.clip((m-a)/max(b-a,1)*(d-c)+c,lo[og].min(),lo[og].max()).round().astype(np.uint8)
  for k in range(3):N[...,k][out_]=vv[out_]
  Image.fromarray(N).save(out)
