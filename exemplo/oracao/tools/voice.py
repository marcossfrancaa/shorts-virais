#!/usr/bin/env python3
"""Gera a voz de cada fala (falas.json) e monta voz/voice.wav + voz/timeline.json.

Uma tomada por fala, pausas encurtadas,
todo mundo no mesmo volume do narrador e o tempo de cada palavra salvo pra
legenda e animação.

Motores por personagem (em "vozes" do falas.json):
  eleven   ElevenLabs com a SUA chave (.env). Usa /with-timestamps, então os
           tempos das palavras vêm prontos. Modelo eleven_v3 aceita marcações
           de emoção na fala, tipo [softly], [warm], [whispering]. Em outros
           modelos as marcações são tiradas.
  kokoro   Grátis, roda no PC (Kokoro-82M, Apache 2.0, pode monetizar).
           Vozes pt-BR: pm_alex, pm_santa (homens), pf_dora (mulher).
  edge     edge-tts (Microsoft, pela internet). Só pra testar: não é serviço oficial.
  chatterbox  Grátis, roda no PC e CLONA a voz de quem usa a partir de uma amostra
           curta (10 a 20 s, só a pessoa falando, sem música). Chatterbox
           Multilingual da Resemble AI, licença MIT (pode monetizar), 23 idiomas
           (pt, en, es, fr, it, de, hi, ja, zh, ko, ru, ar...). Emoção por fala:
           "emocao" (0,25 calma a 1,0 intensa) e "ritmo" (0,3 mais devagar).
           Amostra em "amostra" na voz ou CHATTERBOX_AMOSTRA no .env; fica no PC
           da pessoa e nunca sobe pro GitHub.
  Se faltar a chave da ElevenLabs (ou o Chatterbox não estiver instalado) e a voz
  tiver "reserva", usa a reserva (grátis).
  "tom" (semitons) muda o tom da voz sem mudar a duração, pra diferenciar personagens.

  arquivo  Usa um áudio pronto em voz/linhas/<quem>_<id>.mp3 (ou .wav), com
           <quem>_<id>.json opcional no formato de alinhamento da ElevenLabs.

Uso: python tools/voice.py            (gera tudo)
     python tools/voice.py --reusar   (não gera de novo as falas que já existem)
"""
import argparse, asyncio, base64, json, os, re, subprocess, sys, urllib.request, wave

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.dirname(os.path.dirname(RAIZ))
OUT = os.path.join(RAIZ, "voz")
LINHAS = os.path.join(OUT, "linhas")
SR = 48000
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
KOKORO_ARQS = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]

LINGUA_GERAL = "pt"


def carregar_env():
    for pasta in (RAIZ, SKILL):
        c = os.path.join(pasta, ".env")
        if os.path.exists(c):
            for ln in open(c, encoding="utf-8"):
                ln = ln.strip()
                if ln and not ln.startswith("#") and "=" in ln:
                    k, v = ln.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"'))


def sem_tags(txt):
    return re.sub(r"\s*\[[^\]]*\]\s*", " ", txt).strip()


def palavras(txt):
    return [w for w in sem_tags(txt).replace("...", " ").split() if any(c.isalnum() for c in w)]


def ler_audio(arq):
    """Qualquer formato -> float32 mono 48 kHz (via ffmpeg)."""
    bruto = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", arq, "-ac", "1", "-ar", str(SR),
                            "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.int16).astype(np.float32) / 32768


def rms_db(x):
    """Volume médio (dB) só das partes com som; o silêncio abaixo de -40 dB não conta."""
    alto = np.abs(x) >= 0.01
    if not alto.any():
        return -99.0
    return 10 * np.log10(float(np.mean(np.square(x[alto]))) + 1e-18)


