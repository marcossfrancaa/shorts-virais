# O que mudou

A versão é a data (ano.mês.dia). Antes de cada vídeo, rode `python atualizar.py`: ele compara com o GitHub e mostra o que mudou aqui.

## 2026.12.22.1
- **Convite de inscrição no ponto certo, com promessa** (novo `referencias/cta-inscricao.md`): antes do vídeo, ler a duração média do canal (Studio > Análises > Conteúdo) e a curva de retenção, e pôr o convite um pouco antes da duração média, num trecho sem queda, logo depois de o vídeo entregar algo. A frase promete o que vem nos próximos vídeos, nunca "ajuda o canal". Passo 0,5 (item 5) e Passo 2.
- **Vídeo longo:** convite no pico de atenção com `"inscricao": {"meio": s}` (pílula ~6 s + fala com a promessa), além do convite do fim. Sem dados: depois da 1ª virada, entre 25% e 40% do vídeo. `referencias/video-longo.md` atualizado.
- **Short:** com duração média perto de 100% o convite do fim já é o pico; com média bem abaixo, `"inicio"` pode adiantar o convite até a metade do vídeo.
- `medir.py`: metas novas "convite no pico" (longo) e "convite com promessa" (reprova "ajuda o canal" e parecidos); o pedido no meio do longo só passa dentro do convite do pico.
- `metricas.py`: sugere o segundo do convite ("convite de inscrição por volta de X s") a partir da duração média e da curva.

## 2026.12.15.2
- **Título e capa modelados dos virais:** antes de escrever o título, pegar os títulos e as capas dos virais da pesquisa, anotar a emoção e o molde que fazem clicar e escrever o nosso com o mesmo sentido e gatilho, com palavras nossas. Nunca cópia: nem o título com uma palavra trocada, nem 4 palavras seguidas iguais, nem a mesma capa. IA pode gerar versões a partir do molde, nunca "reescreva este título". Em `referencias/postagem-seo.md` (um dos 3 títulos com nota é o modelado) e no Passo 6.

## 2026.12.15.1
- **Subnicho validado antes do canal:** canal novo (ou mudança de nicho) começa escolhendo um subnicho estreito e só segue se tiver pelo menos 3 vídeos de canais sem o criador aparecendo, com 1 milhão de views ou mais no último ano. Passo novo em `referencias/canal-youtube.md` (seção 0) e no SKILL.md.
- **Outlier só de canal parecido:** vídeo em que o criador aparece ou é conhecido não conta como prova de tema (a view veio da pessoa). Regra no Passo 1 e em `pesquisa-outliers.md`.
- **Transcrição do vencedor:** ler a transcrição dos melhores (vidIQ ou "Mostrar transcrição") pra marcar em que segundo entra cada parte e copiar o ritmo, nunca o texto; olhar capa e título dele e fazer os nossos diferentes.
- **Meta de 30 vídeos e seguir a onda:** não trocar de nicho nem de formato antes de uns 30 vídeos; quando um vídeo pega, os próximos 3 a 5 ficam no mesmo assunto. Em `canal-youtube.md` (rotina) e no Passo 0,5.

## 2026.12.14.8
- **Convite curto pra seguir/se inscrever perto do fim (todo vídeo):** o motor desenha sozinho uma pílula vermelha com sininho no alto da zona segura (`ui.inscreva`), com o texto pela língua do roteiro ("SIGA PRA MAIS", "FOLLOW FOR MORE"; no vídeo longo "INSCREVA-SE", "SUBSCRIBE"). No Short entra nos últimos ~3 s e some antes da emenda, então o loop continua fechando na capa; no longo entra uns 5 s antes da última fala acabar e fica ~6 s, antes da tela final. Texto comprido diminui pra caber na zona segura. `"inscricao"` no `falas.json` muda o texto, a hora e a altura, ou desliga. O `medir.py` ganhou a meta "convite pra seguir" (aparece, só perto do fim, nunca na emenda). Continua valendo: nada de pedir inscrição no meio.

## 2026.12.14.7
- **Fala rápida demais regravada sozinha:** no Kokoro, o `voice.py` mede as palavras por segundo de cada fala e, se passar do limite do `ritmo.palavras_por_s_max` (o mesmo que o `medir.py` confere), grava de novo mais devagar (até 3 tentativas, nunca abaixo de 0,6). Antes a fala passava e só o `medir.py` reprovava depois do render. Nos outros motores, ajuste `velocidade` ou o texto da fala.

