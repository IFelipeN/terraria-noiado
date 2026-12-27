/* Terraria de Noiadão: liga a ficha à sala do Owlbear Rodeo */
(()=>{
const K='tdn.ger',FK='tdn.ficha';
const DEF=()=>({r:1,i:0,o:[],bau:{},log:[]});
async function mut(fn){
  const m=await OBR.room.getMetadata();const g=Object.assign(DEF(),JSON.parse(JSON.stringify(m[K]||{})));
  fn(g);while(g.log.length>20&&JSON.stringify(g).length>14000)g.log.pop();
  await OBR.room.setMetadata({[K]:g});return g;
}
OBR.onReady(async()=>{
  const eu=await OBR.player.getName();
  const btn=document.getElementById('invSend');if(btn)btn.hidden=false;
  window.TDNenviar=(id,q)=>mut(g=>{g.bau[id]=(g.bau[id]||0)+q;g.log.unshift([Date.now(),'item',`${eu} mandou ${q}× ${TDN.ITEMS[id].n} pro baú`,eu])});
  let t=0;const pub=()=>{clearTimeout(t);t=setTimeout(()=>{try{OBR.player.setMetadata({[FK]:TDN.resumo()})}catch(e){}},400)};
  window.TDNsalvou=pub;pub();
  const x=document.createElement('button');x.textContent='Fechar ficha';x.title='Fecha a ficha e volta pra mesa';
  x.style.cssText='position:fixed;right:10px;bottom:10px;z-index:9999';x.onclick=()=>OBR.modal.close('tdn.ficha');document.body.append(x);
});
})();
