# Trapos nos corpos pequenos: proc do humano, mas sem clarear o cinza (o Trapos humano não foi clareado)
import sys;sys.path.insert(0,'/home/claude/gem')
import numpy as np;from PIL import Image
from pad import pad;from proc_hum import proc
def orc(cap,corpo,out):
  pad(cap,'/tmp/it/_pzo.png');proc('/tmp/it/_pzo.png',corpo,out,ya=36)
  L=np.asarray(Image.open(out).convert('RGBA')).copy();r=L[...,:3].astype(float);la=L[...,3]>0
  sat=r.max(-1)-r.min(-1);gz=la&(sat<=26)&(r.mean(-1)>55)
  for c in range(3):L[...,c][gz]=np.clip(r[...,c][gz]/1.38,0,255).astype(np.uint8)
  Image.fromarray(L).save(out)
if __name__=='__main__':orc(*sys.argv[1:4])
