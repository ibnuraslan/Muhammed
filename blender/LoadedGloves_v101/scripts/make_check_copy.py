"""Copy of the film with the cast rigs renamed to the MPFB bone names that pipeline/clip_scan.py, limb_check.py
and body_prop_cross.py expect (our Tripo rigs use short names). Adds non-deforming helper bones
(upperarm02, lowerarm02, wrist, jaw) that follow their parents. Only for running the checks.
blender -b film.blend --python make_check_copy.py -- check.blend"""
import bpy, sys
from mathutils import Vector as V
out = sys.argv[sys.argv.index('--') + 1]
bpy.context.scene.frame_set(int(sys.argv[sys.argv.index('--') + 2]) if len(sys.argv) > sys.argv.index('--') + 2 else 1500)   # a frame where every rig is visible (Frank's visibility is keyed)
REN = {'hips': 'pelvis', 'spine': 'spine03', 'chest': 'spine05', 'neck': 'neck01'}
for s in ('L', 'R'):
    REN.update({f'clav.{s}': f'clavicle.{s}', f'upperarm.{s}': f'upperarm01.{s}', f'forearm.{s}': f'lowerarm01.{s}',
                f'thigh.{s}': f'upperleg01.{s}', f'shin.{s}': f'lowerleg01.{s}'})
for ao in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    for old, new in REN.items():
        if old in ao.data.bones: ao.data.bones[old].name = new
    bpy.context.view_layer.objects.active = ao
    hid = ao.hide_viewport; ao.hide_viewport = False; ao.hide_set(False)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ao.data.edit_bones
    for s in ('L', 'R'):
        for src, nm in ((f'upperarm01.{s}', f'upperarm02.{s}'), (f'lowerarm01.{s}', f'lowerarm02.{s}')):
            b = eb.new(nm); b.head = eb[src].head; b.tail = eb[src].tail; b.roll = eb[src].roll; b.parent = eb[src]; b.use_deform = False
        h = eb[f'hand.{s}']; b = eb.new(f'wrist.{s}'); b.head = h.head; b.tail = h.head + (h.tail - h.head).normalized() * 0.01
        b.parent = eb[f'lowerarm01.{s}']; b.use_deform = False
    hd = eb['head']; j = eb.new('jaw'); j.head = hd.head + V((0, -0.03, 0.02)); j.tail = hd.head + V((0, -0.10, 0.0)); j.parent = hd; j.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    ao.hide_viewport = hid
for o in bpy.data.objects:   # the keyed hand mask changes vertex counts mid-film; the checks need stable topology
    m = o.modifiers.get('HideHands') if o.type == 'MESH' else None
    if m: o.modifiers.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('CHECK_COPY', out)
