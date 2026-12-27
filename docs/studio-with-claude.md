# Running the studio with Claude Code

`PROMPT-ESTUDIO.md` is the brief: request, technical rules, stages, acceptance checklist and limits. Agents and commands are in `.claude/`, written in Portuguese.

## Agents

| Agent | Role |
|---|---|
| `roteirista` | Story, dialogue and shot table |
| `storyboard` | Framing and shot length |
| `cenografo` | Sets and props |
| `animador` | Acting, walk, face and mouth |
| `luz-e-efeitos` | Light, fog, particles and magic |
| `som` | Voices, music, effects and mix |
| `montador` | Edit, captions, credits and versions |
| `critico` | Independent review; sees only the video and the script |

## Commands

| Command | What it does |
|---|---|
| `/novo-episodio` | Idea to approved script, with a cold read |
| `/previa` | Preview with sound and contact sheet |
| `/renderizar` | Resumable final render |
| `/revisar` | Independent review with scores |

`/previa` and `/renderizar` drive the three.js pipeline and have not been moved to Blender yet.

## Limits set by the owner

- Free to do: edit this repository, install dependencies, render, use up to 1,000 ElevenLabs credits per episode, and push to the working branch.
- Ask first: spend more, generate paid images or video, publish on social networks, or delete the owner's work.
- Only original or freely licensed material, recorded in [CREDITS.md](../CREDITS.md). No Mojang assets, logos or characters.
