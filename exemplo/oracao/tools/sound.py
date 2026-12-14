#!/usr/bin/env python3
"""Efeitos e trilha feitos em código (sem direito autoral de ninguém) + mixagem final.

O que faz:
- cada evento das cenas (shots.SOM) vira um efeito sintetizado;
- a trilha troca de clima onde shots.MUSICA manda (calma, suspense, festa);
- a voz fica pelo menos 15 dB acima de tudo (a música abaixa sozinha quando alguém fala);
- deixa o volume no padrão de CADA plataforma (tools/plataformas.py), com limitador de pico,
  e confere medindo de novo. Nunca sai baixo.

Saída: audio/mix_<plataforma>.wav pra cada plataforma do falas.json ("plataformas")
       e audio/mix.wav (= a primeira da lista)  (lê voz/voice.wav e voz/timeline.json)
"""
import json
import os
import shutil
import subprocess
import sys
import wave
import zlib

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "film"))
from film import Filme  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plataformas  # noqa: E402

SR = 48000
rng = np.random.default_rng(20261213)   # sorteio fixo: mesmo vídeo, mesmos efeitos


def T(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.1):
    e = np.ones(n)
    a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def tom(f, d, forma="sin"):
    t = T(d)
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR if np.ndim(f) else 2 * np.pi * f * t
    if forma == "tri":
        return 2 / np.pi * np.arcsin(np.sin(ph))
    if forma == "quad":
        return np.sign(np.sin(ph)) * 0.5
    return np.sin(ph)


def ruido(d, corte=0.5):
    x = rng.standard_normal(int(d * SR))
    y = np.zeros_like(x)
    for i in range(1, len(x)):   # passa-baixa simples
        y[i] = y[i - 1] + corte * (x[i] - y[i - 1])
    return y / (np.abs(y).max() + 1e-9)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ efeitos
def pop(_=None):
    d = 0.12
    return tom(np.linspace(900, 300, int(d * SR)), d) * env(int(d * SR), 0.002, 0.08)


def vibra(_=None):
    d = 0.9
    x = tom(150, d, "quad") * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 6 * T(d))))
    return 0.5 * x * env(len(x), 0.01, 0.05)


def grito(_=None):
    d = 0.45
    return 0.8 * ruido(d, 0.25) * env(int(d * SR), 0.01, 0.3) * np.linspace(1, 0.3, int(d * SR))


def boing(_=None):
    d = 0.5
    f = 220 + 160 * np.sin(2 * np.pi * 9 * T(d)) * np.exp(-T(d) * 5)
    return tom(f, d, "tri") * env(int(d * SR), 0.003, 0.25)


def tchan(_=None):
    d = 1.3
    x = sum(tom(hz(m), d, "tri") for m in (72, 76, 79, 84)) / 4
    return x * env(int(d * SR), 0.004, 1.0)


def whoosh(_=None):
    d = 0.5
    n = int(d * SR)
    return 0.7 * ruido(d, 0.6) * np.sin(np.linspace(0, np.pi, n)) ** 2


def confete(_=None):
    d = 1.2
    x = np.zeros(int(d * SR))
    for i in range(16):
        s = int(rng.uniform(0, d - 0.1) * SR)
        b = tom(rng.uniform(1800, 3800), 0.06) * env(int(0.06 * SR), 0.001, 0.05)
        x[s:s + len(b)] += 0.35 * b
    return x


def sino(_=None):
    d = 1.8
    x = tom(hz(84), d) + 0.4 * tom(hz(91), d) + 0.2 * tom(hz(96), d)
    return 0.5 * x * np.exp(-T(d) * 3)


def brilho(_=None):
    d = 1.0
    x = sum(tom(hz(m), 0.18) * env(int(0.18 * SR), 0.002, 0.15) for m in (84,))
    out = np.zeros(int(d * SR))
    for i, m in enumerate((79, 83, 86, 91)):
        b = tom(hz(m), 0.3) * np.exp(-T(0.3) * 10)
        s = int(i * 0.08 * SR)
        out[s:s + len(b)] += 0.4 * b
    return out + 0 * x.sum()


def risada(_=None):
    d = 0.6
    f = np.linspace(300, 700, int(d * SR))
    return 0.6 * tom(f, d, "tri") * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * T(d)))) * env(int(d * SR), 0.01, 0.1)


def rebobina(_=None):
    d = 0.55
    f = np.linspace(1400, 200, int(d * SR))
    return 0.5 * tom(f, d, "quad") * env(int(d * SR), 0.01, 0.05)


