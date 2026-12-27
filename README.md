# Magick Universe
Série animada original sobre magia, feita por código.

- `PROMPT-ESTUDIO.md`: prompt completo do estúdio
- `serie/`: bíblia, temporada 1, roteiro do ep. 1 e cenas
- `lib/`: motores (blocos 3D, ator sem deslize, pixel art, som)

```sh
scripts/instalar.sh                                        # Blender 5.2 LTS + extensões
uv venv .venv && uv pip install -p .venv/bin/python -r requirements.txt
.venv/bin/python serie/pixel/curta.py                      # curta em pixel art
blender -b -P cenas/teste_rig.py                           # mede o deslize dos pés
blender -b -P serie/teaser/cena.py -- renders/teaser3d     # quadros do teaser 3D
```
