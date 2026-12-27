/* Terraria de Noiadão: liga a ficha à sala do Owlbear Rodeo */
(()=>{
const K='tdn.ger',FK='tdn.ficha',SK='tdn.s';
const DEF=()=>({r:1,i:0,o:[],bau:{},log:[]});
async function mut(fn){
  const m=await OBR.room.getMetadata();const g=Object.assign(DEF(),JSON.parse(JSON.stringify(m[K]||{})));
  fn(g);while(g.log.length>20&&JSON.stringify(g).length>14000)g.log.pop();
  await OBR.room.setMetadata({[K]:g});return g;
}
function fechar(rot){
  const x=document.createElement('button');x.textContent=rot;x.title='Fecha e volta pra mesa';
  x.style.cssText='position:fixed;right:10px;bottom:10px;z-index:9999';x.onclick=()=>OBR.modal.close(TDN.SOVER?'tdn.ver':'tdn.ficha');document.body.append(x);
}
OBR.onReady(async()=>{
  if(TDN.SOVER){
    /* modo mestre/colega: mostra a ficha de outro jogador, sem salvar nada aqui */
    const alvo=localStorage.getItem('tdn-ver');
    const faixa=document.createElement('div');
    faixa.style.cssText='position:sticky;top:0;z-index:9998;background:#a8323a;color:#fff;text-align:center;padding:6px 10px;border-bottom:3px solid #0d1338;font:20px VT323,monospace';
    document.body.prepend(faixa);
    const aplicar=L=>{const p=L.find(x=>x.id===alvo),o=p?.metadata?.[SK];
      if(!o){faixa.textContent='Esse jogador não está na sala agora, ou ainda não abriu a ficha.';return}
      TDN.carregar(o);faixa.textContent=`Vendo a ficha de ${o.nome||'personagem sem nome'} (${p.name}). Atualiza sozinha. O que você mexer aqui não salva.`};
    aplicar(await OBR.party.getPlayers());OBR.party.onChange(aplicar);fechar('Fechar');return;
  }
  const eu=await OBR.player.getName();
  const btn=document.getElementById('invSend');if(btn)btn.hidden=false;
  window.TDNenviar=(id,q)=>mut(g=>{g.bau[id]=(g.bau[id]||0)+q;g.log.unshift([Date.now(),'item',`${eu} mandou ${q}× ${TDN.ITEMS[id].n} pro baú`,eu])});
  let t=0;const pub=()=>{clearTimeout(t);t=setTimeout(()=>{try{OBR.player.setMetadata({[FK]:TDN.resumo(),[SK]:TDN.copia()})}catch(e){}},500)};
  window.TDNsalvou=pub;pub();
  fechar('Fechar ficha');
});
})();
