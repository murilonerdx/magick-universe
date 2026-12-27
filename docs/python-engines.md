# Python engines

The first experiments. They still run on their own and are kept for reference.

| File | Purpose |
|---|---|
| `lib/blocos.py` | Block world, original 16×16 textures, fog, sky and portal (Blender) |
| `lib/ator.py` | Block actor with a walk that does not slide |
| `lib/magia.py` | Runes, particles and magic effects |
| `lib/set.py` | Scene and shot helper with synced voice |
| `lib/pixel.py` | Pixel-art engine: 320×180 enlarged six times, no smoothing |
| `lib/som.py` | Synthesised music and effects, ducked under the voice |
| `serie/pixel/curta.py` | Pixel-art short, "The Singing Crystal" |
| `serie/teaser/cena.py` | Block-style 3D teaser |
| `cenas/teste_rig.py` | Measures foot slide |
| `cenas/compara_rigs.js` | Compares the three.js rig with KayKit |

```sh
uv venv .venv && uv pip install -p .venv/bin/python -r requirements.txt
.venv/bin/python serie/pixel/curta.py
blender -b -P cenas/teste_rig.py
blender -b -P serie/teaser/cena.py -- renders/teaser3d
```

Sample: [amostras/pixel_o-cristal-cantor.mp4](../amostras/pixel_o-cristal-cantor.mp4).
