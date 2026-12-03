# Two-avatar motion reuse — Blender 5.0.1

One authored motion, transferred onto a second humanoid that differs in both
proportions **and bone roll**, with the transfer verified numerically instead of
by eye — and a negative control showing the check actually rejects a naive
transfer.

## Files

| File | What it is |
|---|---|
| `havc_motion_reuse.py` | The whole project as source. Builds rigs, bodies, motion, retarget, renders, and the verification report. |
| `havc-motion-reuse.blend` | The result, editable. Two rigs, two skinned meshes, 48-frame action each, camera and lights set. |
| `havc-motion-reuse.glb` | Same scene for web/Unity/Unreal import. Two skins, two animations, 48 keys per animated bone. |
| `frames/frame-01.png … frame-25.png` | Five preview frames from the moving part of the cycle. |
| `verification.json` | The machine-readable proof described below. |

## Reproduce

```
blender -b --factory-startup --python havc_motion_reuse.py
```

Blender 4.4+ required, built and verified on 5.0.1. Exits non-zero if any check
fails. No add-ons, no external assets, no downloads. `numpy` is needed only for
the glTF export (the distro `python3-numpy` suffices for Blender's bundled
Python).

## The claim

The motion is authored **as rotations only** on `AvatarShort`: breathing chest,
raised right arm, elbow flex, wrist twist. Joint *positions* are never copied —
rotations are the thing that generalises.

`AvatarTall` differs two ways:

1. **Proportions** — shoulder height 1.50 → 1.91 m, upper arm 0.253 → 0.297 m
   (+17.5%), thigh 0.40 → 0.52 m, shin 0.43 → 0.58 m.
2. **Bone roll** — 35° on the arm and hand chain. Rolling a bone about its own
   axis does not move it, so both rigs look identical at rest while a bone-local
   rotation means a different thing on each. Rigs from different tools almost
   never agree here.

## How it is checked

`verification.json`, three checks:

1. `orientation_preserved: true` — comparing each bone's rotation **delta from
   its own rest pose** in armature space, the worst error over 16 bones × 48
   frames is `0.0°`.
2. `motion_is_nonzero: true` — the right hand travels 0.184 m on the source rig,
   so exactness is not "nothing moves".
3. `proportions_genuinely_differ: true` — arm length ratio 1.175 and a 0.469 m
   same-pose hand offset, so the target is a different body.

## The negative control

`naive_control.py` runs the identical check on the naive transfer (copying
bone-local quaternions verbatim):

```
verbatim local-quaternion copy → max_bone_orientation_error_deg: 52.793 (forearm.R)
roll-correct retarget          → max_bone_orientation_error_deg: 0.0
```

A check that passes everything proves nothing. This one rejects the naive method
by 52.8° and accepts the correct one at 0.0°.

## Three things worth knowing before you reuse this

**1. Sharing an Action no longer retargets.** In Blender 4.4+ actions carry
slots. Assigning the same action to a second object leaves
`animation_data.action_slot` null and the second rig silently stays at rest —
measured: `target_is_animated: false`, deviation 0.0, while the source moves.
The fix is to sample the source and key the target, which is what a retarget
add-on does underneath.

**2. Bone-local axes are not world axes.** On this skeleton a local-X rotation
on `upper_arm.R` lifts the arm; local-Z barely moves it. Poses authored on the
wrong local axis look plausible in the graph editor and produce almost no
visible motion — 0.0159 m of hand travel in the first attempt versus 0.184 m
once corrected.

**3. Copying bone-local quaternions is not a retarget.** It happens to work when
both rigs share bone rolls — which is why a demo built from two rigs with roll 0
can look like proof and be worthless. Measured on identical geometry with a 35°
roll difference, verbatim copying moves the hand 0.281 m from where it belongs,
*larger than the 0.167 m arc it was meant to trace*. The retarget here instead
takes each bone's armature-space rotation delta and re-expresses it in the
target's rest frame.

A related measurement, because it is the obvious question: does copying local
quaternions preserve *world* motion? No — 0.0 m deviation at roll 0°, 0.281 m at
35°, 0.658 m at 90°.

## Rights

Everything is generated from the numbers in the script: no third-party models,
rigs, mocap, textures, or add-ons. I can license it for commercial use and
redistribution with no upstream obligation. The two bodies are rigging
stand-ins, not character designs.

## Scope

This is a motion-transfer test, not a finished character: no facial animation,
no IK controls, no baked locomotion set. The natural next step is dropping your
character onto the same bone naming and re-running the same three checks.
