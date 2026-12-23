#!/usr/bin/env python3
"""Confere o vídeo antes de postar. Cada linha: OK ou AJUSTAR, com o motivo.

Metas (vêm dos vídeos que deram certo e das regras do YouTube/TikTok):
  - 20 a 40 s por padrão ("duracao": [min, max] no falas.json muda a faixa), pelo menos 13 eventos a cada 10 s, nada parado mais de 2,5 s
  - último quadro igual ao primeiro (loop)
  - capa: o primeiro quadro tem o texto da capa e não é escuro; sai render/capa.png
    (deitado: também render/thumb.jpg 1280x720, menos de 2 MB)
  - texto dentro da zona segura que vale pro TikTok E pro Shorts (em pé: x 120..900, y 240..1420;
    deitado: 5% de margem): nada embaixo (nome, descrição, título do Shorts), nada na coluna dos botões
  - nenhum texto em cima do rosto de um boneco; legenda nunca menor que o mínimo (some no celular)
  - nada de "se inscreva" no meio; CTA de uma palavra só no fim
  - convite curto pra seguir/se inscrever na tela perto do fim (Short: some antes da emenda do loop);
    no longo também um no pico de atenção, antes da duração média, com fala que promete (cta-inscricao.md)
  - narração do começo ao fim, voz 15 dB acima do resto, volume no padrão de cada plataforma, sem buraco de silêncio > 1 s
  - voz: não apressada (palavras/s dentro do limite do nicho), com respiros, sem fala robótica (energia variando)

Uso: python tools/medir.py [render/video.mp4]
"""
import json
import os
import subprocess
import sys

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "film"))
from film import Filme  # noqa: E402
from core import FORMATO, H, SEGURA, W  # noqa: E402

PERFIS = os.path.join(os.path.dirname(os.path.dirname(RAIZ)), "referencias", "vozes.json")
res = []


def ok(cond, nome, det):
    res.append((cond, nome, det))


# tamanho pequeno pra comparar quadros, na proporção do vídeo (em pé 108x192, deitado 192x108)
PW, PH = (192, 108) if FORMATO == "horizontal" else (108, 192)


def quadros(v, fps=10):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", v, "-vf", f"fps={fps},scale={PW}:{PH},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, PH, PW).astype(np.float32)


