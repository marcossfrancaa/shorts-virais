"""Volume de cada plataforma: o vídeo sai com o áudio no padrão de onde vai ser postado.

lufs = volume médio do áudio inteiro. pico = o máximo que um som pode chegar (dBTP).
Abaixo do alvo a plataforma NÃO aumenta: o vídeo soa baixo perto dos outros.
Acima do alvo a plataforma abaixa sozinha (YouTube) ou o som distorce.

Referências usadas pela skill (o YouTube publica o seu; TikTok, Instagram e Kwai não
publicam um número oficial, então usamos o que os vídeos mais fortes de lá medem).
Pra outra plataforma, acrescente uma linha aqui.
"""
PLATAFORMAS = {
    "youtube":   {"lufs": -14.0, "pico": -1.0, "nome": "YouTube (Shorts e vídeo normal)"},
    "tiktok":    {"lufs": -11.0, "pico": -1.0, "nome": "TikTok"},
    "instagram": {"lufs": -13.0, "pico": -1.0, "nome": "Instagram Reels"},
    "facebook":  {"lufs": -13.0, "pico": -1.0, "nome": "Facebook Reels / vídeo"},
    "kwai":      {"lufs": -11.0, "pico": -1.0, "nome": "Kwai"},
}
PADRAO = ["tiktok", "youtube", "instagram"]


def lista(falas):
    """Plataformas do vídeo: "plataformas" no falas.json (ex.: ["tiktok", "youtube"]); sem isso, as 3 principais."""
    ps = [p.lower() for p in (falas.get("plataformas") or PADRAO)]
    desconhecidas = [p for p in ps if p not in PLATAFORMAS]
    if desconhecidas:
        raise SystemExit(f"plataforma sem volume definido: {desconhecidas}. Acrescente em tools/plataformas.py")
    return ps


def arquivo_audio(raiz, p):
    import os
    return os.path.join(raiz, "audio", f"mix_{p}.wav")


def arquivo_video(raiz, p):
    """render/video_tiktok.mp4 (em pé) ou render/video_youtube_horizontal.mp4 (deitado)."""
    import os
    try:
        from core import FORMATO
    except ImportError:
        from film import FORMATO
    return os.path.join(raiz, "render", f"video_{p}" + ("_horizontal" if FORMATO == "horizontal" else "") + ".mp4")


def salva_capa(img, raiz, formato):
    """A capa é o PRIMEIRO QUADRO do vídeo (é o que aparece no feed e no perfil).
    Salva render/capa.png (em pé) ou render/capa_horizontal.png (deitado).
    Deitado também sai a thumbnail do YouTube: render/thumb.jpg, 1280x720, menos de 2 MB."""
    import os
    from PIL import Image
    suf = "_horizontal" if formato == "horizontal" else ""
    os.makedirs(os.path.join(raiz, "render"), exist_ok=True)
    capa = os.path.join(raiz, "render", f"capa{suf}.png")
    img.convert("RGB").save(capa)
    saidas = [capa]
    if formato == "horizontal":
        thumb = os.path.join(raiz, "render", "thumb.jpg")
        t = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
        for q in (92, 85, 75, 65):
            t.save(thumb, quality=q, optimize=True)
            if os.path.getsize(thumb) < 2 * 1024 * 1024:
                break
        saidas.append(thumb)
    return saidas


# ------------------------------------------------------------------ metadados limpos
# Todo arquivo entregue (vídeo de cada plataforma, capa, thumb) sai SEM metadados: sem nome de
# programa (encoder do FFmpeg, x264), sem data, sem título, sem EXIF. Vídeo só leva o que o
# formato exige. O medir.py confere.
LIMPA_FFMPEG = ["-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact",
                "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-bsf:v", "filter_units=remove_types=6"]
_TAGS_OK = {"major_brand", "minor_version", "compatible_brands", "language", "handler_name", "vendor_id"}


def limpa_video(arq):
    """Regrava o vídeo sem metadados (cópia direta, sem perder qualidade)."""
    import os
    import subprocess
    tmp = arq + ".limpo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-map", "0", "-c", "copy"] + LIMPA_FFMPEG +
                   ["-movflags", "+faststart", tmp], check=True)
    if confere_limpo(tmp):                 # o áudio AAC do FFmpeg leva o nome dele dentro: refaz só o áudio
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-map", "0", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k"] + LIMPA_FFMPEG + ["-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, arq)
    return arq


def limpa_imagem(arq):
    """Regrava a imagem só com os pixels (sem texto do PNG, sem EXIF)."""
    from PIL import Image
    im = Image.open(arq)
    limpa = Image.new(im.mode, im.size)
    limpa.putdata(list(im.getdata()))
    if arq.lower().endswith((".jpg", ".jpeg")):
        limpa.convert("RGB").save(arq, quality=90, optimize=True)
    else:
        limpa.save(arq)
    return arq


def confere_limpo(arq):
    """Lista o que sobrou de metadado no arquivo ([] = limpo)."""
    import json
    import subprocess
    sobra = []
    if arq.lower().endswith((".png", ".jpg", ".jpeg")):
        from PIL import Image
        im = Image.open(arq)
        sobra += [k for k in im.info if k not in ("dpi", "jfif", "jfif_version", "jfif_unit", "jfif_density",
                                                    "progressive", "progression", "gamma", "aspect")]
        if hasattr(im, "getexif") and len(im.getexif()):
            sobra.append("exif")
        return sobra
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", arq],
                       capture_output=True, text=True)
    d = json.loads(p.stdout or "{}")
    for bloco in [d.get("format", {})] + d.get("streams", []):
        sobra += [f"{k}={v}" for k, v in (bloco.get("tags") or {}).items() if k not in _TAGS_OK]
    with open(arq, "rb") as f:
        dado = f.read()
    sobra += [m.decode() for m in (b"x264 - core", b"Lavf", b"Lavc") if m in dado]
    return sobra
