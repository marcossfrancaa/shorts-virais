"""rig: um boneco base pra todo o elenco (pose -> desenho), rostos e objetos na mão.

Um corpo só, o visual muda por personagem,
o rosto é a piada. Aqui o boneco é um cartoon de cabeça grande (serve pra qualquer
nicho); troque LOOKS pra criar o seu elenco.

Pose (dict): x, y (pés no mundo), s (escala), flip (1/-1), rot, sq (estica e volta),
quem, olhos, sobr, boca, fala (bool), abre (0-1, modo diálogo), maos, pernas, fase (andar), prop, suor,
corado, lagrima, aureola, sombra, t (tempo, pra piscar).
olhos: normal, brilho, fechado, feliz, enorme, estrela, espiral, pisca (piscadela, um olho
fechado; pisca_lado 1 ou -1). prop: celular, conta, trofeu, caneca.
"""
import math

from core import OUT, S, ell_pts, gira, hsh, rr_pts, star_pts, mix, clamp

LOOKS = {
    "voce": dict(pele=(255, 206, 164), peleS=(233, 168, 124), camisa=(79, 140, 255), camisaS=(54, 104, 214),
                 calca=(47, 59, 102), calcaS=(33, 42, 77), sapato=(255, 255, 255), cabelo=(59, 36, 23),
                 estilo="curto"),
    "chefe": dict(pele=(232, 180, 138), peleS=(204, 146, 104), camisa=(244, 244, 248), camisaS=(212, 212, 226),
                  calca=(74, 74, 90), calcaS=(56, 56, 70), sapato=(40, 30, 30), cabelo=(150, 150, 160),
                  estilo="careca", gravata=(229, 57, 70), bigode=True),
    "mae": dict(pele=(246, 198, 160), peleS=(221, 160, 122), camisa=(255, 122, 170), camisaS=(222, 86, 136),
                calca=(107, 63, 160), calcaS=(83, 48, 125), sapato=(61, 36, 89), cabelo=(110, 60, 30),
                estilo="longo"),
}

HIP_Y, OMBRO_Y, OMBRO_X = -150, -282, 80
CAB = (0, -432)          # centro da cabeça
BRACO = 70               # cada metade do braço


def _ik(o, alvo, lado):
    """Cotovelo pra mão chegar no alvo (2 ossos iguais), dobrando pra fora."""
    dx, dy = alvo[0] - o[0], alvo[1] - o[1]
    d = math.hypot(dx, dy)
    d2 = min(d, 2 * BRACO - 1)
    if d > 2 * BRACO - 1:
        alvo = (o[0] + dx / d * d2, o[1] + dy / d * d2)
    h = math.sqrt(max(0.0, BRACO ** 2 - (d2 / 2) ** 2))
    mx, my = (o[0] + alvo[0]) / 2, (o[1] + alvo[1]) / 2
    nx, ny = -dy / (d or 1), dx / (d or 1)
    if nx * lado < 0:
        nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h), alvo


MAOS = {   # alvo de cada mão (esquerda, direita) em coordenadas do boneco
    "baixo": ((-108, -168), (108, -168)),
    "orando": ((-6, -292), (6, -292)),
    "cima": ((-170, -470), (170, -470)),
    "celular": ((-104, -170), (34, -330)),
    "cintura": ((-130, -205), (130, -205)),
    "aponta": ((-104, -170), (205, -330)),
    "abraço": ((-190, -300), (190, -300)),
    "grita": ((-150, -300), (165, -390)),
}


