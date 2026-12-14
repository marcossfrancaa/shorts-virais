"""core: contas, easing, valores com chave e a tela de desenho com câmera.

Escrito em Python/Pillow pra rodar sem navegador. Tudo é desenhado em coordenadas do "mundo"
(~ o quadro de 1080x1920) e a câmera decide o que aparece. Desenha em 2x e reduz
no fim (bordas lisas).
"""
import bisect
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ_VIDEO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _formato():
    """Formato da tela: "vertical" (Short/Reels/TikTok, 1080x1920) ou "horizontal" (vídeo normal, 1920x1080).
    Vem da variável TELA ou de "tela" no falas.json."""
    f = os.environ.get("TELA")
    if not f:
        try:
            import json
            f = json.load(open(os.path.join(RAIZ_VIDEO, "falas.json"), encoding="utf-8")).get("tela")
        except (OSError, ValueError):
            f = None
    return "horizontal" if (f or "").lower().startswith("h") else "vertical"


FORMATO = _formato()
if FORMATO == "horizontal":
    W, H = 1920, 1080
    ZM = 0.62              # mundo (pensado em pé) visto mais de longe: cabe o boneco inteiro na altura de 1080
    ZMU = 0.75             # interface (pensada em pé) cabe inteira na altura de 1080
    # área onde texto pode ficar (margem de 5% pra TV e celular deitado)
    SEGURA = (96, 54, 1824, 1026)
else:
    W, H = 1080, 1920
    ZM = ZMU = 1.0
    # zona segura que vale pro TikTok E pro YouTube Shorts ao mesmo tempo (a mais apertada das duas):
    # topo 240 (barra de cima + corte 3:4 da capa no perfil), embaixo 500 (nome do perfil, descrição,
    # música e título do Shorts), direita 180 (curtir, comentar, compartilhar), esquerda 120.
    # Medidas do modelo oficial do TikTok (720x1280 escalado) e da interface do Shorts, dez/2026.
    SEGURA = (120, 240, 900, 1420)
CX, CY = W / 2, H / 2
S = 2                      # superamostragem
OUT = (42, 27, 61)         # contorno escuro de tudo
AQUI = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ contas
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(int(round(lerp(a, b, k))) for a, b in zip(c1, c2))


