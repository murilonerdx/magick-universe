"""Boca guiada pela voz: volume de cada gravação, 24 valores por segundo.
uso: python3 estudio/bocas.py saida.js nome=arquivo.mp3 ..."""
import json, pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
import numpy as np
from som import SR, ler
o = {}
for a in sys.argv[2:]:
    n, arq = a.split("="); x = ler(arq); p = SR // 24; v = np.array([np.sqrt((x[i:i + p] ** 2).mean()) for i in range(0, len(x) - p, p)]); v = np.clip(v / np.percentile(v, 93), 0, 1) ** .7; v[v < .12] = 0; o[n] = [round(float(k), 3) for k in v] + [0, 0]
    t = np.flatnonzero(v); print(n, "quadros", len(v), "voz de", t[0], "a", t[-1])
pathlib.Path(sys.argv[1]).write_text("// gerado por estudio/bocas.py (24 qps); não edite à mão\nexport default " + json.dumps(o) + ";\n")
