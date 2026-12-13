"""sets: cenários chapados e coloridos, com contorno grosso.

Coordenadas do mundo ~ o quadro de 1080x1920, desenhado com margem larga pra câmera
andar e pro vídeo deitado (1920x1080) não mostrar borda. Cada cenário recebe o tempo t, então nuvem, sol e luz podem mexer.
Pra outro nicho: copie uma função e troque formas e cores.
"""
import math

from core import OUT, ell_pts, hsh, mix, rr_pts

X0, X1, Y0, Y1 = -1500, 2600, -420, 2340   # largo pra servir também no vídeo deitado


def ceu(tl, topo, base, y0=Y0, y1=1300):
    tl.degrade(X0, y0, X1, y1, [(0, topo), (1, base)], 40)


def nuvem(tl, x, y, s, cor=(255, 255, 255), sombra=(223, 236, 255)):
    pts_l = [(x + (-60 + 60 * math.cos(a)) * s, y + (10 + 44 * math.sin(a)) * s) for a in [i * math.pi / 12 for i in range(25)]]
    for cx, cy, r in ((-60, 10, 44), (0, -16, 60), (64, 8, 46)):
        tl.circulo(x + cx * s, y + cy * s, (r + 7) * s, OUT, None, 0)
    tl.caixa(x - 67 * s, y + 3 * s, 138 * s, 58 * s, 26 * s, OUT, None, 0)
    for cx, cy, r in ((-60, 10, 44), (0, -16, 60), (64, 8, 46)):
        tl.circulo(x + cx * s, y + cy * s, r * s, cor, None, 0)
    tl.caixa(x - 60 * s, y + 10 * s, 124 * s, 44 * s, 20 * s, cor, None, 0)
    tl.retangulo(x - 95 * s, y + 34 * s, x + 105 * s, y + 52 * s, sombra)
    del pts_l


def sol(tl, x, y, r, t, cor=(255, 214, 90)):
    tl.brilho(x, y, r * 4.2, (255, 236, 170), 0.55)
    tl.brilho(x, y, r * 2.2, (255, 244, 200), 0.8)
    tl.circulo(x, y, r, cor, (255, 190, 60), 0)


def raios(tl, x, y, n, comp, t, cor=(255, 240, 190, 60), largura=0.13, vel=0.15):
    for i in range(n):
        a = i * 2 * math.pi / n + t * vel
        tl.poly([(x, y), (x + comp * math.cos(a - largura), y + comp * math.sin(a - largura)),
                 (x + comp * math.cos(a + largura), y + comp * math.sin(a + largura))], cor, 0)


def janela(tl, x, y, w, h, t, amanhecer=1.0):
    """Janela com o céu do amanhecer: moldura de madeira clara, peitoril embaixo e cruz no meio."""
    b = 28                                                    # largura da moldura
    tl.caixa(x - b, y - b, w + 2 * b, h + 2 * b, 12, (250, 244, 232), (226, 212, 190), 8)
    tl.caixa(x - b - 16, y + h + b - 6, w + 2 * b + 32, 30, 8, (240, 230, 214), (214, 198, 172), 8)
    topo = mix((40, 60, 140), (255, 160, 110), amanhecer * 0.6)
    tl.degrade(x, y, x + w, y + h, [(0, topo), (0.7, mix((255, 150, 120), (255, 214, 150), amanhecer)), (1, (255, 230, 170))], 16)
    sol(tl, x + w * 0.62, y + h * (0.86 - 0.25 * amanhecer), 46, t)
    nuvem(tl, x + 90 + (t * 14) % 60, y + 90, 0.5)
    tl.retangulo(x, y + h - 70, x + w, y + h, (93, 170, 110))
    tl.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], None, 9)
    tl.linha([(x + w / 2, y), (x + w / 2, y + h)], 12, (255, 255, 255))
    tl.linha([(x, y + h / 2), (x + w, y + h / 2)], 12, (255, 255, 255))


def facho_de_luz(tl, x0, y0, x1, y1, abre, cor=(255, 236, 170), alfa=70):
    """Raio de luz entrando pela janela (trapézio transparente)."""
    tl.poly([(x0, y0), (x1, y0), (x1 + abre, y1), (x0 - abre * 0.2, y1)], cor + (alfa,), 0)


