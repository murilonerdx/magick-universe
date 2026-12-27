# Blender pipeline

Rule of this pipeline: **the character comes from a professional artist under a free license; the studio does the acting, set, light, camera, effects, sound and edit.** Characters sculpted by code were rejected twice.

## Files

| File | Purpose |
|---|---|
| `estudio/blender/luma.py` | Turns Ellie into Luma and provides pose helpers |
| `estudio/blender/cena_luma.py` | The Luma scene: set, acting, camera and light |
| `estudio/blender/acabar_luma.py` | Its glow, captions, sound mix and 1080p encode |
| `estudio/blender/medir_luma.py` | Measures foot slide and limb jumps without rendering |
| `estudio/blender/bosque.py`, `acabar.py` | Earlier forest test with the Sprite character |
| `scripts/baixar_blender.py` | Downloads and verifies every external asset |

## Commands

```sh
blender -b assets/baixados/ellie/arq.blend -P estudio/blender/cena_luma.py -- <folder> <frames> [scale] [samples]
```

- `<frames>`: a range (`0-95`, skips existing files) or a list (`30,120`, always re-renders).
- `scale`: `.25` for previews, `.5` for final. Finishing upscales to 1920×1080.
- `samples`: 5 for previews, 14 for final.
- `FIOS=2` sets threads per process. On 4 cores, two processes with two threads each worked well.

| Setting | Time per frame, per process | Whole scene, two processes |
|---|---|---|
| `.25`, 5 samples | about 10 s | about 17 min |
| `.5`, 14 samples | 40–50 s | about 80 min |

Measured on 4 CPU cores without a GPU.

```sh
python3 estudio/blender/acabar_luma.py <folder> <output.mp4>   # needs all 204 frames
FAIXA=0-38 blender -b assets/baixados/ellie/arq.blend -P estudio/blender/medir_luma.py -- /tmp/x 1
```

The finishing script expects the Inter font at `/usr/share/fonts/opentype/inter/Inter-Bold.otf`; change `fontfile` in `leg()` if yours is elsewhere.

## Workflow for a scene

1. Record the voice first; its waveform sets the timing.
2. Render two or three stills at `.4` and look at them.
3. Run `medir_luma.py`. Fix slides and jumps before rendering more.
4. Render the whole scene at `.25`, add sound, and watch it.
5. Only then render at `.5`, in resumable ranges.

## How the Luma scene works

`quadro(q)` builds frame `q` from its number alone: it resets every bone, then applies walk, arms, head, face, camera, lights and particles. Nothing accumulates between frames.

- **Shot A, frames 0–73:** Luma walks towards the camera behind three singing lights, which fade as the melody stops.
- **Shot B, frames 74–203:** she cups her ear, looks around, says her two lines, and a cyan light answers.
- **Walk:** `CT` and `CX` hold the frame and position of each footfall. A planted foot stays fixed in the world while the body moves over it. Footstep sounds use the same frames.
- **Mouth:** `SIL` maps syllables to mouth poses, counted from `FALA` (98), the frame where the recording starts.
- **Blinks:** centre frames in `PISCA`.

## Ellie rig notes

The character faces −Y, Z is up, and she is about 1.32 m tall (1.6 m with the hat).

| Control | Effect |
|---|---|
| `root` | Moves the whole character |
| `IK-MSTR-Foot.L/R` | Foot; local y+ forward, z+ up |
| `ROLL-Foot.L/R` | x+ lifts the heel over the planted toe, x− lands on the heel |
| `MSTR-Spine_Torso`, `_Hips`, `_Chest` | Body weight and twist |
| `FK-Neck`, `FK-Head` | Head |
| `PRP-UpperArm.L/R` → `ik_left_arm`, `ik_right_arm` | 0 = rotate the arm by hand, 1 = hand follows a target |

Helpers in `luma.py`: `vestir()` dresses her, `aplicar(pose, weight)` applies a library pose, `olhar(side, up)` aims the eyes, `braco_solto(side)` hangs an arm.

## Pitfalls already paid for

- **Rendering re-evaluates the action and erases manual poses.** Detach it first with `animation_data.action = None`. Never call `animation_data_clear()`: it deletes the face drivers.
- **Eyes that point straight ahead look crossed.** They need a small outward offset: `ABRE = .07` for Ellie, about 18° per eye for Sprite. Let the head do most of the turn.
- **The gaze target must follow the head,** or the pupils vanish when it tilts. `olhar()` handles this.
- **Some files are set to video output.** Set `image_settings.media_type = 'IMAGE'` before choosing PNG.
- **Sprite's walk is animated on twos.** Switch its keys from CONSTANT to BEZIER when the camera moves.
- **Downloaded `.blend` files are untrusted.** Keep auto-run of embedded scripts off, which is the default in background mode.