## 2026.12.14.6
- **Modo vídeo longo deitado** (3 a 12 min, pra horas de exibição): `"formato": "longo"` no `falas.json`. Sem loop nem rebobinar no fim; capítulos com cartão na tela (`ui.capitulo`) e `render/capitulos.txt` pronto pra descrição; capa tirada do melhor instante (`THUMB_T`); filtro de flashback (`"lembranca"`). Regras novas em `referencias/video-longo.md` e no SKILL.md: abertura com um pedaço do fim, pergunta respondida no último terço, virada a cada 60-90 s, convite só no fim e tela final de 10-22 s. O `medir.py` confere tudo isso no longo.
- **Bichos desenhados:** `rig.bicho` desenha cachorro, filhote e gato (poses, olhos, rabo, tremer de frio, coisa na boca). O `elenco.md` já falava de bicho no elenco, mas não existia desenho pra ele (bug); agora `"tipo": "cachorro"` ou `"gato"` na aparência do elenco vira o visual do bicho.
- **Sons e trilhas novos:** efeitos `latido`, `ganido`, `vento`, `crash`, `chiado`; climas `"emocao"` e `"aventura"`.
- **Bug do convite de inscrição em outras línguas:** o `medir.py` só reconhecia palavras em português; agora reconhece inglês e espanhol também (subscribe, follow, suscríbete).

## 2026.12.14.5
- **Câmera sempre dentro do cenário:** nova meta "sem borda preta" no `medir.py`: reprova quando algum quadro mostra faixa preta lisa numa borda (a câmera passou do fim do set, ex. câmera baixa demais pra mostrar alguém caído no chão). Regra no SKILL.md.

## 2026.12.14.4
- **Palavra buscada em todo título:** todo título leva pelo menos uma palavra que as pessoas buscam no nicho (da pesquisa de antes de gravar) junto com o gancho de situação + reação. Nos Shorts o gancho continua mais importante; em vídeo longo a palavra buscada pesa mais. Entrou na nota de 0 a 10: título sem palavra buscada vale no máximo 6 e perde pra um que tenha.

## 2026.12.14.3
- **Tema pelo que está em alta, antes de gravar:** todo vídeo começa levantando as palavras e os Shorts em alta no nicho (com o vidIQ, se estiver conectado; sem ele, busca do YouTube, `seo.py` e web) e escolhe o tema por elas. Regra no Passo 1 e em `pesquisa-outliers.md`.
- **3 títulos com nota:** antes de escolher, a skill faz 3 títulos com ideia de capa e dá nota de 0 a 10 (busca, curiosidade, clareza, verdade e variação); entrega o vencedor com a nota e o motivo, e os outros dois pra teste. Regra no Passo 6 e em `postagem-seo.md`.

## 2026.12.14.2
- **Conflito no primeiro segundo:** o quadro 0 já mostra a confusão ou a ação acontecendo, sem apresentação, nome de personagem nem cartão de título. Nos dados de Shorts, quase metade das pessoas desliza antes de entender a situação quando a abertura é lenta. Regra no SKILL.md, no `formatos.md` e na leitura de métricas ("continuaram assistindo" abaixo de ~70% = trocar o primeiro segundo).
- **Duração padrão 20 a 40 s** (antes 1 minuto). O `medir.py` confere a faixa nova; um vídeo que precisa ser mais longo declara `"duracao": [min, max]` no `falas.json` (o exemplo de oração declara 57-63 s).
- **Título situação + reação:** a situação que todo mundo reconhece + o que aconteceu ("... be like", "... backfires"), em vez de só o nome do personagem ou do episódio.

## 2026.12.14.1
- **Zona segura única pro TikTok e o YouTube Shorts:** todo texto em pé fica entre x 120..900 e y 240..1420 (antes x 80..920, y 300..1500, que deixava texto na faixa do título do Shorts e na coluna dos botões). Medidas do modelo oficial do TikTok e da interface do Shorts; vale a mais apertada das duas. Capa, legenda, cartões e CTA foram reposicionados, e o `medir.py` confere a zona nova.
- **Legenda grande:** a legenda não diminui mais abaixo do mínimo (96 em pé, 110 deitado): se o pedaço não cabe numa linha, vai em 2 linhas. Nova meta "legenda grande" no `medir.py`.
- **Texto nunca em cima de rosto:** o `rig.desenha` registra a caixa do rosto de cada boneco e o `medir.py` reprova ("rosto livre") quando capa, cartão, balão ou legenda cobre um rosto. O cartão "DIA" e o balão do CTA subiram pra faixa de cima (o meio da tela é dos rostos). O exemplo foi ajustado e passa.
- **Medir 100% antes de entregar:** regra escrita no SKILL.md.

## 2026.12.13.11
- **Conferência do loop corrigida:** o `medir.py` comparava o último quadro com um "primeiro quadro" tirado do filtro de 10 quadros por segundo, que nem sempre é o primeiro do arquivo, e no vídeo deitado ainda espremia a imagem em pé. O loop dava diferença falsa (ex.: 14,8 num vídeo que emenda certinho, quando a diferença real era 0,5). Agora pega o primeiro e o último quadro reais, na proporção do vídeo.