def desenha(tl, p):
    lk = LOOKS[p.get("quem", "voce")]
    s, fl = p.get("s", 1.0), p.get("flip", 1)
    sq = p.get("sq", 1.0)
    sx, sy = s * (1 + (1 - sq) * 0.6) * fl, s * sq
    rot = p.get("rot", 0.0)
    pernas = p.get("pernas", "pe")
    baixa = 115 if pernas == "ajoelhado" else (55 if pernas == "sentado" else 0)
    bob = p.get("bob", 0.0)
    X, Y = p["x"], p["y"]

    def T(pts):
        return gira([(a, b + baixa + bob) for a, b in pts], 0, 0, rot, sx, sy, X, Y)

    def t1(pt):
        return T([pt])[0]

    lw = 8
    # sombra no chão
    if p.get("sombra", True):
        tl.elipse(X, Y + 4, 150 * s, 26 * s, (20, 10, 30, 70))

    # cabelo comprido vai atrás
    if lk["estilo"] == "longo":
        tl.forma(T(rr_pts(-138, -560, 276, 330, 110)), lk["cabelo"], mix(lk["cabelo"], (0, 0, 0), 0.25), lw)

    # pernas
    fase = p.get("fase")
    for lado in (-1, 1):
        quadril = (lado * 34, HIP_Y - 8)
        if pernas == "ajoelhado":
            pe = (lado * 46, -6 - baixa + 115 - 115)
            pe = (lado * 48, -2)
            joelho = pe
        elif pernas == "sentado":
            pe = (lado * 60, -10)
        elif fase is not None:
            a = math.sin(fase) * lado
            pe = (lado * 36 + 60 * a, -14 - max(0.0, -a) * 40)
        else:
            pe = (lado * 38, -14)
        a_, b_ = t1(quadril), t1((pe[0], pe[1] - baixa if pernas == "ajoelhado" else pe[1]))
        if pernas == "ajoelhado":
            b_ = t1((pe[0], -baixa))
        tl.membro(a_, b_, 44 * s, lk["calca"], lw)
        sp = (pe[0], (-baixa if pernas == "ajoelhado" else pe[1]))
        tl.forma(T(rr_pts(sp[0] - 34, sp[1] - 12, 68, 34, 14)), lk["sapato"], mix(lk["sapato"], OUT, 0.25), lw - 2,
                 "bottom", 0.35)

    # tronco
    tl.forma(T(rr_pts(-82, OMBRO_Y - 22, 164, HIP_Y - OMBRO_Y + 30, 44)), lk["camisa"], lk["camisaS"], lw)
    if lk.get("gravata"):
        tl.forma(T([(-14, OMBRO_Y - 18), (14, OMBRO_Y - 18), (20, OMBRO_Y + 70), (0, OMBRO_Y + 92),
                    (-20, OMBRO_Y + 70)]), lk["gravata"], mix(lk["gravata"], OUT, 0.25), 5)

    # braços
    alvos = p.get("maos", "baixo")
    if isinstance(alvos, str):
        alvos = MAOS[alvos]
    maos = []
    for i, lado in enumerate((-1, 1)):
        o = (lado * OMBRO_X, OMBRO_Y)
        cot, mao = _ik(o, alvos[i], lado)
        tl.membro(t1(o), t1(cot), 36 * s, lk["camisa"], lw)
        tl.membro(t1(cot), t1(mao), 32 * s, lk["camisa"] if p.get("manga_longa") else lk["pele"], lw)
        maos.append(mao)
    for m in maos:
        c = t1(m)
        tl.circulo(c[0], c[1], 22 * s, lk["pele"], None, lw - 2)

    # objeto na mão direita
    prop = p.get("prop")
    if prop:
        _prop(tl, prop, t1(maos[1]), s, rot, p.get("t", 0))

    # cabeça
    tl.forma(T(rr_pts(CAB[0] - 118, CAB[1] - 108, 236, 214, 96)), lk["pele"], lk["peleS"], lw, "right", 0.2)
    _cabelo(tl, T, lk)
    _rosto(tl, T, p, s)
    # caixa do rosto em pixels de tela: o medir.py confere que nenhum texto fica em cima
    if hasattr(tl, "rostos"):
        cant = [tl.p(*q) for q in T([(CAB[0] - 118, CAB[1] - 108), (CAB[0] + 118, CAB[1] - 108),
                                     (CAB[0] - 118, CAB[1] + 106), (CAB[0] + 118, CAB[1] + 106)])]
        tl.rostos.append([round(min(c[0] for c in cant) / S), round(min(c[1] for c in cant) / S),
                          round(max(c[0] for c in cant) / S), round(max(c[1] for c in cant) / S)])
    if p.get("aureola"):
        c = t1((0, CAB[1] - 150))
        tl.brilho(c[0], c[1], 120 * s, (255, 230, 120), 0.6)
        pts = ell_pts(c[0], c[1], 95 * s, 22 * s)
        tl.linha(pts, 22 * s, OUT)
        tl.linha(pts, 12 * s, (255, 214, 60))
    return {"mao_d": t1(maos[1]), "mao_e": t1(maos[0]), "cabeca": t1(CAB), "topo": t1((0, CAB[1] - 120))}


