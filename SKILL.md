---
name: shorts-virais
description: Cria Shorts/Reels/TikToks virais curtos (20 a 40 s por padrão) em qualquer nicho, desenhados e animados em código (sem imagem de IA). A pessoa diz o nicho e a ideia; a skill pesquisa vídeos que deram certo (EUA e Brasil), escolhe o formato pelo pedido e pela pesquisa, copia a ESTRUTURA do vencedor, escreve o roteiro, dirige a voz com a emoção do nicho (ElevenLabs com a sua voz, ou voz grátis), anima, mixa, confere as metas e depois lê as métricas do vídeo postado pra se corrigir. Use quando pedirem um Short, um vídeo viral, um vídeo animado pro canal, ou citarem esta skill.
---

# Shorts virais (qualquer nicho)

Serve pra **qualquer nicho que a pessoa pedir**. Tudo é desenhado em código, quadro a quadro: boneco, cenários, interface, legendas. Nada de imagem ou vídeo de IA.

**A regra principal é monetizar.** Todo vídeo tem que poder ser monetizado: original, diferente dos anteriores do canal (o YouTube recusa canal com vídeos repetitivos, inclusive os feitos com IA), com trilha sem direitos de terceiros e com o aviso de IA quando a plataforma pedir. Veja `referencias/monetizacao.md` e `referencias/variacao-e-lote.md`.

## Antes de tudo: a skill está na versão nova?
Ela é atualizada sempre. **Antes de cada vídeo**, na pasta da skill, rode `python atualizar.py`.
- "TEM VERSÃO NOVA": rode `python atualizar.py --atualiza`, conte à pessoa em uma linha o que mudou (sai na tela, do `CHANGELOG.md`) e **leia este SKILL.md de novo**, porque as regras podem ter mudado. Pastas de vídeo copiadas antes da atualização ficam com o código antigo: pra vídeo novo, copie de novo de `exemplo/`.
- Sem internet ou sem acesso (ou se a atualização der qualquer erro): **não trave e não vá conferir na mão**. Avise numa linha ("não consegui checar atualização, sigo com a versão X") e siga com a versão que tem.
- Se a pasta não puder ser gravada (skill instalada só pra leitura), diga que tem versão nova e que a pessoa baixa de novo do GitHub.
Versão desta pasta: arquivo `VERSAO`.

Pastas:
- `exemplo/oracao/` um vídeo completo de exemplo (nicho oração, formato desafio de dias; é só um exemplo de formato, não o padrão). Para um vídeo novo, copie a pasta e troque `falas.json` e `film/shots.py`.
  - `film/` o desenho: `core.py` (tela, câmera, formas), `rig.py` (boneco e rostos), `sets.py` (cenários), `ui.py` (legendas, DIA, contador, avisos, confete, CTA), `shots.py` (as cenas do roteiro), `film.py` (monta o quadro de cada instante).
  - `tools/` `voice.py`, `sound.py`, `shot.py` (folha de contato), `render.py`, `medir.py`, `metricas.py`, `outliers.py`, `seo.py` (pesquisa de SEO pra postar), `plataformas.py` (volume de cada plataforma), `amostra_voz.py` (amostra da voz pro Chatterbox a partir de um link ou vídeo), `limpa.py` (tira metadados), `confere_envio.py` (confere se é o master antes de postar), `elenco.py` (elenco fixo do canal).
- `referencias/` formatos de vídeo, pesquisa de outliers, vozes por nicho, postagem com SEO, canal do YouTube, variação e semana em lote, monetização, métricas.
- `aprendizados/` um arquivo por nicho com o que as métricas ensinaram, e `historico-<canal>.md` com uma linha por vídeo feito (título, gancho, capa, CTA, trilha, visual). **Leia os dois antes de escrever o roteiro** e não repita o que já saiu.
- `atualizar.py`, `VERSAO`, `CHANGELOG.md`: a conferência de versão nova.

