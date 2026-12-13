# shorts-virais

Skill pro Claude criar Shorts, Reels e TikToks virais em **qualquer nicho**, desenhados e animados em código (sem imagem de IA).

Você diz o nicho e a ideia. A skill pesquisa vídeos que estouraram (EUA e Brasil), escolhe o formato que combina com o pedido (desafio de dias, lista, história, "E se...?"...), copia a estrutura do vencedor, escreve o roteiro, grava a voz com a emoção certa, anima, mixa, confere as metas e, depois de postado, lê as métricas pra melhorar o próximo.

## Como é feita

| Parte | O que faz |
|---|---|
| Nicho | Qualquer um, a pessoa escolhe |
| Desenho | Python (Pillow), sem navegador, 60 quadros por segundo |
| `film/` | core, rig, sets, shots, ui, film |
| `tools/` | voice, sound, shot, render, medir, metricas, outliers, seo, plataformas, amostra_voz |
| Voz | ElevenLabs (sua voz, com emoção por fala), Chatterbox (sua voz clonada grátis no PC) ou Kokoro grátis |
| Aprendizado | `aprendizados/<nicho>.md` atualizado pelas métricas de cada vídeo |

## Instalar
1. Baixe: botão **Code > Download ZIP** (ou `git clone`).
2. Precisa de Python 3.10+ e ffmpeg. Depois: `pip install -r requirements.txt`
3. Copie `.env.exemplo` para `.env` e preencha só o que for usar. O `.env` nunca sobe pro GitHub.
4. Coloque a pasta nas skills do Claude (Claude Code: `~/.claude/skills/shorts-virais`) e peça: "faz um Short de [nicho] sobre [ideia]".

A primeira vez que usar a voz grátis, ela baixa o modelo Kokoro (~350 MB) para `modelos/`.

## Formatos, capa e plataformas
- **Short em pé** (1080x1920) ou **vídeo normal deitado** (1920x1080): `"tela"` no `falas.json`, ou `TELA=horizontal` na frente do comando.
- **Volume certo pra cada plataforma**: sai um vídeo pra TikTok, YouTube, Instagram... (lista em `"plataformas"`), cada um no volume dela.
- Legenda sempre inteira dentro da tela nos dois formatos.
- **Capa = primeiro quadro**, já com o texto da capa (`"capa"` no `falas.json`): sai `render/capa.png`, e no vídeo deitado também `render/thumb.jpg` (1280x720).

## Postar com SEO e montar o canal
- `seo.py "termo"` mostra o que as pessoas digitam na busca do YouTube e, com `YOUTUBE_API_KEY`, as tags dos vídeos que bombam. Com isso a skill faz título, descrição, tags e até 5 hashtags de cada vídeo (`referencias/postagem-seo.md`).
- `referencias/canal-youtube.md`: montar o canal inteiro (nome, descrição, palavras-chave, banner, playlists, padrões de envio) com foco em monetizar.

## Sempre na versão nova
A skill é atualizada sempre. Antes de cada vídeo ela roda `python atualizar.py`, que compara o arquivo `VERSAO` com o do GitHub e mostra o que mudou (`CHANGELOG.md`). `python atualizar.py --atualiza` baixa a nova (git pull, ou o zip por cima) sem mexer no seu `.env`, em `aprendizados/` e em `projetos/`.

## Testar o exemplo
```
cd exemplo/oracao
python tools/voice.py && python tools/sound.py && python tools/render.py && python tools/medir.py
```

## Métricas (a skill olha antes de cada vídeo)
Antes de fazer cada vídeo novo, a skill analisa os vídeos do canal postados há mais de 48 h: logada no canal, lê os gráficos; com a API, `python exemplo/oracao/tools/metricas.py --canal` mostra o painel de todos; sem acesso, ela pede os prints. O próximo sai melhor pra aquele nicho e aquele público.
Pra mandar os números, depois de 48 h mande um print da retenção do YouTube Studio ou TikTok, ou exporte o CSV. Quem quiser automático pode criar credenciais OAuth próprias da YouTube Analytics API (passo a passo em `referencias/metricas.md`). As credenciais ficam só no seu PC.

## Licenças
- Código: MIT (veja `LICENSE`).
- Fonte Lilita One: SIL OFL 1.1.
- Voz Kokoro-82M: Apache 2.0 (pode monetizar). Chatterbox (Resemble AI): MIT (pode monetizar). Vozes da ElevenLabs seguem o plano da sua conta.
