/* Terraria de Noiadão: liga a ficha à sala do Owlbear Rodeo */
(()=>{
const CK='tdn.cmb',CQ='tdn.cq.',K='tdn.ger',FK='tdn.ficha',SK='tdn.s',BK='tdn.bk.',EK='tdn.env.',KEY='tdn-ficha-v1',VIVO='tdn-bg-vivo';
const DEF=()=>({d:{n:1,h:8,f:'acao',ac:{}},o:[],bau:{},log:[],ev:{},seq:0});
async function mut(fn){
  const m=await OBR.room.getMetadata();const g=Object.assign(DEF(),JSON.parse(JSON.stringify(m[K]||{})));
  fn(g);while(g.log.length>20&&JSON.stringify(g).length>9000)g.log.pop();
  await OBR.room.setMetadata({[K]:g});return g;
}
const b64=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)};
async function comprime(o){const r=new Response(new Blob([JSON.stringify(o)]).stream().pipeThrough(new CompressionStream('deflate-raw')));return b64(new Uint8Array(await r.arrayBuffer()))}
async function descomprime(s){const u=Uint8Array.from(atob(s),c=>c.charCodeAt(0));return JSON.parse(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text())}
function fechar(rot,id){
  const x=document.createElement('button');x.textContent=rot;x.title='Fecha e volta pra mesa';
  x.style.cssText='position:fixed;right:10px;bottom:10px;z-index:9999';x.onclick=()=>OBR.modal.close(id);document.body.append(x);
}
OBR.onReady(async()=>{
  if(TDN.SOVER){
    /* mostra a ficha de outro jogador, sem salvar nada aqui */
    const alvo=localStorage.getItem('tdn-ver');
    const faixa=document.createElement('div');
    faixa.style.cssText='position:sticky;top:0;z-index:9998;background:#a8323a;color:#fff;text-align:center;padding:6px 10px;border-bottom:3px solid #0d1338;font:20px VT323,monospace';
    document.body.prepend(faixa);fechar('Fechar','tdn.ver');
    const aplicar=L=>{const p=L.find(x=>x.id===alvo),o=p?.metadata?.[SK];if(!o)return false;
      TDN.carregar(o);faixa.textContent=`Vendo a ficha de ${o.nome||'personagem sem nome'} (${p.name}). Atualiza sozinha. O que você mexer aqui não salva.`;return true};
    if(!aplicar(await OBR.party.getPlayers())){
      const bk=(await OBR.room.getMetadata())[BK+alvo];
      if(bk){TDN.carregar(await descomprime(bk[3]));faixa.textContent=`Backup da ficha de ${bk[0]||'personagem sem nome'} (${bk[1]}), salvo em ${new Date(bk[2]).toLocaleString('pt-BR')}. O jogador não está na sala. O que você mexer aqui não salva.`}
      else faixa.textContent='Esse jogador não está na sala e não tem backup da ficha.';
    }
    OBR.party.onChange(aplicar);return;
  }
  const eu=await OBR.player.getName(),meuId=await OBR.player.getId(),sala=OBR.room.id;

  /* resumo e cópia pra sala: o mestre vê, e fica o backup */
  let t=0,tb=0,aviso=false;
  const backup=async()=>{try{const o=TDN.copia(),z=await comprime(o),m=await OBR.room.getMetadata(),v=[o.nome||'',eu,Date.now(),z];
    const tam=JSON.stringify({...m,[BK+meuId]:v}).length;
    if(tam>12500){ /* guarda espaço pro Gerenciador e pro combate */if(!aviso){aviso=true;OBR.notification.show('A sala do Owlbear está sem espaço pro backup da sua ficha. Avise o mestre.','WARNING')}return}
    await OBR.room.setMetadata({[BK+meuId]:v})}catch(e){}};
  const pub=()=>{clearTimeout(t);t=setTimeout(async()=>{const r=TDN.resumo();try{await OBR.player.setMetadata({[FK]:r,[SK]:TDN.copia()})}catch(e){ /* passou de 16 kB: manda ao menos o resumo, que é o que o Gerenciador usa */try{await OBR.player.setMetadata({[FK]:r,[SK]:undefined})}catch(_){}}},500);clearTimeout(tb);tb=setTimeout(backup,4000)};
  window.TDNsalvou=pub;
  /* conquista feita pela primeira vez: o mestre decide o XP no Gerenciador */
  window.TDNconquista=async(tipo,txt)=>{try{const m=await OBR.room.getMetadata(),L=Array.isArray(m[CQ+meuId])?m[CQ+meuId]:[];L.push([Date.now(),tipo,txt,TDN.S.nome||eu]);while(L.length>10)L.shift();await OBR.room.setMetadata({[CQ+meuId]:L})}catch(e){}};

  /* a outra cópia da ficha (fundo ou janela) salvou: recarrega pra não sobrescrever */
  addEventListener('storage',e=>{if(e.key===KEY&&e.newValue){TDN.recarregar();pub()}});

  /* eventos do dia: gasto das ações, descanso, sono, comida achada, item inspecionado */
  const fundoVivo=()=>Date.now()-(+localStorage.getItem(VIVO)||0)<12000;
  let ocupado=false;
  const eventos=async m=>{if(ocupado)return;if(!TDN.BG&&fundoVivo())return;ocupado=true;try{
    const L=m[K]?.ev?.[meuId]||[];if(!L.length)return;
    TDN.recarregar();
    let s=TDN.S.obrSeq?.[sala];
    if(s==null){const velho=localStorage.getItem('tdn-seq-'+sala);s=velho!=null?+velho:0}
    for(const [q,tp,v] of L)if(q>s){TDN.evento(tp,tp==='bes'?(v||[]).map(n=>m[K]?.bes?.[n]).filter(Boolean):v);s=q;TDN.S.obrSeq={...(TDN.S.obrSeq||{}),[sala]:s};TDN.salvar()}
  }finally{ocupado=false}};

  if(TDN.BG){
    /* roda escondido enquanto a pessoa está na sala, mesmo com a ficha fechada */
    const bate=()=>localStorage.setItem(VIVO,Date.now());bate();setInterval(bate,4000);
    TDN.recarregar();pub();
    eventos(await OBR.room.getMetadata());OBR.room.onMetadataChange(eventos);
    /* abre o tracker de combate pra todo mundo quando o mestre abre um combate */
    let aberto=false;const cmb=async m=>{const on=!!m?.[CK]?.on;if(on&&!aberto){aberto=true;try{await (async()=>{let W=1600,H=900;try{W=await OBR.viewport.getWidth();H=await OBR.viewport.getHeight()}catch(e){}return OBR.popover.open({id:'tdn.combate',url:new URL('combate.html',location.href).href,width:420,height:Math.max(400,Math.min(760,H-120)),anchorReference:'POSITION',anchorPosition:{left:W-70,top:56},anchorOrigin:{horizontal:'RIGHT',vertical:'TOP'},transformOrigin:{horizontal:'RIGHT',vertical:'TOP'},disableClickAway:true})})()}catch(e){}}
      if(!on&&aberto){aberto=false;try{await OBR.popover.close('tdn.combate')}catch(e){}}};
    const cena=async()=>{try{if(await OBR.scene.isReady())cmb(await OBR.scene.getMetadata())}catch(e){}};
    cena();OBR.scene.onReadyChange(cena);OBR.scene.onMetadataChange(cmb);
    return;
  }

  /* janela da ficha */
  const btn=document.getElementById('invSend');if(btn)btn.hidden=false;
  window.TDNenviar=(id,q)=>mut(g=>{g.bau[id]=(g.bau[id]||0)+q;g.log.unshift([Date.now(),'item',`${eu} mandou ${q}× ${TDN.ITEMS[id].n} pro baú`,eu])});
  pub();
  let vistoEnv=+localStorage.getItem('tdn-env-'+sala)||0;
  const ficha=async m=>{await eventos(m);
    const env=m[EK+meuId];
    if(env&&env[0]>vistoEnv){vistoEnv=env[0];localStorage.setItem('tdn-env-'+sala,vistoEnv);
      if(confirm(`O mestre te mandou a ficha de "${env[2]||'personagem sem nome'}". Trocar a sua ficha atual por ela?`)){TDN.substituir(await descomprime(env[1]));OBR.notification.show('Ficha recuperada','SUCCESS')}
      await OBR.room.setMetadata({[EK+meuId]:undefined})}};
  ficha(await OBR.room.getMetadata());OBR.room.onMetadataChange(ficha);
  fechar('Fechar ficha','tdn.ficha');
});
})();