## Passo 0: perguntar antes de gerar
Pergunte, numa mensagem só:
1. **Nicho** e público (ex.: oração, finanças, curiosidades, fitness) e o idioma.
2. **Ideia** do vídeo, se já tiver. Se não tiver, a skill sugere 3 a partir da pesquisa.
3. **Voz**: ElevenLabs com a voz dela (precisa de `ELEVENLABS_API_KEY` e `ELEVENLABS_VOICE_ID` no `.env`), a voz dela clonada grátis no PC (Chatterbox, com uma amostra de 10 a 20 s; a amostra pode vir do link de um vídeo dela, e a skill procura sozinha o trecho limpo, mas antes pergunte se a voz é dela ou autorizada) ou voz grátis pronta (Kokoro, roda no PC).
4. **Narrado ou diálogo?** Narrado: um narrador conta a história e os personagens reagem (o jeito de sempre). Diálogo: os personagens conversam entre si, cada um com a sua voz, sem narrador (ou com o narrador só no começo e no fim). A pessoa escolhe; se não disser, sugira pelo formato (história com briga, conversa ou piada de dois = diálogo; desafio, lista, oração, dica = narrado). Vai em `"modo"` no `falas.json` (`"narrado"` ou `"dialogo"`). Veja "Modo diálogo" no Passo 3.
5. **Formato da tela**: Short em pé (1080x1920), vídeo normal deitado (1920x1080) ou os dois. Vai em `"tela"` no `falas.json` (`"vertical"` ou `"horizontal"`). **Vídeo longo** (3 a 12 min, pra horas de exibição): deitado com `"formato": "longo"`; siga `referencias/video-longo.md` (abertura com um pedaço do fim, pergunta respondida no último terço, capítulos, virada a cada 60-90 s, final emocional e tela final).
6. **Onde vai postar** (TikTok, YouTube, Instagram, Facebook, Kwai). Vai em `"plataformas"` no `falas.json`; sai um vídeo pra cada uma, com o volume certo dela.
7. **Um vídeo ou a semana?** Se for a semana (ou vários), faça o calendário em lote (veja "Semana em lote").
8. **Trilha**: feita em código pela skill (muda sozinha a cada vídeo) ou uma música que ela gerou numa IA de música (Suno, Udio, ElevenLabs Music...).
9. **Mais canais**: se ela quer montar canais em outros idiomas com o mesmo tema (um canal por idioma). Só pergunte; não crie nada sem ela pedir.
10. **Elenco fixo?** (só na primeira vez de cada canal) O canal tem personagens que voltam em todo vídeo? Se sim, crie o arquivo de elenco do canal (nome, aparência e cores, voz por motor, jeito de falar) **na pasta dela, fora da skill** (ex.: `~/canais/<canal>/elenco.json`) e aponte cada vídeo pra ele com `"elenco"` no `falas.json`. Nos próximos vídeos, leia o elenco e não pergunte de novo. Se não, siga como sempre: personagens novos a cada vídeo. Veja `referencias/elenco.md`.
Mostre **roteiro e lista de cenas** e espere o ok antes de gerar voz e vídeo.

