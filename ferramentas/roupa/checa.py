# renderiza todas as raças/tamanhos com pele verde-pura e conta pele aparecendo abaixo do pescoço
import asyncio,base64,io,sys,json
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
async def main():
  res={}
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for raca in ['Humano','Goblin','Anão','Elfo','Orc']:
      pg=await b.new_page();await pg.goto('http://localhost:8765/index.html');await pg.wait_for_timeout(700)
      val=await pg.evaluate("r=>[...document.querySelectorAll('#raca option')].map(o=>o.value).find(v=>v.endsWith('||'+r))",raca)
      await pg.evaluate("v=>{const s=document.getElementById('raca');s.value=v;s.dispatchEvent(new Event('input',{bubbles:true}))}",val)
      await pg.evaluate("()=>{try{mqCarrega()}catch(e){}}");await pg.wait_for_timeout(2500)
      for sx in 'mf':
       for t in ['magro','medio','forte']:
         ap={'roupa':'roupa_elfo','corpo':t,'corP':'#00ff00','corR':'#808080','cab':'cabelo_careca','barba':''}
         u=await pg.evaluate("([ap,sx])=>mqCompor(apNorm(ap,sx),sx).toDataURL()",[ap,sx])
         im=np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')).astype(int)
         r,g,bb,a=[im[...,i] for i in range(4)]
         verde=(a>0)&(g>r+60)&(g>bb+60)
         ys=np.where(verde.any(1))[0]
         # queixo: última linha da cabeça = primeira linha com roupa cinza abaixo da cabeça
         rows=[y for y in range(im.shape[0]) if verde[y].sum()>0]
         # pescoço acaba na linha onde a roupa começa + 6
         roupa=(a>0)&~verde
         cnt=verde.sum(1);yy=[y for y in range(len(cnt)) if cnt[y]>=6];y0=(yy[-1]+2) if yy else 60
         n=int(verde[y0:].sum());pts=list(zip(*np.where(verde[y0:])))[:6]
         n=(n,y0,[(int(a)+y0,int(b)) for a,b in pts])
         res[f'{raca}-{sx}-{t}']=n
         Image.fromarray(im.astype(np.uint8)).save(f'/tmp/it/chk_{raca}_{sx}_{t}.png')
      await pg.close()
    await b.close()
  print(json.dumps(res,ensure_ascii=False))
asyncio.run(main())
