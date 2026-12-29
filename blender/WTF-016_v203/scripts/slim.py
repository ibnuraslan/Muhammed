"""WTF-016 v203 package size pass (after package.py + dedupe.py): v203 carries 9 cast figures, so the dense Tripo meshes are
decimated where it cannot show. blender -b in.blend --python slim.py -- OUT.blend
- shape keys that nothing drives or animates are dropped (Basis kept): their meshes become decimatable;
- the two beach girls (G1/G2, only ever small / in the water / in the print) lose their shoulder correctives and share one body
  and one shirt mesh;
- every mesh without shape keys over 15k vertices is collapse-decimated (ratio 0.40 above 30k verts, 0.55 below; UVs and vertex
  groups are kept by the decimate modifier); bodies with animated/driven face keys are left untouched.
- the two identical kid meshes and the two trolleys share mesh data."""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
def users_of(me): return [o for o in bpy.data.objects if o.type == 'MESH' and o.data == me]
# 1) drop unused shape keys; G1/G2 correctives too
for me in list(bpy.data.meshes):
    key = me.shape_keys
    if not key: continue
    ad = key.animation_data
    used = ad and (ad.action or len(ad.drivers))
    obs = users_of(me)
    g12 = any(o.parent and o.parent.name in ('Woman_Rig_G1', 'Woman_Rig_G2') for o in obs)
    if used and not g12: continue
    if ad: key.animation_data_clear()
    for o in obs[:1]:
        bpy.context.view_layer.objects.active = o
        o.shape_key_clear()
    print('SLIM keys dropped', me.name)
# 1b) shoulder correctives (bone-driven) off on every figure: the adult MAIN never had working shirt correctives and reads fine;
# removing them on body + shirt together keeps the two layers deforming identically, and frees the shirts for decimation
for key in list(bpy.data.shape_keys):
    me = key.user; ad = key.animation_data
    if ad:
        for d in list(ad.drivers):
            if 'shoulder_corr' in d.data_path: ad.drivers.remove(d)
    obs = users_of(me)
    if not obs: continue
    o = obs[0]
    for kb in list(key.key_blocks):
        if kb.name.startswith('shoulder_corr'): o.shape_key_remove(kb)
    if me.shape_keys and len(me.shape_keys.key_blocks) <= 1:
        if me.shape_keys.animation_data: me.shape_keys.animation_data_clear()
        o.shape_key_clear(); print('SLIM correctives off + keys cleared', me.name)
# 2) G1/G2 share body + shirt (same source topology); kids + trolleys share
def share(a_obj, b_obj):
    if a_obj and b_obj and len(a_obj.data.vertices) == len(b_obj.data.vertices) and a_obj.data != b_obj.data:
        mats = [sl.material for sl in b_obj.material_slots]          # keep b's own look (colour swaps, rim glow): object-linked slots
        old = b_obj.data; b_obj.data = a_obj.data; print('SLIM share', b_obj.name, '->', a_obj.data.name)
        for sl, mt in zip(b_obj.material_slots, mats): sl.link = 'OBJECT'; sl.material = mt
        if old.users == 0: bpy.data.meshes.remove(old)
O = bpy.data.objects
def child(rig, sub):
    return next((o for o in O if o.type == 'MESH' and o.parent and o.parent.name == rig and sub in o.name), None)
for sub in ('Body', 'Shirt', 'Trousers', 'Hair', 'Footwear'):
    share(child('Woman_Rig_G1', sub), child('Woman_Rig_G2', sub))