def _cabelo(tl, T, lk):
    c, cs = lk["cabelo"], mix(lk["cabelo"], (0, 0, 0), 0.25)
    if lk["estilo"] == "curto":
        pts = ([(-122, -455)] + [(x, y) for x, y in ell_pts(0, -470, 124, 96, 24, math.pi, 2 * math.pi)] +
               [(122, -455), (95, -500), (40, -488), (-10, -505), (-60, -486), (-100, -500)])
        tl.forma(T(pts), c, cs, 8)
    elif lk["estilo"] == "longo":
        pts = ([(-124, -430)] + [(x, y) for x, y in ell_pts(0, -462, 126, 104, 24, math.pi, 2 * math.pi)] +
               [(124, -430), (100, -500), (30, -470), (-80, -505)])
        tl.forma(T(pts), c, cs, 8)
    elif lk["estilo"] == "careca":
        for lado in (-1, 1):
            tl.forma(T(rr_pts(lado * 118 - 18, -470, 36, 70, 16)), c, None, 6)
        x, y = T([(-40, -515)])[0]
        tl.elipse(x, y, 26, 10, (255, 255, 255, 90))


def _rosto(tl, T, p, s):
    t = p.get("t", 0.0)
    olhos = p.get("olhos", "normal")
    sem_piscar = p.get("sem_piscar") or olhos in ("fechado", "feliz", "estrela", "espiral", "enorme", "pisca")
    semente = p.get("semente", 1)
    piscando = (not sem_piscar) and ((t * 0.66 + hsh(semente) * 3) % 1.0) < 0.07
    olhos_base = olhos
    for lado in (-1, 1):
        cx, cy = T([(lado * 48, -428)])[0]
        # "pisca": uma piscadela, um olho fechado (o do lado "pisca_lado", 1 = direita) e o outro aberto
        olhos = ("fechado" if lado == p.get("pisca_lado", 1) else "normal") if olhos_base == "pisca" else olhos_base
        if piscando or olhos == "fechado":
            pts = T([(lado * 48 + dx, -424 + 8 * math.sin(math.pi * (dx + 18) / 36)) for dx in range(-18, 19, 4)])
            tl.linha(pts, 7 * s, OUT)
        elif olhos == "feliz":
            pts = T([(lado * 48 + dx, -422 - 10 * math.sin(math.pi * (dx + 18) / 36)) for dx in range(-18, 19, 4)])
            tl.linha(pts, 7 * s, OUT)
        elif olhos == "enorme":
            tl.circulo(cx, cy, 34 * s, (255, 255, 255), None, 6)
            tl.circulo(cx + lado * 4 * s, cy + 4 * s, 13 * s, OUT, None, 0)
        elif olhos == "estrela":
            tl.forma(star_pts(cx, cy, 30 * s, 13 * s), (255, 210, 63), None, 5)
        elif olhos == "espiral":
            pts = [(cx + (2 + i * 1.3) * s * math.cos(i * 0.55 + t * 12), cy + (2 + i * 1.3) * s * math.sin(i * 0.55 + t * 12))
                   for i in range(22)]
            tl.linha(pts, 5 * s, OUT)
        else:
            ry = 20 if olhos == "brilho" else 17
            tl.elipse(cx, cy, 14 * s, ry * s, OUT)
            tl.circulo(cx + 5 * s, cy - 6 * s, 5 * s, (255, 255, 255), None, 0)
            if olhos == "brilho":
                tl.circulo(cx - 5 * s, cy + 6 * s, 3 * s, (255, 255, 255), None, 0)
    sob = p.get("sobr")
    if sob:
        for lado in (-1, 1):
            a = {"brava": (12, -10), "preocupada": (-10, 10), "alta": (-4, -4)}.get(sob, (0, 0))
            pts = T([(lado * 30, -462 + a[0] - (16 if sob == "alta" else 0)), (lado * 66, -462 + a[1] - (16 if sob == "alta" else 0))])
            tl.linha(pts, 8 * s, OUT)
    boca = p.get("boca", "sorriso")
    abre = p.get("abre")                     # modo diálogo: 0 a 1, do volume da voz (fala.py)
    if abre is not None:
        if abre > 0.22:
            boca = "aberta"
    elif p.get("fala") and int(t * 9) % 2 == 0:
        boca = "aberta"
    mx, my = 0, -372
    if boca == "sorriso":
        tl.linha(T([(mx + dx, my + 12 * math.sin(math.pi * (dx + 26) / 52)) for dx in range(-26, 27, 4)]), 7 * s)
    elif boca == "triste":
        tl.linha(T([(mx + dx, my + 10 - 12 * math.sin(math.pi * (dx + 22) / 44)) for dx in range(-22, 23, 4)]), 7 * s)
    elif boca == "reta":
        tl.linha(T([(mx - 18, my + 4), (mx + 18, my + 4)]), 7 * s)
    elif boca == "smirk":
        tl.linha(T([(mx - 20, my + 6), (mx + 4, my + 8), (mx + 24, my - 4)]), 7 * s)
    elif boca == "o":
        x, y = T([(mx, my + 6)])[0]
        tl.forma(ell_pts(x, y, 12 * s, 15 * s), OUT, None, 0)
    else:  # aberta / grito / riso
        g = {"grito": (40, 34), "riso": (34, 24)}.get(boca, (26, 20))
        if abre is not None and boca == "aberta":
            g = (g[0] * (0.7 + 0.35 * abre), g[1] * (0.3 + 1.0 * abre))
        pts = T([(mx - g[0], my - 4)] + [(mx + g[0] * math.cos(a), my - 4 + g[1] * math.sin(a))
                                          for a in [i * math.pi / 12 for i in range(13)]])
        tl.forma(pts, OUT, None, 0)
        x, y = T([(mx, my - 4 + g[1] * 0.62)])[0]
        tl.elipse(x, y, g[0] * 0.5 * s, g[1] * 0.28 * s, (255, 110, 130))
    if p.get("corado", 0):
        for lado in (-1, 1):
            x, y = T([(lado * 78, -392)])[0]
            tl.elipse(x, y, 20 * s, 11 * s, (255, 110, 140, int(150 * p["corado"])))
    if p.get("suor", 0):
        x, y = T([(104, -486)])[0]
        tl.forma([(x, y - 26 * s), (x + 14 * s, y), (x, y + 12 * s), (x - 14 * s, y)], (130, 210, 255), None, 4)
    if p.get("lagrima", 0):
        for lado in (-1, 1):
            x, y = T([(lado * 64, -404)])[0]
            k = (t * 1.8 + (0.5 if lado > 0 else 0)) % 1
            tl.forma([(x, y + 40 * k * s - 12 * s), (x + 9 * s, y + 40 * k * s + 6 * s), (x, y + 40 * k * s + 14 * s),
                      (x - 9 * s, y + 40 * k * s + 6 * s)], (130, 210, 255), None, 3)
    if p.get("bigode") or LOOKS[p.get("quem", "voce")].get("bigode"):
        tl.forma(T([(-46, -398), (0, -408), (46, -398), (40, -384), (0, -392), (-40, -384)]), (110, 90, 90), None, 4)


