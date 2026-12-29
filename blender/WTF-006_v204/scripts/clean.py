"""WTF-006 stage 0: strip the SUR-001 v201 packed scene (OR set, cast in scrubs, gantry, monitors, stage cyc) down to a clean base.
blender -b SUR-001_v201_60fps.blend --python clean.py -- base.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
OB = bpy.data.objects
def kill(o):
    for c in list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(o, do_unlink=True)
# SUR story props / devices / ward / skull section
for n in ('Knife_HeadPivot', 'Knife_FreePivot', 'EyePad', 'GauzeRing', 'WardEyePad', 'HeadBandage', 'Logo_Gown', 'Dev_EyeRingPop',
          'Blanket', 'BodyDrape', 'Pillow', 'SEC', 'Dev_AccessRing', 'DrapeArch', 'Knife_Head', 'Knife_Free'):
    if n in OB: kill(OB[n])
for cn in ('DEVICES', 'SET_B'):
    c = bpy.data.collections[cn]
    for o in list(c.all_objects):
        if o.name in OB: bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
for o in list(bpy.data.collections['SET_C'].objects):
    if o.name.startswith('Dev_'): bpy.data.objects.remove(o, do_unlink=True)
for o in list(OB):
    if o.name.startswith(('Dev_', 'Knife')): bpy.data.objects.remove(o, do_unlink=True)
# clear every action (drivers stay), make everything visible again
def clr(idb):
    ad = getattr(idb, 'animation_data', None)
    if ad: ad.action = None
for coll_ in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.node_groups, bpy.data.scenes, bpy.data.shape_keys, bpy.data.worlds):
    for idb in coll_:
        clr(idb)
        nt = getattr(idb, 'node_tree', None)
        if nt: clr(nt)
for o in OB:
    o.hide_render = False; o.hide_viewport = False
for n in ('Older_TeethLower', 'Older_TeethUpper', 'Older_Tongue', 'Second_TeethLower', 'Second_TeethUpper', 'Second_Tongue'):
    OB[n].hide_render = True; OB[n].hide_viewport = True
for c in (bpy.data.cameras['FilmCam'],): pass
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('BASE_SAVED', len(OB))
