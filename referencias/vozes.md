# Voz por nicho: timbre da pessoa + emoção do vídeo

A voz soa "estranha" quando o texto é lido no mesmo tom do começo ao fim, rápido demais, ou com ajustes que achatam a emoção. Pra cada vídeo:

1. Escolha o **perfil do nicho** abaixo e escreva em `falas.json` em `perfil_de_voz` e `ritmo.palavras_por_s_max`.
2. Dê a **cada fala** uma marcação de emoção (eleven_v3): `[warm]`, `[softly]`, `[excited]`, `[serious]`, `[whispering]`, `[suspense, slower]`, `[playful]`, `[amused]`, `[sighs]`, `[laughs]`. Use inglês nas marcações, mesmo com fala em português.
3. Escreva pra respirar: reticências antes da parte importante, frases curtas, vírgula onde a pessoa pausaria.
4. Gere, **ouça cada fala** (`voz/linhas/`) e refaça só a que destoar (`voice.py --reusar` mantém as outras).

## Ajustes da ElevenLabs (voz clonada)
| ajuste | o que faz | faixa boa |
|---|---|---|
| similarity_boost | quanto fica igual ao seu timbre | 0,80 a 0,90 |
| stability | baixo = mais emoção e variação; alto = mais igual e "locutor" | 0,40 a 0,60 |
| style | exagero de estilo; alto demais soa teatral | 0,20 a 0,45 |
| speed | velocidade | 0,90 a 1,00 (quase nunca acima de 1) |
| use_speaker_boost | reforça a semelhança | true |
Modelo: `eleven_v3` (lê as marcações). Se a conta não tiver, `eleven_multilingual_v2` sem marcações, stability 0,45 e style 0,3.

## Perfis
| nicho | tom | ritmo (palavras/s máx) | pausas | energia | ajustes |
|---|---|---|---|---|---|
| oração / fé | caloroso, perto, sorriso na voz; íntimo na oração | 3,3 | muitas, antes do nome de Deus e do pedido | baixa a média, sobe na virada | stability 0,5 · style 0,35 · speed 0,95 |
| motivação | firme, convicto, crescendo | 3,6 | curtas e secas antes da frase forte | média a alta | stability 0,45 · style 0,4 · speed 1,0 |
| curiosidades | curioso, intrigado, "você não vai acreditar" | 3,8 | uma grande antes da revelação | média, pico na revelação | stability 0,45 · style 0,35 · speed 1,0 |
| finanças | seguro, didático, sem pressa | 3,4 | depois de cada número | média | stability 0,55 · style 0,25 · speed 0,95 |
| humor / histórias | brincalhão, exagerado nas reações | 3,8 | timing antes da piada | alta | stability 0,4 · style 0,45 · speed 1,0 |
| saúde / fitness | animado mas confiável | 3,6 | depois de cada passo | média a alta | stability 0,5 · style 0,3 · speed 1,0 |
| infantil | doce, expressivo, devagar | 3,0 | longas | média | stability 0,45 · style 0,4 · speed 0,9 |

## O que o medir.py confere
- **apressada**: palavras/s de uma fala acima do limite do nicho;
- **sem respiro**: menos de 1 em cada 5 falas com pausa marcada;
- **robótica**: energia da voz quase sem variação dentro das falas (abaixo de 3 dB).

## Chatterbox: a sua voz clonada, grátis, no PC
Pra quem não quer pagar ElevenLabs. Chatterbox Multilingual (Resemble AI), licença MIT no código e no modelo: pode monetizar.
- **Idiomas (23)**: português, inglês, espanhol, francês, italiano, alemão, holandês, polonês, russo, turco, árabe, hebraico, hindi, japonês, coreano, chinês, grego, dinamarquês, finlandês, norueguês, sueco, malaio, suaíli. Idioma fora dessa lista: ElevenLabs ou Edge.
- **Instalar**: `pip install chatterbox-tts` (Python 3.10 ou 3.11; baixa uns 3 GB de modelo na primeira vez). Com placa de vídeo NVIDIA é rápido; só no processador funciona, mas demora alguns minutos por vídeo.
- **Amostra por link ou vídeo** (o jeito mais fácil): antes de baixar, pergunte numa linha se a voz é de quem está usando a skill ou de alguém que autorizou. **Só clone essas vozes**; voz de outra pessoa sem autorização, não. Com o sim, rode `python exemplo/oracao/tools/amostra_voz.py "LINK_DO_VIDEO" --autorizado` (ou o caminho de um vídeo/áudio no lugar do link). O script baixa o áudio (YouTube, TikTok, Instagram, Kwai... com `pip install yt-dlp`), separa a voz da música (com `pip install demucs`; sem ele, só um filtro), **procura no vídeo inteiro** os trechos em que a pessoa fala sozinha e limpa, mostra os 3 melhores e salva o melhor em `amostras/minha_voz.wav`. Se não achar trecho bom, avisa: aí peça outro vídeo em que a pessoa fala sozinha, ou 15 s gravados no celular num lugar quieto. Ouça a amostra antes de usar (só a pessoa, sem outra voz por cima). Opções: `--inicio 30 --fim 90` pra procurar só num pedaço, `--segundos 15`.
- **Amostra da voz** (o que conta como boa): 10 a 20 s da pessoa falando no mesmo idioma do vídeo, no tom do nicho (calmo pra oração), sem música e sem eco. Salve em `amostras/minha_voz.wav` e ponha `CHATTERBOX_AMOSTRA=amostras/minha_voz.wav` no `.env`. A pasta `amostras/` não sobe pro GitHub. **Nunca** coloque a amostra dentro de `exemplo/` ou `projetos/`, e só clone a voz de quem autorizou.
- **No falas.json**:
```json
"narr": {"motor": "chatterbox", "emocao": 0.5, "reserva": {"motor": "kokoro", "voz": "pm_santa"}}
```
- **Emoção por fala**: `"emocao"` vai de 0,25 (calma, íntima) a 1,0 (intensa). Oração: 0,35 a 0,5; virada ou louvor: 0,6 a 0,7. Também lê a primeira marcação da fala: `[softly]` 0,35, `[warm]` 0,45, `[excited]` 0,8. Com emoção alta o motor acelera; o `voice.py` já põe `"ritmo"` 0,35 pra segurar (pode ajustar por fala; mais baixo = mais devagar).
- **Gerar**: `python tools/voice.py`. Sem o Chatterbox instalado, usa a `reserva`.
- O áudio sai com uma marca d'água inaudível da Resemble AI (identifica que é voz de IA). Na postagem, a pergunta de conteúdo alterado ou sintético segue `referencias/postagem-seo.md` §7 (voz clonada de pessoa real = Sim).
- O projeto foi encerrado pela Resemble AI em agosto de 2026: continua público e com licença MIT, mas sem atualizações. Se um dia não instalar mais, use ElevenLabs ou Kokoro.