## 2026.12.13.10
- **Sempre o master na postagem** (regra de monetização): suba o vídeo do `render/` como saiu, 1080x1920 ou 1920x1080 a 60 quadros por segundo; nunca versão comprimida ou reduzida pra caber em limite de envio. Novo `confere_envio.py` confere com ffprobe resolução, quadros e metadados antes de postar ("PODE POSTAR" ou "NÃO POSTE"), e o `medir.py` ganhou a meta "qualidade master". Se a ferramenta de envio não aceitar o master, quem escolhe o arquivo é a pessoa.
- **Elenco fixo do canal** (opcional): na primeira vez a skill pergunta se o canal tem personagens fixos. Se tiver, cria um arquivo de elenco na pasta da pessoa, fora da skill (nome, aparência e cores, voz por motor, jeito de falar), e todo vídeo com `"elenco"` no `falas.json` reusa: o boneco sai igual, com a mesma voz, cor e nome na legenda. A história, as falas e as cenas continuam mudando. Sem elenco, nada muda. Formato em `referencias/elenco.md`; `elenco/` e `elenco*.json` no `.gitignore`.

## 2026.12.13.9
- **Metadados limpos (passo fixo):** o `render.py` entrega todo vídeo e a capa/thumb sem nome de programa, data, codificador ou EXIF (`-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`, e o vídeo principal passa por uma limpeza no fim). Novo `limpa.py` pra limpar qualquer arquivo que saiu de outro jeito, e o `medir.py` ganhou a meta "metadados limpos" (confere com ffprobe).
- **Pergunta de conteúdo alterado/sintético ao postar:** fica em **Não** por padrão; **Sim** só quando o vídeo parece real (voz clonada de pessoa real, cena realista, pessoa real dizendo o que não disse), como diz o YouTube. Cartoon é Não.

## 2026.12.13.8

- **Modo diálogo** (novo, opcional): `"modo": "dialogo"` no falas.json faz os personagens conversarem, cada um com a sua voz. A boca de quem fala abre e fecha no volume da própria voz (fecha nas pausas), a legenda sai na cor de cada personagem e o nome dele aparece pequeno em cima. `"narrado"` continua sendo o padrão e não mudou nada. A skill pergunta qual dos dois no Passo 0.
- Voz em inglês: a Kokoro tinha o idioma fixo em português e lia inglês com sotaque. Agora segue a `"lingua"` do roteiro e avisa se a voz escolhida for de outro idioma.
- Busca de palavras-chave (`seo.py`): pesquisa no idioma e no país do roteiro (canal em inglês = inglês nos EUA), não mais sempre Brasil/português. Se a busca for bloqueada, avisa em vez de voltar vazia calada.
- Fim do vídeo: o balão do comentário some antes da emenda e não volta na rebobinada; o último quadro é igual à capa, e o texto da capa reaparece no fim.
- Capa: número fica com a palavra dele ("SALMO 23" / "DA SUA MANHÃ", nunca "SALMO" / "23 DA SUA").
- Personagens: olhos `pisca` (piscadela, um olho fechado) e a `caneca` (com vapor) como objeto na mão.
- Nada trava: sem acesso ao Studio e sem prints (ou num teste), a análise de 48 h é pulada com um aviso de uma linha, sem parar pra perguntar; se a atualização falhar ou não tiver internet, avisa e segue com a versão daqui.
- Legenda: as palavras não grudam mais ("Threeguys"). O contorno das letras comia o espaço entre elas; agora o espaço conta o contorno e o pulo da palavra.
- Capa (primeiro quadro): texto bem maior e quebrado por grupo de sentido ("3 GUYS" / "1 LOCKED DOOR"), nunca com número, artigo ou preposição sozinho no fim da linha; cada linha no maior tamanho que cabe.
- Loop: o vídeo vai sempre até o fim da volta pro começo. Antes, se o áudio fosse mais curto (mix.wav velho), o fim era cortado e o vídeo não emendava; agora completa com silêncio e avisa pra rodar o sound.py de novo.
- Depois de postar: pôr o vídeo na playlist do tema (no YouTube não é automático); a skill diz qual ou entrega nome e descrição de uma nova.
- Postagem: título = gancho + o termo que as pessoas buscam; hashtags específicas do formato (nada de #shorts, #funny, #viral); tags só do que está no vídeo, com o tema em palavras de busca; responder sempre a pergunta de conteúdo alterado/IA (cartoon = Não; voz clonada de pessoa real ou cena realista = Sim).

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