## Passo 0,5: analisar os vídeos já postados (obrigatório antes de cada vídeo)
Antes de pesquisar e escrever qualquer vídeo novo, olhe o que já foi postado no canal. É assim que o próximo sai melhor pra aquele nicho e aquele público. Nunca pule quando o canal já tem vídeo postado.
1. **Quais vídeos**: os postados há **mais de 48 h** (antes disso os números ainda mudam). Os mais novos que 48 h só entram na lista "esperando".
2. **Se a IA estiver logada no canal** (YouTube Studio, TikTok Studio, Instagram, Facebook, Kwai) ou tiver a API com as credenciais da pessoa: abra cada vídeo e leia os gráficos. No YouTube: curva de retenção, "continuaram assistindo" (assistiram x deslizaram), duração média, views, taxa de cliques da capa, de onde veio o público, curtidas, comentários, compartilhamentos, inscritos ganhos. Se "continuaram assistindo" fica abaixo de ~70%, o problema é o primeiro segundo (abertura lenta ou sem conflito), não o resto do vídeo: troque o primeiro quadro e a primeira frase antes de mexer em qualquer outra coisa. No TikTok e nos outros: retenção, tempo médio, % que viu até o fim, de onde veio. Com a API: `python exemplo/oracao/tools/metricas.py --canal` mostra o painel de todos de uma vez, e `--api ID_DO_VIDEO` (de dentro da pasta do vídeo) liga cada queda da curva à fala e à cena.
3. **Se não estiver logada**: se a pessoa já mandou os prints da aba de análise (ou o CSV) junto do pedido, use (veja `referencias/metricas.md`). **Se não mandou, ou se o pedido é um teste, não pare pra perguntar**: diga numa linha "Este vai sem a análise das métricas; quando quiser, me mande os prints dos vídeos com mais de 48 h" e siga direto pro roteiro.
4. **O que tirar**: o vídeo que foi melhor (repita a estrutura dele com outra situação; **se ele pegou, os próximos 3 a 5 vídeos ficam no mesmo assunto**, enquanto a onda dura, porque um vídeo que pega puxa os anteriores do canal junto), o pior (não repita gancho, capa e tema), o segundo em que a curva cai em cada um, e o que os comentários pedem. Anote em `aprendizados/<nicho>.md` e na linha do vídeo em `aprendizados/historico-<canal>.md`.
5. **Ponto do convite de inscrição**: leia a duração média do canal (Studio > Análises > Conteúdo, separada em Vídeos e Shorts) e a curva dos últimos vídeos, e marque onde o convite entra no próximo: um pouco antes da duração média, num trecho sem queda (`referencias/cta-inscricao.md`; o `metricas.py` sugere o segundo).
6. **Mostre à pessoa em 3 a 5 linhas** o que os números dizem e o que vai mudar no próximo vídeo, junto com o roteiro.
Canal sem nenhum vídeo postado (ou todos com menos de 48 h): diga isso numa linha e siga.

## Passo 1: pesquisar o que deu certo no nicho
Veja `referencias/pesquisa-outliers.md`. Resumo:
- **Tema escolhido pelo que está em alta, antes de gravar (todo vídeo):** levante as palavras e os Shorts em alta no nicho do canal nos últimos dias. Com o vidIQ conectado, use as ferramentas dele (pesquisa de palavras-chave e vídeos em alta/outliers do nicho); sem vidIQ, use a busca do YouTube (autocompletar, filtro Shorts, mais vistos da semana), o `tools/seo.py` e uma busca na web. Escolha o tema do vídeo a partir dessas palavras e diga quais usou e de onde vieram. Nunca grave um tema só porque "parece bom".
- Busque Shorts do nicho nos EUA (termos em inglês) e no Brasil. Com `YOUTUBE_API_KEY`, rode `python exemplo/oracao/tools/outliers.py "termo"`; sem chave, pesquise na web.
- **Outlier** = views muito acima dos inscritos do canal (5x ou mais). Pegue 3 a 5. **Só vale outlier de canal parecido com o nosso** (sem o criador aparecendo, no mesmo tipo de vídeo): se a pessoa que aparece é conhecida ou o canal vive da imagem dela, quem trouxe a view foi ela, não o tema. Esse vídeo não entra.
- **Leia a transcrição do vencedor** (vidIQ, ou "Mostrar transcrição" na descrição do YouTube) pra marcar em que segundo entra cada parte (gancho, promessa, viradas, final). Use isso pra copiar o **ritmo**, nunca o texto. Olhe também a capa e o título dele pra entender o que fez clicar, e faça os seus diferentes.
- De cada um, anote só a **estrutura**: o gancho dos 2 primeiros segundos, a promessa, como divide as partes (dias, níveis, lista, antes/depois...), a virada, o final em loop, o CTA, e qual formato de `referencias/formatos.md` ele é. Nunca copie texto, desenho ou personagem de ninguém.

## Passo 2: roteiro (20-40 s por padrão, ~50-100 palavras)
**O formato segue o pedido da pessoa e a pesquisa, não um modelo fixo.** Escolha em `referencias/formatos.md` (desafio de dias, "E se...?", história com virada, lista, antes e depois, POV, tutorial rápido...). A contagem (DIA 1 / DIA 2 / contador) é **só** do formato desafio de dias: use quando a pessoa pedir ou quando os vencedores do tema usarem. Num pedido de oração da manhã, dica, história ou lista, não tem contagem.

