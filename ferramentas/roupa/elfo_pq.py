# roupa de elfo nos corpos pequenos: proc do humano, sem clarear o cinza.
# Da cintura pra baixo (luva, cinto, calça, bota) não tem pele à mostra: o que o proc achou que era pele (brilho do couro) volta a ser a cor da captura.
import sys;sys.path.insert(0,'/home/claude/gem')
import numpy as np;from PIL import Image
from pad import pad;from proc_hum import proc
M='/home/claude/terraria-ficha/manequim/'
def elfo(cap,corpo,out,quadril=40,ycouro=60):
  pad(cap,'/tmp/it/_pze.png');proc('/tmp/it/_pze.png',corpo,out,ya=36,quadril=quadril)
  L=np.asarray(Image.open(out).convert('RGBA')).copy();r=L[...,:3].astype(float);la=L[...,3]>0
  sat=r.max(-1)-r.min(-1);gz=la&(sat<=26)&(r.mean(-1)>55)
  for c in range(3):L[...,c][gz]=np.clip(r[...,c][gz]/1.38,0,255).astype(np.uint8)
  Z=np.asarray(Image.open('/tmp/it/_pze.png').convert('RGB')).astype(int);S=Z[3::6,3::6][:130,:82]
  fig=np.abs(S-[255,0,255]).sum(2)>=150
  cm=np.asarray(Image.open(M+corpo+'.png').convert('RGBA'))[...,3]>0
  volta=fig&(L[...,3]==0)&(np.arange(130)[:,None]>=ycouro)&cm
  L[volta,:3]=S[volta];L[volta,3]=255
  Image.fromarray(L).save(out);return int(volta.sum())
if __name__=='__main__':print(elfo(*sys.argv[1:4]))
