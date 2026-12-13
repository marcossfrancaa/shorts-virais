"""ui: legendas palavra por palavra, cartão de DIA, contador no alto, avisos,
notificações, confete, poof, chamada final e o efeito de voltar a fita.

Tudo em coordenadas de TELA (sem câmera). Zona segura: x 80..920 (a direita
tem os botões do TikTok/Shorts) e y 300..1500.
"""
import math

from core import FORMATO, OUT, clamp, ease, hexa, hsh, key, lerp, mix, pop_in, rr_pts, squash, star_pts

# legenda: em pé fica no terço de baixo, centrada um pouco à esquerda (botões do app na direita);
# deitado fica embaixo, no centro, maior e mais larga. Nunca passa da largura máxima: se passar, diminui.
if FORMATO == "horizontal":
    LEG_Y, LEG_X, LEG_MAX, LEG_TAM = 1490, 540, 1900, 132
else:
    LEG_Y, LEG_X, LEG_MAX, LEG_TAM = 1300, 500, 820, 108
AMARELO, VERDE, VERMELHO, ROXO = (255, 210, 63), (93, 255, 143), (255, 81, 101), (162, 107, 224)


# ------------------------------------------------------------------ legendas
def blocos(tl_json):
    """Quebra as falas em pedaços de 1 a 3 palavras (até ~14 letras)."""
    out = []
    linhas = tl_json["lines"]
    for li, L in enumerate(linhas):
        cur = []
        prox = linhas[li + 1]["start"] if li + 1 < len(linhas) else L["end"] + 0.6
        pedacos = []
        for w in L["words"]:
            letras = sum(len(x["w"]) + 1 for x in cur)
            if cur and (len(cur) >= 3 or letras + len(w["w"]) > 14 or cur[-1]["w"][-1] in ",.!?"):
                pedacos.append(cur)
                cur = []
            cur.append(w)
        if cur:
            pedacos.append(cur)
        for i, pc in enumerate(pedacos):
            fim = pedacos[i + 1][0]["s"] if i + 1 < len(pedacos) else min(L["end"] + 0.35, prox - 0.03)
            out.append({"words": pc, "s": pc[0]["s"], "e": fim, "cores": L.get("cores", {})})
    return out


def _limpa(w):
    return w.replace("...", "").rstrip(".,").replace("*", "")


def legendas(tl, t, blocos_):
    b = next((c for c in blocos_ if c["s"] <= t < c["e"]), None)
    if not b:
        return
    k = squash(t, b["s"])
    tam = LEG_TAM
    pal = [_limpa(w["w"]) for w in b["words"]]
    pal = [p for p in pal if p]
    if not pal:
        return
    larg = [tl.largura(p, tam) for p in pal]
    gap = 26
    total = sum(larg) + gap * (len(pal) - 1)
    if total > LEG_MAX:
        tam *= LEG_MAX / total
        larg = [tl.largura(p, tam) for p in pal]
        total = sum(larg) + gap * (len(pal) - 1)
    x = LEG_X - total / 2
    for p, w in zip(pal, larg):
        cor = b["cores"].get(p.upper())
        cor = hexa(cor) if cor else ((255, 255, 255) if not p.isupper() or len(p) < 2 else AMARELO)
        tl.texto(p, x + w / 2, LEG_Y, tam, cor, lw=12, sombra=8, escala=max(0.01, k))
        x += w + gap


# ------------------------------------------------------------------ capa (primeiro quadro)
CAPA_FIM = 1.6     # a capa fica inteira até aqui e some em 0,3 s


def _quebra(tl, txt, tam, larg_max):
    """Até 2 linhas, cada uma cabendo na largura."""
    pal = txt.split()
    if tl.largura(txt, tam) <= larg_max or len(pal) < 2:
        return [txt]
    melhor = None
    for i in range(1, len(pal)):
        a, b = " ".join(pal[:i]), " ".join(pal[i:])
        m = max(tl.largura(a, tam), tl.largura(b, tam))
        if melhor is None or m < melhor[0]:
            melhor = (m, [a, b])
    return melhor[1]


