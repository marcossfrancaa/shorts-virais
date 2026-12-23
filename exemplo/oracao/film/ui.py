"""ui: legendas palavra por palavra, cartão de DIA, contador no alto, avisos,
notificações, confete, poof, chamada final, convite pra seguir/se inscrever e o efeito de voltar a fita.

Tudo em coordenadas de TELA (sem câmera). Zona segura (vale pro TikTok e pro Shorts juntos):
x 120..900 (a direita tem os botões) e y 240..1420 (embaixo ficam nome, descrição e título).
"""
import math

from core import FORMATO, OUT, clamp, ease, hexa, hsh, key, lerp, mix, pop_in, rr_pts, squash, star_pts

# legenda: em pé fica no terço de baixo, centrada um pouco à esquerda (botões do app na direita);
# deitado fica embaixo, no centro, maior e mais larga. Nunca passa da largura máxima: se passar, diminui.
if FORMATO == "horizontal":
    LEG_Y, LEG_X, LEG_MAX, LEG_TAM = 1490, 540, 1900, 132
    CAPA_X, CAPA_Y, CAPA_MAX, CAPA_TAM = 540, 560, 1900, 200
else:
    LEG_Y, LEG_X, LEG_MAX, LEG_TAM = 1290, 510, 760, 108
    CAPA_X, CAPA_Y, CAPA_MAX, CAPA_TAM = 510, 560, 760, 172
# legenda nunca menor que isso (em pé ~5% da altura; deitado ~7%): se não cabe, vai em 2 linhas
LEG_MIN = 96 if FORMATO != "horizontal" else 110
LEG_LW = 12          # contorno da legenda
AMARELO, VERDE, VERMELHO, ROXO = (255, 210, 63), (93, 255, 143), (255, 81, 101), (162, 107, 224)


# ------------------------------------------------------------------ legendas
# modo diálogo: cor da legenda de cada personagem (vozes.<quem>.cor no falas.json; sem cor,
# o narrador fica branco e os outros pegam desta paleta, na ordem em que aparecem em "vozes")
PALETA_DIALOGO = ["#5BC8FF", "#FF8FB1", "#8CFF7A", "#FFB547", "#C69CFF"]


def cores_dialogo(cfg):
    out, i = {}, 0
    for quem, v in (cfg.get("vozes") or {}).items():
        v = v or {}
        cor = v.get("cor")
        if not cor:
            if quem == "narr":
                cor = "#FFFFFF"
            else:
                cor = PALETA_DIALOGO[i % len(PALETA_DIALOGO)]
                i += 1
        out[quem] = (cor, v.get("nome"))
    return out


def blocos(tl_json, cores=None):
    """Quebra as falas em pedaços de 1 a 3 palavras (até ~14 letras).
    Com cores (modo diálogo), cada pedaço leva a cor e o nome de quem fala."""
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
            b = {"words": pc, "s": pc[0]["s"], "e": fim, "cores": L.get("cores", {})}
            if cores is not None:
                b["quem"] = cores.get(L["quem"], ("#FFFFFF", None))
            out.append(b)
    return out


def _limpa(w):
    return w.replace("...", "").rstrip(".,").replace("*", "")


