"""Elenco fixo do canal (opcional).

Canal com personagens que voltam em todo vídeo: o elenco fica num arquivo JSON do canal, FORA do
repositório da skill (ele é seu, não sobe no GitHub). Cada vídeo aponta pra ele com "elenco" no
falas.json (ou ELENCO=caminho no .env). A história, as falas e as cenas mudam a cada vídeo; o que
fica igual é quem aparece: nome, aparência, cores, voz e jeito de falar.

Sem "elenco", nada muda: cada vídeo cria os personagens dele, como sempre.
Formato: referencias/elenco.md.
"""
import json
import os


def caminho(cfg, raiz):
    arq = cfg.get("elenco") or os.environ.get("ELENCO")
    if not arq:
        return None
    arq = os.path.expanduser(arq)
    return arq if os.path.isabs(arq) else os.path.normpath(os.path.join(raiz, arq))


def carrega(cfg, raiz):
    """Lê o elenco do canal (ou None se o vídeo não usa elenco)."""
    arq = caminho(cfg, raiz)
    if not arq:
        return None
    if not os.path.exists(arq):
        raise SystemExit(f"Elenco não encontrado: {arq}\nConfira o \"elenco\" no falas.json (ou ELENCO no .env).")
    el = json.load(open(arq, encoding="utf-8"))
    el["_pasta"] = os.path.dirname(arq)
    return el


def _rgb(v):
    if isinstance(v, str):
        v = v.lstrip("#")
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(x) for x in v)


def _sombra(c):
    return tuple(int(x * 0.85) for x in c)


def aplica_vozes(cfg, el):
    """Põe em cfg["vozes"] a voz de cada personagem do elenco. O que o falas.json já define manda.

    No elenco cada personagem tem uma voz por motor ("vozes": {"kokoro": {...}, "eleven": {...},
    "chatterbox": {...}}). Usa o motor de "motor_elenco" no falas.json, ou "motor" do elenco, ou o
    primeiro que o personagem tiver; com Kokoro guardado, ele vira a voz reserva."""
    if not el:
        return cfg
    pref = cfg.get("motor_elenco") or el.get("motor") or "kokoro"
    vozes = cfg.setdefault("vozes", {})
    for quem, p in el.get("personagens", {}).items():
        vs = p.get("vozes") or {}
        if quem not in vozes and vs:
            motor = pref if pref in vs else next(iter(vs))
            v = dict(vs[motor], motor=motor)
            if motor != "kokoro" and "kokoro" in vs:
                v.setdefault("reserva", dict(vs["kokoro"], motor="kokoro"))
            vozes[quem] = v
        if quem in vozes:
            if p.get("nome"):                       # o narrador fica sem nome (não aparece em cima da legenda)
                vozes[quem].setdefault("nome", p["nome"])
            if p.get("cor"):
                vozes[quem].setdefault("cor", p["cor"])
    return cfg


def looks(el, base):
    """Aparência de cada personagem pro rig.LOOKS (cartoon desenhado em código).
    base = o visual padrão (rig.LOOKS["voce"]), usado no que o elenco não disser."""
    out = {}
    for quem, p in (el or {}).get("personagens", {}).items():
        a = p.get("aparencia") or {}
        lk = dict(base)
        for k in ("pele", "camisa", "calca", "sapato", "cabelo"):
            if k in a:
                lk[k] = _rgb(a[k])
        for k in ("pele", "camisa", "calca"):
            if k in a or k + "S" in a:
                lk[k + "S"] = _rgb(a[k + "S"]) if k + "S" in a else _sombra(lk[k])
        lk["estilo"] = a.get("estilo", lk.get("estilo", "curto"))
        lk.pop("gravata", None)
        lk.pop("bigode", None)
        if a.get("gravata"):
            lk["gravata"] = _rgb(a["gravata"])
        if a.get("bigode"):
            lk["bigode"] = True
        out[quem] = lk
    return out


def bichos(el):
    """Bichos do elenco (aparencia.tipo = "cachorro" ou "gato") pro rig.BICHOS, desenhados por rig.bicho."""
    out = {}
    for quem, p in (el or {}).get("personagens", {}).items():
        a = p.get("aparencia") or {}
        if a.get("tipo") in ("cachorro", "gato"):
            out[quem] = {k: (v if k == "tipo" or v is None else _rgb(v)) for k, v in a.items()
                         if k == "tipo" or v is None or isinstance(v, (str, list, tuple))}   # null = sem (ex. coleira)
    return out
