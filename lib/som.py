"""Trilha e efeitos 100% sintetizados (sem direitos de terceiros) + mixagem."""
import json, pathlib, subprocess, sys, wave
import numpy as np
SR = 44100; rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d * SR)) / SR
def env(n, a=.005, r=.1): e = np.ones(n); k, m = min(n, int(a * SR) + 1), min(n, int(r * SR) + 1); e[:k] = np.linspace(0, 1, k); e[-m:] *= np.linspace(1, 0, m); return e
def quad(f, d, pw=.5): p = (np.cumsum(np.broadcast_to(f, (int(d * SR),))) / SR) % 1; return np.where(p < pw, 1., -1.)
def tri(f, d): p = (np.cumsum(np.broadcast_to(f, (int(d * SR),))) / SR) % 1; return 4 * abs(p - .5) - 1
def seno(f, d): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (int(d * SR),))) / SR)
def ruido(d): return rng.uniform(-1, 1, int(d * SR))
def grave(x, c): # passa-baixa por FFT
    F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / (1 + (q / c) ** 4) ** .5, len(x))
def agudo(x, c): return x - grave(x, c)
def eco(x, d=.31, fb=.42, n=6):
    k = int(d * SR); o = np.zeros(len(x) + k * n)
    for i in range(n + 1): o[i * k:i * k + len(x)] += (grave(x, 6000 / (i + 1)) if i else x) * fb ** i
    return o
def sala(x, d=1.6, m=.35):
    ir = ruido(d) * np.exp(-t_(d) * 4.5 / d); n = len(x) + len(ir); w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n) ; w *= m * abs(x).max() / (abs(w).max() + 1e-9); w[:len(x)] += x; return w
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
def sino(f, d=2.5): t = t_(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dd) for k, a, dd in ((1, 1, 1.6), (2.01, .5, 2.6), (3.02, .28, 4), (4.9, .14, 7))) * env(len(t), .002, .2)
def pad(f, d): return grave(sum(quad(f * (1 + x), d, .5) + tri(f * (1 + x) * .5, d) for x in (-.004, 0, .005)), 900) * env(int(d * SR), d * .3, d * .4) * .3
EFEITOS = {
    "passo":    lambda: grave(ruido(.10), 900) * np.exp(-t_(.10) * 45) * 2.2 + grave(ruido(.10), 3500) * np.exp(-t_(.1) * 90) * .5,
    "vento":    lambda: grave(ruido(6), 500) * (1 + .6 * np.sin(t_(6) * 1.3)) * env(6 * SR, 1.5, 2.5) * 1.5,
    "sino":     lambda: sala(np.concatenate([np.pad(sino(nota(n), 2.4), (int(i * .30 * SR), int((2 - i) * .30 * SR))) for i, n in enumerate((74, 77, 81))]).reshape(3, -1).sum(0) * .35),
    "carga":    lambda: (seno(np.geomspace(80, 900, int(.8 * SR)), .8) * .5 + agudo(ruido(.8), 3000) * .25) * np.linspace(0, 1, int(.8 * SR)) ** 2,
    "impacto":  lambda: sala(seno(np.geomspace(140, 32, int(1.1 * SR)), 1.1) * np.exp(-t_(1.1) * 3.5) * 1.3 + grave(ruido(1.1), 1800) * np.exp(-t_(1.1) * 9)),
    "portal":   lambda: sala((pad(55, 3.5) * 2 + grave(ruido(3.5), 700) * .5 * (1 + np.sin(t_(3.5) * 14)) * env(int(3.5 * SR), .3, 1.5))),
    "grave":    lambda: grave(quad(np.linspace(46, 38, int(2.6 * SR)), 2.6), 260) * env(int(2.6 * SR), .05, 1.6) * 1.4,
    "pulo":     lambda: quad(np.geomspace(220, 760, int(.18 * SR)), .18, .25) * env(int(.18 * SR), .004, .08) * .35,
    "poc":      lambda: quad(np.geomspace(900, 200, int(.09 * SR)), .09, .5) * env(int(.09 * SR), .002, .05) * .35,
    "brilho":   lambda: np.concatenate([quad(nota(n), .05, .25) * env(int(.05 * SR), .002, .02) for n in (84, 88, 91, 96, 100, 103)]) * .22,
    "susto":    lambda: np.concatenate([quad(nota(n), .10, .5) * env(int(.10 * SR), .002, .03) for n in (72, 66, 60)] + [quad(nota(54) * (1 + .03 * np.sin(t_(.6) * 40)), .6) * env(int(.6 * SR), .005, .3)]) * .33,
    "explosao": lambda: (np.sign(grave(ruido(.9), 2200)) * .3 + seno(np.geomspace(300, 40, int(.9 * SR)), .9)) * np.exp(-t_(.9) * 4) * .7,
    "iris":     lambda: tri(np.geomspace(900, 90, int(.9 * SR)), .9) * env(int(.9 * SR), .01, .2) * .5,
}
def somar(m, x, q, v=1.):
    i = int(q * SR); n = min(len(x), len(m) - i)
    if n > 0 and i >= 0: m[i:i + n] += x[:n] * v