def legendas(tl, t, blocos_):
    b = next((c for c in blocos_ if c["s"] <= t < c["e"]), None)
    if not b:
        return
    k = squash(t, b["s"])
    pal = [_limpa(w["w"]) for w in b["words"]]
    pal = [p for p in pal if p]
    if not pal:
        return

    # o contorno engorda cada palavra pros dois lados: o espaço entre elas conta o contorno
    # e o pulo (squash) aumenta a linha toda junto, então as palavras nunca se encostam
    def mede(ps, tam):
        larg = [tl.largura(p, tam) + 2 * LEG_LW for p in ps]
        gap = tl.largura(" ", tam) * 1.15
        return larg, gap, sum(larg) + gap * (len(ps) - 1)

    # cabe numa linha no tamanho padrão? senão diminui, mas nunca abaixo de LEG_MIN:
    # passou disso, a legenda vai em 2 linhas (legenda pequena some no celular)
    tam = LEG_TAM
    total = mede(pal, tam)[2]
    if total * 1.08 > LEG_MAX:                 # 1.08 = o maior pulo do squash
        tam *= LEG_MAX / (total * 1.08)
    linhas = [pal]
    if tam < LEG_MIN and len(pal) > 1:
        tam = LEG_TAM
        corte = min(range(1, len(pal)), key=lambda i: max(mede(pal[:i], tam)[2], mede(pal[i:], tam)[2]))
        linhas = [pal[:corte], pal[corte:]]
        maior = max(mede(li, tam)[2] for li in linhas)
        if maior * 1.08 > LEG_MAX:
            tam *= LEG_MAX / (maior * 1.08)
    tam = max(tam, min(LEG_MIN, LEG_TAM))      # palavra única enorme: fica no mínimo e o medir avisa
    tl.leg_tam.append(tam)
    esc = max(0.01, k)
    base = None
    ys = [LEG_Y] if len(linhas) == 1 else [LEG_Y - tam * 0.56, LEG_Y + tam * 0.56]
    if b.get("quem"):                          # modo diálogo: a legenda toda na cor de quem fala
        base = hexa(b["quem"][0])
        nome = b["quem"][1]
        if nome:                               # e o nome em cima, pequeno, na mesma cor
            tl.texto(nome.upper(), LEG_X, ys[0] - tam * 0.95, tam * 0.46, base, lw=8, sombra=6)
    for ps, y in zip(linhas, ys):
        larg, gap, total = mede(ps, tam)
        x = LEG_X - total / 2
        for p, w in zip(ps, larg):
            cor = b["cores"].get(p.upper())
            if cor:
                cor = hexa(cor)
            elif base is not None:
                cor = base
            else:
                cor = (255, 255, 255) if not p.isupper() or len(p) < 2 else AMARELO
            cx = LEG_X + (x + w / 2 - LEG_X) * esc
            tl.texto(p, cx, y, tam, cor, lw=LEG_LW, sombra=8, escala=esc)
            x += w + gap


# ------------------------------------------------------------------ capa (primeiro quadro)
CAPA_FIM = 1.6     # a capa fica inteira até aqui e some em 0,3 s


# palavras que nunca ficam sozinhas no fim da linha (puxam a próxima): artigos,
# preposições, conjunções e números ("3 GUYS. 1 / LOCKED DOOR" fica "3 GUYS / 1 LOCKED DOOR")
GRUDA = set("""a o as os um uma uns umas e ou de do da dos das no na nos nas em ao à com por pra pro sem que se
sua seu suas seus minha meu minhas meus nossa nosso tua teu
the a an and or of to in on at for with by from my your his her our their is no not
el la los las un una y del al en con para por mi tu su le les des du et pour avec""".split())


def _gruda(w):
    p = w.lower().strip(".,!?:;\"'")
    return p in GRUDA or p.isdigit() or (len(p) == 1 and p.isalpha())


