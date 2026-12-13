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
