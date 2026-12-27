# Magick Universe

An original animated fantasy series, made almost entirely with code. Characters act, walk and talk through scripts; the same frame number always produces the same picture, so any shot can be re-rendered, resumed or fixed on its own.

![Luma in the cherry-pink forest](amostras/luma_bosque.png)

▶ [Preview of the first Luma scene](amostras/luma_previa.mp4) (8.5 s, low resolution, Portuguese voice and captions)

**The story.** In the Valley of Murmurs, crystals sing and every rune costs a sound: write one and you stop hearing something you love, forever. Luma, a 12-year-old apprentice who is only allowed to *read* runes, follows a three-note melody that always stops before the end.

## Status

Work is paused. Season 1 is outlined and episode 1 is scripted. The first Blender scene is animated and previewed; its final render is two thirds done. See [docs/status.md](docs/status.md) for what is finished, what is weak and how to resume.

## Three ways of making it

| Pipeline | Look | State | Docs |
|---|---|---|---|
| **Blender + ready-made characters** | Stylised 3D, Cycles lighting | **Current direction** | [docs/blender-pipeline.md](docs/blender-pipeline.md) |
| three.js + HyperFrames | Block-style 3D | Stopped at preview; reusable tooling | [docs/threejs-pipeline.md](docs/threejs-pipeline.md) |
| Python engines (`lib/`) | Pixel art and blocks | Early experiments | [docs/python-engines.md](docs/python-engines.md) |

## Quick start (current pipeline)

Linux x64 with Python 3.12 or newer. The first script needs root, installs Blender 5.2 LTS and ffmpeg, and downloads from blender.org. The second downloads about 500 MB of free models.

```sh
scripts/instalar.sh
python3 -m pip install numpy pillow
python3 scripts/baixar_blender.py

# one still, about 15 s on 4 CPU cores
blender -b assets/baixados/ellie/arq.blend -P estudio/blender/cena_luma.py -- renders/test 120 .4 8
```

## Layout

| Path | Contents |
|---|---|
| `serie/` | Series bible, season outline, episode 1 script and recorded voices (Portuguese) |
| `estudio/blender/` | Current pipeline: costume, scenes, sound, measuring |
| `estudio/*.mjs`, `estudio/motor/` | three.js pipeline |
| `lib/`, `cenas/` | Python engines and rig tests |
| `scripts/` | Installers and asset downloads |
| `docs/` | Documentation |
| `amostras/` | Sample images and videos |
| `partial-renders/` | Finished frames of the paused render |
| `.claude/` | Agents and commands for running the studio with Claude Code |
| `PROMPT-ESTUDIO.md` | The original studio brief and acceptance checklist (Portuguese) |

`renders/` and `assets/baixados/` are not in Git.

More: [the series in English](docs/series.md) (spoilers), [research notes](docs/research.md), [running the studio with Claude Code](docs/studio-with-claude.md).

Code identifiers, comments and the scripts themselves are in Portuguese, the language of the series. [docs/glossary.md](docs/glossary.md) translates the names you will meet in the code.

## Credits and rights

Luma is based on **Ellie** by Blender Studio (CC-BY 4.0). Nature models are from Poly Haven (CC0). Full list, with changes made, in [CREDITS.md](CREDITS.md). The credit to Blender Studio must accompany any published video.

The repository has no license file, so no permission is granted to reuse the original story, scripts or code.