O que vale em todo formato (o padrão de qualidade):
0. **Capa = primeiro quadro.** O feed, o perfil e o Shorts mostram o primeiro quadro como capa. Escreva o texto da capa em `"capa"` no `falas.json` (3 a 6 palavras, com a palavra que as pessoas buscam): ele já aparece inteiro e grande no 0 s, sobre a primeira cena (que tem que ser bonita: personagem de frente, cenário cheio de cor), e some aos 1,6 s. Sai `render/capa.png`; no vídeo deitado sai também `render/thumb.jpg` (thumbnail 1280x720 do YouTube). O `medir.py` confere.
1. **Conflito no primeiro segundo.** O quadro 0 já mostra a confusão ou a ação acontecendo (alguém em apuros, a coisa dando errado, a reação no meio). Nada de apresentação, "oi, hoje...", nome do personagem, cartão de título ou cena parada antes. A frase do gancho entra junto, em 0-2 s, falando da situação. Se ninguém entende o que está rolando ao ver só o primeiro segundo, o gancho falhou.
2. **Promessa** clara do que vem se continuar assistindo.
3. **Partes curtas** com marco visual em cada uma (cartão, título, item da lista, dia), algo novo a cada 2-3 s.
4. **Virada ou pico** perto do fim (o resultado, a revelação, o melhor item).
5. **CTA de uma palavra** no comentário, **convite curto pra seguir** na tela onde o público ainda está (no Short, perto do fim) e volta pro primeiro quadro (loop).
Varie formato, gancho, título e CTA entre os vídeos do mesmo canal.