def quebra(pal, mede, larg_max, max_linhas=3):
    """Quebra em até 3 linhas por GRUPO DE SENTIDO. Cada jeito de quebrar ganha pontos
    contra: deixar número, artigo ou preposição no fim da linha (proibido), cortar no meio
    de um grupo quando a frase tem pontuação ("3 GUYS. 1 LOCKED DOOR." -> grupos "3 GUYS" e
    "1 LOCKED DOOR"), precisar diminuir a letra pra caber, linha a mais e linhas desiguais.
    Fica o que tiver menos pontos. Quem chama diminui a letra se a linha mais larga não couber."""
    from itertools import combinations
    n = len(pal)
    tem_pont = any(w[-1] in ".,!?:;" for w in pal[:-1])
    melhor = None
    for nl in range(1, min(max_linhas, n) + 1):
        for cortes in combinations(range(1, n), nl - 1):
            lim = (0,) + cortes + (n,)
            linhas = [pal[lim[i]:lim[i + 1]] for i in range(nl)]
            ws = [mede(" ".join(li)) for li in linhas]
            pena = 0.0
            for i, li in enumerate(linhas[:-1]):
                fecha_num = (li[-1].strip(".,!?:;").isdigit() and len(li) > 1
                             and li[-2][-1] not in ".,!?:;" and not _gruda(li[-2]))  # "SALMO 23" fecha o grupo
                if _gruda(li[-1]) and not fecha_num:
                    pena += 1000
                elif fecha_num and not _gruda(linhas[i + 1][0]):
                    pena += 400                      # "ORE 3 / VEZES": talvez o número fosse da palavra seguinte
                if tem_pont and li[-1][-1] not in ".,!?:;":
                    pena += 500                      # cortou um grupo no meio
            for a, b in zip(linhas, linhas[1:]):
                if b[0].strip(".,!?:;").isdigit() and a[-1][-1] not in ".,!?:;":
                    pena += 800                      # número fica com a palavra de antes ("SALMO 23")
            pena += sum(500 for li in linhas for w in li[:-1] if w[-1] in ".!?:;")  # 2 grupos na mesma linha
            encolhe = max(ws) / larg_max
            pena += max(0.0, encolhe - 1) * 500      # 10% menor = 50 pontos
            pena += (nl - 1) * 40
            pena += sum(300 for li in linhas if nl > 1 and len(li) == 1 and len(li[0].strip(".,!?:;")) <= 5)  # "DIA" sozinho
            pena += (max(ws) - min(ws)) / larg_max * 60
            if melhor is None or pena < melhor[0]:
                melhor = (pena, [" ".join(li) for li in linhas])
    return melhor[1]


def _quebra(tl, txt, tam, larg_max):
    return quebra(txt.split(), lambda s: tl.largura(s, tam) + 48, larg_max)


def capa(tl, t, texto):
    """O PRIMEIRO QUADRO É A CAPA do vídeo (feed, perfil, Shorts): o texto da capa já
    aparece inteiro no 0 s, grande, no alto (dentro da zona segura), e some depois."""
    if not texto or t >= CAPA_FIM + 0.3:
        return
    k = 1 - ease.inQ(clamp((t - CAPA_FIM) / 0.3))
    linhas = [li.rstrip(".") or li for li in _quebra(tl, texto.upper(), CAPA_TAM, CAPA_MAX)]
    # cada linha no maior tamanho que cabe (até 15% acima do padrão): linha curta fica enorme
    tams = [min(CAPA_TAM * 1.15, CAPA_TAM * CAPA_MAX / (tl.largura(li, CAPA_TAM) + 48)) for li in linhas]
    alt = sum(tm * 1.08 for tm in tams)
    y = CAPA_Y - alt / 2 + tams[0] * 0.54
    for i, (li, tm) in enumerate(zip(linhas, tams)):
        if i:
            y += (tams[i - 1] + tm) * 0.54
        tl.texto(li, CAPA_X, y, tm, AMARELO if i == len(linhas) - 1 else (255, 255, 255),
                 lw=14, sombra=10, escala=max(0.01, k))


# ------------------------------------------------------------------ cartão "DIA 1"
def dia(tl, t, texto, t0, cor=AMARELO):
    d = t - t0
    if d < -0.05 or d > 1.15:
        return
    k = pop_in(t, t0, 0.22)
    sai = clamp((d - 0.85) / 0.25)
    y = 600 + 60 * ease.inQ(sai)        # faixa de cima: o meio da tela é dos rostos
    k = k * (1 - ease.inQ(sai))
    rot = -0.1
    w, h = 560 * k, 220 * k
    if w < 4:
        return
    tl.forma(_gira_caixa(510, y, w, h, 40 * k, rot), cor, mix(cor, OUT, 0.18), 12, "bottom", 0.22)
    tl.texto(texto, 510, y + 4, 150 * k, (255, 255, 255), lw=14, rot=rot)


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


