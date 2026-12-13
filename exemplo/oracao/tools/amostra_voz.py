#!/usr/bin/env python3
"""Tira a amostra da voz pro Chatterbox de um link de vídeo ou de um arquivo.

Só use com a voz de quem está usando a skill, ou de alguém que autorizou por escrito.
A skill pergunta isso antes; sem --autorizado o script não roda.

Faz:
  1. baixa o áudio do link (YouTube, TikTok, Instagram, Kwai... via yt-dlp) ou lê o arquivo;
  2. separa a voz da música (demucs, se instalado; sem ele, só um filtro leve);
  3. procura no vídeo inteiro os trechos em que a pessoa fala sozinha e limpa (sem música alta
     nem barulho por baixo) e escolhe o melhor, de 10 a 20 s; avisa se não achar trecho bom;
  4. salva em amostras/minha_voz.wav (mono, 24 kHz). A pasta amostras/ não sobe pro GitHub.

Uso (na pasta da skill ou de um vídeo):
  python <caminho>/amostra_voz.py "https://youtube.com/shorts/..." --autorizado
  python <caminho>/amostra_voz.py meu_video.mp4 --autorizado --segundos 15
  Opções: --inicio 30 (procura a partir do segundo 30), --fim 90, --nome outra_voz.wav, --sem-separar

Instalar: pip install yt-dlp   (opcional, melhor: pip install demucs, ~1 GB de modelo na primeira vez)
"""
import argparse, os, shutil, subprocess, sys, tempfile, wave

import numpy as np

SR = 24000


def raiz_da_skill():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, "VERSAO")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def baixar(link, pasta):
    try:
        import yt_dlp
    except ImportError:
        sys.exit("Instale o baixador: pip install yt-dlp")
    opcoes = {"format": "bestaudio/best", "outtmpl": os.path.join(pasta, "orig.%(ext)s"),
              "noplaylist": True, "quiet": True, "no_warnings": True}
    try:
        with yt_dlp.YoutubeDL(opcoes) as y:
            info = y.extract_info(link, download=True)
    except Exception as erro:
        sys.exit(f"Não consegui baixar esse link ({str(erro)[:160]}). "
                 "Baixe o vídeo pelo app e passe o arquivo no lugar do link.")
    arq = next((os.path.join(pasta, f) for f in os.listdir(pasta) if f.startswith("orig.")), None)
    if not arq:
        sys.exit("Não consegui baixar o áudio desse link. Baixe o vídeo no celular e passe o arquivo.")
    print(f"Baixado: {info.get('title', '')} ({info.get('uploader', '')})")
    return arq


def para_wav(origem, destino, sr=44100, canais=2):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", origem, "-vn", "-ac", str(canais), "-ar", str(sr),
                    destino], check=True)


def separar(wav, pasta):
    """Voz e música em faixas separadas, com o demucs (MIT). Sem demucs, devolve (None, None)."""
    try:
        import demucs  # noqa: F401
    except ImportError:
        return None, None
    print("Separando a voz da música (demucs)...")
    r = subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", pasta, wav],
                       capture_output=True, text=True)
    d = os.path.join(pasta, "htdemucs", os.path.splitext(os.path.basename(wav))[0])
    voz, mus = os.path.join(d, "vocals.wav"), os.path.join(d, "no_vocals.wav")
    if r.returncode or not os.path.exists(voz):
        print("O demucs falhou; sigo só com o filtro.", r.stderr[-300:])
        return None, None
    return voz, (mus if os.path.exists(mus) else None)


def ler(arq):
    bruto = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", arq, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32).copy()


Q = 0.03                                                   # quadros de 30 ms


def energia(x):
    q = int(Q * SR)
    n = len(x) // q
    b = x[:n * q].reshape(n, q)
    return 20 * np.log10(np.sqrt((b ** 2).mean(1)) + 1e-9), np.abs(b).max(1)