Regras que vêm dos vídeos que deram certo:
- **Duração: 20 a 40 s por padrão.** Nos dados de Shorts, vídeo curto com conflito logo no começo segura mais gente que 1 minuto com abertura lenta. O `medir.py` reprova fora da faixa. Só passe disso quando o formato pedir (oração completa, tutorial, desafio de muitos dias) ou a pesquisa mostrar que os vencedores do tema são longos: aí declare `"duracao": [min, max]` no `falas.json` e anote o motivo. Se a voz sair longa, corte partes e palavras; se sair curta, acrescente uma virada. Nunca acelere a voz pra caber.
- **Não pedir inscrição no meio do Short** (a retenção caiu ali). Só o CTA de uma palavra no fim. No vídeo longo, o convite entra no pico de atenção (abaixo).
- **Convite no ponto certo e com promessa (regra geral, veja `referencias/cta-inscricao.md`):** a pessoa se inscreve pelo que o canal vai entregar, não pelo vídeo que já viu, e só pede quem ainda está assistindo. Então: (1) analise a duração média do canal e a curva de retenção (Passo 0,5); (2) o convite entra **um pouco antes da duração média, num trecho sem queda, logo depois de o vídeo entregar algo**; (3) a frase diz o que vem nos próximos vídeos ("toda semana uma história nova assim"), nunca "ajuda o canal". Vídeo longo: um convite no pico (`"inscricao": {"meio": s}`) + o do fim. Short com duração média perto de 100%: o do fim já é o pico; com média bem abaixo, `"inicio"` adianta o convite (até a metade). O `medir.py` confere ("convite no pico", "convite com promessa").
- **Convite curto pra seguir/se inscrever perto do fim (todo vídeo, Short e longo):** uma pílula vermelha com sininho no alto da zona segura ("SIGA PRA MAIS", "FOLLOW FOR MORE", "SÍGUENOS PARA MÁS" pela `"lingua"`; no longo "INSCREVA-SE", "SUBSCRIBE", "SUSCRÍBETE"). O motor (`ui.inscreva`) desenha sozinho: no Short entra nos últimos ~3 s e some antes da emenda, então o loop continua fechando na capa; no longo entra uns 5 s antes da última fala acabar e fica ~6 s (dentro dos últimos 30 s, antes da tela final); no longo, também o do pico (`"meio"`). No Short é só na tela, sem fala pedindo inscrição. `"inscricao": {"texto": "...", "inicio": s, "y": ...}` no `falas.json` muda o texto, quantos segundos antes do fim ele entra ou a altura (se bater em outro cartão); `"inscricao": false` desliga, só com motivo anotado. O `medir.py` confere ("convite pra seguir"): aparece, só perto do fim, e nunca na emenda do loop.
- **13+ eventos a cada 10 s** (corte, cartão, pop, tremida, troca de legenda, efeito).
- Nada parado mais de 2,5 s.
- **Legenda sempre inteira dentro da tela**: 1 a 3 palavras por vez (nunca a frase toda numa linha), centrada, longe das bordas. Em pé: um pouco abaixo do meio, dentro da zona segura. Deitado: embaixo, no centro, com 5% de margem em volta. O `ui.legendas` já faz isso; **se for montar o vídeo com outro código, siga as mesmas regras** e confira olhando os quadros.
- **Zona segura do TikTok e do YouTube Shorts ao mesmo tempo (vale pra qualquer vídeo em pé):** todo texto (capa, título, legenda, cartões, palavra do comentário, "siga", faixas) fica entre **x 120 e 900** e **y 240 e 1420** num quadro de 1080x1920. Embaixo (último ~26%) ficam nome do perfil, descrição, música e o título do Shorts; na direita (~17%) ficam curtir, comentar, compartilhar; no alto, a barra do app e o corte 3:4 da capa no perfil. Nunca ponha texto ou faixa com escrita nessas áreas, nem "bem embaixo". Fundo e cenário podem ir até a borda; só o que é importante fica dentro. O `medir.py` confere todo texto desenhado.
- **Legenda grande:** nunca menor que o mínimo do motor (~5% da altura em pé). Se o pedaço não cabe numa linha, vai em 2 linhas em vez de diminuir. Legenda miúda some na tela do celular. O `medir.py` confere ("legenda grande").
- **Texto nunca em cima de rosto:** cartões, capa, legenda e balões não cobrem o rosto de nenhum personagem. O `rig.desenha` registra onde está cada rosto e o `medir.py` reprova ("rosto livre") se um texto cobrir. Se reprovar, mude o personagem ou a câmera da cena (o rosto fica no meio da tela; o texto de cartão fica na faixa de cima).
- **Câmera sempre dentro do cenário:** zoom e posição da câmera nunca mostram além da borda do set (aparece uma faixa preta). O `medir.py` reprova ("sem borda preta"). Cuidado em cena com a câmera baixa ou com zoom menor que o resto: confira que o fim do cenário (`sets.Y1`, `sets.X0`/`X1`) fica fora do quadro.
- **Medir 100% antes de entregar:** com qualquer AJUSTAR, corrija e renderize de novo. Nunca entregue nem poste vídeo que não passou em todas as metas.

## Vídeo longo (quando pedirem vídeo longo, de vários minutos ou pra horas de exibição)
Mesmo motor, deitado, com `"formato": "longo"` no `falas.json`. Regras em `referencias/video-longo.md`: os primeiros 10 s mostram um pedaço do fim; uma pergunta feita no começo só é respondida depois de 70% do vídeo; 3 a 6 capítulos com cartão na tela e na descrição; uma virada a cada 60-90 s; nada parado mais de 4 s; convite só nos últimos 30 s (o convite de inscrição na tela entra sozinho perto da última fala); tela final de 10-22 s. O `medir.py` confere tudo isso. Roteiro longo: ~2,3 a 2,6 palavras por segundo de vídeo.

