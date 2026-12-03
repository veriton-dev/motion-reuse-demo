"""Control: run the same orientation check on the VERBATIM-copy retarget.
If the check is meaningful, this must FAIL on the 35 degree roll difference."""
import json, math, sys
import bpy
sys.path.insert(0, ".")
import havc_motion_reuse as H

bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
col = bpy.data.collections.new("C"); bpy.context.scene.collection.children.link(col)
short = H.make_rig("S", H.SHORT, col, (0,0,0), 0.0)
tall  = H.make_rig("T", H.TALL,  col, (0,0,0), 35.0)
H.author(short)

# verbatim copy of bone-local quaternions — the naive retarget
tall.animation_data_create()
tall.animation_data.action = bpy.data.actions.new("Naive")
for f in range(1, H.FRAMES+1):
    bpy.context.scene.frame_set(f)
    pose = {pb.name: pb.rotation_quaternion.copy() for pb in short.pose.bones}
    for pb in tall.pose.bones:
        pb.rotation_quaternion = pose[pb.name]
        pb.keyframe_insert("rotation_quaternion", frame=f)

rest_s = {b.name: b.matrix_local.to_quaternion() for b in short.data.bones}
rest_t = {b.name: b.matrix_local.to_quaternion() for b in tall.data.bones}
worst = 0.0; wb = None
for f in range(1, H.FRAMES+1):
    bpy.context.scene.frame_set(f)
    for bn in rest_s:
        ds = short.pose.bones[bn].matrix.to_quaternion() @ rest_s[bn].inverted()
        dt = tall.pose.bones[bn].matrix.to_quaternion() @ rest_t[bn].inverted()
        a = math.degrees(ds.rotation_difference(dt).angle)
        if a > worst: worst, wb = a, bn
print("NAIVE_JSON " + json.dumps({"method":"verbatim local-quaternion copy",
    "max_bone_orientation_error_deg": round(worst,3), "worst_bone": wb,
    "check_rejects_naive": worst > 1.0}))