def capa(tl, t, texto):
    """O PRIMEIRO QUADRO É A CAPA do vídeo (feed, perfil, Shorts): o texto da capa já
    aparece inteiro no 0 s, grande, no alto (dentro da zona segura), e some depois."""
    if not texto or t >= CAPA_FIM + 0.3:
        return
    k = 1 - ease.inQ(clamp((t - CAPA_FIM) / 0.3))
    tam, larg = 124, 820
    linhas = _quebra(tl, texto.upper(), tam, larg)
    maior = max(tl.largura(li, tam) for li in linhas)
    if maior > larg:
        tam *= larg / maior
    y0 = 500 - (len(linhas) - 1) * tam * 0.55
    for i, li in enumerate(linhas):
        tl.texto(li, 500, y0 + i * tam * 1.1, tam, AMARELO if i == len(linhas) - 1 else (255, 255, 255),
                 lw=14, sombra=10, escala=max(0.01, k))


# ------------------------------------------------------------------ cartão "DIA 1"
def dia(tl, t, texto, t0, cor=AMARELO):
    d = t - t0
    if d < -0.05 or d > 1.15:
        return
    k = pop_in(t, t0, 0.22)
    sai = clamp((d - 0.85) / 0.25)
    y = 820 + 60 * ease.inQ(sai)
    k = k * (1 - ease.inQ(sai))
    rot = -0.1
    w, h = 560 * k, 220 * k
    if w < 4:
        return
    tl.forma(_gira_caixa(500, y, w, h, 40 * k, rot), cor, mix(cor, OUT, 0.18), 12, "bottom", 0.22)
    tl.texto(texto, 500, y + 4, 150 * k, (255, 255, 255), lw=14, rot=rot)


def _gira_caixa(cx, cy, w, h, r, rot):
    from core import gira
    return gira(rr_pts(-w / 2, -h / 2, w, h, r), 0, 0, rot, 1, 1, cx, cy)


# ------------------------------------------------------------------ contador no alto
def _fmt(n):
    return f"{int(round(n)):,}".replace(",", ".")


def hud(tl, t, st):
    if not st:
        return
    k = pop_in(t, st["t0"], 0.35)
    if k <= 0:
        return
    bump = 1 + 0.25 * math.exp(-max(0.0, t - st.get("bump", -9)) * 9) * (t >= st.get("bump", -9))
    cx, cy = 500, 395
    w, h = 690 * k, 120 * k
    tl.caixa(cx - w / 2, cy - h / 2, w, h, 60 * k, (255, 255, 255), (232, 226, 248), 10)
    tl.caixa(cx - w / 2 + 14 * k, cy - h / 2 + 14 * k, 92 * k, h - 28 * k, 40 * k, st.get("cor_icone", (255, 214, 63)), None, 6)
    tl.texto(st.get("icone", "+"), cx - w / 2 + 60 * k, cy + 4 * k, 64 * k, (255, 255, 255), lw=8)
    tl.texto(st["rotulo"], cx - 5 * k, cy + 4 * k, 40 * k, OUT)
    tl.texto(_fmt(st["valor"]), cx + 268 * k, cy + 2 * k, 72 * k * bump, st.get("cor", AMARELO), lw=10)
    for t0, txt, cor in st.get("mais", []):
        d = t - t0
        if 0 <= d < 0.9:
            tl.texto(txt, cx + 268, cy + 110 + 60 * ease.out(d / 0.9), 60, cor, lw=10, escala=1 - d * 0.3)


# ------------------------------------------------------------------ aviso em pílula
def aviso(tl, t, t0, dur, msg, cor=VERMELHO, icone="!"):
    d = t - t0
    if d < 0 or d > dur:
        return
    k = ease.back(clamp(d / 0.25)) * (1 - ease.inQ(clamp((d - dur + 0.25) / 0.25)))
    y = lerp(380, 560, k)
    w = tl.largura(msg, 50) + 170
    tl.caixa(500 - w / 2, y - 52, w, 104, 52, (255, 255, 255), (232, 226, 248), 9)
    tl.circulo(500 - w / 2 + 56, y, 34, cor, None, 6)
    tl.texto(icone, 500 - w / 2 + 56, y + 3, 48, (255, 255, 255), lw=6)
    tl.texto(msg, 500 + 40, y + 3, 50, cor, lw=0)