## Passo 3: voz com a emoção do nicho
Leia `referencias/vozes.md` e escolha o **perfil de voz do nicho** (tom, ritmo, pausas, energia).
- Escreva em `falas.json` cada fala com a **marcação de emoção** dela, ex.: `"[softly, trusting] e você entrega nas mãos de Deus."`. O `eleven_v3` lê essas marcações; nos outros motores elas são tiradas.
- Use reticências e vírgulas pra respirar. Falas curtas. Nada de frase longa sem pausa.
- Ajustes da ElevenLabs por nicho ficam em `vozes.narr.ajustes` (stability, similarity_boost, style, speed). Similarity alta (0,8-0,9) mantém o timbre da voz clonada; stability ~0,5 deixa a emoção variar; style baixo (0,2-0,4) evita exagero.
- Voz clonada grátis: `"motor": "chatterbox"` com a amostra da pessoa e `"emocao"` por fala (veja `referencias/vozes.md`).
- Gere: `python tools/voice.py`. Sem chave da ElevenLabs ou sem o Chatterbox instalado, usa a voz `reserva` (Kokoro grátis). Personagens extras usam Kokoro com `tom` diferente.
- **Idioma**: `"lingua"` no `falas.json` (`"pt"`, `"en"`, `"es"`...). A Kokoro lê no idioma do roteiro e avisa se a voz escolhida for de outro (em inglês use `am_adam`, `af_heart`...; em português `pm_alex`, `pf_dora`). O `seo.py` também pesquisa nesse idioma e no país dele (inglês = EUA).
- **Modo diálogo** (`"modo": "dialogo"`): cada personagem em `vozes` com motor, voz e, se quiser, `"nome"` (aparece pequeno em cima da legenda) e `"cor"` (cor da legenda dele; sem isso, o narrador fica branco e os outros pegam azul, rosa, verde...). Cada fala tem o `quem` de quem fala, com o mesmo nome do personagem em `rig.LOOKS`. No vídeo, a boca de quem fala abre e fecha no volume da própria voz (fecha nas pausas) e a legenda sai na cor dele, então dá pra saber quem está falando. Vozes bem diferentes entre si (homem e mulher, grave e agudo, `tom` diferente). Falas curtas e alternadas, com resposta rápida (`pausa` 0,2 a 0,4). Em `"narrado"` (o padrão) nada disso muda: a boca do personagem com fala abre e fecha no ritmo de sempre.
- Se a voz soar estranha: ouça `voz/linhas/`, ajuste a marcação ou o texto **só daquela fala** e gere de novo com `--reusar` (as outras ficam).

## Passo 4: cenas e animação
Edite `film/shots.py`: cada cena começa numa fala (âncora do `voz/timeline.json`), então tudo acompanha a voz.
Estilo: um boneco base pra todo elenco (`rig.LOOKS`; olhos `pisca` pra piscadela, objetos `celular`, `conta`, `trofeu`, `caneca` em `prop`), **o rosto é a piada** (olhos enormes, estrela, espiral, suor), cenários chapados com contorno grosso, algo se mexendo a cada 1-3 s, entradas com pop (sem fade), câmera empurrando e tremendo nos impactos, interface de jogo (avisos, cartões de título; contador e cartões de DIA só no formato desafio).
O balão do CTA do fim (`ui.chamada`) recebe `fim=self.TE` e some antes da emenda, e não aparece na volta da fita: o último quadro é igual à capa.
Confira com `python tools/shot.py` (folha com a CAPA no 0 s + 15 quadros) e **olhe a folha** antes de renderizar. Varie cenário, cores e elenco (`rig.LOOKS`) de um vídeo pro outro. **Com elenco fixo** (`"elenco"` no `falas.json`), os personagens do canal entram sozinhos no `rig.LOOKS` e nas vozes, com o mesmo nome em `"quem"`; não mude a aparência deles, e escreva as falas no jeito de falar de cada um. A história, as falas, os cenários e as cenas continuam mudando a cada vídeo.

**Trilha**: diferente em todo vídeo. Sem música própria, o `sound.py` faz uma em código e sorteia tom, progressão e andamento pela semente (`"trilha": {"semente": N}`; sem isso, sai do título). Com música feita por IA, salve como `audio/musica.mp3` (ou `"trilha": {"arquivo": "...", "fonte": "Suno, data"}`) e anote a fonte. Nunca a mesma trilha em dois vídeos.

## Passo 5: som, render e conferência
```
python tools/sound.py     # efeitos + trilha feitos em código, voz 15 dB acima, volume no padrão de cada plataforma
python tools/render.py    # render/video_<plataforma>.mp4 (master: 1080x1920, 60 fps) + capa.png; --rapido (15 fps) só pra conferir, nunca pra postar
python tools/medir.py     # metas: duração, eventos, movimento, loop, zona segura, CTA, convite pra seguir, volume, metadados, voz
```
Pros dois formatos: rode `render.py` e `medir.py` de novo com `TELA=horizontal` na frente (sai `video_<plataforma>_horizontal.mp4`, `capa_horizontal.png` e `thumb.jpg`).

