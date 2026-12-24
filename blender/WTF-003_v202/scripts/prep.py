"""WTF-003 v201 stage 1: reuse the SUR-001 v201 packed file (claude/sur-001-v201) as the set + cast library.
blender -b SUR-001_v201_60fps.blend --python prep.py -- OUT_base.blend
Strips every animation, deletes the SUR-only story props (knife, eye pads, bandage, skull/brain section, devices, camera),
keeps: OR (Set A), ward (Set B), the sky-blue cyc stage, MAIN/OLDER/SECOND with scrubs, caps, masks, gloves, IK helpers."""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene

def clear_anim(idb):
    ad = getattr(idb, 'animation_data', None)
    if ad:
        ad.action = None
        for d in list(ad.drivers):
            pass                       # rig drivers (shoulder raise, jaw viseme) are kept
for coll in (bpy.data.objects, bpy.data.shape_keys, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.worlds,
             bpy.data.meshes, bpy.data.node_groups, bpy.data.scenes):
    for idb in coll:
        clear_anim(idb)
        nt = getattr(idb, 'node_tree', None)
        if nt is not None: clear_anim(nt)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)

KILL = ['Knife_Head', 'Knife_HeadPivot', 'EyePad', 'GauzeRing', 'WardEyePad', 'HeadBandage', 'Knife_FreePivot', 'Knife_Free', 'FilmCam']
for n in KILL:
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for cn in ('DEVICES', 'SET_C'):
    c = bpy.data.collections.get(cn)
    if not c: continue
    for o in list(c.all_objects):
        if o.name in ('Cyc', 'SC_Key', 'SC_Fill', 'SC_Rim'): continue      # keep the sky-blue stage + its lights
        bpy.data.objects.remove(o, do_unlink=True)
# every object visible (SUR keyed visibility; actions are gone so reset the flags)
for o in bpy.data.objects:
    o.hide_render = False; o.hide_viewport = False
if sc.sequence_editor:
    for st in list(sc.sequence_editor.strips_all): sc.sequence_editor.strips.remove(st)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('BASE', OUT, len(bpy.data.objects), 'objects')