def latido(_=None):
    """Latido de cachorro: duas batidas curtas de ruído com tom que cai."""
    out = np.zeros(int(0.5 * SR))
    for i, a in enumerate((0.0, 0.2)):
        d = 0.14
        f = np.linspace(620, 330, int(d * SR))
        b = (0.6 * tom(f, d, "quad") + 0.5 * ruido(d, 0.5)) * env(int(d * SR), 0.004, 0.09)
        s = int(a * SR)
        out[s:s + len(b)] += b * (1.0 if i == 0 else 0.8)
    return 0.7 * out


def ganido(_=None):
    """Chorinho fino de filhote (frio, medo)."""
    d = 0.7
    f = 900 + 260 * np.sin(np.linspace(0, np.pi, int(d * SR))) - np.linspace(0, 300, int(d * SR))
    return 0.35 * tom(f, d, "tri") * env(int(d * SR), 0.05, 0.3)


def vento(_=None):
    """Rajada de vento de nevasca (2,5 s)."""
    d = 2.5
    n = int(d * SR)
    return 0.55 * ruido(d, 0.08) * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * T(d)))


def crash(_=None):
    """Tombo grande (árvore caindo, prateleira): pancada grave e cacos."""
    d = 1.0
    x = 0.9 * tom(np.linspace(120, 50, int(d * SR)), d) * np.exp(-T(d) * 6) + 0.5 * ruido(d, 0.7) * np.exp(-T(d) * 8)
    for i in range(10):
        s = int(rng.uniform(0.05, 0.6) * SR)
        b = tom(rng.uniform(2500, 5000), 0.05) * env(int(0.05 * SR), 0.001, 0.04)
        x[s:s + len(b)] += 0.25 * b
    return x


def chiado(_=None):
    """Gato bravo: chiado de ar."""
    d = 0.6
    return 0.6 * ruido(d, 0.9) * env(int(d * SR), 0.02, 0.25)


EFEITOS = dict(pop=pop, vibra=vibra, grito=grito, boing=boing, tchan=tchan, whoosh=whoosh, confete=confete,
               sino=sino, brilho=brilho, risada=risada, rebobina=rebobina,
               latido=latido, ganido=ganido, vento=vento, crash=crash, chiado=chiado)


# ------------------------------------------------------------------ trilha
# progressões de 4 acordes (graus em semitons a partir da tônica): cada vídeo sorteia uma
PROGRESSOES = [
    [(0, 4, 7), (-5, -1, 2), (-3, 0, 4), (-7, -3, 0)],     # I V vi IV
    [(-3, 0, 4), (-7, -3, 0), (0, 4, 7), (-5, -1, 2)],     # vi IV I V
    [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)],     # I vi IV V
    [(-7, -3, 0), (0, 4, 7), (-5, -1, 2), (-3, 0, 4)],     # IV I V vi
    [(0, 4, 7), (-7, -3, 0), (-3, 0, 4), (-5, -1, 2)],     # I IV vi V
    [(-3, 0, 4), (-5, -1, 2), (-7, -3, 0), (-5, -1, 2)],   # vi V IV V
    [(0, 4, 7), (2, 5, 9), (-7, -3, 0), (-5, -1, 2)],      # I ii IV V
    [(0, 3, 7), (-4, 0, 3), (-9, -5, -2), (-2, 2, 5)],     # menor: i VI III VII
]


def variacao(semente):
    """Cada vídeo com uma trilha diferente: tom, progressão, andamento e desenho da melodia.
    A semente vem de "trilha": {"semente": N} no falas.json; sem isso, do título (muda sozinha)."""
    rng = np.random.default_rng(semente)
    tonica = 62 + int(rng.integers(-5, 6))
    prog = PROGRESSOES[int(rng.integers(len(PROGRESSOES)))]
    return {"acordes": [tuple(tonica + g for g in ac) for ac in prog],
            "bpm": float(rng.uniform(0.88, 1.12)),
            "melodia": [int(x) for x in rng.permutation(3)],
            "oitava": int(rng.choice([12, 12, 24])),
            "forma": str(rng.choice(["sin", "tri"])),
            "pulso": int(rng.choice([1, 1, 2]))}


