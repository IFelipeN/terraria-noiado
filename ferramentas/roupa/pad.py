from PIL import Image
def pad(src,dst,K=6,oy=8):
  a=Image.open(src).convert('RGB');b=Image.new('RGB',(82*K,130*K),(255,0,255));b.paste(a,(0,oy*K));b.save(dst)