# ------------------------------------------------------------------ cenários
def quarto(tl, t, luz=1.0, celular_mesa=True):
    tl.degrade(X0, Y0, X1, 1450, [(0, (126, 110, 200)), (1, (176, 150, 230))], 24)
    for x in range(X0, X1, 120):
        tl.retangulo(x, Y0, x + 56, 1450, (186, 162, 238))
    janela(tl, 590, 330, 400, 440, t, luz)
    facho_de_luz(tl, 600, 760, 980, 1650, 520 * luz, alfa=int(60 * luz))
    # cruz na parede
    tl.caixa(255, 360, 40, 170, 10, (160, 100, 60), (130, 78, 44), 8)
    tl.caixa(205, 405, 140, 38, 10, (160, 100, 60), (130, 78, 44), 8)
    # chão
    tl.retangulo(X0, 1440, X1, 1478, (110, 70, 190))
    tl.degrade(X0, 1476, X1, Y1, [(0, (255, 170, 90)), (1, (232, 130, 50))], 10)
    for y in range(1560, Y1, 110):
        tl.retangulo(X0, y, X1, y + 10, (226, 128, 46))
    tl.linha([(X0, 1440), (X1, 1440)], 9)
    tl.linha([(X0, 1478), (X1, 1478)], 9)
    tl.forma(ell_pts(560, 1730, 360, 90), (93, 220, 150), (63, 190, 120), 9, "bottom", 0.35)
    # cama
    tl.caixa(30, 1060, 70, 440, 24, (255, 122, 170), (224, 86, 136), 9)
    tl.caixa(50, 1290, 690, 130, 30, (255, 255, 255), (220, 214, 240), 9, "bottom", 0.3)
    tl.caixa(80, 1236, 210, 92, 40, (255, 255, 255), (232, 226, 248), 8)
    tl.caixa(250, 1262, 500, 180, 34, (46, 136, 238), (31, 105, 194), 9, "bottom", 0.3)
    for i in range(4):
        tl.caixa(300 + i * 110, 1300, 50, 50, 10, (255, 210, 63), None, 6)
    tl.caixa(60, 1420, 40, 90, 10, (255, 122, 170), None, 8)
    tl.caixa(690, 1420, 40, 90, 10, (255, 122, 170), None, 8)
    # criado-mudo
    tl.caixa(800, 1230, 220, 230, 20, (255, 176, 80), (226, 140, 50), 9)
    tl.caixa(830, 1300, 160, 50, 12, (226, 140, 50), None, 6)
    if celular_mesa:
        tl.caixa(880, 1176, 70, 54, 10, (52, 52, 74), None, 7)


def escritorio(tl, t):
    tl.degrade(X0, Y0, X1, 1420, [(0, (88, 156, 196)), (1, (140, 200, 220))], 20)
    # janela com prédios
    tl.caixa(120, 260, 840, 600, 24, (255, 255, 255), (227, 220, 245), 9)
    tl.degrade(140, 280, 940, 840, [(0, (120, 200, 255)), (1, (200, 240, 255))], 12)
    for i, (bx, bh, cor) in enumerate(((150, 300, (90, 110, 170)), (300, 420, (110, 90, 160)), (470, 260, (70, 120, 160)),
                                        (620, 380, (100, 100, 150)), (790, 300, (80, 110, 150)))):
        tl.retangulo(bx, 840 - bh, bx + 150, 840, cor)
        for jy in range(840 - bh + 30, 820, 60):
            for jx in (bx + 25, bx + 85):
                tl.retangulo(jx, jy, jx + 36, jy + 30, (255, 236, 150) if hsh(i * 9 + jy + jx) > 0.4 else (60, 70, 110))
    nuvem(tl, 330 + (t * 10) % 120, 360, 0.55)
    tl.poly([(140, 280), (940, 280), (940, 840), (140, 840)], None, 9)
    # relógio
    tl.circulo(980, 170, 70, (255, 255, 255), (230, 230, 240), 8)
    a = t * 2
    tl.linha([(980, 170), (980 + 40 * math.sin(a), 170 - 40 * math.cos(a))], 8)
    tl.linha([(980, 170), (980 + 28 * math.sin(a / 12), 170 - 28 * math.cos(a / 12))], 10)
    # chão e mesa
    tl.degrade(X0, 1420, X1, Y1, [(0, (120, 120, 150)), (1, (90, 90, 120))], 8)
    tl.linha([(X0, 1420), (X1, 1420)], 9)
    tl.caixa(-60, 1330, 820, 70, 20, (200, 140, 90), (170, 110, 66), 9, "bottom", 0.35)
    tl.caixa(0, 1390, 40, 400, 10, (170, 110, 66), None, 8)
    tl.caixa(660, 1390, 40, 400, 10, (170, 110, 66), None, 8)
    tl.caixa(120, 1060, 360, 240, 22, (52, 52, 74), None, 9)
    tl.caixa(140, 1080, 320, 200, 12, (120, 220, 255), (90, 190, 240), 0)
    tl.caixa(270, 1300, 60, 40, 6, (52, 52, 74), None, 7)
    # planta
    tl.caixa(880, 1300, 140, 140, 20, (230, 110, 80), (200, 86, 60), 8)
    for a in (-0.6, -0.2, 0.2, 0.6):
        x, y = 950 + 150 * math.sin(a + math.sin(t * 2) * 0.05), 1300 - 150 * math.cos(a)
        tl.forma(ell_pts((950 + x) / 2, (1300 + y) / 2, 34, 90), (80, 200, 110), (60, 170, 90), 6)


