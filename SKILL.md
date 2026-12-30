---
name: blender-game-assets
description: Checklist of the faults Blender game assets usually ship with. Use when making a character, creature, prop, weapon or environment piece in Blender, and when retopologising, baking, skinning or rigging an existing mesh. Replicas of real vehicles use replica-garage.
---

# Blender game assets

Build it your own way. Past builds looked good and still shipped with the faults below, so read the whole list before modelling, then check every line on the exported file. If you sculpt or remesh, read [SCULPTING.md](SCULPTING.md) first.

## Plan

- **Rigged later.** Treat every character or creature as one that will be animated, even when nobody says so. List each part that should move and give it geometry plus a bone or shape key: both eyelids, a mouth that opens (mouth shapes on a painted anime face), eyes, fingers, toes, tail, hair and loose gear.
- **Reference is the spec.** Match its colours, proportions and exact details: the same number of studs, locks and seams.
- **Budget.** Set a triangle count for the camera distance, outline shell included. Spend it on the silhouette, hands and joints.

## Mesh

- **One continuous skin** for the body: head, neck, limbs, fingers, toes and tail. Eyes, lids, teeth, hair, clothes and gear can be separate.
- At least three loops around every joint that bends, in even rows of quads. Save weight by dropping whole loops, and keep Decimate for parts that never bend.
- **Solid stays solid.** Nothing passes through anything else, standing or moving: skin inside clothes, each layer inside the next, gear outside them all. Delete skin that is always covered, and copy weights from the surface below onto whatever is worn over it. Loose coats, skirts and scarves get their own bones. Parent the front panels of a long coat or skirt to the thighs, so any pose lifts the cloth with the leg, then key the walk's swing on top. Bury only edges nobody can see.
- **Worn things touch.** Straps, collars, clips and pockets follow the surface under them with no gap from the side or back. Sleeves slope off the shoulder in one line, as on the best coat so far, with no puffed top or ledge. Its stitching ran thin and even beside every edge.

## Face

Lay the front render over the reference on both pupils with [scripts/line_up.py](scripts/line_up.py), and move the mesh and paint until the features sit on the red lines. Then do the side. Past builds that skipped this shipped with:

- **Sleepy eyes.** The lid covered half the iris and the lash line was a thread. Match how much iris and white shows, how bright the iris is and how thick the brow and lash line are. On an anime face the upper lash line is the boldest mark below the brow.
- **The wrong jaw.** The chin ran long and pointed. Match the chin's height and width and the corner of the jaw.
- **A lost jaw line.** It broke up or blurred into the neck. In a drawn style keep one clean line from ear to ear, with a hard-edged shadow under it and no soft airbrushing on the skin.

## Hands and forearms

Every past build got these wrong: sausages stuck into a mitten, or straight sticks fanned off a flat palm. For any hand with four fingers and a thumb, **start from the finished one in [hands/](hands/hands.py)**. It brings hand and forearm in one skin, finger bones, seven poses and paint for flat and lit looks. Read [HANDS.md](HANDS.md) before you build the arms. Then hold the result, or any hand you shape yourself, to these:

- The palm is a cupped wedge, narrow at the wrist and widest at the knuckles. The thumb grows from a thick pad beside the wrist and faces across the fingers.
- Knuckles sit on an arc, highest at the middle finger. Fingers flow out of the back of the hand there, with webbing about halfway to the next joint.
- Each finger has its own length and a slight curl, and narrows smoothly to the tip. Joints show as low knuckles on the back and creases on the palm side, never as a band around the finger.
- Nails sit into the fingertip, centred. The forearm widens evenly from a narrow wrist, with no dent or step. The hand is one piece of colour with the arm, with no line at the wrist or where fingers and thumb join.

## Texture

- **Flat look** (anime, cel, unlit): paint only the shadows the art style would draw, as clean shapes. Every part keeps its true colour from every angle, so baked occlusion stays out of the colour map.
- **Lit look**: bake the normal and occlusion maps from high-poly detail and keep them as separate maps. Unity and Godot use Blender's green channel, Unreal needs it flipped.
- Colour and detail run unbroken across the neck, limb joins and seams, and from the face round to the back of the head. A front view projected onto the head smears the temples, cheeks, ears and neck: paint those from the side view.

## Check the exported file

Import it into a clean scene or the engine, and fix what you find.

1. **Every part, close up.** Render front, both sides, back, three-quarter and game camera, then the face, side of the head, both sides of each hand, feet, garment edges and gear. Put each beside the same crop of the reference at the same size.
2. **Colours, measured.** Take each part's median colour from the same spot in the reference and in an evenly lit render. Subtract the shift all parts share, then fix any part more than 5 away in Lab.
3. **Poses.** Run, crouch, overhead reach, twist, head turn, fist, blink and open mouth. Fix weights first. If a joint still collapses, fix its loops.
4. **Clipping.** Key those poses as an extra action and run [scripts/clip_check.py](scripts/clip_check.py) on the export. It tests every part against every other. Clear each clash that shows from outside.
5. **Walk**, from the side and front. Feet stay planted, knees straighten as each foot lands, hips shift and turn against the shoulders, hair and gear trail behind, and the last frame meets the first. Hands hang close and clear of the body, palms to the thighs, thumbs in front, fingers softly curled. `hands.hang()` does this.
6. **Fresh eyes.** Builders pass their own faults. Give the reference and the step 1 renders, and nothing about the build, to an agent that did not make it. Ask for every difference and fault, worst first, naming hands, clothes and colours. Fix them and ask a new agent, up to three rounds. If you cannot start one, write three differences for each crop before you judge any.

**Done when** every line above passes on the exported file, or is named in your notes as a known fault, along with whatever the last reviewer still saw.
