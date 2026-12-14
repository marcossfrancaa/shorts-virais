"""film: seek(t) -> quadro pronto (cena + câmera + tremida + interface + legenda).

O render pede o quadro de
cada instante e o film monta. Depois do fim, volta a fita até o quadro 0
(loop: quem assiste de novo nem percebe onde acabou).
"""
import json
import math
import os

import fala
import rig
import ui
from core import Tela, clamp, ease
from shots import Roteiro

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REBOBINA = 0.55


class Filme:
    def __init__(self, timeline=None):
        tl_json = json.load(open(timeline or os.path.join(RAIZ, "voz", "timeline.json"), encoding="utf-8"))
        falas = os.path.join(RAIZ, "falas.json")
        cfg = json.load(open(falas, encoding="utf-8")) if os.path.exists(falas) else {}
        # elenco fixo do canal (opcional, "elenco" no falas.json): aparência, cor e nome de cada personagem
        import sys
        sys.path.insert(0, os.path.join(RAIZ, "tools"))
        import elenco
        el = elenco.carrega(cfg, RAIZ)
        elenco.aplica_vozes(cfg, el)
        rig.LOOKS.update(elenco.looks(el, rig.LOOKS["voce"]))
        rig.BICHOS.update(elenco.bichos(el))      # cachorro, gato: desenhados por rig.bicho
        # "modo": "narrado" (padrão) ou "dialogo" (os personagens conversam; boca no volume
        # da voz e legenda na cor de cada um). Veja fala.py.
        self.modo = cfg.get("modo", "narrado")
        self.r = Roteiro(tl_json)
        self.r.voz = fala.Voz(tl_json, self.modo, os.path.join(RAIZ, "voz", "voice.wav"))
        cores = ui.cores_dialogo(cfg) if self.modo == "dialogo" else None
        self.blocos = ui.blocos(tl_json, cores)
        self.TE = self.r.TE
        # "formato": "longo" no falas.json (vídeo longo, 3 a 12 min): termina numa tela final, sem voltar a fita;
        # a capa vira thumbnail separada (render/thumb.jpg), feita do quadro em r.THUMB_T com o texto da capa
        self.longo = cfg.get("formato") == "longo"
        self.DUR = self.TE + (0.0 if self.longo else REBOBINA)
        # texto da capa (primeiro quadro): "capa" no falas.json; sem isso, o título do vídeo
        self.capa = cfg.get("capa") or cfg.get("titulo", "")
        # convite curto pra seguir/se inscrever perto do fim (regra geral, Short e longo); veja ui.convite_cfg
        fim_fala = tl_json["lines"][-1]["end"] if tl_json.get("lines") else self.TE
        self.convite = ui.convite_cfg(cfg, self.longo, self.TE, fim_fala)

    def tremida(self, t):
        dx = dy = 0.0
        for t0, forca in self.r.HITS:
            d = t - t0
            if 0 <= d < 0.45:
                a = 34 * forca * math.exp(-d * 9)
                dx += a * math.sin(d * 70)
                dy += a * 0.6 * math.cos(d * 55)
        return dx, dy

    def cena(self, t):
        for c in self.r.cenas:
            if c[0] <= t < c[1]:
                return c
        return self.r.cenas[-1]

    def seek(self, t, thumb=False):
        rebob = None
        if t >= self.TE and not self.longo:                       # volta a fita até o começo
            k = clamp((t - self.TE) / (REBOBINA - 0.05))
            rebob = k
            t = self.TE * (1 - ease.inOut(k))
        self.r.rebobinando = rebob is not None     # o roteiro esconde o balão do CTA na volta
        tl = Tela()
        t0, t1, mundo, camera = self.cena(t)
        d = t - t0
        cx, cy, z = camera(t, d)
        dx, dy = self.tremida(t)
        tl.cam(cx, cy, z, dx, dy)
        mundo(tl, t, d)
        tl.tela_fixa()
        self.r.interface(tl, t)
        if thumb:                              # thumbnail do vídeo longo: quadro escolhido + texto da capa
            ui.capa(tl, 0.0, self.capa)
            return tl
        if not self.longo:
            ui.capa(tl, t, self.capa)            # na volta da fita ela reaparece: o loop fecha na capa
        if rebob is None:
            ui.inscreva(tl, t, self.convite)     # some antes da emenda: não aparece na volta da fita
            ui.legendas(tl, t, self.blocos)
        if rebob is not None:
            ui.rebobina(tl, rebob)
        return tl

    def quadro(self, t):
        img = self.seek(t).final()
        filtro = getattr(self.r, "filtro", None)     # ex.: "lembranca" (flashback em sépia) num trecho
        nome = filtro(t) if filtro else None
        if nome:
            img = ui.filtro(img, nome)
        return img

    def thumb(self):
        """Thumbnail (vídeo longo): o quadro em r.THUMB_T, sem legenda, com o texto da capa por cima."""
        return self.seek(getattr(self.r, "THUMB_T", 0.0), thumb=True).final()


if __name__ == "__main__":
    import sys
    f = Filme()
    t = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    f.quadro(t).save(f"/tmp/q_{t:.2f}.png")
    print("ok", f.DUR)
