"""Sintetiza os efeitos sonoros (sem gravações) e salva em packs/RP/sounds/espaco/*.ogg.

Requer numpy e ffmpeg.  Rode:  python3 tools/sons.py
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(ROOT, "packs", "RP", "sounds", "espaco")
TAXA = 22050
rng = np.random.default_rng(7)


def t(dur):
    return np.arange(int(TAXA * dur)) / TAXA


def tom(f_ini, f_fim, dur, vib_hz=0.0, vib_amt=0.0, forma="seno", curva=1.0):
    """Tom com frequência deslizando de f_ini a f_fim (e vibrato opcional)."""
    tt = t(dur)
    prog = (tt / dur) ** curva
    freq = f_ini + (f_fim - f_ini) * prog
    if vib_amt:
        freq = freq * (1 + vib_amt * np.sin(2 * np.pi * vib_hz * tt))
    fase = 2 * np.pi * np.cumsum(freq) / TAXA
    if forma == "seno":
        return np.sin(fase)
    if forma == "serra":
        return 2 * ((fase / (2 * np.pi)) % 1) - 1
    if forma == "quadrada":
        return np.sign(np.sin(fase)) * 0.6
    raise ValueError(forma)


def envelope(sinal, ataque=0.01, soltura=0.05):
    n = len(sinal)
    env = np.ones(n)
    a, s = int(TAXA * ataque), int(TAXA * soltura)
    if a: env[:a] = np.linspace(0, 1, a)
    if s: env[-s:] = np.minimum(env[-s:], np.linspace(1, 0, s))
    return sinal * env


def silencio(dur):
    return np.zeros(int(TAXA * dur))


def ruido(dur, nivel=0.3):
    return rng.uniform(-1, 1, int(TAXA * dur)) * nivel


def juntar(*partes):
    return np.concatenate(partes)


def mix(*sinais):
    n = max(len(s) for s in sinais)
    out = np.zeros(n)
    for s in sinais:
        out[:len(s)] += s
    return out


def salvar(nome, sinal, volume=0.8):
    sinal = sinal / (np.max(np.abs(sinal)) + 1e-9) * volume
    dados = (sinal * 32767).astype(np.int16)
    os.makedirs(SAIDA, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, nome + ".wav")
        with wave.open(wav, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(TAXA)
            f.writeframes(dados.tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "4",
                        os.path.join(SAIDA, nome + ".ogg")], check=True)


def main():
    # ---------- Alienzinho: bipes curiosos e agudos
    salvar("alien_ambient1", juntar(
        envelope(tom(900, 1500, 0.08, 30, 0.03)), silencio(0.04),
        envelope(tom(1300, 800, 0.11, 30, 0.04))))
    trinado = np.concatenate([envelope(tom(f, f * 1.05, 0.045), 0.005, 0.015)
                              for f in [1000, 1300, 1000, 1300, 1050, 1400]])
    salvar("alien_ambient2", trinado)
    salvar("alien_ambient3", envelope(tom(600, 1500, 0.32, 12, 0.05, curva=2.0), 0.02, 0.08))
    salvar("alien_hurt", envelope(mix(tom(1700, 700, 0.16, 40, 0.06), ruido(0.16, 0.12)), 0.003, 0.05))
    salvar("alien_death", envelope(tom(1300, 180, 0.85, 9, 0.12, curva=0.7), 0.01, 0.2))
    salvar("alien_troca", juntar(*[envelope(tom(f, f, 0.08), 0.005, 0.03) for f in (1047, 1319, 1568)],
                                 envelope(tom(2093, 2093, 0.16), 0.005, 0.12)), 0.6)

    # ---------- Guardião Alien: grunhidos graves
    def grunhido(f1, f2, dur, seed_ruido=0.25):
        base = tom(f1, f2, dur, 7, 0.08, forma="serra")
        trem = 0.7 + 0.3 * np.sin(2 * np.pi * 13 * t(dur))
        return envelope(mix(base * trem, ruido(dur, seed_ruido)), 0.04, 0.15)
    salvar("guardiao_ambient1", grunhido(110, 85, 0.65))
    salvar("guardiao_ambient2", juntar(grunhido(95, 120, 0.25), silencio(0.05), grunhido(120, 70, 0.4)))
    salvar("guardiao_hurt", envelope(mix(tom(220, 120, 0.22, 25, 0.1, forma="serra"), ruido(0.22, 0.35)), 0.005, 0.08))
    salvar("guardiao_death", envelope(mix(tom(180, 40, 1.1, 6, 0.15, forma="serra", curva=0.6), ruido(1.1, 0.2)), 0.01, 0.35))

    # ---------- chegada à Lua: acorde suave
    dur = 1.6
    acorde = mix(*[envelope(tom(f, f, dur) * np.exp(-t(dur) * 2.2), 0.02, 0.4) for f in (523, 659, 784, 1047)])
    salvar("chegada_lua", acorde, 0.6)
    print("sons OK ->", os.path.relpath(SAIDA, ROOT))


if __name__ == "__main__":
    main()
