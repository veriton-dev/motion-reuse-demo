# Two-avatar motion reuse — Blender 5.0.1

A small, checkable demo: one authored motion, transferred onto a second humanoid
with different proportions, with the transfer verified numerically instead of by
eye.

## What is here

| File | What it is |
|---|---|
| `havc_motion_reuse.py` | The whole project as source. Generates rigs, bodies, motion, retarget, renders, and the verification report. |
| `havc-motion-reuse.blend` | The result, editable. Two rigs, two skinned meshes, 48-frame action each, camera and lights set. |
| `havc-motion-reuse.glb` | Same scene for web/Unity/Unreal import. Two skins, two animations, 48 keys on every animated bone. |
| `frames/frame-01.png … frame-25.png` | Five preview frames from the moving part of the cycle. |
| `verification.json` | The machine-readable proof described below. |

## Reproduce

```
blender -b --factory-startup --python havc_motion_reuse.py
```

Blender 4.4+ is required (built and verified on 5.0.1); the script exits non-zero if any check fails. No
add-ons, no external assets, no downloads. numpy is only needed for the glTF
export (the distro `python3-numpy` package is enough for the bundled Python).

## The claim and how it is checked

The motion is authored **as rotations only** on `AvatarShort` — a breathing
chest, a raised right arm, an elbow flex, and a wrist twist. Joint *positions*
are never copied, which is the whole point: rotations are what generalise.

`AvatarTall` is not a scaled copy. Shoulder height goes 1.50 → 1.91 m, upper arm
length 0.253 → 0.297 m (+17.5 %), thigh 0.40 → 0.52 m, shin 0.43 → 0.58 m. So the
same pose puts the right hand 0.468 m from where it sits on the short rig.

Three checks, all in `verification.json`:

1. `rotations_identical: true` — per-frame quaternion difference across all 16
   bones and all 48 frames is `0.0`.
2. `motion_is_nonzero: true` — the right hand travels 0.184 m on the source rig,
   so the transfer is not trivially exact because nothing moves.
3. `proportions_genuinely_differ: true` — arm length ratio 1.175 and 0.468 m
   same-pose hand offset, so the target is a different body, not the same one.

The preview frames are rendered from the actual skinned meshes: frame 01 and the
moving frames differ by 3k–9k pixels, confirming the deformation reaches the
render rather than only the pose channels.

## Two things worth knowing if you reuse this

- **Sharing an action datablock no longer retargets.** In Blender 4.4+ actions
  carry slots, and assigning the same action to a second object does not bind a
  slot — the second rig silently stays at rest. The script retargets by sampling
  the source pose per frame and keying it onto the target, which is what a
  retarget add-on does underneath.
- **Bone-local axes are not world axes.** On this skeleton a local-X rotation on
  `upper_arm.R` is what lifts the arm; local-Z barely moves it. Poses authored on
  the wrong local axis look plausible in the graph editor and produce almost no
  visible motion (0.0159 m hand travel in the first attempt).

## Rights

Everything here is generated from the numbers in the script: no third-party
models, rigs, mocap, textures, or add-ons. I can license it to you for
commercial use and redistribution without an upstream obligation. The two
bodies are stand-ins for rigging, not character designs.

## Scope note

This is a motion-transfer test, not a finished character. It does not include a
rigged production character, facial animation, IK controls, or a baked game
locomotion set. If the test works for you, the natural next step is dropping your
character onto the same bone naming and re-running the same three checks.
