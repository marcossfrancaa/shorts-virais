# Vídeo longo deitado (3 a 12 min)

Serve pra qualquer canal que queira horas de exibição (o YouTube pede 4.000 horas em 12 meses pra monetizar vídeo longo; Short não conta). O mesmo motor dos Shorts, deitado (1920x1080 a 60 quadros), com estas mudanças.

## Ligar no `falas.json`
```json
"tela": "horizontal",
"formato": "longo",
"duracao": [240, 360],
"intervalo_max": 8
```
- `formato: "longo"` desliga o loop do Short (sem rebobinar no fim, sem capa no quadro 0) e liga as conferências de vídeo longo no `medir.py`.
- `duracao` padrão do longo: 180 a 720 s. `intervalo_max`: maior silêncio visual permitido entre eventos (padrão 8 s; no Short é bem menor).

## Estrutura que segura gente até o fim
1. **Abertura com um pedaço do fim (primeiros 10 s):** mostre o momento mais tenso da história (alguém procurando, alguém chorando, o perigo) e corte: "vamos voltar pro começo". Nada de apresentação nem "neste vídeo".
2. **Uma pergunta aberta** feita nos primeiros 15 s ("o que ele achou debaixo da ponte?") e **respondida só no último terço** (depois de 70% do vídeo). Vai em `PERGUNTA = (t_pergunta, t_resposta)` no roteiro.
3. **Capítulos** (3 a 6), com cartão na tela (`ui.capitulo`) e o mesmo nome na descrição do YouTube. O primeiro em 0:00, cada um com 10 s ou mais. Vão em `CAPITULOS = [(t, "nome"), ...]`; o `render.py` grava `render/capitulos.txt` pronto pra colar na descrição.
4. **Uma virada a cada 60 a 90 s** (alguém some, algo quebra, uma descoberta, um susto, uma piada). Vão em `VIRADAS = [t, ...]`; o `medir.py` reprova se duas ficam a mais de 90 s.
5. **Algo novo na tela a cada 20 a 40 s** no mínimo (troca de cena, gesto, efeito), e nada parado mais de 4 s.
6. **Convite no pico de atenção:** um convite de inscrição **um pouco antes da duração média do canal**, num trecho em que a curva está reta, logo depois de uma resposta ou virada (sem dados: depois da 1ª virada, entre 25% e 40% do vídeo). Uma fala curta que promete o que vem nos próximos vídeos ("se inscreve: toda semana tem uma história nova dessas"), nunca "ajuda o canal", junto da pílula: `"inscricao": {"meio": s}`. Veja `cta-inscricao.md`. Fora desse ponto, nenhum pedido no meio.
7. **Final emocional** que responde a pergunta do começo, e o convite do fim (comentário ou inscrição) nos últimos 30 s. A pílula do fim ("SUBSCRIBE"/"INSCREVA-SE") entra sozinha uns 5 s antes da última fala acabar e fica ~6 s; `"inscricao"` no `falas.json` muda ou desliga.
8. **Tela final de 10 a 22 s** depois da última fala, pros elementos finais do YouTube (vídeo seguinte e inscrever).

Meta de retenção de um vídeo de 5 a 10 min: 40 a 50% de duração média. Se a curva cai num ponto, a virada daquele trecho demorou.

## No roteiro (`film/shots.py`)
- `THUMB_T`: o instante usado na capa (o momento da resposta costuma dar a melhor). `fl.thumb()` desenha a capa por cima desse quadro.
- `filtro(t)`: devolva `"lembranca"` num trecho de flashback (sépia com borda escura); `None` no resto.
- Efeitos novos no `sound.py`: `latido`, `ganido`, `vento`, `crash`, `chiado`. Climas novos de trilha: `"emocao"` (lento, piano e pad) e `"aventura"` (baixo e arpejo).
- Bichos: `rig.bicho(tl, pose)` desenha cachorro, filhote e gato (veja `elenco.md`).
- A câmera nunca para: use câmeras que andam devagar (zoom ou pan leve) mesmo em cena calma.

## Conferências extras do `medir.py` no longo
duração na faixa, eventos sem buraco maior que `intervalo_max`, nada parado mais de 4 s, tela final de 10 a 22 s, estrutura (capítulos, viradas, pergunta), capa clara, convite no pico (`"meio"`, entre 15% e 60%, com fala) e no fim, nenhum outro pedido no meio, convite com promessa, sem borda preta. Tudo tem que dar OK antes de postar, como no Short.

## Postagem
- Título com a palavra que as pessoas buscam no nicho (no longo pesa mais que no Short) + a curiosidade. 3 títulos com nota, como sempre.
- Descrição com os capítulos do `render/capitulos.txt`, a primeira linha com a palavra buscada.
- Suba o master do `render/` (1920x1080, 60 quadros), nunca uma versão reduzida.