def hexa(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


class ease:
    lin = staticmethod(lambda k: k)
    inOut = staticmethod(lambda k: 2 * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 2 / 2)
    out = staticmethod(lambda k: 1 - (1 - k) ** 3)
    inQ = staticmethod(lambda k: k * k)

    @staticmethod
    def back(k, s=1.6):
        """Passa um pouco do ponto e volta (chegada com pulo)."""
        u = k - 1
        return 1 + u * u * ((s + 1) * u + s)

    @staticmethod
    def elastic(k):
        """Mola: chega, passa e balança até parar."""
        if k <= 0 or k >= 1:
            return clamp(k)
        return 1 - math.cos(k * 3.5 * math.pi) * math.exp(-6 * k)


def key(t, keys, e=ease.inOut):
    """Valor nas chaves [[t, v], ...] (v número ou lista), suavizado entre uma chave e a próxima."""
    i = bisect.bisect_right([c[0] for c in keys], t)
    if i == 0:
        return keys[0][1]
    if i >= len(keys):
        return keys[-1][1]
    (ta, va), (tb, vb) = keys[i - 1], keys[i]
    k = e(clamp((t - ta) / max(tb - ta, 1e-9)))
    if isinstance(va, (list, tuple)):
        return [a + (b - a) * k for a, b in zip(va, vb)]
    return va + (vb - va) * k


def squash(t, t0):
    """Chegada elástica: começa achatado, passa um pouco do tamanho e assenta em ~0,4 s."""
    d = t - t0
    if d < 0:
        return 0
    if d >= 0.4:
        return 1
    return 1 - 0.28 * math.cos(d * 20) * math.exp(-d * 9)


def pop_in(t, t0, dur=0.3):
    return 0 if t < t0 else ease.back(clamp((t - t0) / dur))


def hsh(n):
    """Número fixo entre 0 e 1 pra cada n (mesmo n, mesmo valor): sorteio sem estado."""
    x = int(round(n * 997)) & 0xFFFFFFFF
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
    return (x ^ (x >> 16)) / 4294967296


def jit(t, a, rate=12):
    return (hsh(math.floor(t * rate)) - 0.5) * a


# ------------------------------------------------------------------ formas (pontos)
def rr_pts(x, y, w, h, r, n=6):
    """Retângulo arredondado (canto de cima à esquerda em x,y) como polígono."""
    r = max(0.0, min(r, w / 2, h / 2))
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                       (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ell_pts(cx, cy, rx, ry, n=36, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def star_pts(x, y, r1, r2, n=5, rot=-math.pi / 2):
    return [(x + (r2 if i % 2 else r1) * math.cos(rot + i * math.pi / n),
             y + (r2 if i % 2 else r1) * math.sin(rot + i * math.pi / n)) for i in range(n * 2)]


def corta(pts, eixo, valor, maior):
    """Recorta um polígono por um semiplano (Sutherland-Hodgman)."""
    i = 0 if eixo == "x" else 1
    dentro = (lambda p: p[i] >= valor) if maior else (lambda p: p[i] <= valor)
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        ia, ib = dentro(a), dentro(b)
        if ia:
            out.append(a)
        if ia != ib:
            k = (valor - a[i]) / ((b[i] - a[i]) or 1e-9)
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out


def gira(pts, ox, oy, ang, sx=1.0, sy=1.0, tx=0.0, ty=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return [(tx + (px - ox) * sx * c - (py - oy) * sy * s, ty + (px - ox) * sx * s + (py - oy) * sy * c)
            for px, py in pts]


# ------------------------------------------------------------------ fontes
_fontes = {}
FONTES = {
    "titulo": [os.path.join(AQUI, "fonts", "LilitaOne-Regular.ttf"), "C:/Windows/Fonts/ariblk.ttf",
               "/System/Library/Fonts/Supplemental/Arial Black.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
}


def fonte(tam, nome="titulo"):
    k = (nome, int(tam))
    if k not in _fontes:
        for c in FONTES[nome]:
            if os.path.exists(c):
                _fontes[k] = ImageFont.truetype(c, int(tam))
                break
        else:
            _fontes[k] = ImageFont.load_default()
    return _fontes[k]


# ------------------------------------------------------------------ brilho (sprite)
_sprite = None


def _brilho_base():
    global _sprite
    if _sprite is None:
        import numpy as np
        n = 256
        yy, xx = np.mgrid[0:n, 0:n].astype("float32")
        r = np.sqrt((xx - n / 2 + 0.5) ** 2 + (yy - n / 2 + 0.5) ** 2) / (n / 2)
        a = np.exp(-(r * 2.2) ** 2) * (r < 1)
        _sprite = Image.fromarray((a * 255).astype("uint8"), "L")
    return _sprite


# ------------------------------------------------------------------ tela
class Tela:
    """Quadro (1080x1920 em pé ou 1920x1080 deitado) desenhado em 2x.
    Coordenadas sempre do mundo (pensado em pé); a câmera converte e, deitado, aplica ZM."""

    def __init__(self, fundo=(0, 0, 0)):
        self.img = Image.new("RGB", (W * S, H * S), fundo)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.cam(540, 960, 1.0)
        self.textos = []   # caixas de texto de interface (o medir.py confere a zona segura)
        self.rostos = []   # caixas dos rostos dos bonecos (o medir.py confere que nenhum texto cobre)
        self.leg_tam = []  # tamanho da legenda em pixels de tela (o medir.py confere o mínimo)
        self.convite = False  # o convite pra seguir/se inscrever foi desenhado neste quadro (ui.inscreva)

    # câmera: (cx, cy) do mundo vai pro centro da tela, com zoom z e tremida
    def cam(self, cx, cy, z, dx=0.0, dy=0.0, rot=0.0):
        self._c = (cx, cy, z * ZM, dx * ZM, dy * ZM, rot)

    def tela_fixa(self):
        """Interface: coordenadas de tela (pensadas em pé), sem câmera."""
        self._salvo = self._c
        self._c = (540, 960, ZMU, 0.0, 0.0, 0.0)

    def volta_camera(self):
        self._c = self._salvo

    def p(self, x, y):
        cx, cy, z, dx, dy, rot = self._c
        X, Y = (x - cx) * z, (y - cy) * z
        if rot:
            c, s = math.cos(rot), math.sin(rot)
            X, Y = X * c - Y * s, X * s + Y * c
        return ((X + CX + dx) * S, (Y + CY + dy) * S)

    def k(self, v):
        return v * self._c[2] * S

    def pts(self, pts):
        return [self.p(x, y) for x, y in pts]

    # primitivas
    def poly(self, pts, fill, lw=8, cor_linha=OUT):
        q = self.pts(pts)
        if len(q) < 3:
            return
        if fill is not None:
            self.d.polygon(q, fill=fill)
        if lw:
            self.d.line(q + [q[0]], fill=cor_linha, width=max(1, int(self.k(lw))), joint="curve")

    def forma(self, pts, fill, sombra=None, lw=8, lado="right", frac=0.26, caixa=None):
        """Forma chapada com uma sombra lisa num lado e contorno grosso (igual ao shape() do core.js)."""
        q = self.pts(pts)
        if len(q) < 3:
            return
        self.d.polygon(q, fill=fill)
        if sombra:
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            if lado == "right":
                sp = corta(pts, "x", x1 - (x1 - x0) * frac, True)
            elif lado == "left":
                sp = corta(pts, "x", x0 + (x1 - x0) * frac, False)
            else:
                sp = corta(pts, "y", y1 - (y1 - y0) * frac, True)
            if len(sp) >= 3:
                self.d.polygon(self.pts(sp), fill=sombra)
        if lw:
            self.d.line(q + [q[0]], fill=OUT, width=max(1, int(self.k(lw))), joint="curve")

    def caixa(self, x, y, w, h, r, fill, sombra=None, lw=8, lado="right", frac=0.26):
        self.forma(rr_pts(x, y, w, h, r), fill, sombra, lw, lado, frac)

    def circulo(self, x, y, r, fill, sombra=None, lw=8):
        self.forma(ell_pts(x, y, r, r), fill, sombra, lw)

    def elipse(self, x, y, rx, ry, fill, lw=0):
        self.forma(ell_pts(x, y, rx, ry), fill, None, lw)

    def linha(self, pts, w, cor=OUT):
        q = self.pts(pts)
        lw = max(1, int(self.k(w)))
        self.d.line(q, fill=cor, width=lw, joint="curve")
        r = lw / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=cor)

    def membro(self, a, b, w, fill, lw=8):
        """Braço/perna: cápsula com contorno."""
        self.linha([a, b], w + 2 * lw, OUT)
        self.linha([a, b], w, fill)

    def retangulo(self, x0, y0, x1, y1, fill):
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=fill)

    def degrade(self, x0, y0, x1, y1, cores, n=48):
        """Faixas horizontais de cor (degradê vertical). cores = [(pos, cor), ...]."""
        for i in range(n):
            v0, v1 = i / n, (i + 1) / n
            vm = (v0 + v1) / 2
            for (p0, c0), (p1, c1) in zip(cores, cores[1:]):
                if p0 <= vm <= p1:
                    cor = mix(c0, c1, (vm - p0) / ((p1 - p0) or 1))
                    break
            else:
                cor = cores[-1][1] if vm > cores[-1][0] else cores[0][1]
            self.retangulo(x0, lerp(y0, y1, v0) - 1, x1, lerp(y0, y1, v1) + 1, cor)

    def brilho(self, x, y, r, cor, alfa=1.0):
        """Mancha de luz suave (sprite gaussiano)."""
        X, Y = self.p(x, y)
        R = int(self.k(r))
        if R < 2 or alfa <= 0:
            return
        m = _brilho_base().resize((2 * R, 2 * R), Image.BILINEAR)
        if alfa < 1:
            m = m.point(lambda v: int(v * alfa))
        self.img.paste(Image.new("RGB", m.size, cor), (int(X - R), int(Y - R)), m)

    def texto(self, s, x, y, tam, fill, lw=0, cor_linha=OUT, ancora="mm", sombra=0, rot=0.0,
              escala=1.0, registrar=True):
        tam_px = max(4, int(self.k(tam * escala)))
        f = fonte(tam_px)
        X, Y = self.p(x, y)
        sw = int(self.k(lw * escala)) if lw else 0
        if rot:
            caixa = self.d.textbbox((0, 0), s, font=f, stroke_width=sw)
            w, h = caixa[2] - caixa[0] + 40, caixa[3] - caixa[1] + 40
            im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im)
            dd.text((w / 2, h / 2), s, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=cor_linha)
            im = im.rotate(-math.degrees(rot), resample=Image.BICUBIC, expand=True)
            self.img.paste(im, (int(X - im.width / 2), int(Y - im.height / 2)), im)
            bb = (X - im.width / 2, Y - im.height / 2, X + im.width / 2, Y + im.height / 2)
        else:
            if sombra:
                o = self.k(sombra)
                self.d.text((X, Y + o), s, font=f, fill=(20, 8, 40, 140), anchor=ancora,
                            stroke_width=sw, stroke_fill=(20, 8, 40, 140))
            self.d.text((X, Y), s, font=f, fill=fill, anchor=ancora, stroke_width=sw, stroke_fill=cor_linha)
            bb = self.d.textbbox((X, Y), s, font=f, anchor=ancora, stroke_width=sw)
        if registrar:
            self.textos.append([round(v / S) for v in bb])
        return bb

    def largura(self, s, tam):
        return fonte(int(tam * S)).getlength(s) / S

    def final(self):
        return self.img.reduce(S)
