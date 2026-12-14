#!/usr/bin/env python3
"""Renderiza o vídeo: pede cada quadro ao film, manda pro ffmpeg e junta com audio/mix.wav.

Tudo em Python, não precisa de navegador nenhum.

Uso: python tools/render.py              (60 fps, qualidade final; formato vem de "tela" no falas.json)
     TELA=horizontal python tools/render.py   (vídeo normal deitado 1920x1080, sem mexer no falas.json)
     python tools/render.py --rapido     (15 fps, pra conferir)
     python tools/render.py --fps 30     (mais leve, se o PC for fraco)
Saída: render/video.mp4 (deitado: video_horizontal.mp4), uma cópia por plataforma
       (render/video_tiktok.mp4, video_youtube.mp4...) com o volume de cada uma,
       render/capa.png (= o primeiro quadro) e, deitado, render/thumb.jpg 1280x720
"""
import argparse
import os
import subprocess
import sys
import time
import wave

from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plataformas  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "film"))

_filme = None


def _q(t):
    global _filme
    if _filme is None:
        from film import Filme
        _filme = Filme()
    return _filme.quadro(t).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--saida")
    a = ap.parse_args()
    from core import FORMATO as _F
    a.saida = a.saida or os.path.join(RAIZ, "render", "video" + ("_horizontal" if _F == "horizontal" else "") + ".mp4")
    fps = 15 if a.rapido else a.fps
    from film import Filme
    from core import W, H, FORMATO
    dur = Filme().DUR
    print(f"tela {FORMATO} {W}x{H}")
    n = int(round(dur * fps))
    os.makedirs(os.path.dirname(a.saida), exist_ok=True)
    mix = os.path.join(RAIZ, "audio", "mix.wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    if os.path.exists(mix):
        # o vídeo inteiro vai até o fim da volta pro começo (loop). Se o áudio for mais curto
        # (mix.wav velho, de antes de mudar as falas), completa com silêncio em vez de cortar o fim.
        with wave.open(mix) as w:
            dur_mix = w.getnframes() / w.getframerate()
        if dur_mix < dur - 0.1:
            print(f"AVISO: audio/mix.wav tem {dur_mix:.1f}s e o vídeo {dur:.1f}s. Rode tools/sound.py de novo.")
        cmd += ["-i", mix, "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{n / fps:.3f}"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast" if a.rapido else "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart"] + plataformas.LIMPA_FFMPEG + [a.saida]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
        for i, q in enumerate(ex.map(_q, [k / fps for k in range(n)], chunksize=8)):
            ff.stdin.write(q)
            if i % (fps * 5) == 0:
                print(f"  {i}/{n} quadros  ({time.time() - t0:.0f}s)", flush=True)
    ff.stdin.close()
    ff.wait()
    plataformas.limpa_video(a.saida)  # tira a marca do codificador que o libx264 deixa no vídeo
    print(f"{a.saida}  {n} quadros em {time.time() - t0:.0f}s")
    # uma cópia por plataforma: mesma imagem, áudio no volume de cada uma (sem renderizar de novo)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import json
    falas = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))
    for pl in plataformas.lista(falas):
        aud = plataformas.arquivo_audio(RAIZ, pl)
        if not os.path.exists(aud):
            continue
        out = plataformas.arquivo_video(RAIZ, pl)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.saida, "-i", aud, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{n / fps:.3f}", "-movflags", "+faststart"] + plataformas.LIMPA_FFMPEG + [out],
                       check=True)
        print(f"  {plataformas.PLATAFORMAS[pl]['nome']}: {out}")
    # capa = primeiro quadro (e thumbnail, se for deitado). Vídeo longo: thumbnail separada (Filme.thumb)
    fl = Filme()
    for arq in plataformas.salva_capa(fl.thumb() if fl.longo else fl.quadro(0.0), RAIZ, FORMATO):
        plataformas.limpa_imagem(arq)
        print(f"  capa: {arq}")
    # vídeo longo: capítulos prontos pra descrição do YouTube (1º em 0:00, cada um com 10 s ou mais)
    caps = getattr(fl.r, "CAPITULOS", None)
    if caps:
        txt = "\n".join(f"{int(t0 // 60)}:{int(t0 % 60):02d} {nome}" for t0, nome in caps)
        open(os.path.join(RAIZ, "render", "capitulos.txt"), "w", encoding="utf-8").write(txt + "\n")
        print("  capítulos: render/capitulos.txt")


if __name__ == "__main__":
    main()
