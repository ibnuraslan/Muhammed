"""Step 0: pull the CC-BY toucan, fig, sticks, plants and clinic props (credited in CREDITS.md) out of ToucanBeak_v009 into a small asset library.
blender -b ToucanBeak_v009/ToucanBeak_v009_60fps.blend --python 00_extract_lib.py -- <lib.blend>"""
import bpy, sys
out=sys.argv[sys.argv.index("--")+1]
O=bpy.data.objects
sc=bpy.context.scene; sc.frame_set(1)
rig=O["ToucanRig"]
keep={"ToucanRig"}|{c.name for c in rig.children}
names=["Fig","Fig_twig","Perch","Strike_stick","monstera","plant2","plant3","desk","chair","cabinet","cabinet2","Monitor","Shelf_0",
 "Supplies_0_0","Supplies_0_1","Supplies_0_2","Glue_syringe","Pin","Exam_lamp","Clinic_plant","Desk_plant","Mouse","Nozzle","Beak_tip_piece","Ground"]
names+=["Beak_shard_%d"%i for i in range(9)]
# unique plant meshes
seen=set()
for o in O:
    if o.name.startswith("Plant_") and o.data.name not in seen:
        seen.add(o.data.name); names.append(o.name)
for o in O:
    if o.name.lower().startswith("tweez"): names.append(o.name)
keep|=set(names)
for o in O:
    if o.name in keep:
        mw=o.matrix_world.copy()
        if o.name not in rig.children and o.parent and o.parent.name not in keep: o.parent=None; o.matrix_world=mw
for o in list(O):
    if o.name not in keep: O.remove(o,do_unlink=True)
for o in O:
    o.animation_data_clear(); o.hide_render=False; o.hide_viewport=False
    for c in list(o.constraints): o.constraints.remove(c)
rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis.identity()
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for o in O:
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
for i in range(4): bpy.data.orphans_purge(do_recursive=True)
for o in O:
    print("LIB",o.type,o.name,"data=",o.data.name if o.data else "-","dim=%.3f,%.3f,%.3f"%tuple(o.dimensions),"loc=%.2f,%.2f,%.2f"%tuple(o.matrix_world.translation),[m.name for m in getattr(o.data,'materials',[]) if m])
for im in bpy.data.images: print("IMG",im.name,im.size[:],im.packed_file is not None)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
