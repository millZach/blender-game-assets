# The hand and forearm kit

`hands/hands.py` runs inside Blender and makes a real human hand and forearm in one skin: 15 finger bones, at most 4 bones a vertex, about 2,100 triangles. Add `smooth=True` for rounder fingertips and knuckles when players see the hands up close: about 7,700. Its header and docstrings list every argument.

```python
import sys; sys.path.append("<this skill>/hands"); import hands
for s in "LR":
    hands.add(s, wrist[s], fingers[s], palm[s], length, elbow=elbow[s], arm_to=.85, armature=arm, hand_bone="Hand."+s, forearm_bone="Forearm."+s, shape=.5)
hands.paint("hand_colour.png", skin=(.94, .76, .64), look="flat")
hands.paint_arm("arm_colour.png", skin=(.94, .76, .64), look="flat", sleeve=.75)
hands.pose(arm, "L", "fist", frame=20)
hands.hang(arm, "L", range(1, 26))                 # last step of a walk or idle
```

If you assemble your body from arrays, `hands.build()` returns the same thing as arrays.

## Fit it

1. **Measure the reference**: wrist to middle fingertip, palm width, finger length and thickness, and the forearm's widest part against its wrist. Set `length`, `shape` (0 slim, 1 broad), `finger_length`, `finger_width` and `arm_width` from those, not from the defaults.
2. **Aim it.** `fingers` carries on the line from elbow to wrist. `palm` points where the reference palm faces, from the front and from the side.
3. **Give it the elbow**, and leave the outline alone: it is the best arm from past builds. `arm_to` stops the forearm just inside a sleeve. For a bare elbow use 1 and start the upper arm at the points in `ring`, so it stays one skin. Under a glove or long sleeve, leave `elbow` out and keep the open edge inside the cuff.
4. **Paint.** Hand and forearm meet at exactly `skin`. One pair of pictures serves both sides. `uv_box` and `arm_box` place them in your own texture. Add any marks the reference draws, and for lit looks add `hands/normal.png` to the hand.
5. **Outline it.** If the style has ink lines, the outline shell covers the hands too. It is what separates the fingers in a fist.

## Restyle it

Move, scale or sculpt the points as the style needs, and keep the loops, weights and bones. A heavy creature takes `shape=1`, `arm_width=2` and a `finger_width` above 1. For a missing finger, delete it and close the hole at the knuckle.

## Pose it

**Walk and idle: finish with `hands.hang()`** for each side, after the arm swing is keyed. Builds that kept the palm-forward hand of the reference sheet looked wrong as soon as they moved. It turns each palm to the thigh with the thumb in front, curls the fingers and lets the wrist trail the swing. Pass `twist_bone` if your forearm has one. If the arms hang wide, bring them in with `close`, and ease it off on the frames where a hand passes gear on the hip. Then watch the walk from the front: you should see the thumb side of each hand, not the palm.

`hands.POSES`: relaxed, open, fist, grip, point, pinch, thumbsup. `amount` blends from the modelled hand. Grip fits a bar about 1/6 of the hand length thick, so adjust the fingers to the real prop. In closed poses the fingers press into the palm, where flesh would give way: leave that when clip_check lists it.

## Credit

The hand is from Blender Studio's Human Base Meshes (CC0). The thumb poses use recordings from handy.js (MIT), so ship `hands/LICENSE.handy` with anything that uses `pose()`.
