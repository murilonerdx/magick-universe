"""Trilha, ambiente, efeitos e mixagem estéreo do curta. Tudo sintetizado; a voz abaixa a música.
uso: python3 serie/ep01/curta/som.py eventos.json saida.wav"""
import json, pathlib, subprocess, sys, wave
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "lib"))
import numpy as np
from som import SR, env, seno, tri, quad, ruido, grave, agudo, sino, pad, nota, ler, t_, rng
ev, saida = json.loads(pathlib.Path(sys.argv[1]).read_text()), sys.argv[2]; D = ev["quadros"] / 24; N = int(D * SR); C = {k: v / 24 for k, v in ev["cortes"].items()}
B = {k: np.zeros((2, N + SR * 8)) for k in ("mus", "amb", "fx", "voz", "sala")}
def poe(b, x, t, v=1., p=0., sala=0.):
    i = int(t * SR); x = np.atleast_2d(x); x = np.vstack([x, x]) if len(x) == 1 else x; n = min(x.shape[1], B[b].shape[1] - i)
    if n <= 0 or i < 0: return
    g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; B[b][:, i:i + n] += x[:, :n] * v * g; B["sala"][:, i:i + n] += x[:, :n] * v * g * sala
rs = np.random.default_rng(3)
# ---------- instrumentos
vidro = lambda f, d=1.8: (np.sin(2 * np.pi * f * t_(d) + .9 * np.sin(2 * np.pi * f * 2.76 * t_(d)) * np.exp(-t_(d) * 9)) * np.exp(-t_(d) * 2.3) + .25 * np.sin(2 * np.pi * f * 2.001 * t_(d)) * np.exp(-t_(d) * 3.5)) * env(int(d * SR), .004, .2)
def voz_cristal(f, d=.95): # quase uma voz: vibrato e formantes suaves (a pista de que o cristal guarda alguém)
    t = t_(d); v = f * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t * 4, 0, 1)); return sum(a * seno(v * k, d) for k, a in ((1, 1), (2, .42), (3, .16), (4, .05))) * env(len(t), .09, .45)
def badalo(d=4.5): t = t_(d); return sum(a * np.sin(2 * np.pi * 220 * k * t + i) * np.exp(-t * q) for i, (k, a, q) in enumerate(((.5, .5, .6), (1, 1, .9), (1.19, .55, 1.2), (1.5, .4, 1.5), (2, .55, 2), (2.74, .25, 3.2), (4.1, .12, 5)))) * env(len(t), .002, .6) + agudo(ruido(d), 2500) * np.exp(-t * 60) * .25
harpa = lambda f, d=1.6: grave(sum(quad(f * k, d, .5) for k in (1, 1.002)) * .3 + tri(f, d) * .7, 2600) * np.exp(-t_(d) * 3.2) * env(int(d * SR), .003, .2)
def cordas(f, d): return np.vstack([grave(sum(2 * ((np.cumsum(np.full(int(d * SR), f * (1 + x + s * .0012))) / SR + rs.random()) % 1) - 1 for x in (-.005, -.002, .001, .004)), 700 + f) * env(int(d * SR), min(1.6, d * .35), min(2, d * .4)) * .16 for s in (-1, 1)])
# ---------- música: ré menor; o motivo de três notas sobe e sempre falta a quarta
b = 60 / 72; m = lambda *n: [nota(k) for k in n]
def acorde(t, d, ns, v=1.):
    for i, f in enumerate(m(*ns)): poe("mus", cordas(f, d), t, .30 * v, (i - len(ns) / 2) * .18, .35)
acorde(0, 5.4, (38, 50, 57, 62, 65), .8); acorde(4.6, 4.8, (46, 53, 58, 62, 69), .9); acorde(8.8, 4.8, (43, 50, 58, 62), .7); acorde(13, 4.6, (41, 53, 57, 60), .6); acorde(17, 3.6, (46, 53, 58, 65, 70), 1.0); acorde(20, 3.6, (38, 53, 57, 62), .5); acorde(23, 3.0, (43, 50, 58, 62), .45)
for i in range(30): # harpa caminhando com a Luma
    t = 9 + i * b / 2
    if t < 20 : poe("mus", harpa(nota((62, 65, 69, 74, 72, 69, 65, 69, 58, 62, 65, 70, 69, 65, 62, 65)[i % 16])), t, .13 + .05 * (i % 4 == 0), .35 * np.sin(i), .45)