def procurar(x, seg, ini=0.0, fim=None, musica=None):
    """Procura no vídeo inteiro os trechos de `seg` s em que a pessoa fala sozinha e limpa.

    Fala limpa = muita fala, com silêncio de verdade entre as palavras (música ou barulho
    por baixo enchem esse silêncio), sem estouro e, com o demucs, com a música bem abaixo da voz.
    Devolve os trechos do melhor pro pior: (início, fim, % fala, vale entre palavras dB, voz acima da música dB, nota).
    """
    e, pico = energia(x)
    n = len(e)
    if n == 0:
        sys.exit("Áudio vazio.")
    em = energia(musica)[0][:n] if musica is not None else None
    fala = e > max(np.percentile(e, 95) - 25, -50)
    w = int(seg / Q)
    a0, a1 = int(ini / Q), min(n, int(fim / Q) if fim else n)
    if a1 - a0 < w:
        w = a1 - a0
        if w * Q < 8:
            sys.exit(f"O áudio só tem {(a1 - a0) * Q:.0f} s úteis; precisa de pelo menos 8 s (ideal 10 a 20 s).")
    # a cada 1 s: diferença entre a voz e o fundo nas pausas. Música ou barulho por baixo
    # enchem as pausas e o vale fica raso; só música (sem fala) também dá vale raso.
    B = int(1 / Q)
    vales = np.array([np.percentile(e[k:k + B], 90) - np.percentile(e[k:k + B], 10) for k in range(0, n - B + 1, B)]
                     or [0.0])
    limpo = np.zeros(n, bool)                              # fala num segundo com fundo limpo
    for k, v in enumerate(vales):
        limpo[k * B:(k + 1) * B] = v >= 20
    fala = fala & limpo
    cands = []
    for i in range(a0 - a0 % B, a1 - w + 1, B // 2):
        j = i + w
        pct = fala[i:j].mean()
        vale = float(np.percentile(vales[i // B:j // B], 20))               # pior parte do trecho conta
        estouro = (pico[i:j] > 0.99).mean()
        acima = None
        if em is not None and fala[i:j].any():
            acima = float(np.median(e[i:j][fala[i:j]] - em[i:j][fala[i:j]]))
        nota = pct * 100 + min(vale, 35) * 2 - estouro * 300 + (min(acima, 25) if acima is not None else 0)
        cands.append((i, j, pct, vale, acima, nota))
    cands.sort(key=lambda c: c[5], reverse=True)
    escolhidos = []
    for c in cands:                                        # até 3 trechos que não se sobrepõem
        if all(c[1] <= o[0] or c[0] >= o[1] for o in escolhidos):
            escolhidos.append(c)
        if len(escolhidos) == 3:
            break
    out = []
    for i, j, pct, vale, acima, nota in escolhidos:
        s, t = i, j                                        # começa e termina numa pausa
        while s > a0 and fala[s] and i - s < 20:
            s -= 1
        while t < a1 - 1 and fala[t] and t - j < 20:
            t += 1
        out.append((s * Q, t * Q, float(pct), float(vale), acima, nota))
    return out


def bom(c):
    _, _, pct, vale, acima, _ = c
    return pct >= 0.4 and vale >= 20 and (acima is None or acima >= 12)


def main():
    ap = argparse.ArgumentParser(description="Amostra da voz pro Chatterbox, a partir de link ou arquivo.")
    ap.add_argument("origem", help="link do vídeo ou caminho do arquivo")
    ap.add_argument("--autorizado", action="store_true",
                    help="confirma que a voz é de quem usa a skill ou de alguém que autorizou")
    ap.add_argument("--segundos", type=float, default=15)
    ap.add_argument("--inicio", type=float, default=0)
    ap.add_argument("--fim", type=float)
    ap.add_argument("--nome", default="minha_voz.wav")
    ap.add_argument("--sem-separar", action="store_true", help="não tenta tirar a música")
    a = ap.parse_args()
    if not a.autorizado:
        sys.exit("Só clono a voz de quem está usando a skill ou de alguém que autorizou. "
                 "Se for o seu caso, rode de novo com --autorizado.")
    if not shutil.which("ffmpeg"):
        sys.exit("Precisa do ffmpeg instalado.")
    seg = min(20.0, max(10.0, a.segundos))
    skill = raiz_da_skill()
    saida_pasta = os.path.join(skill, "amostras")
    os.makedirs(saida_pasta, exist_ok=True)
    saida = os.path.join(saida_pasta, os.path.basename(a.nome))
    with tempfile.TemporaryDirectory() as tmp:
        eh_link = a.origem.startswith(("http://", "https://"))
        origem = baixar(a.origem, tmp) if eh_link else a.origem
        if not os.path.exists(origem):
            sys.exit(f"Não achei o arquivo {origem}")
        base = os.path.join(tmp, "audio.wav")
        para_wav(origem, base)
        voz, mus = (None, None) if a.sem_separar else separar(base, tmp)
        if voz is None and not a.sem_separar:
            print("Sem o demucs: uso só um filtro. Se tiver música por baixo, instale: pip install demucs")
        x = ler(voz or base)
        trechos = procurar(x, seg, a.inicio, a.fim, ler(mus) if mus else None)
        print(f"Procurei no vídeo inteiro ({len(x) / SR:.0f} s). Melhores trechos:")
        for k, (s0, t0, pct, vale, acima, _) in enumerate(trechos, 1):
            extra = f", voz {acima:.0f} dB acima da música" if acima is not None else ""
            print(f"  {k}) {s0:.1f}s a {t0:.1f}s: {pct * 100:.0f}% fala, fundo {vale:.0f} dB abaixo{extra}"
                  f"{'  OK' if bom(trechos[k - 1]) else '  fraco'}")
        s, t, pct, vale, acima, _ = trechos[0]
        filtro = "highpass=f=70,lowpass=f=11000,afftdn=nf=-30,loudnorm=I=-20:TP=-2,afade=t=in:d=0.05,afade=t=out:st={:.2f}:d=0.1"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.2f}", "-t", f"{t - s:.2f}", "-i", voz or base,
                        "-ac", "1", "-ar", str(SR), "-af", filtro.format(max(0.0, t - s - 0.1)), saida], check=True)
    with wave.open(saida) as w:
        dur = w.getnframes() / w.getframerate()
    print(f"Amostra salva: {saida}")
    print(f"Trecho {s:.1f}s a {t:.1f}s do original ({dur:.1f} s, {pct * 100:.0f}% com fala).")
    print("Ouça antes de usar: precisa ser só a pessoa falando, sem música e sem outra voz.")
    print(f"No .env: CHATTERBOX_AMOSTRA=amostras/{os.path.basename(saida)}")
    if not bom(trechos[0]):
        print("AVISO: não achei trecho bom nesse vídeo (pouca fala, música ou barulho por baixo). "
              "A voz clonada pode sair ruim. Mande outro vídeo em que a pessoa fala sozinha, "
              "ou grave 15 s no celular num lugar quieto.")
        sys.exit(2)


if __name__ == "__main__":
    main()
