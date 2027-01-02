# Regras pra gerar roupa no Gemini (LER ANTES DE COMEÇAR)

Cada crédito gasto errado faz falta. Seguir exatamente isto.

## O que FUNCIONA (comprovado)
1. **Molde com ROSTO.** Usar os moldes antigos já testados (ex.: molde_fem_f_{magro,medio,forte}.png, molde_fem_gf_*, moldes do orc). Corpo pelado, rosto desenhado, fundo magenta chapado, UM boneco, bloco 8, origem (184,16).
2. **Referência da roupa em desenho normal (não pixel art).** Se a roupa precisa de versão feminina, primeiro pedir ao Gemini pra transformar o personagem da referência em mulher (mesmo estilo, sem pixel art). Depois usar ESSA imagem como referência.
3. **Prompt curto e simples:** "Edit image 1 (the pixel-art woman/man on magenta): dress her/him in the outfit of image 2: <descrição curta>. Barefoot/sem arma se precisar. Keep everything else of image 1 exactly the same: same body, face, pose, size, position and pixel size, and the same flat magenta background."
4. Conferir o alinhamento antes de capturar: bbox do boneco tem que bater com o molde (ex.: feminino médio ≈ x 360..744, y 48..912). Se bater, captura normal com __moda (bloco 8, origem 184,16, K=6).
5. Cada tamanho (magro/médio/forte) é gerado no Gemini com o molde daquele tamanho, na MESMA conversa.

## O que NÃO FAZER (erros que já custaram crédito)
- NÃO criar molde novo com cabeça em branco e NÃO pedir "blank head / no face": o Gemini redesenha o corpo (pixel pequeno, proporção realista ou chibi, 864x1152).
- NÃO pedir várias vezes "corrige" na mesma conversa quando ele já redesenhou o corpo: ele não volta. Abrir conversa nova com o molde certo.
- NÃO "consertar na mão" roupa que veio errada: completar pano copiando textura, esticar/deformar figura de outra proporção (warp por marcos), registrar figura redesenhada. Fica feio e o usuário reprova.
- NÃO pedir pano roxo e depois esquecer que roxo parece magenta: o proc converte roxo -> cinza tingível antes de tirar o fundo.
- NÃO deixar conversa velha no Gemini: quando não precisar mais, apagar (menu ⋮ no topo -> Excluir -> Excluir).

## Limpeza depois da captura (proc_hum.py / processa_pele.py + acabamento.py)
- Pele = igual ao corpo E clara (tom escuro da saia parecia contorno da perna e era apagado -> saia comida).
- Não cortar saia pela distância do corpo (limite 14 px abaixo do quadril); pedaço solto < 25 px some.
- Buraco da saia/faixa onde aparece contorno ou pele do corpo -> preencher com marrom/vizinho (senão aparece listra verde na pele verde).
- Manchas coloridas dentro do pano -> cinza; contorno vinho/magenta -> marrom escuro.
- Testar SEMPRE: pele verde + pano cinza, pele rosa + pano vermelho, e checa.py = 0.

## Registro de problemas -> solução (acrescentar SEMPRE que aparecer um novo)
Formato: data | problema | causa | solução (arquivo/função)

- 2027-01-02 | Túnica da orc forte com manchas marrons que não tingiam ("suja de barro") | pixels coloridos dentro do pano cinza | acabamento.py: pixel com saturação >26 cercado de cinza vira cinza
- 2027-01-02 | Contorno magenta/avermelhado em volta da orc média | sobra do fundo magenta | acabamento.py: vinho/rosado -> marrom escuro; pele avermelhada solta -> vizinho
- 2027-01-02 | Saia dos humanos "comida" e pedaços flutuando | tom escuro da saia ~ contorno da perna, era tratado como pele; corte por distância do corpo; erosão das pontas | processa_pele.py: pele só se clara (soma>=330) ou quase igual ao corpo (<=18); proc_hum.py: limite 14 px abaixo do quadril; pedaço < 25 px some
- 2027-01-02 | Listras verdes na saia com pele verde | buraco da saia mostrava o contorno da perna (pega cor da pele) | buraco entre pedaços de saia em cima de contorno do corpo -> marrom escuro da própria saia
- 2027-01-02 | Pontinhos de pele verde na faixa da cintura | buraquinho dentro da roupa | proc_hum.py: transparente dentro do corpo com >=6 vizinhos de roupa -> cor do vizinho (abaixo do topo)
- 2027-01-02 | Gemini redesenhando o corpo (pixel pequeno / chibi / 864x1152) | molde novo SEM rosto + prompt "blank head" | usar molde antigo COM rosto + prompt curto "keep everything else exactly the same"
- 2027-01-02 | Versão feminina ruim quando completada na mão | invenção minha | pedir ao Gemini: personagem da referência -> versão mulher (desenho normal), depois vestir o molde feminino com ela

