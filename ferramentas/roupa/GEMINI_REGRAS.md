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
