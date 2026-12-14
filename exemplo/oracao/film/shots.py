"""shots: o roteiro virado em cenas. Cada cena começa numa fala (âncora do
timeline.json), então se a voz mudar de duração, tudo acompanha.

Pra um vídeo novo, troque só este arquivo
(e o elenco em rig.LOOKS / os cenários em sets.py, se precisar).

Cada cena: (início, fim, mundo, camera)
  mundo(tl, t, d)   desenha cenário e bonecos (d = segundos desde o início da cena)
  camera(t, d)      devolve (cx, cy, zoom)
Mais as listas: CARDS (DIA 1...), HITS (tremidas), POPS (eventos pro medir.py),
HUD (contador), SOM (efeitos) e MUSICA (onde a trilha corta).
"""
import math

import rig
import sets
import ui
from core import clamp, ease, key, lerp

CHAO = 1660


class Roteiro:
    def __init__(self, tl_json):
        self.L = {l["id"]: l for l in tl_json["lines"]}
        self.TE = tl_json["duration"] + 0.9          # fim da última fala + respiro pro CTA
        A, E = self.A, self.E
        mid4 = A(4) + (E(4) - A(4)) * 0.52           # "...e você ora um minuto"
        mid7 = A(7) + (E(7) - A(7)) * 0.5
        mid10 = A(10) + (E(10) - A(10)) * 0.5
        mid12 = A(12) + (E(12) - A(12)) * 0.45         # "Agora ele é que espera..."
        mid24 = A(24) + (E(24) - A(24)) * 0.5          # "...e você para, respira e ora"
        self.marcos = dict(mid4=mid4, mid7=mid7, mid10=mid10, mid12=mid12, mid24=mid24)
        b14 = (E(14) - A(14)) / 3
        self.cenas = [
            (0, A(2), self.s_quarto_inicio, lambda t, d: (lerp(520, 640, ease.inOut(clamp(d / 2.8))), 1180, lerp(1.0, 1.22, ease.inOut(clamp(d / 2.8))))),
            (A(2), A(20), self.s_ora_perto, lambda t, d: (440, 1160 - 20 * d, 1.55 + 0.05 * d)),
            (A(20), A(3), self.s_regra, lambda t, d: (540, lerp(1250, 1100, ease.inOut(clamp(d / 3))), lerp(1.3, 1.0, ease.inOut(clamp(d / 3))))),
            (A(3), mid4, self.s_celular_chama, lambda t, d: (540, 960, 1.0 + 0.04 * d)),
            (mid4, A(21), self.s_ora_ignora, lambda t, d: (500, 1200, 1.15 + 0.03 * d)),
            (A(21), A(6), self.s_notif_espera, lambda t, d: (lerp(820, 700, ease.inOut(clamp(d / 2))), 1120, lerp(1.6, 1.25, ease.inOut(clamp(d / 3))))),
            (A(6), mid7, self.s_chefe_grita, lambda t, d: (560, 1180, 1.05 + 0.05 * d)),
            (mid7, A(8), self.s_voce_calmo, lambda t, d: (330, 1150, 1.45 + 0.04 * d)),
            (A(8), A(9), self.s_chefe_ue, lambda t, d: (760, 1080, 1.7)),
            (A(9), mid10, self.s_conta, lambda t, d: (440, 1170, 1.2 + 0.05 * d)),
            (mid10, A(23), self.s_entrega, lambda t, d: (480, 1050 - 40 * d, 1.1)),
            (A(23), mid24, self.s_cansado, lambda t, d: (420, 1180, 1.25 + 0.05 * d)),
            (mid24, A(11), self.s_ora_tarde, lambda t, d: (420, 1150 - 15 * d, 1.35 + 0.04 * d)),
            (A(11), mid12, self.s_dia5, lambda t, d: (500, 1230, 1.1 + 0.04 * d)),
            (mid12, A(13), self.s_celular_espera, lambda t, d: (lerp(760, 640, ease.inOut(clamp(d / 2.5))), 1150, lerp(1.7, 1.2, ease.inOut(clamp(d / 2.5))))),
            (A(13), A(14), self.s_toca, lambda t, d: (lerp(600, 900, ease.inOut(clamp(d / 1.2))), lerp(1200, 1180, clamp(d)), lerp(1.1, 2.4, ease.inOut(clamp(d / 1.4))))),
            (A(14), A(14) + b14, self.s_corte_chefe, lambda t, d: (540, 1080, 1.25 + 0.15 * d)),
            (A(14) + b14, A(14) + 2 * b14, self.s_corte_voce, lambda t, d: (540, 1100, 1.35 + 0.15 * d)),
            (A(14) + 2 * b14, A(15), self.s_corte_festa, lambda t, d: (540, 1080, 1.1)),
            (A(15), A(26), self.s_gracas, lambda t, d: (540, 1150, 1.05 + 0.04 * d)),
            (A(26), A(16), self.s_mudou, lambda t, d: (540, lerp(1150, 1050, ease.inOut(clamp(d / 3))), lerp(1.0, 1.25, ease.inOut(clamp(d / 3))))),
            (A(16), A(18), self.s_celular_ora, lambda t, d: (lerp(900, 560, ease.inOut(clamp(d / 0.7))), lerp(1180, 1050, ease.inOut(clamp(d / 0.7))), lerp(2.2, 1.0, ease.inOut(clamp(d / 0.7))))),
            (A(18), A(19), self.s_pera, lambda t, d: (440, 1120, 1.9)),
            (A(19), self.TE + 5, self.s_final, lambda t, d: (540, 1130, 1.0)),
        ]
        self.CARDS = [(A(3), "DIA 1"), (A(6), "DIA 2"), (A(9), "DIA 3"), (A(23), "DIA 4"), (A(11), "DIA 5")]
        self.HITS = [(A(6) + 0.35, 1.0), (A(8), 0.8), (A(14), 1.2), (A(14) + b14, 1.0), (A(14) + 2 * b14, 1.0),
                     (A(18), 0.6), (A(13) + 0.6, 0.5)]
        self.SOM = ([("pop", t) for t, _ in self.CARDS] + [("vibra", A(3) + 0.25), ("vibra", A(13) + 0.3),
                    ("grito", A(6) + 0.35), ("boing", A(8)), ("tchan", A(14)), ("whoosh", A(14) + b14),
                    ("whoosh", A(14) + 2 * b14), ("confete", A(15)), ("sino", mid4), ("sino", A(11) + 0.4),
                    ("brilho", mid10), ("risada", A(18)), ("brilho", A(20) + 0.3), ("vibra", A(21) + 0.2), ("sino", mid24),
                    ("brilho", A(25)), ("vibra", mid12 + 0.2), ("brilho", A(26)), ("sino", A(26) + 1.4), ("pop", A(19)), ("rebobina", self.TE)])
        self.MUSICA = [(0, "calma"), (A(13), "suspense"), (A(14), "festa"), (A(16), "calma")]
        self.NOTIF = [("Grupo da família (12)", (93, 200, 120)), ("Promoção imperdível!", (255, 81, 101)),
                      ("Vídeo novo pra você", (255, 60, 60)), ("Mensagem do chefe", (79, 140, 255)),
                      ("+26 notificações", (162, 107, 224))]
        self.POPS = sorted(set([c[0] for c in self.cenas] + [t for t, _ in self.CARDS] + [t for t, _ in self.HITS] +
                               [t for _, t in self.SOM] + [A(3) + 0.25 + i * 0.16 for i in range(5)] +
                               [A(16) + 0.7, A(17), A(5), A(15) + 0.3, A(20) + 1.8, A(21) + 1.6, A(24) + 1.2,
                                mid12 + 1.5, A(26) + 2.2]))

    def A(self, i):
        return self.L[i]["start"]

    def E(self, i):
        return self.L[i]["end"]

    def falando(self, quem, t):
        return any(l["quem"] == quem and l["start"] <= t <= l["end"] for l in self.L.values())

    def P(self, t, **kw):
        p = dict(t=t, s=1.0, olhos="normal", boca="sorriso", maos="baixo")
        p.update(kw)
        p["fala"] = self.falando(p.get("quem", "voce"), t)
        voz = getattr(self, "voz", None)               # o film.py liga (fala.Voz)
        if voz is not None and voz.modo == "dialogo" and "abre" not in kw:
            p["abre"] = voz.abre(p.get("quem", "voce"), t)
        return p

    # ---------------------------------------------------------- HUD (contador)
    def hud(self, t):
        A, E, m = self.A, self.E, self.marcos
        if t < m["mid4"] or t > self.A(13):
            return None
        passos = ((A(5), 1), (A(8), 2), (E(10), 3), (A(25), 4), (A(11) + 0.4, 5))
        v = max([n for tt, n in passos if t >= tt] or [0])
        bumps = [tt for tt, _ in passos if t >= tt]
        return {"t0": m["mid4"], "rotulo": "MINUTOS COM DEUS", "valor": v, "icone": "+",
                "bump": bumps[-1] if bumps else -9,
                "mais": [(tt, "+1", ui.VERDE) for i, tt in enumerate(bumps)]}

    # ---------------------------------------------------------- cenas
    def s_quarto_inicio(self, tl, t, d):
        sets.quarto(tl, t, luz=0.35 + 0.65 * ease.inOut(clamp(d / 2.6)))
        alcanca = ease.out(clamp(d / 0.8))
        para = clamp((d - 1.5) / 0.4)
        rig.desenha(tl, self.P(t, quem="voce", x=560 - 30 * alcanca * (1 - para), y=CHAO + 80, s=1.35,
                               maos="aponta" if para < 1 else "orando", olhos="normal" if para < 0.5 else "enorme",
                               boca="o" if 0.5 < para else "sorriso", sq=1 - 0.05 * math.sin(d * 6) * (1 - para)))
        if para > 0:
            ui.brilho_estrela(tl, 900, 1150, 1.4, self.A(1) + 1.6, t)

    def s_ora_perto(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=440, y=CHAO, s=1.35, maos="orando", olhos="fechado",
                               boca="sorriso", aureola=d > 0.4, corado=True))
        tl.brilho(440, 1000, 260 * clamp(d / 0.8), (255, 240, 180), 0.5)

    def s_regra(self, tl, t, d):
        sets.ceu_de_luz(tl, t, 0.9)
        k = ease.back(clamp((d - 0.3) / 0.4))
        tl.texto("1", 540, 620, 260 * k, (255, 210, 63), lw=16, registrar=False)
        rig.desenha(tl, self.P(t, quem="voce", x=540, y=1720, s=1.35, maos="cima" if d > 1.2 else "aponta",
                               olhos="feliz", boca="sorriso", aureola=d > 2.0))

    def s_notif_espera(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=260, y=CHAO, s=1.0, maos="orando", olhos="fechado",
                               boca="sorriso", aureola=True, pernas="ajoelhado"))
        rig.celular(tl, 760, 1120, 0.9, t, olhos="enorme" if d < 1.6 else "espiral", boca="triste",
                    vibra=0.4 if d < 1.6 else 0, notif=30)

    def s_cansado(self, tl, t, d):
        sets.escritorio(tl, t)
        rig.desenha(tl, self.P(t, quem="voce", x=420, y=CHAO, s=1.25, maos="baixo", olhos="fechado",
                               boca="triste", suor=True, sq=1 - 0.04 * math.sin(d * 3)))
        tl.texto("Z", 600 + 30 * math.sin(t * 3), 800 - 60 * (d % 1.2), 90, (162, 107, 224), lw=10, registrar=False)

    def s_ora_tarde(self, tl, t, d):
        sets.escritorio(tl, t)
        sets.raios(tl, 420, 300, 12, 1300, t, (255, 250, 210, int(60 * clamp(d / 0.8))), 0.08, 0.1)
        rig.desenha(tl, self.P(t, quem="voce", x=420, y=CHAO, s=1.3, maos="orando", olhos="fechado",
                               boca="sorriso", aureola=d > 1.0, corado=d > 1.5))
        tl.brilho(420, 1050, 240 * clamp(d / 1.0), (255, 240, 180), 0.45)

    def s_celular_espera(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=280, y=CHAO, s=1.05, maos="orando", olhos="fechado",
                               boca="sorriso", pernas="ajoelhado", aureola=True))
        rig.celular(tl, 760, 1150, 0.75, t, olhos="normal", boca="reta", notif=1,
                    maos=[(700, 1020), (820, 1020)], pernas=True)
        tl.texto("...", 760, 820, 110 * ease.back(clamp(d / 0.4)), (255, 255, 255), lw=10, registrar=False)

    def s_mudou(self, tl, t, d):
        sets.ceu_de_luz(tl, t, 1.0)
        sets.raios(tl, 540, 500, 16, 1500, t, (255, 245, 200, int(70 * clamp(d / 0.8))), 0.06, 0.12)
        rig.desenha(tl, self.P(t, quem="voce", x=540, y=1720, s=1.4, maos="orando", olhos="fechado",
                               boca="sorriso", aureola=True, corado=True))

    def s_celular_chama(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0, celular_mesa=False)
        rig.desenha(tl, self.P(t, quem="voce", x=210, y=CHAO + 60, s=1.0, maos="cintura", olhos="normal", flip=1))
        n = min(30, int(max(0, d - 0.2) * 22))
        rig.celular(tl, 640, 1080, 1.25, t, olhos="enorme" if d > 0.4 else "normal", boca="grito" if d > 0.4 else "aberta",
                    vibra=0.8 if d > 0.25 else 0, maos=[(470, 860 - 40 * math.sin(t * 20)), (820, 860 + 40 * math.sin(t * 20))],
                    notif=n, pernas=True)

    def s_ora_ignora(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.celular(tl, 880, 1150, 0.35, t, olhos="espiral", boca="triste", vibra=0.6, notif=30)
        rig.desenha(tl, self.P(t, quem="voce", x=430, y=CHAO, s=1.25, maos="orando", olhos="fechado",
                               boca="sorriso", aureola=True, pernas="ajoelhado"))

    def s_chefe_grita(self, tl, t, d):
        sets.escritorio(tl, t)
        rig.desenha(tl, self.P(t, quem="voce", x=300, y=CHAO, s=1.05, maos="orando", olhos="feliz", boca="sorriso"))
        rig.desenha(tl, self.P(t, quem="chefe", x=780, y=CHAO, s=1.2, flip=-1, maos="grita", olhos="normal",
                               sobr="brava", boca="grito", fala=True, suor=True, sq=1 + 0.06 * math.sin(d * 18)))

    def s_voce_calmo(self, tl, t, d):
        sets.escritorio(tl, t)
        rig.desenha(tl, self.P(t, quem="chefe", x=820, y=CHAO, s=1.2, flip=-1, maos="cintura", sobr="brava", boca="reta"))
        rig.desenha(tl, self.P(t, quem="voce", x=320, y=CHAO, s=1.1, maos="baixo", olhos="feliz", boca="sorriso"))
        tl.brilho(320, 1150, 200, (190, 230, 255), 0.35)

    def s_chefe_ue(self, tl, t, d):
        sets.escritorio(tl, t)
        rig.desenha(tl, self.P(t, quem="chefe", x=780, y=CHAO, s=1.2, flip=-1, maos="baixo", olhos="enorme",
                               sobr="alta", boca="o", sq=1 + 0.12 * math.exp(-d * 8)))
        tl.texto("?", 900 + 20 * math.sin(t * 8), 760, 160 * ease.back(clamp(d / 0.25)), (255, 210, 63), lw=12, registrar=False)

    def s_conta(self, tl, t, d):
        sets.cozinha(tl, t)
        rig.desenha(tl, self.P(t, quem="voce", x=430, y=CHAO, s=1.25, maos="celular", prop="conta",
                               olhos="enorme" if d > 0.3 else "normal", boca="o", suor=d > 0.3))
        tl.texto("R$", 640, 820 - 30 * d, 110 * ease.back(clamp(d / 0.3)), (255, 81, 101), lw=12, registrar=False)

    def s_entrega(self, tl, t, d):
        sets.cozinha(tl, t)
        sets.raios(tl, 480, 300, 14, 1400, t, (255, 250, 210, int(70 * clamp(d / 0.6))), 0.08, 0.1)
        sobe = ease.inOut(clamp(d / 1.6))
        tl.caixa(560 - 60, 760 - 520 * sobe, 120, 150, 12, (255, 255, 255), (230, 230, 240), 7)
        tl.texto("CONTA", 560, 800 - 520 * sobe, 30, (255, 81, 101), registrar=False)
        rig.desenha(tl, self.P(t, quem="voce", x=430, y=CHAO, s=1.25, maos="cima", olhos="fechado", boca="sorriso", aureola=d > 0.8))

    def s_dia5(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=420, y=CHAO, s=1.25, maos="orando", olhos="fechado",
                               boca="sorriso", pernas="ajoelhado", aureola=True))

    def s_toca(self, tl, t, d):
        sets.quarto(tl, t, luz=0.8)
        rig.desenha(tl, self.P(t, quem="voce", x=420, y=CHAO, s=1.25, maos="orando", olhos="normal" if d > 0.5 else "fechado",
                               boca="o" if d > 0.5 else "sorriso", pernas="ajoelhado", flip=1))
        rig.celular(tl, 915, 1140, 0.32, t, olhos="enorme", boca="aberta", vibra=1.0 if d > 0.3 else 0, notif=1)

    def s_corte_chefe(self, tl, t, d):
        sets.explosao(tl, t, (255, 196, 40), (255, 150, 40))
        rig.desenha(tl, self.P(t, quem="chefe", x=540, y=1700, s=1.5, maos="cima", olhos="feliz", boca="riso", prop="trofeu",
                               sq=1 + 0.1 * math.exp(-d * 10)))

    def s_corte_voce(self, tl, t, d):
        sets.explosao(tl, t, (93, 200, 255), (60, 150, 240))
        rig.desenha(tl, self.P(t, quem="voce", x=540, y=1720, s=1.55, maos="cima", olhos="estrela", boca="aberta",
                               sq=1 + 0.1 * math.exp(-d * 10)))

    def s_corte_festa(self, tl, t, d):
        sets.explosao(tl, t, (255, 90, 150), (240, 60, 120))
        rig.desenha(tl, self.P(t, quem="voce", x=360, y=1720, s=1.2, maos="cima", olhos="feliz", boca="riso"))
        rig.desenha(tl, self.P(t, quem="chefe", x=760, y=1720, s=1.2, flip=-1, maos="cima", olhos="feliz", boca="riso"))

    def s_gracas(self, tl, t, d):
        sets.ceu_de_luz(tl, t, 1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=540, y=1700, s=1.4, maos="cima", olhos="feliz", boca="riso",
                               aureola=True, sq=1 + 0.05 * math.sin(d * 10)))

    def s_celular_ora(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0, celular_mesa=False)
        k = ease.back(clamp((d - 0.6) / 0.4))
        rig.celular(tl, 600, 1120, 0.4 + 0.75 * k, t, olhos="fechado", boca="sorriso", aureola=k > 0.5,
                    maos=[(600 - 30 * k, 980 - 20 * k), (600 + 30 * k, 980 - 20 * k)] if k > 0.2 else None,
                    pernas=k > 0.2, ajoelhado=True)

    def s_pera(self, tl, t, d):
        sets.quarto(tl, t, luz=1.0)
        rig.desenha(tl, self.P(t, quem="voce", x=440, y=CHAO, s=1.35, maos="cintura", olhos="enorme", boca="o",
                               suor=True, sobr="alta", sq=1 + 0.1 * math.exp(-d * 9)))

    def s_final(self, tl, t, d):
        sets.ceu_de_luz(tl, t, 0.8)
        rig.desenha(tl, self.P(t, quem="voce", x=320, y=1640, s=1.1, maos="orando", olhos="fechado", boca="sorriso", aureola=True))
        rig.celular(tl, 760, 1420, 0.7, t, olhos="fechado", boca="sorriso", aureola=True,
                    maos=[(730, 1300), (790, 1300)], pernas=True, ajoelhado=True)

    # ---------------------------------------------------------- interface por cima
    def interface(self, tl, t):
        for t0, txt in self.CARDS:
            ui.dia(tl, t, txt, t0)
        ui.hud(tl, t, self.hud(t))
        if self.A(3) + 0.25 <= t < self.marcos["mid4"]:
            ui.notificacoes(tl, t, self.A(3) + 0.25, self.NOTIF, y0=480)
        ui.aviso(tl, t, self.A(13) + 0.5, 1.6, "CHEFE LIGANDO", ui.VERDE, "!")
        ui.aviso(tl, t, self.A(6) + 0.35, 1.2, "CHEFE BRAVO", ui.VERMELHO, "!")
        ui.confete(tl, t, self.A(14) + 2 * (self.E(14) - self.A(14)) / 3)
        ui.confete(tl, t, self.A(15), n=70, cy=600)
        # o balão do CTA some antes da emenda e não volta na rebobinada (o loop fecha limpo na capa)
        if t >= self.A(19) + 0.2 and not getattr(self, "rebobinando", False):
            ui.chamada(tl, t, self.A(19) + 0.2, "AMÉM", fim=self.TE)