def trilha_encanto(dur, tonica=146.83, escala=(0, 2, 3, 7, 9, 12), andamento=72, clima="encanto"):
    m = np.zeros(int(dur * SR)); b = 60 / andamento
    if clima == "tensao":
        for i in range(int(dur / 6) + 1): somar(m, pad(tonica, 8) + pad(tonica * 1.059, 8) * .5, i * 6, .5)
        for i in range(int(dur / b)): somar(m, EFEITOS["impacto"]() * .2, i * b, .5)
        return m
    ac = ((0, 7, 12, 15), (-4, 3, 8, 12), (3, 10, 15, 19), (-2, 5, 10, 14)); i = 0
    while i * b * 4 < dur:
        for n in ac[i % 4]: somar(m, pad(tonica * 2 ** (n / 12), b * 5), i * b * 4, .22)
        for k in range(8): somar(m, eco(sino(tonica * 4 * 2 ** (escala[(k * 2 + i) % len(escala)] / 12), 1.2), .4, .4, 3), (i * 4 + k * .5) * b, .05 + .03 * (k % 2 == 0))
        i += 1
    return m
def trilha_chip(dur, bpm=120):
    """Ragtime 8-bit original, para desenho antigo."""
    m = np.zeros(int(dur * SR)); b = 60 / bpm
    ac = ((48, 64, 67, 72), (45, 64, 69, 72), (50, 65, 69, 74), (43, 65, 71, 74), (48, 64, 67, 72), (53, 65, 69, 72), (43, 65, 71, 74), (48, 64, 67, 76))
    mel = ((76, 0, 79, 76, 72, 0, 74, 76), (72, 0, 69, 72, 76, 0, 0, 0), (74, 0, 77, 74, 69, 0, 72, 74), (71, 74, 79, 0, 77, 0, 74, 0),
           (76, 0, 79, 76, 84, 0, 83, 79), (81, 0, 77, 81, 84, 0, 81, 0), (79, 77, 74, 71, 67, 0, 71, 74), (72, 0, 76, 0, 72, 0, 0, 0))
    k = 0
    while k * 4 * b < dur:
        r, *ch = ac[k % 8]
        for i in range(4):
            if i % 2 == 0: somar(m, tri(nota(r - (5 if i else 0)), b * .8) * env(int(b * .8 * SR), .004, .1), (k * 4 + i) * b, .42)
            else:
                for n in ch: somar(m, quad(nota(n - 0), b * .3, .25) * env(int(b * .3 * SR), .002, .08), (k * 4 + i) * b, .055)
            somar(m, agudo(ruido(.04), 5000) * np.exp(-t_(.04) * 80), (k * 4 + i) * b, .25); somar(m, agudo(ruido(.03), 7000) * np.exp(-t_(.03) * 120), (k * 4 + i + .66) * b, .15)
        for i, n in enumerate(mel[k % 8]):
            if n: d = b * .42; somar(m, quad(nota(n) * (1 + .006 * np.sin(t_(d) * 38)), d, .5) * env(int(d * SR), .004, .06), (k * 4 + i / 2 + (.16 if i % 2 else 0)) * b, .13)
        k += 1
    return m
def ler(arq): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], check=True, capture_output=True).stdout, np.int16) / 32768
def mixar(saida, dur, musica, eventos, raiz=".", fps=24, desl=0., vol_musica=.5):
    """eventos: [{q, som|voz, vol}]. A música abaixa sozinha sob a voz."""
    fx, vz = np.zeros(int(dur * SR)), np.zeros(int(dur * SR)); cache = {}
    for e in eventos:
        t = e["q"] / fps + desl
        if "voz" in e: x = ler(pathlib.Path(raiz) / e["voz"]); somar(vz, sala(x / (abs(x).max() + 1e-9), .9, .10), t, e.get("vol", 1) * .85)
        else:
            x = cache.setdefault(e["som"], EFEITOS[e["som"]]()); somar(fx, x, t, e.get("vol", 1) * .5 * (rng.uniform(.8, 1.1) if e["som"] == "passo" else 1))
    pres = grave(np.clip(abs(vz) * 12, 0, 1), 3); mus = musica[:len(fx)] * vol_musica * (1 - .6 * np.clip(pres, 0, 1)); mus *= env(len(mus), .4, 1.5)
    m = np.tanh((mus + fx + vz) * 1.05); m *= .93 / max(.93, abs(m).max())
    w = wave.open(str(saida), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes()); w.close()