def _prop(tl, prop, mao, s, rot, t):
    x, y = mao
    if prop == "celular":
        pts = gira(rr_pts(-26, -50, 52, 92, 12), 0, 0, rot - 0.15, s, s, x, y - 18 * s)
        tl.forma(pts, (40, 40, 60), None, 6)
        tela = gira(rr_pts(-19, -42, 38, 70, 7), 0, 0, rot - 0.15, s, s, x, y - 18 * s)
        tl.forma(tela, (120, 220, 255), (90, 180, 240), 0)
    elif prop == "conta":
        pts = gira(rr_pts(-50, -70, 100, 120, 8), 0, 0, rot + 0.1, s, s, x, y - 30 * s)
        tl.forma(pts, (255, 255, 255), (225, 225, 235), 6)
    elif prop == "caneca":                    # caneca de café com vapor subindo
        cor = (229, 57, 70)
        tl.forma(gira(rr_pts(-30, -78, 60, 72, 10), 0, 0, rot, s, s, x, y), cor, (190, 40, 52), 6)
        tl.linha(gira([(30, -64), (50, -62), (54, -44), (48, -26), (30, -22)], 0, 0, rot, s, s, x, y), 9 * s, OUT)
        for i in (-1, 1):
            k = (t * 0.9 + (0.5 if i > 0 else 0)) % 1
            tl.linha(gira([(i * 10 + 6 * math.sin((k + j * 0.15) * 9), -88 - j * 12 - k * 30) for j in range(5)],
                          0, 0, rot, s, s, x, y), 5 * s, (255, 255, 255, int(200 * (1 - k))))
    elif prop == "trofeu":
        tl.forma(gira([(-46, -110), (46, -110), (30, -40), (8, -26), (8, 0), (30, 6), (30, 18), (-30, 18), (-30, 6),
                       (-8, 0), (-8, -26), (-30, -40)], 0, 0, rot, s, s, x, y - 10 * s), (255, 210, 63), (233, 170, 20), 6)