**Volume por plataforma** (`tools/plataformas.py`): cada vídeo sai no padrão de onde vai ser postado, com limitador de pico, e o `medir.py` confere um por um. Nunca poste o vídeo de uma plataforma em outra: o do YouTube no TikTok soa baixo.
| plataforma | volume (LUFS) |
|---|---|
| TikTok | -11 |
| YouTube (Shorts e normal) | -14 |
| Instagram Reels | -13 |
| Facebook | -13 |
| Kwai | -11 |
O YouTube publica o padrão dele; TikTok, Instagram e Kwai não publicam um número oficial, então a skill usa o que os vídeos fortes de lá medem. Pra outra plataforma, acrescente uma linha em `tools/plataformas.py`.
Só entregue com tudo OK. `medir.py` também avisa se a voz está **apressada** (palavras/s acima do limite do nicho), **sem respiro** ou **robótica** (energia chapada).

**Metadados limpos (passo fixo, antes de entregar qualquer vídeo):** o `render.py` já entrega os vídeos e a capa/thumb sem nome de programa, data, codificador ou EXIF (ffmpeg com `-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`), e o `medir.py` confere com ffprobe na meta "metadados limpos". Arquivo que saiu de outro jeito (editado em outro programa, cortado, convertido, capa refeita) passa por `python tools/limpa.py arquivo1 arquivo2...` antes de entregar. Só entregue com OK.

