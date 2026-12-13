# O que mudou

A versão é a data (ano.mês.dia). Antes de cada vídeo, rode `python atualizar.py`: ele compara com o GitHub e mostra o que mudou aqui.

## 2026.12.13.7

- Canal do YouTube: arte do canal (foto, capa, marca d'água) no mesmo estilo dos vídeos; descrição, palavras-chave e tags falando do estilo real (tag que não bate conta como spam).
- Capa do canal: título e personagens só na faixa central, nada de texto pequeno. E-mail de contato só o de parcerias, nunca o pessoal.
- Palavras-chave do canal conferidas no autocompletar da busca do YouTube, trocando as que quase ninguém busca.
- Configurações: "Desativar anúncios com base em interesses" desmarcado (marcado derruba a receita); dublagem automática, clipes e melhoria de vídeo e áudio ligados; verificação por SMS; marcação de produtos só depois da monetização.
- Hashtags no YouTube: 1 ou 2 fixas do nicho + 1 que muda a cada vídeo. Descrição com CTA de inscrição e link da playlist.

## 2026.12.13.6

- Depois de postar: a skill entrega o primeiro comentário pronto (pergunta do CTA, no idioma do canal, nunca repetida) e o checklist: comentar, fixar, curtir o comentário, curtir o vídeo, responder os primeiros.
- YouTube: visibilidade sempre Pública (nunca "Não listado"), também nos padrões de envio.
- Revisão do canal (checklist em `referencias/canal-youtube.md`): nome, @, foto, capa no celular, descrição e 15 palavras-chave no idioma do público, "não é para crianças", nada de outro nicho, padrões de envio (tags do nicho, categoria, idioma, descrição com inscrição, CTA e até 3 hashtags), playlists e trailer.

## 2026.12.13.5

- Vídeo final agora sai a 60 quadros por segundo (antes 30), com o mesmo motor em Python. Movimento mais liso, sem trocar nada no resto. `--fps 30` continua valendo pra PC fraco; `--rapido` segue em 15.
- Funções de animação (chegada com pulo, mola, sorteio) e de áudio (volume, gravação do wav) reescritas do nosso jeito; textos e licença revisados.

## 2026.12.13.4
- **Amostra da voz por link**: `exemplo/oracao/tools/amostra_voz.py` recebe o link de um vídeo (YouTube, TikTok, Instagram, Kwai...) ou um arquivo, baixa o áudio, separa a voz da música, procura no vídeo inteiro os trechos em que a pessoa fala sozinha e limpa e salva o melhor em `amostras/minha_voz.wav` pro Chatterbox. Avisa quando não acha trecho bom.
- Só clona a voz de quem usa a skill ou de quem autorizou: a skill pergunta antes, e o script só roda com `--autorizado`.

## 2026.12.13.3
- **Voz clonada grátis (Chatterbox)**: novo motor `chatterbox` no `voice.py`. Clona a voz de quem usa com uma amostra de 10 a 20 s, roda no PC, 23 idiomas (português incluído), emoção por fala (`"emocao"`, ou a marcação `[softly]`, `[warm]`, `[excited]`). Licença MIT: pode monetizar. Configuração em `referencias/vozes.md` e no `.env.exemplo`.
- A amostra da voz fica em `amostras/`, que não sobe pro GitHub. ElevenLabs e Kokoro continuam como opções; sem o Chatterbox instalado, usa a `reserva`.
- ElevenLabs agora usa o idioma do `falas.json` (antes era sempre português).

## 2026.12.13.2
- **Analisar os vídeos já postados antes de cada vídeo novo (obrigatório)**: novo Passo 0,5. Logada no canal, a IA lê os gráficos de todos os vídeos postados há mais de 48 h (retenção, assistiram x deslizaram, duração média, cliques na capa, comentários); sem acesso, pede os prints. O próximo vídeo sai melhor pra aquele nicho e aquele público.
- **Painel do canal**: `exemplo/oracao/tools/metricas.py --canal` lista os vídeos com 48 h ou mais, com os números de cada um, aponta o melhor e o pior e anota em `aprendizados/<nicho>.md`. A API agora pede também "YouTube Data API v3" (só leitura).
- A postagem e a semana em lote usam o que a análise mostrou (títulos, capas e horário do público).

## 2026.12.13
- **Volume por plataforma**: sai um vídeo pra cada lugar (TikTok -11, YouTube -14, Instagram -13, Facebook -13, Kwai -11 LUFS), com limitador e medido de novo. O áudio não sai mais baixo.
- **Vídeo deitado (16:9)** além do Short em pé: `"tela": "horizontal"` no `falas.json` ou `TELA=horizontal` na frente dos comandos.
- **Legenda sempre inteira na tela**, nos dois formatos; o `medir.py` confere a zona segura de cada formato.
- **Capa = primeiro quadro**: o texto da capa (`"capa"` no `falas.json`) aparece inteiro no 0 s. Sai `render/capa.png`; deitado também `render/thumb.jpg` (1280x720). O `medir.py` confere.
- **Postagem com SEO**: `tools/seo.py` (buscas reais do YouTube + tags dos vídeos que bombam) e `referencias/postagem-seo.md` (título, descrição, tags, até 5 hashtags, pacote de postagem).
- **Canal do YouTube**: `referencias/canal-youtube.md` (montar o canal inteiro e deixar pronto pra monetizar).
- **Atualização**: `atualizar.py`, `VERSAO` e este arquivo.

## Antes
- Formato livre: contagem de dias só quando o pedido ou a pesquisa pedem.
- Vídeo de 1 minuto como regra.
- Pesquisa de outliers, leitura de métricas e loop do final.