def chamada(tl, t, t0, palavra="AMÉM", cor=AMARELO, fim=None):
    """Balão de comentário com UMA palavra (o CTA do final). Com fim, ele encolhe e some
    antes desse instante (passe o fim da fita, TE): o balão nunca fica em cima da emenda do loop."""
    k = pop_in(t, t0, 0.35)
    if fim is not None:
        k *= 1 - ease.inQ(clamp((t - (fim - 0.45)) / 0.3))
    if k <= 0:
        return
    cx, cy = 510, 520                  # no alto: o meio da tela é dos rostos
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


# ------------------------------------------------------------------ convite pra seguir / se inscrever
# Regra geral (Short e vídeo longo): o convite entra onde a maior parte do público ainda está assistindo
# (veja referencias/cta-inscricao.md), nunca no meio de uma queda da curva.
# Short: entra nos últimos ~3 s e some antes da emenda do loop (o último quadro continua igual à capa).
#   Se a duração média do canal mostra que muita gente sai antes, "inicio" adianta (até a metade do vídeo).
# Longo: dois convites. Um no pico de atenção, "meio": s (um pouco antes da duração média do canal,
#   num trecho sem queda, logo depois de uma resposta ou virada), junto com uma fala curta que promete
#   o que vem nos próximos vídeos; e outro uns 5 s antes da última fala acabar (fica ~6 s).
# Texto padrão pela "lingua" do falas.json; "inscricao": {"texto": ..., "inicio": s, "meio": s, "y": ...}
# muda, "inscricao": false desliga (só com motivo anotado).
CONVITE_TEXTO = {
    "curto": {"pt": "SIGA PRA MAIS", "en": "FOLLOW FOR MORE", "es": "SÍGUENOS PARA MÁS"},
    "longo": {"pt": "INSCREVA-SE", "en": "SUBSCRIBE", "es": "SUSCRÍBETE"},
}


def convite_cfg(cfg, longo, TE, fim_fala):
    """Quando e o que o convite mostra. Devolve None se desligado."""
    c = cfg.get("inscricao", True)
    if c is False:
        return None
    c = c if isinstance(c, dict) else {}
    lingua = (cfg.get("lingua") or "pt").lower()[:2]
    tipo = "longo" if longo else "curto"
    texto = c.get("texto") or CONVITE_TEXTO[tipo].get(lingua) or CONVITE_TEXTO[tipo]["en"]
    if longo:
        t0 = max(TE - 28.0, fim_fala - 5.0)
        t1 = min(TE, t0 + 6.0)
    else:
        t0 = max(0.75 * TE, TE - 3.2)
        t1 = TE                      # fim = emenda do loop: encolhe e some antes dela
    if "inicio" in c:                # segundos antes do fim (TE) em que o convite entra
        t0 = max(0.0, TE - float(c["inicio"]))
    janelas = [(t0, t1)]
    meio = c.get("meio") if longo else None
    if isinstance(meio, (int, float)) and meio is not True:   # convite no pico de atenção (só no longo)
        janelas.insert(0, (float(meio), min(TE, float(meio) + 6.0)))
    return {"texto": texto.upper(), "t0": t0, "t1": t1, "y": c.get("y"), "janelas": janelas,
            "meio": janelas[0][0] if len(janelas) > 1 else None, "meio_off": c.get("meio") is False,
            "inicio_cfg": "inicio" in c}