# ------------------------------------------------------------------ notificações do celular
def notificacoes(tl, t, t0, lista, x=500, y0=560, intervalo=0.16):
    """Cartões de notificação empilhando (o celular chamando atenção)."""
    vis = [(i, m) for i, m in enumerate(lista) if t >= t0 + i * intervalo]
    for j, (i, m) in enumerate(vis[-4:]):
        ti = t0 + i * intervalo
        k = ease.back(clamp((t - ti) / 0.2))
        y = y0 + j * 118
        w = 700 * k
        if w < 10:
            continue
        tl.caixa(x - w / 2, y - 50, w, 100, 26, (255, 255, 255, 235), (232, 226, 248, 235), 7)
        tl.caixa(x - w / 2 + 16, y - 34, 68, 68, 18, m[1], None, 5)
        tl.texto(m[0], x + 30, y + 2, 40 * k, OUT)


# ------------------------------------------------------------------ efeitos
def confete(tl, t, t0, n=70, cx=500, cy=760, dur=2.2):
    d = t - t0
    if d < 0 or d > dur:
        return
    cores = [AMARELO, VERDE, VERMELHO, ROXO, (79, 196, 255), (255, 255, 255)]
    for i in range(n):
        a = hsh(i * 3.1) * 2 * math.pi
        v = 500 + 900 * hsh(i * 7.7)
        x = cx + math.cos(a) * v * d * 0.8
        y = cy + math.sin(a) * v * d * 0.8 - 500 * d + 900 * d * d
        r = 12 + 10 * hsh(i * 1.3)
        g = d * 8 + i
        pts = [(x + r * math.cos(g), y + r * 0.5 * math.sin(g)), (x - r * math.sin(g), y + r * math.cos(g)),
               (x - r * math.cos(g), y - r * 0.5 * math.sin(g)), (x + r * math.sin(g), y - r * math.cos(g))]
        tl.poly(pts, cores[i % len(cores)] + (int(255 * (1 - d / dur)),), 0)


def poof(tl, x, y, s, t0, t, dur=0.45):
    d = t - t0
    if d < 0 or d > dur:
        return
    k = d / dur
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.4
        r = (40 + 160 * ease.out(k)) * s
        tl.circulo(x + math.cos(a) * r, y + math.sin(a) * r, (50 - 40 * k) * s, (255, 255, 255, int(230 * (1 - k))), None, 0)


def brilho_estrela(tl, x, y, s, t0, t):
    d = t - t0
    if d < 0 or d > 0.6:
        return
    k = math.sin(math.pi * d / 0.6)
    tl.forma(star_pts(x, y, 60 * s * k, 12 * s * k, 4, 0), (255, 255, 255), None, 0)


def chamada(tl, t, t0, palavra="AMÉM", cor=AMARELO):
    """Balão de comentário com UMA palavra (o CTA do final)."""
    k = pop_in(t, t0, 0.35)
    if k <= 0:
        return
    cx, cy = 500, 600
    w, h = 640 * k, 230 * k
    tl.caixa(cx - w / 2, cy - h / 2, w, h, 60 * k, (255, 255, 255), (232, 226, 248), 12)
    tl.forma([(cx - 140 * k, cy + h / 2 - 6), (cx - 60 * k, cy + h / 2 - 6), (cx - 160 * k, cy + h / 2 + 80 * k)],
             (255, 255, 255), None, 0)
    tl.linha([(cx - 140 * k, cy + h / 2), (cx - 160 * k, cy + h / 2 + 80 * k), (cx - 60 * k, cy + h / 2)], 12)
    pulso = 1 + 0.06 * math.sin((t - t0) * 9)
    tl.texto(palavra, cx, cy + 6 * k, 150 * k * pulso, cor, lw=14)
    # mãozinha tocando
    d = t - t0 - 0.5
    if d > 0:
        toque = 0.5 + 0.5 * math.cos(d * 7)
        hx, hy = cx + 230, cy + 150 + 30 * toque
        tl.forma(rr_pts(hx - 30, hy - 70, 60, 120, 28), (255, 206, 164), (233, 168, 124), 8)
        tl.forma(rr_pts(hx - 50, hy - 10, 100, 90, 34), (255, 206, 164), (233, 168, 124), 8)


def rebobina(tl, k):
    """Faixas e rótulo do 'voltando a fita' (k 0..1). Some no fim pra emendar no quadro 0."""
    a = 1 - clamp((k - 0.7) / 0.3)
    if a <= 0:
        return
    for y in range(-600, 2520, 24):
        tl.retangulo(-1500, y, 2600, y + 8, (0, 0, 0, int(70 * a)))
    tl.texto("<<", 200, 420, 90 * a, (255, 255, 255), lw=10, registrar=False)