# ------------------------------------------------------------------ o celular-personagem
def celular(tl, x, y, s, t, olhos="normal", boca="sorriso", vibra=0.0, maos=None, aureola=False,
            pernas=False, notif=0, ajoelhado=False, tela=(120, 220, 255)):
    """Um celular com rosto. vibra = 0..1 (treme), notif = número no balão vermelho."""
    dx = math.sin(t * 90) * 10 * vibra
    x = x + dx
    rot = math.sin(t * 70) * 0.06 * vibra
    if pernas:
        for lado in (-1, 1):
            if ajoelhado:
                tl.membro((x + lado * 40 * s, y + 140 * s), (x + lado * 46 * s, y + 175 * s), 22 * s, (50, 50, 70), 6)
            else:
                tl.membro((x + lado * 40 * s, y + 150 * s), (x + lado * 46 * s, y + 220 * s), 22 * s, (50, 50, 70), 6)
    corpo = gira(rr_pts(-120, -200, 240, 400, 46), 0, 0, rot, s, s, x, y)
    tl.forma(corpo, (52, 52, 74), (38, 38, 56), 9)
    tl.forma(gira(rr_pts(-100, -170, 200, 340, 30), 0, 0, rot, s, s, x, y), tela, mix(tela, (0, 0, 0), 0.12), 0)
    if maos:
        for i, lado in enumerate((-1, 1)):
            a = (x + lado * 118 * s, y + 10 * s)
            b = maos[i]
            tl.membro(a, b, 20 * s, (52, 52, 74), 6)
            tl.circulo(b[0], b[1], 14 * s, (52, 52, 74), None, 5)
    fake = {"x": x, "y": y + 380 * s, "s": s * 0.62, "olhos": olhos, "boca": boca, "t": t, "semente": 7,
            "quem": "voce"}
    # rosto do celular: reaproveita o rosto do boneco, centrado na tela
    from core import gira as _g

    def T(pts):
        return _g([(a, b + 400) for a, b in pts], 0, 0, rot, s * 0.62, s * 0.62, x, y - 20 * s)
    _rosto(tl, T, fake, s * 0.62)
    if notif:
        cx, cy = gira([(105, -185)], 0, 0, rot, s, s, x, y)[0]
        tl.circulo(cx, cy, 40 * s, (255, 60, 80), None, 6)
        tl.texto(str(notif), cx, cy + 2 * s, 46 * s, (255, 255, 255), registrar=False)
    if aureola:
        c = (x, y - 250 * s)
        tl.brilho(c[0], c[1], 120 * s, (255, 230, 120), 0.6)
        pts = ell_pts(c[0], c[1], 85 * s, 20 * s)
        tl.linha(pts, 22 * s, OUT)
        tl.linha(pts, 12 * s, (255, 214, 60))