for i in range(14): poe("mus", harpa(nota((50, 57, 62, 65, 69, 74, 77, 74, 53, 60, 65, 69, 72, 77)[i])), 25.5 + i * .25, .20 + .012 * i, .3 * (-1) ** i, .4); poe("mus", grave(ruido(.12), 160) * np.exp(-t_(.12) * 24) * 5, 25.5 + i * .25, .35 if i % 2 == 0 else .16)
acorde(25.4, 3.9, (38, 50, 57, 65, 69), 1.05); acorde(29, 4.6, (50, 57, 62, 64), .55); acorde(32.8, 4, (46, 58, 62, 65), .5); acorde(36, 4.6, (43, 55, 58, 62), .42); acorde(40, 4.2, (41, 53, 57, 60, 67), .8); acorde(43.4, 4, (46, 53, 58, 65), .9); acorde(46.4, 3.6, (45, 52, 57, 61, 64), 1.15); acorde(50.2, 3.0, (26, 38, 39), 1.2)
acorde(56, 4.6, (38, 50, 57, 62, 66, 69), 1.25); acorde(56, 4.6, (26, 38), 1.0)
# ---------- ambiente
def fita(d, c, lfo, s): x = grave(np.random.default_rng(s).uniform(-1, 1, int(d * SR)), c); return x / abs(x).max() * (.65 + .35 * np.sin(2 * np.pi * lfo * t_(d) + s))
def janela(x, a, z, e1=.4, e2=.4): t = np.arange(len(x)) / SR; return x * np.clip((t - a) / e1, 0, 1) * np.clip((z - t) / e2, 0, 1)
v = np.vstack([fita(D, 420, .13, 1), fita(D, 420, .11, 2)]); alto = np.vstack([fita(D, 1500, .21, 3), fita(D, 1500, .17, 4)]); g = np.interp(np.arange(v.shape[1]) / SR, [0, 1, 5.5, 9, 9.5, 28.5, 29.5, 46, 50, 53.7, 53.9, 56, 57, 60], [0, .5, .8, .75, .3, .35, .16, .16, .3, .3, .0, .0, .35, .3]); B["amb"][:, :v.shape[1]] += v * g * .5 + alto * g * .10
for k in range(7): # grilos: calam quando o cristal canta de perto
    f, per, ph, p = 3900 + 260 * k, .62 + .07 * k, rs.random(), rs.uniform(-.9, .9); t = t_(D); c = ((t / per + ph) % 1); x = np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 34 * t) > 0) * np.exp(-((c - .2) / .11) ** 2); x = janela(x, 0, C["roda"] + .45, 1, .25) * np.interp(t, [0, 9, 9.5, 29.5], [.35, .35, 1, 1]); poe("amb", grave(x, 9000), 0, .014, p)