def trilha(dur, cortes, var=None):
    out = np.zeros(int(dur * SR))
    var = var or variacao(0)
    acordes = var["acordes"]
    for i, (t0, clima) in enumerate(cortes):
        t1 = cortes[i + 1][0] if i + 1 < len(cortes) else dur
        if t1 <= t0:
            continue
        seg = np.zeros(int((t1 - t0) * SR))
        bpm = {"calma": 80, "suspense": 70, "festa": 128, "emocao": 62, "aventura": 104}[clima] * var["bpm"]
        bat = 60 / bpm
        n_bat = int((t1 - t0) / bat) + 1
        for b in range(n_bat):
            ac = acordes[(b // 4) % 4]
            s = int(b * bat * SR)
            if clima == "calma":
                if b % 4 == 0:
                    nota = sum(tom(hz(m), bat * 4) for m in ac) / 3 * env(int(bat * 4 * SR), 0.4, 1.0) * 0.5
                    seg[s:s + len(nota)] += nota[:len(seg) - s]
                if b % var["pulso"] == 0:
                    m = ac[var["melodia"][b % 3]] + var["oitava"]
                    pl = tom(hz(m), bat, var["forma"]) * np.exp(-T(bat) * 4) * 0.25
                    seg[s:s + len(pl)] += pl[:len(seg) - s]
            elif clima == "emocao":           # emoção: acordes longos e uma melodia lenta que fica no ar
                if b % 4 == 0:
                    nota = sum(tom(hz(m), bat * 4.5) for m in ac) / 3 * env(int(bat * 4.5 * SR), 0.6, 1.6) * 0.45
                    seg[s:s + len(nota)] += nota[:len(seg) - s]
                if b % 2 == 0:
                    m = ac[var["melodia"][(b // 2) % 3]] + 12
                    pl = tom(hz(m), bat * 2, "tri") * np.exp(-T(bat * 2) * 1.6) * 0.22
                    seg[s:s + len(pl)] += pl[:len(seg) - s]
            elif clima == "aventura":         # busca e aventura: baixo marcado e arpejo saltado
                bx = tom(hz(ac[0] - 24), bat * 0.8, "tri") * env(int(bat * 0.8 * SR), 0.005, 0.3) * 0.6
                seg[s:s + len(bx)] += bx[:len(seg) - s]
                for k in range(2):
                    ss = s + int(k * bat / 2 * SR)
                    ar = tom(hz(ac[(b + k) % 3] + 12), bat / 2, "tri") * np.exp(-T(bat / 2) * 9) * 0.3
                    seg[ss:ss + len(ar)] += ar[:max(0, len(seg) - ss)]
            elif clima == "suspense":
                pl = tom(hz(38), bat * 0.9) * env(int(bat * 0.9 * SR), 0.01, 0.4) * 0.8
                seg[s:s + len(pl)] += pl[:len(seg) - s]
                if b % 2:
                    tk = tom(hz(86), 0.05) * np.exp(-T(0.05) * 50) * 0.3
                    seg[s:s + len(tk)] += tk[:len(seg) - s]
            else:
                bx = tom(hz(ac[0] - 24), bat * 0.5, "tri") * env(int(bat * 0.5 * SR), 0.005, 0.1) * 0.7
                seg[s:s + len(bx)] += bx[:len(seg) - s]
                for k in range(2):
                    ss = s + int(k * bat / 2 * SR)
                    ar = tom(hz(ac[(b * 2 + k) % 3] + 12), bat / 2, "quad") * env(int(bat / 2 * SR), 0.002, 0.1) * 0.25
                    seg[ss:ss + len(ar)] += ar[:max(0, len(seg) - ss)]
        f = int(0.04 * SR)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        a = int(t0 * SR)
        out[a:a + len(seg)] += seg[:len(out) - a]
    return out


def musica_externa(cfg, dur):
    """Música pronta (ex.: gerada por IA no Suno, Udio, ElevenLabs Music): "trilha": {"arquivo": "audio/musica.mp3",
    "fonte": "de onde veio"} no falas.json, ou um arquivo audio/musica.* na pasta. Repete se for curta."""
    tr = cfg.get("trilha", {})
    arq = tr.get("arquivo")
    if not arq:
        for e in (".mp3", ".wav", ".m4a", ".ogg", ".flac"):
            if os.path.exists(os.path.join(RAIZ, "audio", "musica" + e)):
                arq = os.path.join("audio", "musica" + e)
                break
    if not arq:
        return None
    arq = arq if os.path.isabs(arq) else os.path.join(RAIZ, arq)
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-i", arq, "-t", f"{dur:.3f}",
                        "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    m = np.frombuffer(b, np.int16).astype(np.float64) / 32768
    out = np.zeros(int(dur * SR))
    out[:min(len(out), len(m))] = m[:len(out)]
    print(f"trilha: {os.path.relpath(arq, RAIZ)}" + (f" (fonte: {tr['fonte']})" if tr.get("fonte") else " (anote a fonte em \"trilha\": {\"fonte\": ...})"))
    return out


def ler_wav(p):
    """wav 16 bits mono -> float; se a taxa for outra, reamostra pra SR."""
    with wave.open(p) as w:
        taxa, bruto = w.getframerate(), w.readframes(w.getnframes())
    x = np.frombuffer(bruto, "<i2") / 32768.0
    if taxa != SR:
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / taxa)), np.arange(len(x)), x)
    return x.astype(np.float32)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def main():
    f = Filme()
    r = f.r
    dur = f.DUR
    voz = ler_wav(os.path.join(RAIZ, "voz", "voice.wav"))
    n = int(dur * SR)
    V = np.zeros(n)
    V[:min(n, len(voz))] = voz[:n]
    fx = np.zeros(n)
    for nome, t in r.SOM:
        s = EFEITOS[nome]()
        a = int(t * SR)
        if a < n:
            fx[a:a + len(s)] += s[:n - a]
    cfg = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))
    mus = musica_externa(cfg, dur)
    if mus is None:
        tr = cfg.get("trilha", {})
        semente = tr.get("semente", zlib.crc32(cfg.get("titulo", "").encode("utf-8")))
        mus = trilha(dur, r.MUSICA, variacao(semente))
        print(f"trilha feita em código, semente {semente} (troque em \"trilha\": {{\"semente\": N}} pra outra)")
    # "ducking": música e efeitos abaixam onde há voz
    fala = np.convolve((np.abs(V) > 0.02).astype(float), np.ones(int(0.25 * SR)) / (0.25 * SR), "same")
    fala = np.clip(fala * 4, 0, 1)
    voz_db = db(V[np.abs(V) > 0.02]) if np.any(np.abs(V) > 0.02) else -20
    mus *= 10 ** ((voz_db - 20 - db(mus + 1e-9)) / 20)            # base: 20 dB abaixo da voz
    mus *= 1 - 0.55 * fala                                       # mais 7 dB embaixo das falas
    fx *= 10 ** ((voz_db - 15 - db(fx[np.abs(fx) > 1e-3]) if np.any(np.abs(fx) > 1e-3) else 0) / 20)
    fx *= 1 - 0.5 * fala
    y = V + mus + fx
    # o fim volta pro começo: fade curtinho pra emendar
    k = int(0.03 * SR)
    y[-k:] *= np.linspace(1, 0, k)
    y /= max(1e-6, np.abs(y).max()) / 0.9
    os.makedirs(os.path.join(RAIZ, "audio"), exist_ok=True)
    bruto = os.path.join(RAIZ, "audio", "bruto.wav")
    pcm = np.round(np.clip(y, -1, 1) * 32767).astype("<i2")
    with wave.open(bruto, "wb") as w:
        w.setparams((1, 2, SR, len(pcm), "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())
    falas_cfg = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))
    volumes = []
    for i, pl in enumerate(plataformas.lista(falas_cfg)):
        cfg = plataformas.PLATAFORMAS[pl]
        arq = plataformas.arquivo_audio(RAIZ, pl)
        L = nivela(bruto, arq, cfg["lufs"], cfg["pico"])
        volumes.append(f"{pl} {L:.1f}")
        if i == 0:
            shutil.copyfile(arq, os.path.join(RAIZ, "audio", "mix.wav"))
    saida = os.path.join(RAIZ, "audio", "mix.wav")
    final = ", ".join(volumes) + " LUFS"
    # margem da voz sobre o resto (o medir.py também confere)
    resto = mus + fx
    margem = db(V[fala > 0.5]) - db(resto[fala > 0.5])
    print(f"{saida}  duração {dur:.2f}s  voz acima do resto: {margem:.1f} dB  volume: {final}")


def mede_lufs(arq):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", arq, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(json.loads(e[e.rindex("{"):e.rindex("}") + 1])["input_i"])


def nivela(bruto, saida, alvo, pico=-1.0):
    """Leva o volume ao alvo de verdade: ganho + limitador de pico, mede de novo e corrige.
    (O loudnorm sozinho às vezes para 1-2 dB abaixo e o vídeo sai baixo.)"""
    ganho = alvo - mede_lufs(bruto)
    L = None
    lim = 10 ** ((pico - 0.3) / 20)
    for _ in range(5):
        filtro = f"volume={ganho:.2f}dB,alimiter=limit={lim:.3f}:attack=3:release=60:level=false"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bruto, "-af", filtro, "-ar", str(SR), "-ac", "2",
                        saida], check=True)
        L = mede_lufs(saida)
        if abs(L - alvo) <= 0.3:
            break
        ganho += alvo - L
    return L


if __name__ == "__main__":
    main()
