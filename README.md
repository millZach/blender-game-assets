# blender-game-assets

> **This skill is now called [Mesh Wizard](https://github.com/millZach/Mesh-Wizard).** This repository is archived and no longer updated.

A skill that helps coding agents make better game characters and props in Blender. It works with Codex, Claude Code and Gemini CLI.

It is a short checklist of the faults that agents' Blender models usually ship with, plus a ready-made hand they can fit to any character. The agent still builds the model its own way.

![Three characters, each built without and with the skill](examples/overview.jpg)

Each pair above was made by the same model (GPT-6.3 Astra, xhigh) from the same picture and the same request. Only the skill differs.

## What it changes

**Girl.** The hands are closer to the picture, the fist closes, and the coat moves with the leg. Her face can blink and talk.

![The girl's face, open hand and fist](examples/girl.jpg)

**Guy.** The face is closer to the picture and the hands look natural.

![The guy's face and open hand](examples/guy.jpg)

**Monster.** This one is a split. The skill gave better open hands and bigger teeth. The build without it has better skin colour, better bark plates and a fist that closes.

![The monster's head, open hand and roar](examples/monster.jpg)

Turn all six around in your browser: [girl](https://github.com/millZach/agent-demos/tree/main/prompts/canal-lamplighter), [guy](https://github.com/millZach/agent-demos/tree/main/prompts/clock-repairman), [monster](https://github.com/millZach/agent-demos/tree/main/prompts/bog-monster).

## Install

Codex and Gemini CLI:

```bash
git clone https://github.com/millZach/blender-game-assets ~/.agents/skills/blender-game-assets
```

Claude Code:

```bash
git clone https://github.com/millZach/blender-game-assets ~/.claude/skills/blender-game-assets
```

Then ask for what you want. The skill loads by itself when you ask for a Blender game asset:

> Make the character in reference.png as a playable character for my third-person game, in Blender, with a walk loop.

You need Blender. The skill was tested on 5.2. `line_up.py` also needs Python with Pillow and NumPy.

## What is in here

| | |
|---|---|
| [SKILL.md](SKILL.md) | The checklist: plan, mesh, face, hands, texture, and checks on the exported file |
| [HANDS.md](HANDS.md) | How to fit, paint and pose the ready-made hand and forearm |
| [SCULPTING.md](SCULPTING.md) | Sculpting and remeshing traps in Blender |
| [hands/](hands) | The hand itself: 15 finger bones, seven poses, paint for flat and lit looks |
| [scripts/clip_check.py](scripts/clip_check.py) | Finds parts that pass through other parts, standing and in every animation |
| [scripts/line_up.py](scripts/line_up.py) | Lays the drawing's lines over a render to show where a face is off |

## How it was tested

The first version told agents how to work: sculpt, retopologise, bake, rig. It never beat having no skill. So it was cut down to only the faults that kept showing up, and each later version was tried on a new character.

[Kite Flyer](https://github.com/millZach/agent-demos/tree/main/prompts/kite-flyer) is one character built eight times. Two AI reviewers scored six of the builds without knowing which was which:

| Out of 10 | No skill | Checklist | Checklist and ready-made hand |
|---|---|---|---|
| Hands | 4.4 | 5.4 | **6.6** |
| Everything else | 6.3 | **7.1** | 6.9 |

The skill has changed since those scores. The final two Kite Flyer builds and the three characters above were compared by eye.

## Limits

- **It is slower.** The girl and guy took 51 and 56 minutes instead of 32 and 34. The monster took 78 instead of 30.
- **Anime outlines cost triangles.** They made up nearly half of the girl and the guy. Leave them out if you need a lighter model.
- **Creatures gain less than people.** The ready-made hand is a human one.
- **Small tests.** There are one or two builds per setup, so small differences may be luck. Nearly all of them used GPT-6.3 Astra in Codex.
- **No game engine tests yet.** The models were checked in Blender and in the browser.

## Licence

MIT. See [LICENSE](LICENSE).

The hand shape comes from Blender Studio's Human Base Meshes (CC0). The thumb poses use recordings from [handy.js](https://github.com/stewdio/handy.js) by Stewart Smith (MIT). If your model uses `hands.pose()`, ship [hands/LICENSE.handy](hands/LICENSE.handy) with it.