def fade(x, n=int(0.006 * SR)):
    """Entrada e saída de 6 ms, pra não estalar nos cortes."""
    if len(x) < 2:
        return x.copy()
    pos = np.arange(len(x))
    rampa = np.minimum(np.minimum(pos, len(x) - 1 - pos) / max(1, min(n, len(x) // 2)), 1.0)
    return (x * rampa).astype(x.dtype)


def grava_wav(caminho, y):
    """float -1..1 -> wav mono 16 bits."""
    pcm = np.round(np.clip(y, -1, 1) * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w:
        w.setparams((1, 2, SR, len(pcm), "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())


def tom(x, semitons):
    f = 2 ** (semitons / 12)
    bruto = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                            "-af", f"asetrate={SR * f:.0f},aresample={SR},atempo={1 / f:.5f}", "-f", "f32le", "-"],
                           input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32).copy()


# ------------------------------------------------------------------ motores
def eleven(linha, cfg, base):
    chave = os.environ.get("ELEVENLABS_API_KEY") or sys.exit(
        "Falta ELEVENLABS_API_KEY no .env (veja .env.exemplo).")
    voz = cfg.get("voice_id") or os.environ.get(cfg.get("voice_id_env", "ELEVENLABS_VOICE_ID")) or sys.exit(
        "Falta o ID da voz: ELEVENLABS_VOICE_ID no .env")
    modelo = cfg.get("modelo", "eleven_multilingual_v2")
    texto = linha["fala"] if modelo.startswith("eleven_v3") else sem_tags(linha["fala"])
    corpo = {"text": texto, "model_id": modelo, "language_code": lingua_2(cfg)}
    if cfg.get("ajustes"):
        corpo["voice_settings"] = cfg["ajustes"]
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(), method="POST",
        headers={"xi-api-key": chave, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        resp = json.load(r)
    open(base + ".mp3", "wb").write(base64.b64decode(resp["audio_base64"]))
    json.dump(resp.get("alignment") or {}, open(base + ".json", "w"), ensure_ascii=False)
    return base + ".mp3"


_kokoro = None

# Kokoro: o idioma da leitura segue o do roteiro ("lingua" no falas.json). Antes ficava
# fixo em pt-br e um roteiro em inglês saía com pronúncia de português.
KOKORO_IDIOMAS = {"pt": "pt-br", "en": "en-us", "es": "es", "fr": "fr-fr", "it": "it",
                  "hi": "hi", "ja": "ja", "zh": "cmn"}
KOKORO_PREFIXO = {"p": "pt-br", "a": "en-us", "b": "en-gb", "e": "es", "f": "fr-fr", "i": "it",
                  "h": "hi", "j": "ja", "z": "cmn"}            # pm_alex = português, am_adam = inglês...


_avisou = set()


def kokoro_idioma(lingua, voz):
    """Idioma da Kokoro pra uma fala: o do roteiro; sem isso, o da voz escolhida."""
    lg = (lingua or "").lower().replace("_", "-")
    if lg in set(KOKORO_IDIOMAS.values()) | set(KOKORO_PREFIXO.values()):
        return lg
    lg = KOKORO_IDIOMAS.get(lg.split("-")[0])
    pela_voz = KOKORO_PREFIXO.get((voz or "p")[0])
    if lg and pela_voz and lg[:2] != pela_voz[:2] and voz not in _avisou:
        _avisou.add(voz)
        print(f"AVISO: a voz {voz} é de outro idioma ({pela_voz}) e o roteiro é {lg}; "
              f"troque por uma voz do idioma (ex.: am_adam/af_heart em inglês, pm_alex em português).")
    return lg or pela_voz or "pt-br"


def kokoro(linha, cfg, base):
    global _kokoro
    import soundfile as sf
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        pasta = os.environ.get("KOKORO_MODELOS") or os.path.join(SKILL, "modelos")
        os.makedirs(pasta, exist_ok=True)
        for nome in KOKORO_ARQS:
            if not os.path.exists(os.path.join(pasta, nome)):
                print(f"Baixando {nome} (só na primeira vez, ~350 MB)...")
                urllib.request.urlretrieve(KOKORO_URL + nome, os.path.join(pasta, nome))
        _kokoro = Kokoro(os.path.join(pasta, KOKORO_ARQS[0]), os.path.join(pasta, KOKORO_ARQS[1]))
    amostras, sr = _kokoro.create(sem_tags(linha["fala"]), voice=cfg.get("voz", "pm_alex"),
                                  speed=linha.get("velocidade", cfg.get("velocidade", 1.0)),
                                  lang=kokoro_idioma(cfg.get("lingua_kokoro") or cfg.get("lingua") or LINGUA_GERAL,
                                                     cfg.get("voz", "pm_alex")))
    sf.write(base + ".wav", amostras, sr)
    return base + ".wav"


def edge(linha, cfg, base):
    import edge_tts

    async def go():
        await edge_tts.Communicate(sem_tags(linha["fala"]), cfg.get("voz", "pt-BR-AntonioNeural"),
                                   rate=cfg.get("rate", "+0%"), pitch=cfg.get("pitch", "+0Hz")).save(base + ".mp3")
    asyncio.run(go())
    return base + ".mp3"


_chatter = {}
# marcação de emoção (a mesma do eleven_v3) -> intensidade do Chatterbox
EMOCAO_TAGS = {"whisper": 0.3, "softly": 0.35, "calm": 0.35, "sad": 0.4, "warm": 0.45, "serious": 0.45,
               "suspense": 0.5, "playful": 0.65, "amused": 0.65, "excited": 0.8, "laugh": 0.75, "shout": 0.9}


def chatterbox_ok():
    import importlib.util
    return importlib.util.find_spec("chatterbox") is not None


def lingua_2(cfg_voz):
    lg = cfg_voz.get("lingua") or os.environ.get("CHATTERBOX_LINGUA") or LINGUA_GERAL
    return lg.split("-")[0].split("_")[0].lower()


def chatterbox(linha, cfg, base):
    try:
        import soundfile as sf
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    except ImportError:
        sys.exit("Instale o Chatterbox: pip install chatterbox-tts  (precisa de Python 3.10 ou 3.11 e uns 4 GB de disco)")
    amostra = cfg.get("amostra") or os.environ.get("CHATTERBOX_AMOSTRA")
    if amostra and not os.path.isabs(amostra):
        amostra = next((c for c in (os.path.join(RAIZ, amostra), os.path.join(SKILL, amostra)) if os.path.exists(c)), amostra)
    if not amostra or not os.path.exists(amostra):
        sys.exit("Falta a amostra da sua voz: grave 10 a 20 s falando (sem música), salve em amostras/minha_voz.wav "
                 "e ponha CHATTERBOX_AMOSTRA=amostras/minha_voz.wav no .env (veja referencias/vozes.md).")
    ref = os.path.join(OUT, "amostra_ref.wav")          # cópia limpa: mono, 24 kHz, no máx. 20 s
    if not os.path.exists(ref) or os.path.getmtime(ref) < os.path.getmtime(amostra):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", amostra, "-ac", "1", "-ar", "24000", "-t", "20", ref],
                       check=True)
    if "modelo" not in _chatter:
        disp = "cuda" if torch.cuda.is_available() else (
            "mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu")
        if disp == "cpu":
            print("Chatterbox no processador (sem placa de vídeo): cada fala demora; deixe rodando.")
        try:
            _chatter["modelo"] = ChatterboxMultilingualTTS.from_pretrained(device=disp, t3_model=cfg.get("versao", "v3"))
        except TypeError:                                   # pacote antigo, sem escolha de versão
            _chatter["modelo"] = ChatterboxMultilingualTTS.from_pretrained(device=disp)
    m = _chatter["modelo"]
    tags = [t.lower() for t in re.findall(r"\[([^\]]*)\]", linha["fala"])]   # a primeira marcação manda
    emocao = linha.get("emocao", next((v for t in tags for k, v in EMOCAO_TAGS.items() if k in t), cfg.get("emocao", 0.5)))
    ritmo = linha.get("ritmo", cfg.get("ritmo", 0.5))
    if emocao >= 0.7 and "ritmo" not in linha and "ritmo" not in cfg:
        ritmo = 0.35                                        # emoção alta acelera: segura o ritmo
    wav = m.generate(sem_tags(linha["fala"]), language_id=lingua_2(cfg), audio_prompt_path=ref,
                     exaggeration=float(emocao), cfg_weight=float(ritmo))
    sf.write(base + ".wav", wav.squeeze(0).detach().cpu().numpy(), m.sr)
    return base + ".wav"


def arquivo(linha, cfg, base):
    for ext in (".mp3", ".wav"):
        if os.path.exists(base + ext):
            return base + ext
    pasta = cfg.get("pasta")
    if pasta:
        for ext in (".mp3", ".wav"):
            c = os.path.join(pasta, f"{linha['quem']}_{linha['id']:02d}{ext}")
            if os.path.exists(c):
                return c
    sys.exit(f"Falta o áudio da fala {linha['id']} ({base}.mp3)")


MOTORES = {"eleven": eleven, "kokoro": kokoro, "edge": edge, "chatterbox": chatterbox, "arquivo": arquivo}


# ------------------------------------------------------------------ tempos das palavras
def tempos_alinhados(alin, n_pal):
    """Alinhamento por letra da ElevenLabs -> tempos por palavra (ignora [marcações])."""
    ch = alin.get("characters") or []
    ini = alin.get("character_start_times_seconds") or []
    fim = alin.get("character_end_times_seconds") or []
    ws, cur, dentro = [], None, False
    for c, a, b in zip(ch, ini, fim):
        if c == "[":
            dentro = True
        if dentro:
            if c == "]":
                dentro = False
            if cur:
                ws.append(cur)
                cur = None
            continue
        if c.isalnum():
            if cur is None:
                cur = {"s": a, "e": b}
            cur["e"] = b
        elif cur:
            ws.append(cur)
            cur = None
    if cur:
        ws.append(cur)
    return ws if len(ws) == n_pal else None


def tempos_estimados(x, pal):
    """Sem alinhamento: divide a parte falada pelas letras de cada palavra."""
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    voz = np.where(env > 10 ** (-38 / 20))[0]
    a, b = (voz[0] / SR, voz[-1] / SR) if len(voz) else (0, len(x) / SR)
    pesos = [len(w) + 2 + (3 if w.endswith(("...", ",", ".")) else 0) for w in pal]
    tot, acc, ws = sum(pesos), 0.0, []
    for w, p in zip(pal, pesos):
        s = a + (b - a) * acc / tot
        acc += p
        ws.append({"s": s, "e": a + (b - a) * (acc - 1.5) / tot})
    return ws


def main():
    carregar_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--reusar", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))
    import elenco                                   # elenco fixo do canal (opcional): voz de cada personagem
    cfg = elenco.aplica_vozes(cfg, elenco.carrega(cfg, RAIZ))
    global LINGUA_GERAL
    LINGUA_GERAL = cfg.get("lingua", "pt")
    os.makedirs(LINHAS, exist_ok=True)
    cortes, avisados = {}, set()
    for L in cfg["linhas"]:
        v = cfg["vozes"][L["quem"]]
        falta = ("sem ELEVENLABS_API_KEY" if v["motor"] == "eleven" and not os.environ.get("ELEVENLABS_API_KEY") else
                 "Chatterbox não instalado" if v["motor"] == "chatterbox" and not chatterbox_ok() else None)
        if falta and v.get("reserva"):
            if L["quem"] not in avisados:
                print(f"[{L['quem']}] {falta}: usando a voz reserva ({v['reserva']['motor']})")
                avisados.add(L["quem"])
            v = v["reserva"]
        base = os.path.join(LINHAS, f"{L['quem']}_{L['id']:02d}")
        existe = next((base + e for e in (".mp3", ".wav") if os.path.exists(base + e)), None)
        arq = existe if (a.reusar and existe) or v["motor"] == "arquivo" and existe else MOTORES[v["motor"]](L, v, base)
        x = ler_audio(arq)
        if v.get("tom"):  # muda o tom em semitons (ex.: -3 deixa a voz mais grave), sem mudar a duração
            x = tom(x, v["tom"])
        pal = palavras(L["fala"])
        ws = None
        if os.path.exists(base + ".json"):
            ws = tempos_alinhados(json.load(open(base + ".json")), len(pal))
        if ws is None:
            ws = tempos_estimados(x, pal)
        ini = max(0.0, ws[0]["s"] - 0.06)
        fim = min(len(x) / SR, ws[-1]["e"] + 0.18)
        seg = fade(x[int(ini * SR):int(fim * SR)])
        # fala acima do limite de palavras por segundo (o medir.py reprova): no Kokoro, grava de novo mais devagar
        lim = cfg.get("ritmo", {}).get("palavras_por_s_max", 3.3)
        vel = len(pal) / max(0.1, len(seg) / SR)
        velo = L.get("velocidade") or v.get("velocidade", 1.0)
        for _ in range(3):
            if not (v["motor"] == "kokoro" and len(pal) >= 4 and vel > lim and velo > 0.6):
                break
            velo = round(max(0.6, velo * lim * 0.92 / vel), 2)
            L2 = dict(L, velocidade=velo)
            x = ler_audio(MOTORES["kokoro"](L2, v, base))
            if v.get("tom"):
                x = tom(x, v["tom"])
            ws = tempos_estimados(x, pal)
            ini = max(0.0, ws[0]["s"] - 0.06)
            fim = min(len(x) / SR, ws[-1]["e"] + 0.18)
            seg = fade(x[int(ini * SR):int(fim * SR)])
            print(f"   fala {L['id']} rápida ({vel:.1f} palavras/s): gravei de novo em velocidade {velo}")
            vel = len(pal) / max(0.1, len(seg) / SR)
        ws = [{"s": w["s"] - ini, "e": w["e"] - ini} for w in ws]
        cortes[L["id"]] = (seg, ws)
        print(f"{L['id']:>2} {L['quem']:<6} {len(seg) / SR:5.2f}s  {sem_tags(L['fala'])}")

    # volume: todo mundo no nível mediano do narrador
    ref = np.median([rms_db(cortes[L["id"]][0]) for L in cfg["linhas"] if L["quem"] == "narr"] or [-20])
    saida, t, tl = [], 0.0, []
    for L in cfg["linhas"]:
        seg, ws = cortes[L["id"]]
        seg = seg * 10 ** ((ref - rms_db(seg)) / 20)
        if t > 0:
            saida.append(np.zeros(int(L.get("pausa", 0.2) * SR), np.float32))
            t += L.get("pausa", 0.2)
        cap = [w for w in L["legenda"].split() if any(c.isalnum() for c in w)]
        words = []
        for i, cw in enumerate(cap):  # liga cada palavra da legenda a uma palavra falada
            j = min(len(ws) - 1, round(i * len(ws) / len(cap)))
            words.append({"w": cw, "s": round(t + ws[j]["s"], 3), "e": round(t + ws[j]["e"], 3)})
        d = len(seg) / SR
        tl.append({"id": L["id"], "quem": L["quem"], "caption": L["legenda"], "start": round(t, 3),
                   "end": round(t + d, 3), "words": words, "cores": L.get("cores", {}),
                   "palavras_por_s": round(len(ws) / max(0.1, d), 2)})
        saida.append(seg)
        t += d
    y = np.concatenate(saida)
    pico = float(np.abs(y).max()) or 1.0
    grava_wav(os.path.join(OUT, "voice.wav"), y * (0.891 / pico))       # pico em -1 dB
    with open(os.path.join(OUT, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump({"duration": round(t, 3), "lines": tl}, f, ensure_ascii=False, indent=2)
    print(f"total {t:.2f} s")


if __name__ == "__main__":
    main()
