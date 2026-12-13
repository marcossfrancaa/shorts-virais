"""fala: quem está falando agora e quanto a boca dele abre.

Dois modos, escolhidos em "modo" no falas.json:
  "narrado"  (padrão)  um narrador conta a história; a boca do personagem que tem fala
                       abre e fecha num ritmo fixo enquanto a fala dele toca.
  "dialogo"            os personagens conversam entre si, cada um com a sua voz
                       (vozes.<quem> no falas.json); a boca de quem fala segue o VOLUME
                       da voz dele, quadro a quadro (fecha nas pausas, abre mais nas
                       sílabas fortes), e a legenda sai na cor de cada personagem.
As falas não se sobrepõem no voice.wav, então o volume num instante é de quem tem a
fala ativa naquele instante.
"""
import os
import wave

import numpy as np

PASSO = 60          # pontos de volume por segundo
FAIXA_DB = 24       # do mais alto da voz até 24 dB abaixo = boca de bem aberta a fechada


class Voz:
    def __init__(self, tl_json, modo="narrado", wav=None):
        self.linhas = tl_json["lines"]
        self.modo = modo if modo in ("narrado", "dialogo") else "narrado"
        self.vol = None
        if self.modo == "dialogo" and wav and os.path.exists(wav):
            self.vol = volume(wav)

    def linha(self, quem, t):
        return next((l for l in self.linhas if l["quem"] == quem and l["start"] <= t <= l["end"]), None)

    def abre(self, quem, t):
        """0 = boca fechada, 1 = bem aberta."""
        if not self.linha(quem, t):
            return 0.0
        if self.vol is None:                                  # narrado (ou sem voice.wav)
            return 1.0 if int(t * 9) % 2 == 0 else 0.0
        i = max(0, min(len(self.vol) - 1, int(t * PASSO)))
        return float(self.vol[i])


def volume(wav):
    """Curva de 0 a 1 do volume da voz, PASSO pontos por segundo."""
    with wave.open(wav) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        dado = w.readframes(w.getnframes())
    tipo = {2: np.int16, 4: np.int32}[sw]
    a = np.frombuffer(dado, dtype=tipo).astype(np.float32) / np.iinfo(tipo).max
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    passo = max(1, sr // PASSO)
    n = len(a) // passo
    if n == 0:
        return np.zeros(1, np.float32)
    db = 20 * np.log10(np.sqrt((a[:n * passo].reshape(n, passo) ** 2).mean(1)) + 1e-9)
    voz = db[db > -60]
    alto = np.percentile(voz, 95) if len(voz) else -20.0
    nivel = np.clip((db - (alto - FAIXA_DB)) / FAIXA_DB, 0, 1)
    out = np.zeros_like(nivel)
    v = 0.0
    for i, x in enumerate(nivel):            # abre na hora, fecha um pouco mais devagar (não pisca)
        v = x if x > v else v * 0.55 + x * 0.45
        out[i] = v
    return out
