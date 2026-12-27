"""Confere o arquivo de vídeo pronto. uso: python3 estudio/conferir.py video.mp4 <curta> [--folha saida.jpg]
Mede: quadros, preto, congelado, repetido, clarões (>3 por segundo), volume, pico e silêncio."""
import json, pathlib, re, subprocess, sys
import numpy as np
v, curta = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); ruim = []; diz = lambda ok, t: (print("OK  " if ok else "FALHA", t), ok or ruim.append(t))
info = json.loads(subprocess.run(["node", "--input-type=module", "-e", f"const m=await import('{curta}/filme.js');console.log(JSON.stringify({{F:m.FIM,C:m.CORTES,V:m.LEGENDAS}}))"], capture_output=True, text=True, check=True).stdout)
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", v], capture_output=True, text=True).stdout)["streams"]; s = next(x for x in p if x["codec_type"] == "video"); W, H = 96, round(96 * s["height"] / s["width"] / 2) * 2
q = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={W}:{H}:flags=area,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255
print(s["width"], "x", s["height"], s["r_frame_rate"], len(q), "quadros"); diz(len(q) == info["F"] and s["r_frame_rate"] == "24/1", f"{info['F']} quadros a 24 por segundo"); cortes = set(info["C"].values())
lum = q @ np.array([.2126, .7152, .0722], np.float32); m = lum.mean((1, 2)); pretos = [i for i in range(len(q)) if m[i] < .02 and 14 < i < info["F"] - 14]; diz(not pretos, f"sem quadro preto no meio {pretos[:5]}")
d = abs(np.diff(lum, axis=0)).mean((1, 2)); parado = [i + 1 for i in range(len(d)) if d[i] < 2e-5 and i > 1 and i < info["F"] - 14]; diz(not parado, f"sem quadro congelado ou repetido {parado[:8]}")
# clarão: par de mudanças opostas de luminância >= 10% em mais de 25% da tela (regra usual de fotossensibilidade)
lin = lum ** 2.2; ev = []; ant = 0
for i in range(1, len(q)):
    a = max(0, i - 3); dl = lin[i] - lin[a]; esc = np.minimum(lin[i], lin[a]) < .8; sob, des = ((dl > .1) & esc).mean() > .25, ((dl < -.1) & esc).mean() > .25; t = 1 if sob else -1 if des else 0
    if t and t != ant: ev.append(i); ant = t
pior = max([sum(1 for e in ev if i <= e < i + 24) for i in range(0, len(q), 4)] or [0]) / 2; diz(pior <= 3, f"no máximo 3 clarões por segundo (pior: {pior}; mudanças nos quadros {ev})")
falta = [k for k, c in info["C"].items() if c and d[c - 1] < 3 * np.median(d[max(0, c - 13):c - 2])]; diz(not falta, f"todo corte cai no quadro previsto {falta}")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; L = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+)", r)[-1]); diz(abs(L + 15) <= 1, f"volume {L} LUFS (alvo -15)"); diz(P <= -1, f"pico {P} dB, sem estourar")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=n=-55dB:d=1.5", "-f", "null", "-"], capture_output=True, text=True).stderr; sil = re.findall(r"silence_start: ([\d.]+)", r); diz(not sil, f"sem buraco de som {sil}")
if "--folha" in sys.argv: # três instantes por plano
    c = sorted(cortes) + [info["F"]]; qs = [round(a + (b - a) * u) for a, b in zip(c, c[1:]) for u in (.12, .5, .88)]; sel = "+".join(f"eq(n\\,{k})" for k in qs); lar = 420 if W > H else 220; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"select='{sel}',scale={lar}:-2,tile=6x{-(-len(qs) // 6)}:padding=4", "-vsync", "0", "-frames:v", "1", "-q:v", "3", sys.argv[sys.argv.index("--folha") + 1]], check=True); print("folha:", qs)
print("RESULTADO:", "REPROVADO" if ruim else "APROVADO"); sys.exit(bool(ruim))
