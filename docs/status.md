# Status and how to resume

Updated on 27 December 2026.

## Done

- **Writing:** series bible, eight-episode season outline, full episode 1 script (42 shots).
- **Luma in Blender:** costume, hair, eyes and hat over the Ellie rig.
- **First Luma scene** (8.5 s, 204 frames, adapted from shots 1.5 and 1.6): walk, stop, listening gesture, dialogue, forest, sound and captions. Rendered in full: `amostras/luma_cena.mp4`.
- **Forest test** with the Sprite character: 3.5 s, preview quality.
- **three.js episode short** (60 s, block style): a full preview exists; the final render was never made.

## Measured on the Luma scene

| Check | Result |
|---|---|
| Planted-foot slide | 0.5 mm per frame at worst |
| Sole below or above ground | 0.6 mm at worst |
| Black or frozen frames | none |
| Loudness | −15.1 LUFS, peak −2.6 dBFS |
| Voice above background | 24 dB |

## Not done or not verified

- **Lip sync** was timed from the waveform and checked on stills only. Nobody has confirmed it by watching with sound.
- **Hair and skirt do not swing** when she walks. This is the most visible weakness.
- **Eyes:** slightly crossed when she looks sideways (around 6.6 s), and mostly white in the last half second, when the gaze goes too far to the side.
- **Arm:** still rises too fast, with the palm turned out (about 3.4 s).
- The independent review required by the brief (8/10 or more in story, animation, image and sound) has not been run on the Blender scene.
- No 9:16 version, thumbnail or publishing text for the Blender version.
- The current `estudio/renderizar.mjs` (parallel shots) has not been tested.
- The commands in `.claude/skills` still drive the three.js pipeline, not Blender.

## Render the Luma scene again

```sh
# two processes, two threads each; existing frames are skipped
S="blender -b assets/baixados/ellie/arq.blend -P estudio/blender/cena_luma.py -- renders/luma-quadros"
FIOS=2 $S 0-101 .5 14 & FIOS=2 $S 102-203 .5 14 & wait

python3 estudio/blender/acabar_luma.py renders/luma-quadros renders/luma.mp4
```

Expect about 80 minutes on 4 CPU cores. If you change the scene, delete the affected frames first: the script skips files that already exist and would mix two versions.

## Next steps

1. Watch the scene with sound to judge the lip sync.
2. Fix the sideways gaze and the arm, and add secondary motion to hair, skirt and hat.
3. Cut render time: remove what the camera never sees, reuse the background in the static shot, or render on a GPU. None of these has been measured.
4. Build the remaining scenes one at a time, approving each on a low-resolution preview.
5. Move the agents and commands to the Blender pipeline, then make the 9:16 version and publishing package.

At the current speed, a 60 s episode (1,440 frames) needs roughly 10 hours of rendering on 4 CPU cores.