share(O.get('KidTee_S'), O.get('KidTee_Y')); share(O.get('TrolleyM'), O.get('TrolleyW'))
# 3) decimate
done = 0
for me in sorted(bpy.data.meshes, key=lambda m: -len(m.vertices)):
    n = len(me.vertices)
    if me.shape_keys or n < 15000 or me.users == 0: continue
    obs = users_of(me)
    if not obs: continue
    if any(o_.name.startswith('KidTee') for o_ in obs): continue      # the kid mesh (already reduced) breaks UV seams on the face when collapsed
    o = obs[0]
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    hid = o.hide_viewport; o.hide_viewport = False
    m = o.modifiers.new('SlimDec', 'DECIMATE'); young = any(o_.name in ('Main_Body_Y', 'Main_Shirt_Y') for o_ in obs)       # young MAIN: live face close-up (S3b)
    m.ratio = 0.60 if young else (0.32 if n > 30000 else 0.50)
    with bpy.context.temp_override(object=o):
        bpy.ops.object.modifier_move_to_index(modifier='SlimDec', index=0)
        if me.users > 1:
            o.data = me.copy(); o.data.name = me.name + '_s'
        bpy.ops.object.modifier_apply(modifier='SlimDec')
    o.hide_viewport = hid
    for x in obs:                       # a decimated mesh no longer matches a CorrectiveSmooth bind: smooth against its own rest shape
        for md in x.modifiers:
            if md.type == 'CORRECTIVE_SMOOTH' and md.rest_source == 'BIND': md.rest_source = 'ORCO'
    for x in obs[1:]:
        x.data = o.data
    if me.users == 0: bpy.data.meshes.remove(me)
    done += 1; print('SLIM dec', o.name, n, '->', len(o.data.vertices))
# 4) rig-setup helper attributes nothing reads at render (kept: any name a material Attribute node or a modifier uses)
ref = set()
for mt in bpy.data.materials:
    if mt.node_tree:
        for n in mt.node_tree.nodes:
            if n.type == 'ATTRIBUTE': ref.add(n.attribute_name)
            if n.type == 'UVMAP': ref.add(n.uv_map)
            if n.type == 'VERTEX_COLOR': ref.add(n.layer_name)
for ng in bpy.data.node_groups:
    for n in ng.nodes:
        if n.type == 'ATTRIBUTE': ref.add(n.attribute_name)
for o in bpy.data.objects:
    for md in getattr(o, 'modifiers', []):
        for k in ('vertex_group', 'uv_layer'):
            v = getattr(md, k, None)
            if v: ref.add(v)
nat = 0
for me in bpy.data.meshes:
    uvn = {u.name for u in me.uv_layers}
    for at in list(me.attributes):
        nm = at.name
        if nm in uvn or nm in ref or nm in ('position', 'sharp_face', 'material_index', 'sharp_edge') or at.is_internal: continue
        if nm.startswith('.') and not nm.startswith(('.select', '.uv_select')): continue
        if at.domain in ('POINT', 'FACE', 'CORNER', 'EDGE') and nm not in ('.edge_verts', '.corner_vert', '.corner_edge'):
            try: me.attributes.remove(at); nat += 1
            except Exception: pass
print('SLIM attrs removed', nat, 'kept refs', sorted(ref)[:20])
# 5) tiny room props: book / magazine cover PNGs -> 512 px JPEG
import os, tempfile
td = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if im.packed_file and any(k in im.name for k in ('book_', 'magazine_', 'leaves_512')) and im.packed_file.size > 150000:
        if max(im.size) > 512:
            sc_ = 512 / max(im.size); im.scale(max(1, int(im.size[0] * sc_)), max(1, int(im.size[1] * sc_)))
        alpha = 'leaves' in im.name
        p = os.path.join(td, f'slim{len(os.listdir(td))}.' + ('png' if alpha else 'jpg'))
        im.filepath_raw = p; im.file_format = 'PNG' if alpha else 'JPEG'; im.save()
        nw = bpy.data.images.load(p); nw.colorspace_settings.name = im.colorspace_settings.name; nw.alpha_mode = im.alpha_mode
        nw.pack(); old = im.packed_file.size; im.user_remap(nw); nm = im.name; bpy.data.images.remove(im); nw.name = nm
        print('SLIM img', nm, old, '->', nw.packed_file.size)
bpy.ops.outliner.orphans_purge(do_recursive=True)
print('SLIM verts total', sum(len(m.vertices) for m in bpy.data.meshes), 'decimated', done)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