- 2027-01-02 | Pedi pro Gemini só "mexer no peito" de uma imagem já vestida (molde+roupa composto por mim) -> ele redesenhou tudo (outra mulher, close) | o Gemini só respeita o molde pelado com rosto + referência da roupa | sempre: molde PELADO com rosto + imagem de referência; se a mudança é pequena, gerar a roupa inteira e copiar só a região que muda (ex.: peito) pro arquivo atual
- 2027-01-02 | Servidor de teste (porta 8765) morre entre respostas | processo em segundo plano é encerrado | antes de renderizar: (setsid nohup python3 -m http.server 8765 &) na pasta terraria-ficha
- 2027-01-02 | Detalhe pequeno (peito na camisa de aventureiro): roupa inteira gerada de novo muda o desenho (camisa por dentro, calça e bota diferentes, contorno preto) e deixa braço de fora -> braço some (aventureiro cobre o corpo todo, não mostra pele) | transplantar sombreado/meia camisa do Gemini fica borrado | NÃO transplantar; ou gerar a roupa feminina inteira nova (fluxo normal, processar como roupa que cobre: processa.py) ou pedir ao usuário; perguntar antes de gastar crédito
- 2027-01-02 | Peito na aventureira (deu certo) | - | molde pelado com rosto + imagem da roupa atual (av_f_*) + ref do peito; do resultado usei só a parte de cima (acima do cinto, topo_camisa.py, cinza ajustado pro tom atual); cinto/calça/bota ficaram os antigos
- 2027-01-02 | Braço sumiu / perna verde aparecendo na aventureira | a roupa nova mostra o braço, mas o jogo só desenhava o corpo acima da gola; e desenhar o corpo todo deixava a perna aparecer do lado da calça | index.html: aventureira humana desenha o corpo até a linha 93 (mãos), perna fica coberta
- 2027-01-02 | Pele humana nas mãos da aventureira (não pegava a cor da raça) | o arquivo da roupa tinha as mãos desenhadas em pele | tirar pixel de pele humana do arquivo da roupa; o corpo da raça aparece por baixo
- 2027-01-02 | Usuário pediu SÓ o peito e eu troquei a parte de cima inteira (mangas do Gemini por cima do braço antigo = vários braços, pixel do corpo pra fora) | desobedeci o pedido e não conferi em cor escura | REGRA: fazer exatamente o que foi pedido; se o detalhe não dá pra fazer sozinho, perguntar. Conferir SEMPRE também com a roupa preta (#303030), que mostra os erros que o azul esconde
- 2027-01-02 | Desenhar detalhe (peito) na mão ficou feio | - | não desenhar na mão; usar a roupa INTEIRA do Gemini (fluxo normal) e limpar
- 2027-01-02 | Aventureira inteira do Gemini: buraco na calça/cinto mostrando perna (tachas do cinto viraram "pele"), tom azulado na calça, contorno marrom que não tinge, pele solta entre braço e cinto | cores parecidas com pele | calca.py: buraco dentro da calça -> cor da calça; colorido fraco -> cinza; marrom -> cinza; pele solta (<=2 vizinhos visíveis) -> coberta; corpo desenhado só até a linha 93
- 2027-01-02 | Gemini respondeu que não conseguiu abrir a imagem de referência e INVENTOU outra roupa no retry | arquivo recém-enviado ao Drive ainda não legível | se ele disser que não abriu a imagem, NÃO mandar "try again" sem conferir: esperar um pouco / reenviar a imagem; conferir se o resultado copia a referência antes de capturar

## Fluxo de conferência automática (fazer sem o usuário pedir)
1. Renderizar os 3 corpos + pele verde/pano cinza + pele rosa/pano vermelho + ROUPA PRETA (#303030), ampliado 7-8x.
2. Procurar: pixel de cor errada dentro do pano, buraco mostrando pele/contorno, pedaço solto, contorno magenta, pele humana sobrando (checa.py = 0).
3. Corrigir com script, registrar aqui o problema novo e a solução, e só então mandar pro GitHub.

## Problema: anexo do Drive fica com ícone genérico e o Gemini não abre a imagem
- Solução: colar a imagem direto no campo via JS (DataTransfer + ClipboardEvent 'paste'), com o PNG reduzido (corte do sprite, NEAREST, paleta de 32 cores, ~2 KB, base64 gerado no shell e colado inteiro). Esperar 7 s e conferir a miniatura antes de enviar.

## Problema: Gemini alongou as botas ~8 blocos para baixo (bbox até 976 em vez de 912)
- Solução: conferir o perfil das linhas contra o molde (largura por linha a cada 48 px). No pedido seguinte, dizer "the boots must end exactly where her feet end in the original naked woman image".

## Problema: pedido de busto "noticeable" sai quase liso
- Solução: pedir de novo na mesma conversa com força: "MUCH bigger and obvious… bulge out past the chest line… dark shadow line under them… Change ONLY the chest area". Na 2ª tentativa funcionou.

## Rework do corpo feminino humano (busto) — deu certo de primeira
- Backup antes: manequim/backup_corpo_f_original/.
- Gemini: molde_fem_f_{medio,magro,forte} COM rosto, um por vez na mesma conversa. Prompt: "more defined bust with two rounded breast shapes, soft shading and a darker curved line under each one, medium natural size (not huge), slightly narrower waist… Keep the head and face exactly the same… Only change the chest and waist." Magro e forte: "Perfect. Now do exactly the same edit on this new image…".
- Conversão (gem/corpo_novo.py): amostra o centro de cada bloco 6x6 do zoom do __moda, troca pela cor mais próxima da paleta do corpo original (assim a troca de cor de pele continua funcionando), linha do corpo = linha do zoom + 8.
- Problema: a boca do molde vazou no queixo. Solução: restaurar do original as linhas 0–45 (cabeça+pescoço, que já são iguais às do homem).
- Problema: 4 px a mais na axila da magra. Solução: zerar tudo que era transparente no corpo original (silhueta idêntica, nenhuma roupa vaza). Conferir com checa.py (deu 0).

## Problema: arquivo recém-enviado ao Drive fica sem miniatura (ícone genérico) por vários minutos e o Gemini não abre
- Solução: não usar o Drive para arquivo novo. Colar via JS: base64 do sprite NATIVO pequeno (82x122, paleta de 32 cores, ~2,5 KB — curto o bastante para não corromper ao digitar), desenhar num canvas 1024 magenta com imageSmoothingEnabled=false (8x em 184,16 ou 6x lado a lado), canvas.toBlob → File → DataTransfer → ClipboardEvent('paste'). Base64 de 10 KB digitado corrompe (atob falha).

## Técnica lado a lado (pedida pelo Felipe) — funcionou
- Uma imagem só: homem vestido à esquerda (x=10, y=164, 6x) e a mulher nua à direita (x=522, y=164, 6x). Pedir "dress the woman on the right in EXACTLY the same outfit as the man on the left… do not change the man".
- Resultado sai alinhado (bbox igual ao de entrada). Captura: __moda(im,522,164,82,116,6,6).

## Pegadinha: fivela/detalhe cor de pele na roupa
- O jogo recolore pixels da paleta de pele dentro da roupa para a cor da raça → a fivela bege ficaria verde num orc. Solução: pedir ao Gemini "buckle cool grey silver metal… no beige/skin on the clothes" e conferir SEMPRE com pele verde.

## Aventureira humana final (lado a lado) — processamento
- pad.py → proc_hum.proc(zoom,corpo,out,ya=36) (ya=36 desliga o ajuste de braço, o Gemini já entrega alinhado) → calca(out,corpo,72).
- Problema: braços/pescoço sumiram no teste. Causa: a cópia local do index estava sem a regra avf (corpo aparece até a linha 93 na aventureira feminina). Solução: testar SEMPRE com o index do git (terraria-noiado), não com cópia local velha.
- A fivela prateada é cinza → pega a cor da roupa junto com o tecido (comportamento normal do tingimento).

## REGRA DO FELIPE: dúvida sobre qual pixel corrigir
- Sempre que eu tiver dúvida de qual pixel ele está falando: NÃO mexer antes. Renderizar ampliado (12x), marcar com quadrados coloridos os pixels candidatos, mandar a imagem e perguntar se são esses mesmo. Só depois corrigir — e só os que ele confirmar.
- Erro que originou a regra: cobri 2 pixels no lado errado da axila da aventureira forte (ele queria o outro lado). Tive que reverter.
- Sempre conferir a mudança com um diff contra a versão anterior (só os pixels confirmados podem mudar).

## Problema: peito da aventureira média parecia grande demais de um lado
- Causa: não era o corpo; a borda da blusa dava um "degrau" pra fora (cobria o começo do braço) na altura do peito. Nas outras versões a borda desce reta e sobra 1 px de pele do braço.
- Como achar: comparar por linha a distância entre a borda da blusa e a borda do corpo nas 3 versões; sobrepor a área da blusa em azul translúcido sobre o corpo nu.
- Solução: tirar só os pixels do degrau (confirmados pelo Felipe) — o braço do corpo aparece por baixo.

## REGRA DO FELIPE: orientação
- "Direita" e "esquerda" = lado da TELA (de quem olha), nunca o lado do personagem. Errei isso duas vezes (axila e cintura da aventureira forte).

## Seio da musculosa encurtado na blusa
- Causa (achada pelo Felipe): no corpo forte a sombra do seio direito se mistura com a sombra do braço; o Gemini não sabe onde o seio termina e desenha ele menor.
- Solução: no prompt lado a lado, avisar isso e pedir "the right one a mirror of the left one, same width, same height, shadow line under each breast at the same height and length". Se vier fraco, pedir na mesma conversa "make both breasts clearly visible… symmetrical".
- Depois só corrigir os pixels que o Felipe confirmar (aqui: 2 buracos cor de pele na borda da blusa perto do antebraço, lado direito da tela).

## Corpo das raças pequenas (25% menor) — como gerar
- Colar o molde (corpo+rosto) via JS com uma LINHA GUIA CIANO horizontal em y=704 (canvas 1024) e pedir "the soles of her feet stand exactly on the cyan horizontal line… then remove the cyan line". Cabeça igual, corpo abaixo do pescoço encurtado.
- Um corpo por CONVERSA NOVA (na mesma conversa o Gemini devolve a imagem sem mudar).
- Se errar a altura, não adianta pedir correção na mesma conversa (devolve igual): abrir conversa nova.
- NUNCA usar o botão "Editar" do Gemini (pedido do Felipe: estraga tudo). Sempre prompt novo.
- Palavra "mannequin"/"character creator" faz ele redesenhar tudo sem rosto → não usar.
- Base64 digitado pode perder caracteres: conferir tamanho + soma de verificação antes (imagem corrompida sai vazia e o Gemini responde "unsafe").
- Guardar os sprites nativos no localStorage do Gemini (__n_*) e as funções em __fn pra não redigitar a cada conversa.

## Opção "Estatura" (Normal / Baixa) — embaixo do Sexo
- Baixa = ADULTO de baixa estatura (ex.: humano de 1,50 m). Qualquer raça de tamanho humano passa a usar o corpo pequeno (corpo_pf/corpo_pm), igual ao anão e ao goblin. Barba e busto normais de adulto.
- Não existe opção de criança na ficha (foi removida). Nunca desenhar personagem criança sem roupa nem com corpo adulto.
- "Sem roupa" na aba Roupa agora se chama "Esqueleto entidade".

## Aventureiro nos corpos pequenos (jan/2027)
- Base64 digitado com checksum errado: calcular o checksum por pedaço de 700 (com o índice global) no bash e no navegador; o pedaço que diverge mostra onde está o erro (ex.: "o/" digitado no lugar de "ow"). Corrigir só aquele pedaço.
- Se o `__l_*` não foi salvo, o `__lado` falha e o prompt sai sem imagem: sempre conferir o checksum ANTES de colar.
- A fivela bege voltou nos homens médio e forte: o follow-up no mesmo chat ("make his whole buckle cool grey silver metal...") resolve. Pedir "silver, not beige" já no primeiro prompt ajudou no magro.
- O overlay `__ov` (do `__moda`) fica por cima do menu e bloqueia o Excluir: remover antes de apagar o chat.
- Processo: `pad` → `proc(..., 'corpo_p{f,m}_{t}', ya=36)` → `calca(..., 64)`. Conferir vazamento renderizando a mesma roupa com pele normal e pele verde e marcando pixel verde cercado de pano.

## Trapos e elfo nos corpos pequenos + Google Flow (jan/2027)
- Prompt que segura o tamanho: "Do NOT move, scale or redraw the short man: the top of his head stays at the same height as the top of the left man's head, his feet stay exactly where they are now (he is much shorter than the left man)". Sem isso o Gemini aumentava e descia o boneco da direita.
- Referência lado a lado: corpo humano + rosto_{f,m}1 + roupa humana à esquerda (linhas 8..124 → 0..116, x 0), corpo pequeno + rosto à direita (x 85). Sem rosto o Gemini estraga a cabeça. Salvas em ferramentas/roupa/pequenos/lado/.
- NÃO digitar base64 de cabeça: eu "completava" com pedaço de outra imagem. Se precisar digitar, mandar pedaços de 600 com checksum por pedaço.
- Limite do Gemini acabou → usar o Google Flow (flow.google.com, projeto novo, Nano Banana 3). Lá o fetch do GitHub funciona: `__mk(n)` baixa o lado do repo (raw.githubusercontent, commit fixo), monta 1024 magenta a 6x em (2,164) e cola no campo "O que você quer criar?" com ClipboardEvent paste. Configurações: proporção 1:1, 1k, x2 (0 créditos). Imagem cheia: trocar `=s512-rw` do src por `=s1024`. Captura igual (recorte 512,164 492x696 num canvas por cima, zoom).
- Processo Trapos: orc_pq.py (proc sem clarear o cinza, sem calca). No jogo, corpo pequeno com Trapos usa yc=130 (pé descalço aparece).
- Processo elfo: elfo_pq.py (proc + da linha 60 pra baixo volta a cor da captura onde o proc achou "pele" no brilho do couro).
- Teste de vazamento com pele verde não serve pro elfo (a capa padrão é verde): olhar com pele rosa e roupa vermelha.
- Pixel de pele na cintura: marcar só pixel solto colado na roupa. A faixa verde colada no braço é a borda de dentro do próprio braço, não é vazamento (o Felipe corrigiu: "do outro lado você está selecionando os braços").
- Depois de corrigir, gerar a imagem de conferência de novo a partir do arquivo novo antes de mostrar (mandei uma imagem velha e pareceu que a correção não tinha pegado).
- ERRO (patrulheiro homem magro): cobri pixel de pele com a mediana dos vizinhos e saiu um marrom-acinzentado quase cinza (saturação ≤ 26). No jogo todo cinza da roupa pega a cor escolhida, então a bolsa ficou com 2 pixels verdes. Solução: em couro/bolsa/cinto usar a cor de um vizinho com saturação > 26 (que não tinge); em pano cinza, usar cinza. Conferir sempre com a cor de roupa padrão, não só com a pele trocada.
- A borda magenta nas luvas/botas do elfo pequeno veio do fundo magenta do Gemini no processamento (elfo_pq.py não limpa). Não foi a correção de pixel; ainda assim tem que limpar.

## Sem esqueleto atrás da roupa (jan/2027, pedido do Felipe)
- Regra: roupa = sprite vestido inteiro (braço, pescoço, perna à mostra ficam DENTRO da roupa). A ficha desenha o corpo só acima do topo da roupa (cabeça), via mqTopo. Nada de corpo inteiro por baixo: é isso que fazia a pele vazar nos furos e a "aura" do contorno do corpo em volta da roupa.
- Como montar: onde a roupa está transparente e a captura do Gemini tem figura (não é fundo), copiar o pixel do corpo (mesma paleta, então a cor de pele da raça continua funcionando). Onde a captura é fundo, fica transparente. Tirar magenta (sobra do fundo).
- Roupa colorida (Trapos, patrulheiro) não tingia nada além do cinza: agora a pele que é da paleta do corpo também pega a cor da raça (mqRoupa com a paleta do corpo).
- Conferir o pescoço: o furo entre cabelo e pescoço também existe no corpo sem roupa, não é defeito.
- REGRA (Felipe): NÃO copiar pixel ruim do Gemini. Pele que sobra fora da roupa (ombro saindo da capa, pedacinho solto) fica SEM NADA (transparente), nunca vira pele do corpo. Analisar a imagem e tapar os furos de DENTRO da roupa com a cor da roupa em volta. Quando achar pixel ruim: remover, trazer pro Felipe analisar (marcado de amarelo), ou pedir pro Flow gerar de novo.
- REGRA DO FELIPE (não esquecer): NÃO copiar pixel do corpo pra dentro do sprite vestido só porque o Gemini desenhou alguma coisa ali. Pixel "fodido" (pele sobrando do lado da capa, pedaço de corpo fora da roupa, sujeira) → REMOVER (fica transparente, aparece o fundo). Furo dentro da roupa → analisar a imagem e tapar com a cor da roupa em volta. Se estiver em dúvida, marcar e trazer pra ele analisar, ou gerar de novo no Flow.
- ERRO: pintar com a cor da raça tudo que tivesse cor da paleta do corpo deixou parte da ombreira verde (a armadura usa cores parecidas com a pele). Solução: a pele de verdade dentro do sprite vestido vai marcada com alfa 254; só ela pega a cor da raça nas roupas coloridas.
- Pixel de pele colado na roupa/armadura: primeiro PINTAR com a cor da peça do lado (capa → cor da capa, ombreira → prata/bege da ombreira). Só apagar se for pixel solto fora da silhueta.

## Pele em ciano (jan/2027) — jeito novo das roupas pequenas
- Problema: o script adivinhava o que era pele na imagem do Gemini e juntava com o esqueleto entidade → pé pra fora, sombra em volta, pele manchada, couro virando pele.
- Solução: a referência (ferramentas/roupa/pequenos/ciano/) tem a pele do pescoço pra baixo pintada em tons de ciano (ciano.py: ciano()). O prompt manda manter a pele exatamente nesse ciano e não usar ciano na roupa. Na volta (ciano.py: proc()), ciano → tom da pele do corpo pelo brilho (alfa 254); o resto fica como o Flow desenhou. Nenhum pixel do esqueleto entra.
- Pedacinhos claros soltos na referência (fivela) NÃO viram ciano (componentes ≤20 px ficam como estão), senão o Flow apaga a fivela.
- Franja arroxeada: só apaga se encostar no fundo; dentro da figura vira cinza escuro (senão abre buraco, ex.: entre as pernas do homem forte).
- Brilho do cinza: não usar ×1.38 fixo. Escala pra o 75% do pano ficar em 181 (o Flow às vezes desenha a blusa bem mais clara → estourava no branco, ex.: mulher forte).
- Pontinho claro isolado no pano (ruído do Flow) → mediana dos vizinhos.
- Fivela: o Felipe quer pintada com a cor da roupa, como antes (não prata). O Flow pinta bege → vira cinza.
- Conferir bbox da captura contra a referência (±1 px). Se o Flow esticar a perna e não corrigir em 2-3 tentativas, propor tirar linhas repetidas da calça (mostrar em amarelo e perguntar). Pedir pro Flow corrigir na própria imagem dele piorou (esticou mais).
- Fivela virou acessório separado (manequim/fivela_aventureiro_p{f,m}_{magro,medio,forte}.png), desenhada por cima da roupa e sempre prata (não pega cor da roupa nem da raça). A roupa por baixo continua com a fivela cinza. Recorte: diferença entre proc(fivela=True) e proc(fivela=False).
- Todo arquivo da lista MQP tem que existir: se um faltar, o carregamento nunca termina e o manequim some.
- Trapos pequeno (jan/2027): referência ciano feita por máscara (ciano_mascara): pele = corpo humano sem roupa por cima (ou alfa 254) e corpo pequeno inteiro, abaixo do queixo. Não usar o filtro de cor avermelhada aqui: o couro marrom viraria ciano.
- Queixo/pescoço: o Flow pinta as 6 linhas logo abaixo do rosto com pele normal (não ciano). proc() trata tom de pele nessa faixa como pele (alfa 254).
- Tom do pano (alvo do 75%): aventureiro 181; Trapos mulher 171, homem 136 (igual ao Trapos dos corpos normais).
- NÃO usar contorno preto na pele (testado e desfeito: o Felipe não gostou). O contorno da pele fica como a paleta do corpo mapeia.
- Trapos simples (homem forte): prompt pedindo áreas lisas, só 3 tons por material, sem ruído nem pixel solto. e_ciano() agora aceita também o ciano bem escuro do contorno (verde-azulado escuro), que vira contorno do corpo.
- Queixo: a roupa pequena começa na linha 43 (topo=43), não 40. As 3 linhas de cima o Flow desenhava por cima do queixo; agora o queixo e o começo do pescoço vêm da cabeça (corpo), igual sem roupa. Aprovado pelo Felipe no Trapos.
- Sujeira verde-azulada que sobra na roupa (não é ciano nem pano) → contorno bem escuro (20,18,20): proc(sujeira=True). Aprovado no Trapos.
- Quando o Felipe apontar um problema numa roupa sem dizer o sexo: olhar os DOIS sexos, mostrar e perguntar qual é antes de mexer (errei a alça do Trapos: mexi no homem, era a mulher).
- Cabeça e começo do pescoço SEMPRE iguais ao esqueleto entidade: o ciano só serve pra achar a pele. Depois: linhas 40-42 vêm da cabeça (topo=43) e nas linhas 43-48 a pele da roupa vira o pixel do corpo (pescoco_entidade). Pano que passa por ali fica.
- Piscada das raças pequenas: em mqMonta o deslocamento do olho usava fil.length, mas na raça pequena fil é um número (PQ_DY) → NaN e a piscada sumia. Corrigido (typeof fil==='number').
- Magro pequeno tinha 2 px a mais de altura (84 vs 82). Cortadas 2 linhas repetidas da perna no corpo e nas 3 roupas magras (mulher: 84 e 90; homem: 78 e 86) e PQ_DY do magro 25→27. Roupa nova do magro tem que sair com 82 de altura (pé na linha 93).
- Regra do queixo (pele normal nas 6 linhas abaixo do rosto) e pescoco_entidade: só na largura do pescoço do corpo (linha 43 ±1). Fora disso a ombreira de bronze virava pele.
- Contorno arroxeado da roupa (magenta misturado): vira o vizinho mais escuro que não é roxo (contorno da peça do lado). Vale pra toda roupa.
- Patrulheiro com acessórios fixos: prompt pedindo capa e túnica em cinza neutro puro e o resto colorido (couro marrom, calça creme, ombreira de bronze). Só o cinza muda de cor. proc(fixo=True): pedacinho cinza (≤12 px) cercado de acessório vira a cor da volta; creme=True pra calça.
- Esperar ~12 s depois de colar a referência antes de enviar o prompt (se enviar antes, o Flow não recebe).

## Grade certa da imagem do Gemini (jan/2027)
- ERRO: o Gemini devolve a figura deslocada (~7 px) e com escala um pouco diferente (0.647–0.652 em vez de 0.656); cortar na posição fixa misturava pixel vizinho ("roupa rasgada").
- SOLUÇÃO: registrar pela cabeça (conhecida pixel por pixel), ler a cor no miolo de cada pixel, paleta de 32 cores (gem/snap/reg.py + snap.py).
- ERRO 2: depois disso o proc apagava detalhe de 1 pixel (botão da bolsa) e o creme deixava bege o cinza da túnica embaixo do cinto.
- SOLUÇÃO 2: proc(leve=True) com captura endireitada: sem limpeza de pontinho, sem alisa, creme só no que já veio quente (r-b≥18). Sempre comparar o final lado a lado com a imagem do Gemini.
- ERRO 3 (patrulheira magra/musculosa): a costura do meio das pernas veio num cinza neutro no Gemini e pegava a cor da capa. Pintar de creme claro ficou feio. SOLUÇÃO: manter o brilho do Gemini e só esquentar o tom (r=l+12, g=l, b=l-18), igual à costura da média, que já veio quente.
- ERRO 4 (patrulheira magra/média): o fixo=True achou que a barra cinza da túnica embaixo do cinto, do lado esquerdo, era um pedaço de acessório e pintou com a mediana bege da volta. SOLUÇÃO: nessa faixa, voltar a cor da captura endireitada onde ela era cinza. Comparar sempre os dois lados da barra da túnica.
- SOLUÇÃO FINAL (patrulheira pequena): Pixel Snapper (pip install pixel-snapper; `pixel-snapper in.png out.png 32`) na imagem do Gemini, registro pela cabeça pra achar o recorte de cada corpo, e proc(alvo=123, creme=True, leve=True), SEM fixo, + pescoco_entidade. Nenhuma correção manual. O Felipe aprovou assim.