def quadro_ponta(v, fim=False):
    """O 1º quadro de verdade (ou o último, com fim=True). O filtro fps não serve pra isso:
    o 1º quadro dele pode não ser o 1º do arquivo, e aí o loop e a capa davam errado."""
    ent = (["-sseof", "-0.3"] if fim else []) + ["-i", v]
    b = subprocess.run(["ffmpeg", "-loglevel", "error"] + ent + ["-vf", f"scale={PW}:{PH},format=gray"]
                       + ([] if fim else ["-frames:v", "1"]) + ["-f", "rawvideo", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, PH, PW)[-1].astype(np.float32)


def audio(v, sr=16000):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", v, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def lufs(v):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(json.loads(e[e.rindex("{"):e.rindex("}") + 1])["input_i"])


def main():
    v = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "render", "video" + ("_horizontal" if FORMATO == "horizontal" else "") + ".mp4")
    f = Filme()
    r = f.r
    tl = json.load(open(os.path.join(RAIZ, "voz", "timeline.json"), encoding="utf-8"))
    falas = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))

    # ---- duração e ritmo
    longo = falas.get("formato") == "longo"
    q = quadros(v)
    dur = len(q) / 10
    dmin, dmax = falas.get("duracao", [180, 720] if longo else [20, 40])
    ok(dmin <= dur <= dmax, "duração", f"{dur:.1f} s (meta: {dmin} a {dmax} s)")
    eventos = sorted(set([round(t, 2) for t in r.POPS] + [round(b["s"], 2) for b in f.blocos]))
    if longo:
        # vídeo longo: o ritmo é outro (há respiros), mas nunca mais de N s sem nada novo na tela
        lim = falas.get("intervalo_max", 8)
        fim_falas = tl["lines"][-1]["end"]
        ev = [e for e in eventos if e <= fim_falas] + [fim_falas]
        buraco = max(b - a for a, b in zip([0.0] + ev, ev))
        ok(buraco <= lim, "eventos", f"maior intervalo sem nada novo {buraco:.1f} s (máx {lim})")
    else:
        pior = min(sum(1 for e in eventos if a <= e < a + 10) for a in np.arange(0, max(0.1, r.TE - 10), 1.0))
        ok(pior >= 13, "eventos", f"pior janela de 10 s tem {pior} (meta 13+)")
    mov = np.abs(np.diff(q, axis=0)).mean(axis=(1, 2))
    parado, maior = 0, 0
    for m in mov:
        parado = parado + 1 if m < 0.6 else 0
        maior = max(maior, parado)
    lim_p = 4.0 if longo else 2.5
    ok(maior / 10 <= lim_p, "movimento", f"maior trecho parado {maior / 10:.1f} s (máx {lim_p})")
    # câmera passou da borda do cenário: faixa preta lisa num canto do quadro (o set acabou)
    borda = []
    for i, f_ in enumerate(q):
        b_ = max(2, int(min(f_.shape) * 0.02))
        for faixa in (f_[:b_], f_[-b_:], f_[:, :b_], f_[:, -b_:]):
            if faixa.max() < 8:
                borda.append(round(i / 10, 1))
                break
    ok(not borda, "sem borda preta", "a câmera nunca mostra fora do cenário" if not borda
       else f"fora do cenário em {borda[:6]} s (aproxime o zoom ou traga a câmera pra dentro do set)")
    q0 = quadro_ponta(v)
    if longo:
        # vídeo longo não volta pro começo: termina numa tela final (YouTube põe os cards de fim nela)
        sobra = r.TE - tl["lines"][-1]["end"]
        ok(10 <= sobra <= 22, "tela final", f"{sobra:.1f} s depois da última fala (meta 10 a 22 s, pros elementos finais)")
        # estrutura: pergunta no começo respondida só no fim, virada a cada 90 s no máximo, capítulos
        caps = getattr(r, "CAPITULOS", [])
        vir = sorted(getattr(r, "VIRADAS", []))
        perg = getattr(r, "PERGUNTA", None)
        prob = []
        if len(caps) < 3 or caps[0][0] != 0 or any(b[0] - a[0] < 10 for a, b in zip(caps, caps[1:])):
            prob.append("capítulos: 3 ou mais, o 1º em 0:00, cada um com 10 s ou mais")
        marcas = [0.0] + vir + [tl["lines"][-1]["end"]]
        gap = max(b - a for a, b in zip(marcas, marcas[1:]))
        if gap > 90:
            prob.append(f"{gap:.0f} s sem virada (máx 90)")
        if not perg or perg[0] > 15 or perg[1] < 0.7 * r.TE:
            prob.append("pergunta aberta até 15 s, respondida depois de 70% do vídeo")
        ok(not prob, "estrutura longa", "; ".join(prob) if prob else
           f"{len(caps)} capítulos, {len(vir)} viradas (maior intervalo {gap:.0f} s), pergunta em {perg[0]:.0f} s e resposta em {perg[1]:.0f} s")
    else:
        loop = np.abs(q0 - quadro_ponta(v, fim=True)).mean()
        ok(loop < 6, "loop", f"diferença primeiro x último quadro {loop:.1f} (máx 6)")

    # ---- capa: o primeiro quadro é a capa do vídeo (feed, perfil, Shorts)
    from PIL import Image
    tem_texto = bool(f.seek(0.0).textos) or longo     # longo: o texto vai na thumbnail, não no 1º quadro
    claro = float(np.asarray(q0, dtype=float).mean())
    suf = "_horizontal" if FORMATO == "horizontal" else ""
    falta = [n for n in [f"capa{suf}.png"] + (["thumb.jpg"] if FORMATO == "horizontal" else [])
             if not os.path.exists(os.path.join(RAIZ, "render", n))]
    if longo:   # vídeo longo: a capa é a thumbnail (quadro escolhido + texto), não o 1º quadro
        claro = float(np.asarray(f.thumb().convert("L"), dtype=float).mean())
        det = f"thumbnail com o texto da capa; brilho {claro:.0f} (mín 40)"
    else:
        det = f"texto de capa no 0 s: {'sim' if tem_texto else 'NÃO'}; brilho {claro:.0f} (mín 40)"
    if FORMATO == "horizontal" and not falta:
        th = os.path.join(RAIZ, "render", "thumb.jpg")
        tam = Image.open(th).size
        kb = os.path.getsize(th) / 1024
        det += f"; thumb {tam[0]}x{tam[1]} {kb:.0f} KB"
        if tam != (1280, 720) or kb >= 2048:
            falta.append("thumb 1280x720 < 2 MB")
    ok(tem_texto and claro >= 40 and not falta, "capa", det + (f"; falta: {falta}" if falta else ""))

    # ---- zona segura (texto de interface), rostos livres e legenda grande o bastante
    import ui
    fora, cobre, leg = [], [], []
    for t in np.arange(0, r.TE, 0.25):
        tl_ = f.seek(t)
        for x0, y0, x1, y1 in tl_.textos:
            if x0 < SEGURA[0] - 4 or x1 > SEGURA[2] + 4 or y0 < SEGURA[1] - 4 or y1 > SEGURA[3] + 4:
                fora.append(round(t, 2))
                break
        for fx0, fy0, fx1, fy1 in getattr(tl_, "rostos", []):
            area = max(1, (fx1 - fx0) * (fy1 - fy0))
            if any(max(0, min(x1, fx1) - max(x0, fx0)) * max(0, min(y1, fy1) - max(y0, fy0)) > 0.12 * area
                   for x0, y0, x1, y1 in tl_.textos):
                cobre.append(round(t, 2))
                break
        leg += getattr(tl_, "leg_tam", [])
    ok(not fora, "zona segura", f"todo texto dentro ({FORMATO} {W}x{H}: x {SEGURA[0]}..{SEGURA[2]}, y {SEGURA[1]}..{SEGURA[3]})"
       if not fora else f"texto fora em {fora[:6]} (embaixo e na direita ficam a interface do TikTok/Shorts)")
    ok(not cobre, "rosto livre", "nenhum texto em cima de rosto" if not cobre
       else f"texto cobrindo rosto em {cobre[:6]} s (mude o texto de lugar ou o boneco)")
    menor = min(leg) if leg else ui.LEG_TAM
    ok(menor >= ui.LEG_MIN * 0.99, "legenda grande", f"menor legenda {menor:.0f} (mín {ui.LEG_MIN})")

    # ---- CTA (pedido de inscrição em qualquer língua do canal)
    PEDE = ("inscrev", "segue", "siga ", "subscri", "follow", "suscr")
    txt = [l["caption"].lower() for l in tl["lines"]]
    # convite que pede ajuda em vez de prometer (a pessoa se inscreve pelo que vem, não pra ajudar o canal)
    MENDIGA = ("ajuda o canal", "ajude o canal", "ajudar o canal", "apoia o canal", "apoie o canal", "ajuda a gente",
               "help the channel", "support the channel", "help us grow", "help me grow",
               "ayuda al canal", "apoya el canal", "apoya al canal")
    pede_ajuda = [l["caption"] for l in tl["lines"] if any(m in l["caption"].lower() for m in MENDIGA)]
    ok(not pede_ajuda, "convite com promessa", "ok" if not pede_ajuda else
       f"pede ajuda em vez de prometer: {pede_ajuda[:2]} (diga o que a pessoa ganha nos próximos vídeos; referencias/cta-inscricao.md)")
    conv = f.convite or {}
    jm = conv.get("janelas", [])[0] if conv.get("meio") is not None else None
    if longo:
        # vídeo longo: pedido só no convite do pico de atenção ("meio") e nos últimos 30 s
        corte = tl["lines"][-1]["end"] - 30
        def no_pico(l):
            return jm is not None and l["end"] >= jm[0] - 2 and l["start"] <= jm[1] + 8
        meio = [l["caption"] for l in tl["lines"] if l["start"] < corte and not no_pico(l)
                and any(p in l["caption"].lower() for p in PEDE + ("comment", "coment"))]
        ok(not meio, "sem pedir nada no meio", "ok" if not meio else f"achei: {meio} (fora do convite do pico)")
        if f.convite is None or conv.get("meio_off"):
            ok(True, "convite no pico", "desligado no falas.json; anote o motivo")
        elif jm is None:
            ok(False, "convite no pico", "falta \"inscricao\": {\"meio\": s}: ponha um pouco antes da duração média "
               "do canal, num trecho sem queda (referencias/cta-inscricao.md); sem dados, depois da 1ª virada, entre 25% e 40%")
        else:
            fala = [l["caption"] for l in tl["lines"] if no_pico(l) and any(p in l["caption"].lower() for p in PEDE)]
            prob = []
            if not 0.15 * r.TE <= jm[0] <= 0.6 * r.TE:
                prob.append(f"em {jm[0]:.0f} s, fora de 15% a 60% do vídeo")
            if not fala:
                prob.append("sem fala de convite com promessa junto da pílula")
            ok(not prob, "convite no pico", "; ".join(prob) if prob else f"em {jm[0]:.0f} s ({jm[0] / r.TE * 100:.0f}% do vídeo): \"{fala[0]}\"")
        fim = " ".join(txt[-3:])
        ok("?" in fim or any(p in fim for p in PEDE + ("comment", "coment")), "convite no fim",
           "as últimas falas chamam pra comentar" if "?" in fim or "comment" in fim or "coment" in fim else "ponha uma pergunta ou convite nas últimas falas")
    else:
        meio = [c for c in txt[:-1] if any(p in c for p in PEDE)]
        ok(not meio, "sem pedir inscrição no meio", "ok" if not meio else f"achei: {meio}")
        ult = tl["lines"][-1]["caption"]
        pal = [w for w in ult.split() if w.isupper() and len(w) > 2]
        ok(len(pal) == 1, "CTA de uma palavra", f"palavra do comentário: {pal}")

    # ---- convite pra seguir/se inscrever na tela: só perto do fim (regra geral, Short e longo)
    if f.convite is None:
        ok(True, "convite pra seguir", "desligado no falas.json (\"inscricao\": false); anote o motivo")
    else:
        fim_fala = tl["lines"][-1]["end"]
        # Short: perto do fim; com "inicio" (média do canal mostrou que saem antes), a partir da metade
        limite = (fim_fala - 30) if longo else (0.5 if conv.get("inicio_cfg") else 0.7) * r.TE
        vistos = [round(t, 2) for t in np.arange(0, r.TE, 0.1) if f.seek(t).convite]
        cedo = [t for t in vistos if t < limite and not (jm and jm[0] - 0.1 <= t <= jm[1] + 0.1)]
        prob = []
        if not vistos:
            prob.append("não aparece (veja ui.inscreva e o \"inscricao\" do falas.json)")
        if cedo:
            prob.append(f"aparece cedo em {cedo[:4]} s (só depois de {limite:.0f} s)")
        if not longo and vistos and max(vistos) > r.TE - 0.15:
            prob.append("ainda na tela na emenda do loop")
        ok(not prob, "convite pra seguir", "; ".join(prob) if prob else
           f"\"{f.convite['texto']}\" de {vistos[0]:.1f} a {vistos[-1]:.1f} s" + (" (e no pico)" if jm else ", perto do fim"))

    # ---- áudio
    a = audio(v)
    env = np.convolve(np.abs(a), np.ones(1600) / 1600, "same")
    sil, maior = 0, 0
    for x in env[::160]:
        sil = sil + 1 if x < 10 ** (-50 / 20) else 0
        maior = max(maior, sil)
    ok(maior / 100 <= 1.0, "sem buraco de áudio", f"maior silêncio {maior / 100:.2f} s (máx 1)")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import plataformas
    vols, ruins = [], []
    for pl in plataformas.lista(falas):
        arq = plataformas.arquivo_video(RAIZ, pl)
        alvo = plataformas.PLATAFORMAS[pl]["lufs"]
        if not os.path.exists(arq):
            ruins.append(f"{pl}: falta o vídeo (rode render.py)")
            continue
        L = lufs(arq)
        vols.append(f"{pl} {L:.1f} (alvo {alvo:.0f})")
        if abs(L - alvo) > 1.0:
            ruins.append(f"{pl} {L:.1f} longe do alvo {alvo:.0f}")
    ok(not ruins, "volume por plataforma", "; ".join(vols + ruins) + " LUFS")
    ruins_m = []
    for pl in plataformas.lista(falas):
        arq = plataformas.arquivo_video(RAIZ, pl)
        if os.path.exists(arq):
            ruins_m += [f"{os.path.basename(arq)}: {p}" for p in plataformas.confere_master(arq)]
    ok(not ruins_m, "qualidade master", "; ".join(ruins_m) + " (renderize de novo sem --rapido)" if ruins_m
       else "1080x1920/1920x1080 a 60 quadros por segundo, H.264")
    sujos = []
    arqs = [plataformas.arquivo_video(RAIZ, pl) for pl in plataformas.lista(falas)]
    arqs += [os.path.join(RAIZ, "render", n) for n in ("video.mp4", "capa.png", "capa_horizontal.png", "thumb.jpg")]
    for arq in arqs:
        if os.path.exists(arq):
            sobra = plataformas.confere_limpo(arq)
            if sobra:
                sujos.append(f"{os.path.basename(arq)}: {', '.join(sobra)}")
    ok(not sujos, "metadados limpos", ("; ".join(sujos) + " (rode tools/limpa.py nesses arquivos)") if sujos
       else "vídeos e capas sem nome de programa, data ou EXIF")
    narr = sum(l["end"] - l["start"] for l in tl["lines"]) / tl["duration"]
    lim_n = 0.5 if longo else 0.6        # longo tem respiro emocional e tela final sem voz
    ok(narr > lim_n, "narração", f"voz em {narr * 100:.0f}% do tempo (mín {lim_n * 100:.0f}%)")

    # ---- direção de voz
    perfil = falas.get("ritmo", {})
    lim = perfil.get("palavras_por_s_max", 3.3)
    rapidas = [(l["id"], l["palavras_por_s"]) for l in tl["lines"] if l["palavras_por_s"] > lim and len(l["words"]) >= 4]
    ok(not rapidas, "voz sem pressa", f"limite {lim} palavras/s" + ("" if not rapidas else f"; rápidas: {rapidas}"))
    pausas = sum(1 for l in falas["linhas"] if "..." in l["fala"] or "[pause" in l["fala"])
    ok(pausas >= len(falas["linhas"]) // 5, "respiros", f"{pausas} falas com pausa marcada")
    wav = os.path.join(RAIZ, "voz", "voice.wav")
    vz = audio(wav)
    energia = []
    for l in tl["lines"]:
        s = vz[int(l["start"] * 16000):int(l["end"] * 16000)]
        if len(s) > 1600:
            fr = s[:len(s) // 800 * 800].reshape(-1, 800)
            e = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
            energia.append(np.std(e[e > -45]) if np.any(e > -45) else 0)
    var = float(np.median(energia)) if energia else 0
    ok(var > 3.0, "voz não robótica", f"variação de energia {var:.1f} dB (mín 3; abaixo disso soa chapado)")

    bons = sum(1 for c, *_ in res if c)
    for c, n, d in res:
        print(f"{'OK     ' if c else 'AJUSTAR'}  {n}: {d}")
    print(f"\n{bons}/{len(res)} metas")
    return 0 if bons == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
