# Research notes

Researched on 27 December 2026. Licenses are as stated on each page at that date.

## Free character rigs

| Rig | License | Strengths | Limits | Decision |
|---|---|---|---|---|
| [Ellie](https://studio.blender.org/characters/ellie/) (Blender Studio) | CC-BY | Full face, mouth and eye poses, hand poses | Blender only | **Luma** |
| [Sprite](https://studio.blender.org/characters/sprite/) (Blender Studio) | CC-BY | 15 ready animations, full face | Blender only | Forest test |
| [Snow](https://studio.blender.org/characters/snow/), [Rain](https://studio.blender.org/characters/rain/v2/), [Storm](https://studio.blender.org/characters/storm/) (Blender Studio) | CC-BY | Among the best free faces | Blender only | Future characters |
| [KayKit Adventurers](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) | CC0 | Mage, rogue, knight, barbarian; 76 animations | Still face: cannot talk or blink | Possible extras |
| [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) | CC0 | More than 120 human movements, 45 in the free version | Needs retargeting; no face | Source of movement |
| [Kenney Blocky Characters](https://opengameart.org/content/blocky-characters) | CC0 | 18 looks, 27 animations | Simple body, no face | Crowd reserve |
| Minecraft rigs for Blender | varies | Classic look | Many use Mojang textures | **Do not use** |

## Foot slide

Largest slide of the planted foot per frame, in blocks, from `cenas/compara_rigs.js`:

| Rig | Walk | Run |
|---|---|---|
| Own three.js rig, v2 | 0.00000004 | 0.00000004 |
| KayKit | 0.019–0.032 | 0.012–0.031 |

KayKit was measured at the best constant speed for each cycle.

## Story

- **Cold read:** a reader who does not know the series gets only what is seen and heard. This changed the short: several lines only made sense to someone who had read the script.
- Link scenes with "therefore" and "but", never only "and then".

## Technical

- HyperFrames moves the scene through the `hf-seek` event and waits for `window.__hf.buildReady`.
- At most three flashes per second (WCAG 2.3.1).
- Loudness target: −15 LUFS.
- Sprite's `ANI-Sprite_Walk` moves forward 0.0068 m per frame along −Y, with planted feet, until about frame 200.

Rig handling lessons are in [blender-pipeline.md](blender-pipeline.md).