## Passo 6: postagem com SEO (todo vídeo)
Siga `referencias/postagem-seo.md`:
- Pesquise: `python tools/seo.py "termo" --pais BR --idioma pt` (no idioma e país de cada público). Mostra o que as pessoas digitam na busca e, com `YOUTUBE_API_KEY`, as tags dos vídeos que bombam.
- **3 títulos com nota antes de escolher:** escreva 3 títulos diferentes (moldes diferentes; **um deles modelado do título de um viral do nicho**, mesmo sentido e gatilho, nunca cópia, veja `referencias/postagem-seo.md`) e uma ideia de capa pra cada, dê nota de 0 a 10 a cada um pelos critérios de `referencias/postagem-seo.md` (seção 2) e entregue o de nota mais alta com a nota e o motivo, junto com os outros dois. Com o vidIQ conectado, pode usar a nota de título dele; sem ele, a nota é pelos critérios. Nunca entregue um título só sem comparar. **Todo título leva pelo menos uma palavra que as pessoas buscam no nicho** (tirada da pesquisa do Passo 1) junto com o gancho de situação + reação. Nos Shorts o gancho pesa mais (quase toda view vem do feed, onde a pessoa decide pelo primeiro segundo), mas a palavra buscada faz o vídeo ser achado também na busca; em vídeo longo a palavra buscada pesa ainda mais.
- Título com a palavra-chave no começo + curiosidade (um por plataforma), descrição com SEO, 10 a 15 tags do YouTube pesquisadas e **no máximo 5 hashtags** (no YouTube: 1 ou 2 fixas do nicho + 1 que muda a cada vídeo), todas específicas do formato (nada de #shorts, #funny, #viral). Título = gancho + o termo que as pessoas buscam. **Molde situação + reação** (é o que mais funciona em Short de história e humor): a situação que todo mundo reconhece + o que aconteceu, ex. "When the wifi drops mid-game be like", "Trying to fix the sink backfires", "Ore isso quando der tudo errado". Nada de título que só dá o nome do personagem ou do episódio. Tags só do que está no vídeo. Pergunta de conteúdo alterado/sintético: **Não** por padrão; **Sim** só quando o vídeo parece real (voz clonada de pessoa real, cena realista, pessoa real dizendo o que não disse). Cartoon é Não. Varie gancho, título e CTA em todo vídeo.
- Use o que o Passo 0,5 mostrou: o tipo de título e de capa que teve mais cliques, e o horário em que aquele público mais assiste (YouTube Studio > Público > "Quando seus espectadores estão no YouTube").
- Capa: `render/capa.png` (o primeiro quadro); deitado, suba `render/thumb.jpg` como miniatura.
- Entregue o **pacote de postagem**: um bloco de código por item (título, descrição, tags, legenda de cada plataforma).
- Acrescente a linha do vídeo em `aprendizados/historico-<canal>.md` (o próximo vídeo lê e não repete).
- No YouTube, visibilidade **Pública** (nunca "Não listado": não entra no feed e não viraliza).
- **Depois de postar**: entregue o primeiro comentário pronto (a pergunta do CTA, no idioma do canal, diferente a cada vídeo) e o checklist: comentar com a conta do canal, fixar o comentário, curtir o comentário, curtir o vídeo, pôr o vídeo na playlist do tema (a skill diz qual, ou entrega nome e descrição de uma nova se o tema não tiver) e responder os primeiros comentários (`referencias/postagem-seo.md`, seção 9).
- **Sempre o arquivo master** (regra de monetização): suba o vídeo do `render/` como saiu, 1080x1920 em pé ou 1920x1080 deitado, a 60 quadros por segundo. Nunca suba versão comprimida, reduzida ou convertida pra caber em limite de envio de alguma ferramenta. Antes de postar, rode `python tools/confere_envio.py <arquivo>` (confere com ffprobe resolução, quadros e metadados) e só suba com "PODE POSTAR". Se a ferramenta de envio não aceitar o master, pare e diga: quem escolhe o arquivo é a pessoa.
- **Não poste nada sozinho.** Quem posta é o dono do canal; se ele mandar a IA postar e ela tiver acesso, preencha todos os campos.

## Semana em lote (quando pedirem vários vídeos ou a semana)
Siga `referencias/variacao-e-lote.md`: faça o Passo 0,5 primeiro (a semana nova parte do que os vídeos postados há mais de 48 h mostraram), pesquisa uma vez, calendário com dia, horário de postar por país (no fuso do público e no de quem agenda), formato, gancho, capa, palavra-chave e trilha de cada vídeo; nada repetido. Mostre o calendário e espere o ok; depois uma pasta por vídeo (copiada de `exemplo/`), todos com o `medir.py` OK, e o pacote de postagem de cada dia.

## Canal do YouTube (quando pedirem pra criar ou arrumar o canal)
Siga `referencias/canal-youtube.md`. **Canal novo começa escolhendo e validando um subnicho** (seção 0 dele): estreito, com prova de que tem público. Depois faça a **revisão do canal** (checklist no fim dele): nome, @, foto, capa (banner) que aparece inteira no celular, descrição e palavras-chave com SEO, marca d'água, padrões de envio, playlists, trailer, e o caminho até a monetização. Entregue tudo preenchido em blocos pra copiar.
- Arte do canal (foto, capa, marca d'água) no **mesmo estilo dos vídeos**; descrição, palavras-chave e tags falam do estilo real (tag que não bate conta como spam).
- Capa: título e personagens só na faixa central, nada de texto pequeno. E-mail de contato só o de parcerias, nunca o pessoal.
- Palavras-chave do canal conferidas no autocompletar da busca do YouTube. Deixe **desmarcado** "Desativar anúncios com base em interesses"; ligue dublagem automática, clipes e melhoria de vídeo e áudio; verificação por SMS; marcação de produtos só depois da monetização.

## Passo 7: 48 h depois, ler as métricas e se corrigir
Isto alimenta o Passo 0,5 do próximo vídeo: não é opcional. Quando o vídeo passar de 48 h no ar, leia os números dele (logada no canal, pela API ou pelos prints) antes de fazer o próximo. Veja `referencias/metricas.md`. Peça à pessoa **um print** da aba de retenção do YouTube Studio / TikTok, ou o CSV exportado, ou (opcional) acesso à YouTube Analytics API com as credenciais DELA (`client_secret.json`, que nunca sobe pro GitHub).
`python tools/metricas.py` lê os números (assistiram x deslizaram, duração média, onde a curva cai), liga cada queda à fala e à cena daquele segundo, e escreve em `aprendizados/<nicho>.md` o que mudar. O próximo vídeo do nicho começa lendo esse arquivo.
