# Magick Universe
Série animada original sobre magia, feita por código.

- `PROMPT-ESTUDIO.md`: prompt completo do estúdio
- `serie/`: bíblia, temporada 1, roteiro do ep. 1 e cenas
- `lib/`: motores (blocos 3D, ator sem deslize, pixel art, som)

- `estudio/`: estúdio em three.js + HyperFrames (motor, prévia, render retomável, conferência) e `referencias.md`
- `.claude/agents` e `.claude/skills`: a equipe e os comandos `/novo-episodio`, `/previa`, `/renderizar`, `/revisar`
- `CREDITOS.md`: licenças

## Fazer um curta
```sh
npm ci
node estudio/verificar.mjs serie/ep01/curta                # pés e câmeras
node estudio/eventos.mjs serie/ep01/curta renders/eventos.json
python3 serie/ep01/curta/som.py renders/eventos.json renders/som-curta.wav
node estudio/previa.mjs serie/ep01/curta 16x9              # prévia com som
node estudio/renderizar.mjs serie/ep01/curta 16x9          # 1080p, retomável
python3 estudio/conferir.py renders/ep01-curta-16x9.mp4 serie/ep01/curta
```

## Motores anteriores
```sh
scripts/instalar.sh                                        # Blender 5.2 LTS + extensões
uv venv .venv && uv pip install -p .venv/bin/python -r requirements.txt
.venv/bin/python serie/pixel/curta.py                      # curta em pixel art
blender -b -P cenas/teste_rig.py                           # mede o deslize dos pés
blender -b -P serie/teaser/cena.py -- renders/teaser3d     # quadros do teaser 3D
```
