# Elenco fixo do canal (opcional)

Canal com personagens que voltam em todo vídeo (a mesma família, a mesma dupla, o mesmo bicho) cria fã:
quem assiste reconhece o personagem e volta pra ver o próximo. A skill guarda o elenco num arquivo do canal
e reusa em todo vídeo. **O que fica igual:** quem aparece (nome, aparência, cores, voz, jeito de falar).
**O que muda a cada vídeo:** a história, as falas, os cenários e as cenas.

Sem elenco, nada muda: cada vídeo cria os personagens dele, como sempre.

## Onde fica
Na pasta da pessoa, **fora da skill e fora de qualquer repositório** (o elenco é do canal dela). Exemplo:
`~/canais/<canal>/elenco.json`. A skill ignora `elenco/` e `elenco*.json` no `.gitignore` pra ninguém subir
sem querer. Cada vídeo aponta pra ele no `falas.json`:

```json
"elenco": "~/canais/meu-canal/elenco.json"
```

(ou `ELENCO=~/canais/meu-canal/elenco.json` no `.env`, pra valer em todos os vídeos). Caminho relativo conta a
partir da pasta do vídeo.

## Primeira vez no canal
Pergunte uma vez: "o canal tem personagens fixos?". Se sim, monte o elenco com a pessoa (ou a partir de um
vídeo que já deu certo: cores lidas dos quadros, vozes do projeto) e mostre antes de salvar. Nos próximos
vídeos, só leia o arquivo. Personagem novo que entrar pra ficar, acrescente no elenco.

## Formato
```json
{
  "canal": "Nome do canal",
  "lingua": "en",
  "motor": "kokoro",
  "personagens": {
    "narr": {
      "papel": "narrador",
      "vozes": {"kokoro": {"voz": "am_michael", "velocidade": 0.96}},
      "jeito_de_falar": "Contação animada, pausa curta antes da virada."
    },
    "heroi": {
      "nome": "Sam",
      "papel": "protagonista",
      "cor": "#8CFF7A",
      "aparencia": {
        "pele": [253, 212, 167], "cabelo": [238, 148, 58], "estilo": "curto",
        "camisa": [117, 204, 147], "calca": [47, 59, 102], "sapato": [255, 255, 255]
      },
      "descricao": "Cabelo ruivo curto, camisa verde. Exagerado e otimista.",
      "vozes": {
        "kokoro": {"voz": "am_puck", "velocidade": 1.0},
        "eleven": {"voice_id_env": "ELEVENLABS_VOICE_ID_SAM", "modelo": "eleven_v3"},
        "chatterbox": {"amostra": "amostras/sam.wav", "emocao": 0.6}
      },
      "jeito_de_falar": "Frases curtas e confiantes que dão errado logo depois."
    }
  }
}
```

- A chave de cada personagem (`"heroi"`) é o mesmo nome usado em `"quem"` nas falas e nas cenas.
- `aparencia`: cores em `[R, G, B]` ou `"#RRGGBB"`; `estilo` do cabelo `curto`, `longo` ou `careca`; opcionais
  `gravata` (cor) e `bigode` (true). As sombras (`peleS`, `camisaS`, `calcaS`) saem sozinhas, ou ponha as suas.
  O que faltar vem do visual padrão.
- `vozes`: uma por motor, no mesmo formato de `"vozes"` do `falas.json`. Usa o motor de `"motor_elenco"` no
  `falas.json`, senão o `"motor"` do elenco, senão o primeiro que o personagem tiver; o Kokoro guardado vira a
  voz reserva. **Nada de chave de API, voice ID ou amostra de voz dentro do arquivo**: o ElevenLabs usa o nome
  da variável do `.env` (`voice_id_env`), e amostra só da voz da própria pessoa ou autorizada.
- `cor` e `nome`: legenda e nome em cima no modo diálogo. O narrador fica sem nome.
- `jeito_de_falar` e `descricao`: a IA lê antes de escrever o roteiro, pra cada um falar do seu jeito.
- O `falas.json` manda: se ele já tiver a voz de um personagem em `"vozes"`, ela vale no lugar da do elenco.

## Bicho no elenco (cachorro, filhote, gato)
Bicho não usa o boneco de gente: é desenhado por `rig.bicho(tl, pose)`. No elenco, marque com `"tipo"` na
`aparencia`, e as cores dele viram o visual do bicho:

```json
"rex": {
  "nome": "Rex", "papel": "cachorro da família",
  "aparencia": {"tipo": "cachorro", "pelo": [232, 170, 92], "orelha": [140, 86, 48],
                "focinho": [255, 236, 206], "coleira": [229, 57, 70]},
  "descricao": "Desenho: rig.bicho. Late, não fala."
}
```

- `tipo`: `cachorro` ou `gato` (o filhote é um cachorro com `s` menor). Cores opcionais: `pelo`, `orelha`,
  `focinho`, `mancha`, `coleira` (`null` = sem coleira), `listras` (gato).
- Na cena: `rig.bicho(tl, {"quem": "rex", "x": ..., "y": ..., "s": 0.9, "pose": "sentado"})`. Poses `pe`,
  `anda`, `corre`, `sentado`, `deitado`; `olhos` `normal`/`fechado`/`feliz`/`enorme`/`triste`; `boca`
  `sorriso`/`aberta`/`reta`; `rabo` de 0 a 1 (abana mais); `treme` (frio, medo); `lagrima`; `prop` na boca
  (`meia`, `luva`, `cachecol`, `estrela`). Sem `quem`, usa os visuais prontos `cachorro`, `filhote` e `gato`.
- Bicho sem fala não precisa de voz: o som dele é efeito (`latido`, `ganido`, `chiado` no `sound.py`).
