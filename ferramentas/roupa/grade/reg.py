import numpy as np;from PIL import Image
from scipy import ndimage
G=np.asarray(Image.open('/home/claude/gem/ppa/gem_full.png').convert('RGB')).astype(float)
R=np.asarray(Image.open('/home/claude/terraria-noiado/ferramentas/roupa/pequenos/ciano/orig3_elfo_f.png').convert('RGB')).astype(float)
def samp(img,x,y):
  return np.stack([ndimage.map_coordinates(img[...,c],[y,x],order=1) for c in range(3)],-1)
res=[]
for i in range(3):
  X0=560+i*496;Y0=228
  # pontos do centro de cada pixel do sprite na cabeça (linhas 0..~34 do recorte)
  yy,xx=np.mgrid[0:36,0:82];px=X0+xx*6+3;py=Y0+yy*6+3
  ref=R[py,px];m=~((ref[...,0]>150)&(ref[...,1]<110)&(ref[...,2]>150))
  best=None
  for s in np.arange(0.645,0.668,0.001):
    for tx in np.arange(-8,8.01,0.5):
      for ty in np.arange(-8,8.01,0.5):
        g=samp(G,px*s+tx,py*s+ty)
        e=np.abs(g-ref)[m].mean()
        if best is None or e<best[0]:best=(e,s,tx,ty)
  print(i,best);res.append(best)
np.save('reg.npy',np.array(res))
