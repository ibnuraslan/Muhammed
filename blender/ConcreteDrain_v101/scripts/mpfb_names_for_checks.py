"""Rename the rig_tripo bones to MPFB-style names so pipeline/clip_scan.py, limb_check.py and body_prop_cross.py
recognise the characters. Run on a COPY only:  blender -b film.blend --python mpfb_names_for_checks.py -- out_copy.blend"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
MAP = {"hips": "pelvis", "spine": "spine05", "chest": "spine01", "neck": "neck01", "head": "head"}
for s in ("L", "R"):
    MAP.update({f"shoulder.{s}": f"clavicle.{s}", f"upperarm.{s}": f"upperarm01.{s}", f"forearm.{s}": f"lowerarm01.{s}",
                f"thigh.{s}": f"upperleg01.{s}", f"shin.{s}": f"lowerleg01.{s}", f"foot.{s}": f"foot.{s}"})
for r in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    for b in r.data.bones:
        if b.name in MAP:
            old = b.name
            b.name = MAP[old]
    for c in r.children:
        if c.type == 'MESH':
            for g in c.vertex_groups:
                if g.name in MAP:
                    g.name = MAP[g.name]
            if not c.name.endswith("_body"):
                pass
    print("RENAMED", r.name, [b.name for b in r.data.bones][:6])
# non-deforming helper bones limb_check samples (same axis as the real segment)
for r in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    if r.animation_data:
        for fc in list(getattr(r.animation_data.action, 'fcurves', [])):
            pass
    for f in (100, 2000, 2500):
        bpy.context.scene.frame_set(f)
        if r.visible_get():
            break
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode='EDIT')
    E = r.data.edit_bones
    for src, dst in [("upperarm01.L", "upperarm02.L"), ("upperarm01.R", "upperarm02.R"), ("lowerarm01.L", "lowerarm02.L"),
                     ("lowerarm01.R", "lowerarm02.R"), ("head", "jaw"), ("spine01", "spine03"), ("hand.L", "wrist.L"), ("hand.R", "wrist.R")]:
        if src in E and dst not in E:
            b = E.new(dst); b.head, b.tail, b.roll = E[src].head.copy(), E[src].tail.copy(), E[src].roll
            b.parent = E[src]; b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=out)