def inscreva(tl, t, conv):
    """Pílula vermelha com sininho e o convite ("SIGA PRA MAIS", "SUBSCRIBE"...), no alto da zona
    segura (o meio é dos rostos; embaixo e na direita fica a interface do app). Entra com pop,
    o sino balança, e encolhe antes de conv["t1"]."""
    if not conv:
        return
    jan = [j for j in conv.get("janelas", [(conv["t0"], conv["t1"])]) if j[0] - 0.05 <= t < j[1]]
    if not jan:
        return
    t0, t1 = jan[0]
    k = pop_in(t, t0, 0.35) * (1 - ease.inQ(clamp((t - (t1 - 0.45)) / 0.3)))
    if k <= 0.01 or t >= t1:
        return
    tl.convite = True                  # o medir.py confere quando ele aparece
    if FORMATO == "horizontal":
        cx, cy, tam, h = 540, conv["y"] or 400, 70, 128
    else:
        cx, cy, tam, h = 510, conv["y"] or 300, 54, 96
    larg = tl.largura(conv["texto"], tam)
    maxw = 1700 if FORMATO == "horizontal" else 760     # texto comprido diminui pra caber na zona segura
    if larg + h * 1.35 > maxw:
        f = (maxw - h * 1.35) / larg
        tam, larg = tam * f, larg * f
    w = (larg + h * 1.35) * k
    hk = h * k
    x0 = cx - w / 2
    tl.caixa(x0, cy - hk / 2, w, hk, hk / 2, (235, 38, 38), (190, 20, 30), 10)
    # sininho na esquerda, balançando
    bx, by = x0 + hk * 0.62, cy
    bal = 7 * k * math.sin((t - t0) * 16) * math.exp(-max(0.0, t - t0 - 0.3) * 2.5)
    s = hk / 96
    tl.forma(rr_pts(bx - 17 * s + bal, by - 24 * s, 34 * s, 38 * s, 15 * s), (255, 255, 255), None, 0)
    tl.caixa(bx - 25 * s + bal, by + 8 * s, 50 * s, 10 * s, 5 * s, (255, 255, 255), None, 0)
    tl.circulo(bx + bal * 1.6, by + 24 * s, 6 * s, (255, 255, 255), None, 0)
    tl.circulo(bx + bal * 0.5, by - 27 * s, 5 * s, (255, 255, 255), None, 0)
    pulso = 1 + 0.04 * math.sin((t - t0) * 8)
    tl.texto(conv["texto"], x0 + hk * 1.12 + larg * k / 2, cy + 3 * k, tam * k * pulso, (255, 255, 255), lw=8)


# ------------------------------------------------------------------ vídeo longo: capítulo e lembrança
def capitulo(tl, t, t0, numero, nome, dur=2.2, cor=AMARELO):
    """Cartão de capítulo do vídeo longo ("CHAPTER 2" + nome), no alto, entra e sai sozinho.
    Marca a virada pra quem assiste e casa com os capítulos da descrição do YouTube."""
    d = t - t0
    if not 0 <= d < dur:
        return
    k = ease.back(clamp(d / 0.35)) * (1 - ease.inQ(clamp((d - dur + 0.3) / 0.3)))
    if k <= 0.01:
        return
    tl.texto(numero, 540, 560, 64, (255, 255, 255), lw=10, sombra=6, escala=max(0.01, k))
    tl.texto(nome.upper(), 540, 660, 104, cor, lw=14, sombra=8, escala=max(0.01, k))


def filtro(img, nome):
    """Filtro de imagem num trecho (vem de r.filtro(t)). "lembranca": sépia com borda escura (flashback)."""
    from PIL import Image, ImageOps
    if nome == "lembranca":
        cinza = ImageOps.grayscale(img)
        sep = ImageOps.colorize(cinza, (48, 30, 20), (255, 236, 200))
        w, h = img.size
        ma = Image.radial_gradient("L").resize((w, h))
        escuro = Image.new("RGB", (w, h), (30, 18, 10))
        return Image.composite(escuro, sep, ma.point(lambda v: max(0, v - 150) * 2))
    return img
