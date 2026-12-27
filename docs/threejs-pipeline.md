# three.js pipeline

A block-style engine built with three.js and assembled with HyperFrames. It produced a full 60 s preview of episode 1, scenes 1–2. The look was not approved, so work moved to [Blender](blender-pipeline.md). The quality checks and render tooling are still useful.

## Files

| File | Purpose |
|---|---|
| `estudio/motor/` | Engine: base, body, actor, light, world, textures |
| `estudio/verificar.mjs` | Checks feet, camera obstruction and cuts without rendering |
| `estudio/eventos.mjs` | Exports sound cues from the animation |
| `estudio/quadro.mjs` | Takes stills at chosen frames |
| `estudio/previa.mjs` | Half-resolution preview with sound |
| `estudio/montar.mjs` | Builds the HyperFrames project |
| `estudio/renderizar.mjs` | Resumable 1080p render, one file per shot |
| `estudio/conferir.py` | Checks a finished video: black or frozen frames, flashes, loudness, peaks |
| `estudio/bocas.py` | Mouth opening from voice volume, 24 values per second |
| `estudio/temas.json` | Presets of sky, fog, light and music by genre |
| `serie/ep01/curta/` | The episode short: scenes, timeline, sound and voices |

## Commands

Needs Node 22, ffmpeg, and Playwright with Chromium. `previa.mjs` and `quadro.mjs` load Playwright from `/opt/node22/lib/node_modules`; that path may need changing on your machine.

```sh
npm ci
python3 -m pip install -r requirements.txt
node estudio/verificar.mjs serie/ep01/curta
node estudio/eventos.mjs serie/ep01/curta renders/eventos.json
python3 serie/ep01/curta/som.py renders/eventos.json renders/som-curta.wav
node estudio/previa.mjs serie/ep01/curta 16x9
node estudio/renderizar.mjs serie/ep01/curta 16x9     # rewritten for parallel shots, not tested
python3 estudio/conferir.py renders/ep01-curta-16x9.mp4 serie/ep01/curta
```

Use `9x16` for the vertical version, which is reframed rather than cropped.

## Rules worth keeping

- Every frame is a pure function of time; random values are seeded.
- Walk phase comes from distance travelled, never from time.
- At most three flashes per second (photosensitivity).
- If a check fails, fix the cause. Never loosen the limit.