def cozinha(tl, t):
    tl.degrade(X0, Y0, X1, 1400, [(0, (255, 226, 160)), (1, (255, 200, 130))], 20)
    for y in range(Y0, 1400, 90):
        for x in range(X0 + (45 if (y // 90) % 2 else 0), X1, 90):
            tl.retangulo(x + 3, y + 3, x + 87, y + 87, (255, 236, 190))
    janela(tl, 140, 300, 360, 380, t, 0.8)
    # geladeira
    tl.caixa(760, 520, 300, 900, 34, (240, 248, 255), (206, 220, 240), 9)
    tl.linha([(760, 860), (1060, 860)], 8)
    tl.caixa(790, 620, 20, 160, 8, (180, 190, 210), None, 5)
    tl.caixa(790, 900, 20, 200, 8, (180, 190, 210), None, 5)
    # chão
    tl.degrade(X0, 1400, X1, Y1, [(0, (120, 200, 210)), (1, (80, 160, 180))], 8)
    for x in range(X0, X1, 160):
        tl.linha([(x, 1400), (x - 300, Y1)], 6, (70, 150, 170))
    tl.linha([(X0, 1400), (X1, 1400)], 9)
    # mesa com toalha
    tl.caixa(40, 1300, 700, 60, 20, (255, 255, 255), (230, 230, 240), 9)
    tl.forma([(60, 1350), (720, 1350), (760, 1560), (20, 1560)], (255, 90, 110), (226, 64, 86), 9, "bottom", 0.3)
    for i in range(6):
        tl.retangulo(60 + i * 110, 1360, 110 + i * 110, 1550, (255, 255, 255, 60))
    # caneca com fumaça
    tl.caixa(520, 1210, 100, 100, 22, (79, 140, 255), (54, 104, 214), 8)
    for i in range(3):
        k = (t * 0.6 + i / 3) % 1
        tl.circulo(560 + 18 * math.sin(k * 6 + i), 1190 - k * 160, 14 + 10 * k, (255, 255, 255, int(150 * (1 - k))), None, 0)


def explosao(tl, t, cor1, cor2, cx=540, cy=900):
    """Fundo de raios coloridos girando (os cortes rápidos das viradas)."""
    tl.retangulo(X0, Y0, X1, Y1, cor1)
    n = 16
    for i in range(n):
        if i % 2:
            continue
        a0 = i * 2 * math.pi / n + t * 0.4
        a1 = (i + 1) * 2 * math.pi / n + t * 0.4
        tl.poly([(cx, cy), (cx + 3000 * math.cos(a0), cy + 3000 * math.sin(a0)),
                 (cx + 3000 * math.cos(a1), cy + 3000 * math.sin(a1))], cor2, 0)
    tl.brilho(cx, cy, 700, (255, 255, 255), 0.35)


def ceu_de_luz(tl, t, forca=1.0):
    """Céu dourado com raios de cima e nuvens embaixo (momentos de oração)."""
    tl.degrade(X0, Y0, X1, Y1, [(0, (255, 214, 140)), (0.45, (255, 236, 196)), (1, (255, 190, 120))], 30)
    raios(tl, 540, -200, 22, 3200, t, (255, 255, 230, int(70 * forca)), 0.07, 0.05)
    tl.brilho(540, 200, 900, (255, 255, 240), 0.7 * forca)
    for i, (x, y, s) in enumerate(((60, 1640, 1.6), (420, 1720, 1.9), (860, 1660, 1.7), (1180, 1760, 1.5),
                                    (240, 1880, 2.0), (700, 1900, 2.2))):
        nuvem(tl, x + 20 * math.sin(t * 0.7 + i), y, s, (255, 255, 255), (255, 236, 210))