# ---------- efeitos
def efeito(e):
    n, d = e["som"], e.get("dur", 1)
    if n == "badalo": return badalo(), .42, .8
    if n == "solta": return grave(ruido(.7), 1200) * np.exp(-t_(.7) * 7) * 2 + seno(np.geomspace(120, 45, int(.7 * SR)), .7) * np.exp(-t_(.7) * 6), .6, .5
    if n == "queda": return seno(np.geomspace(900, 160, int(1.7 * SR)), 1.7) * env(int(1.7 * SR), .2, .8) * .15 + grave(ruido(1.7), 900) * env(int(1.7 * SR), 1, .4) * .6, .3, .6
    if n == "passo_terra": return (grave(ruido(.13), 700) * np.exp(-t_(.13) * 38) * 3 + agudo(grave(ruido(.13), 4500), 1500) * np.exp(-t_(.13) * 55) * .5) * rs.uniform(.85, 1.15), .40, .06
    if n == "passo_pedra": return (grave(ruido(.10), 1500) * np.exp(-t_(.10) * 60) * 2.6 + seno(rs.uniform(170, 200), .1) * np.exp(-t_(.1) * 50) * .7) * rs.uniform(.85, 1.15), .40, .35
    if n == "fio": return (seno(np.linspace(73, 110, int(d * SR)), d) * .8 + seno(np.linspace(147, 220, int(d * SR)), d) * .35 * (1 + np.sin(2 * np.pi * 7 * t_(d)))) * env(int(d * SR), 1.2, 1), .34, .3
    if n == "runa": f = nota((62, 65, 69, 72, 74, 77, 81, 82)[e["i"]]); return np.pad(vidro(f, 2), (0, 0)) + .5 * vidro(f / 2, 2) + grave(ruido(2), 500) * np.exp(-t_(2) * 18), .26, .7
    if n == "pulso": return seno(np.geomspace(110, 50, int(1.4 * SR)), 1.4) * np.exp(-t_(1.4) * 3) + .3 * vidro(nota(86), 1.4), .55, .6
    if n == "tremor": return grave(ruido(d), 95) * 14 * np.linspace(.25, 1, int(d * SR)) * (1 + .4 * np.sin(2 * np.pi * 9 * t_(d))) * env(int(d * SR), .5, .15), .42, .2
    if n == "estalo": return agudo(grave(ruido(.22), 3200), 300) * np.exp(-t_(.22) * 26) * 3 * (rs.random(int(.22 * SR)) > .35), .34, .4
    if n == "carga": k = int(.58 * SR); return (seno(np.geomspace(90, 1300, k), .58) * .4 + agudo(ruido(.58), 2500) * .5) * np.linspace(0, 1, k) ** 2.4, .55, .3
    if n == "estrondo": return seno(np.geomspace(130, 27, int(2.4 * SR)), 2.4) * np.exp(-t_(2.4) * 1.7) * 1.5 + grave(ruido(2.4), 1500) * np.exp(-t_(2.4) * 5) * 1.4 + agudo(ruido(2.4), 1800) * np.exp(-t_(2.4) * 12) * .5, .72, .7
    if n == "portal": return np.vstack([janela(pad(55, d) * 2.4 + pad(58.3, d) * 1.2 + fita(d, 600, 1.7, 9 + s) * .5, .0, (1258 - e["q"]) / 24, .3, .35) for s in (0, 1)]), .55, .3
    if n == "respira": k = int(1.15 * SR); e1 = np.interp(np.arange(k) / k, [0, .42, .5, .62, 1], [0, 1, .05, .75, 0]); x = ruido(1.15); return (agudo(grave(x, 1600), 380) + .4 * agudo(grave(x, 3600), 2200)) * e1 ** 1.5, .30, .8
    if n == "olhos": return (seno(41, 2) * np.exp(-t_(2) * 1.6) * 1.2 + (seno(nota(73), 2) + seno(nota(74), 2)) * .12 * np.exp(-t_(2) * 1.5)) * env(2 * SR, .01, .5), .6, .8
    if n == "titulo": return seno(np.geomspace(98, 36.7, int(2.5 * SR)), 2.5) * np.exp(-t_(2.5) * 1.8) + grave(ruido(2.5), 900) * np.exp(-t_(2.5) * 9) * 1.2, .65, .6
    if n == "cintila": x = np.zeros(int(1.6 * SR)); [x.__setitem__(slice(int(i * .055 * SR), int(i * .055 * SR) + int(.6 * SR)), x[int(i * .055 * SR):int(i * .055 * SR) + int(.6 * SR)] + vidro(nota((86, 90, 93, 98)[i % 4] + 12 * (i // 8)), .6) * .4) for i in range(16)]; return x, .22, .7
for e in ev["sons"]:
    t = e["q"] / 24
    if "voz" in e:
        x = ler(R / e["voz"]); x = agudo(x, 90); x = x / abs(x).max(); poe("voz", x, t, .92, 0, .10); continue
    if e["som"] == "canto":
        for i, n in enumerate((74, 77, 81)):
            x = vidro(nota(n), 2.2); y = voz_cristal(nota(n), 1.0); x[:len(y)] += y * .55; x = grave(x, 1400) if e.get("longe") else x; poe("fx", x, t + i * 9 / 24, .27 * e["vol"], e["pan"], 1.3 if e.get("longe") else .7)
        continue
    x, v0, s = efeito(e); poe("fx", x, t + 1 / 24, v0 * e["vol"], e["pan"], s)
# ---------- sala estéreo, "tudo cala" antes dos olhos, abaixamento sob a voz, soma
ir = np.vstack([np.random.default_rng(20 + s).normal(size=int(2.6 * SR)) * np.exp(-t_(2.6) * 2.6) for s in (0, 1)]); ir = np.vstack([grave(x, 4200) for x in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); L = B["sala"].shape[1] + ir.shape[1]; sala = np.fft.irfft(np.fft.rfft(B["sala"], L) * np.fft.rfft(ir, L), L)[:, :N] * .30
tt = np.arange(N) / SR; cala = np.interp(tt, [0, 52.35, 52.6, 53.72, 53.78, 60], [1, 1, .35, .12, 1, 1]); cala_m = np.interp(tt, [0, 52.2, 52.6, 55.9, 56, 60], [1, 1, 0, 0, 1, 1])
vz = B["voz"][:, :N]; pres = np.clip(grave(np.clip(abs(vz).max(0) * 14, 0, 1), 2.5), 0, 1); k_ = int(.18 * SR); pres = np.maximum(pres, np.maximum(np.roll(pres, -k_), np.roll(pres, k_))); mix = (B["mus"][:, :N] * .62 * cala_m + B["amb"][:, :N]) * (1 - .80 * pres) + B["fx"][:, :N] * (1 - .86 * pres) + sala * cala * (1 - .86 * pres) + vz * 1.12
fundo = mix - vz * 1.12; mix *= np.interp(tt, [0, .25, 59.1, 59.95], [0, 1, 1, 0]); mix = np.tanh(mix * .9); tmp = saida + ".cru.wav"; w = wave.open(tmp, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1).T * 32000).astype(np.int16).tobytes()); w.close()
f = "loudnorm=I=-15:TP=-1.5:LRA=14"; r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"{f}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", saida], check=True); pathlib.Path(tmp).unlink()
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
falou = abs(vz).max(0); falou = grave((falou > .04).astype(float), 8) > .3
for e in ev["sons"]:
    if "voz" in e:
        a = int(e["q"] / 24 * SR); m_ = np.zeros(N, bool); m_[a:a + int(2.2 * SR)] = True; m_ &= falou
        fala, atras = rms(vz[:, m_] * 1.12), rms(fundo[:, m_]); print("voz", e["q"], "acima do fundo:", round(fala - atras, 1), "dB", "OK" if fala - atras >= 8 else "BAIXA")
print("entrada", j["input_i"], "LUFS")
