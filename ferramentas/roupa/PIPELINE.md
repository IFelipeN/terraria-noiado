# Pipeline de roupa (Gemini -> camada)
1. Molde: UM boneco por imagem, bloco 8 (grandes) — corpo pelado no magenta.
2. Captura: no navegador, cor MAIS COMUM dentro de cada bloco (ignora a borda), desenhada em bloco 6/7 e salva por zoom (PNG).
3. paleta.gera(ncor=0): fundo magenta fora; pescoço aberto só na largura do pescoço do corpo; pele fora do pescoço -> tecido vizinho; buraco no corpo -> tecido vizinho.
4. limpa.conserta: ilhas soltas fora, pontos soltos raros, tons verde/azul/roxo -> vizinho ou contorno.
5. ruído no cinza: pixel meio colorido cercado de cinza -> cinza.
6. croma.croma: ruído de cor (tom) substituído pelo tom dos vizinhos, mantendo o brilho.
7. contorno avermelhado na borda do tecido cinza -> contorno neutro escuro.
8. Checagem: /tmp/it/checa.py (pele verde-pura abaixo do pescoço) + olhar o zoom 6-8x antes de mandar.
9. Gola: abaixo de (topo da roupa + 2) NENHUM buraco — todo pixel do corpo é coberto pela roupa (a fivela/presilha da capa estava deixando pele aparecer).
10. Só entrega com checa.py = 0 em TODAS as raças e tamanhos (pele verde-pura) e depois de olhar a gola e as bordas ampliadas.

## Problemas já vistos (não repetir)
- pele humana na gola (não troca pro tom da raça)
- braço saindo pela manga / corpo aparecendo (buracos)
- ombreira de metal confundida com pescoço
- contorno roxo/rosado do magenta e pontinhos verdes/azuis de ruído no cinza
- pixels soltos fora do boneco
- remendo espalhado que apaga músculos (não tapar: pedir outra imagem)
- pele aparecendo na presilha da capa
11. Metal (ombreira/fivela): cinza claro vira prata-quente fixo (saturação 28, acima do limite 26 do tingimento) e a região cresce por cima dos cinzas do mesmo metal — senão a ombreira pega a cor da roupa.
12. Prompt feminino: descrever os detalhes exatos (escada de tiras douradas, luva e bota MARROM ESCURO com flor-de-lis, faixa azul-petróleo na calça); se vier diferente, pedir correção na mesma conversa.
13. Roupa que mostra pele (ex.: Trapos do clã): usar processa_pele.py — pixel que o Gemini deixou igual ao corpo (pele) vira transparente e o corpo da raça aparece; ilhas só são apagadas se < 8 px (punhos/faixas soltas são roupa).
14. Cinza "bege" (saturação 13-55) vira cinza puro, senão a parte não tinge com a cor escolhida.
15. Depois do processa_pele rodar acabamento.py: manchas marrons/coloridas dentro do pano (ficam "sujas de barro" quando troca a cor) viram cinza; contorno vinho/magenta vira marrom escuro; pontinho de pele avermelhada solto some. Testar SEMPRE com pele verde-clara + roupa verde e pele rosa + roupa vermelha.
16. Corpo humano no Gemini: ele costuma redesenhar o corpo (pixel menor, outra proporção, às vezes chibi). Quando mantém o corpo mas muda o enquadramento, usar __reg (registro pela altura cabeça->pé e largura da cabeça) + proc_hum.py (alinha braço por linha). Magro/forte do mesmo sexo saem do médio por deformação por linha (fonte=corpo médio).
17. NÃO completar roupa feminina "na mão" copiando textura do pano — fica ruim. A feminina tem que vir desenhada pelo Gemini.
