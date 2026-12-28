"""Package for RenderStreet: final render settings, drop the LIB source objects, shrink/recompress textures (alpha PNGs saved with
Image.save so alpha survives, EXR normals -> 8-bit PNG, HDRIs -> 1k), pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2760
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 48; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = False
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.use_simplify = True; sc.cycles.texture_limit_render = '2048'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/RealWinnie_'
r.use_stamp = False
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# every set collection on (the preview renderer toggles them)
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = (lc.name == 'LIB')
# drop the LIB source objects (instances keep their mesh data)
lib = bpy.data.collections.get('LIB')
if lib:
    for o in list(lib.all_objects):
        if len(o.users_collection) == 1: bpy.data.objects.remove(o)
    bpy.data.collections.remove(lib)
# VO strip
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
have = [s for s in (se.strips_all if hasattr(se, 'strips_all') else se.sequences_all) if s.type == 'SOUND']
if not have:
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
# the hidden library originals the film duplicated from (bear rig, crow) are never rendered: remove them and their actions
for rn in ('Bear_Animated', 'Crow0'):
    r_ = bpy.data.objects.get(rn)
    if r_ and r_.hide_render:
        for o_ in [r_] + list(r_.children_recursive):
            ad_ = o_.animation_data
            if ad_ and ad_.action and ad_.action.users <= 1: bpy.data.actions.remove(ad_.action)
            bpy.data.objects.remove(o_)
bpy.ops.outliner.orphans_purge(do_recursive=True)
# drop actions nothing uses (bear clip library, source animations): keep active actions and NLA strip actions
used_a = set()
def _ad(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad: return
    if ad.action: used_a.add(ad.action)
    for t in ad.nla_tracks:
        for st in t.strips:
            if st.action: used_a.add(st.action)
for coll_ in (bpy.data.objects, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.scenes, bpy.data.shape_keys,
              bpy.data.node_groups, bpy.data.worlds, bpy.data.curves, bpy.data.meshes, bpy.data.armatures):
    for idb in coll_: _ad(idb)
    for idb in coll_:
        nt = getattr(idb, 'node_tree', None)
        if nt: _ad(nt)
for m_ in bpy.data.materials:
    if m_.node_tree: _ad(m_.node_tree)
n_rm = 0
for a_ in list(bpy.data.actions):
    if a_ not in used_a: bpy.data.actions.remove(a_); n_rm += 1
print('ACTIONS_REMOVED', n_rm, 'kept', len(bpy.data.actions))
bpy.ops.outliner.orphans_purge(do_recursive=True)
# the bear clips are baked on every frame: keep every other key (30 keys/s, Bezier in between)
CLIPS = ('Stand', 'Sitting', 'Lying', 'Trans_', 'Walk', 'Trot', 'Run', 'Sneak', 'Sprint', 'Death', 'Hit', 'Attack', 'Loco', 'CanonBall', 'Take')
n_k = 0
for a_ in bpy.data.actions:
    if not a_.name.startswith(CLIPS): continue
    for l_ in a_.layers:
        for st_ in l_.strips:
            for cb_ in st_.channelbags:
                for fc_ in cb_.fcurves:
                    kp = fc_.keyframe_points
                    if len(kp) < 6: continue
                    idx = [i for i in range(1, len(kp) - 1) if i % 2 == 1]
                    for i in reversed(idx): kp.remove(kp[i], fast=True); n_k += 1
                    fc_.update()
print('KEYS_THINNED', n_k)
# heavy background meshes: decimate (far instanced trees, station, locomotive). NOT the teddy: decimating its fur mesh broke it into speckles in the packed file (render check, Dec 24)
import bmesh
DEC = {'Mesh_0': 0.55, 'NurbsPath.014': 0.045, 'NurbsPath.002': 0.045, 'NurbsPath.012': 0.06,  'Object_5.003': 0.35,
       'Object_0': 0.22, 'NurbsPath.008': 0.28, 'dead_tree': 0.2, 'NurbsPath.009': 0.32, 'NurbsPath.010': 0.4}
def decimate_skinned(me, ratio):
    # a rigged mesh: apply DECIMATE as the FIRST modifier on a real user object so the vertex groups (skin weights) survive
    # (the temp-object route below drops them: the OLDER cast then rendered in rest pose in the packed file, render check Dec 24)
    users = [o for o in bpy.data.objects if o.type == 'MESH' and o.data is me]
    o0 = users[0]; n0 = len(me.vertices); o0.data = me.copy()
    d = o0.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
    with bpy.context.temp_override(object=o0, active_object=o0, selected_objects=[o0]):
        bpy.ops.object.modifier_move_to_index(modifier='Dec', index=0)
        bpy.ops.object.modifier_apply(modifier='Dec')
    for o in users[1:]: o.data = o0.data
    print('decimated (skinned)', me.name, n0, '->', len(o0.data.vertices), 'groups', len(o0.vertex_groups))
    return o0.data
for mn, ratio in DEC.items():
    me = bpy.data.meshes.get(mn)
    if me is None or me.shape_keys: continue
    if any(o.type == 'MESH' and o.data is me and len(o.vertex_groups) for o in bpy.data.objects):
        me2 = decimate_skinned(me, ratio)
        if mn == 'Mesh_0':
            for an in ('custom_normal', 'sharp_face', 'sharp_edge'):
                if an in me2.attributes: me2.attributes.remove(me2.attributes[an])
            for p_ in me2.polygons: p_.use_smooth = True
        continue
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); me.clear_geometry(); bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', mn, n0, '->', len(me.vertices))
    if mn == 'Mesh_0':   # the hunter: stale custom normals after decimation facet the face -> drop them, shade smooth
        for an in ('custom_normal', 'sharp_face', 'sharp_edge'):
            if an in me.attributes: me.attributes.remove(me.attributes[an])
        for p_ in me.polygons: p_.use_smooth = True
# loose vertices (no faces) render nothing: delete them
n_lv = 0
for me in bpy.data.meshes:
    if me.shape_keys or len(me.polygons) == 0: continue
    used_v = set(v for p_ in me.polygons for v in p_.vertices)
    if len(used_v) >= len(me.vertices): continue
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    dead = [v for v in bm.verts if not v.link_faces]
    n_lv += len(dead); bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(me); bm.free()
print('LOOSE_VERTS_REMOVED', n_lv)
# attributes no shader reads (rig-build leftovers) off every mesh
USED = set()
for m_ in bpy.data.materials:
    if m_.node_tree:
        for n_ in m_.node_tree.nodes:
            for k_ in ('attribute_name', 'layer_name', 'uv_map'):
                v_ = getattr(n_, k_, None)
                if v_: USED.add(v_)
        for n_ in m_.node_tree.nodes:
            if n_.type == 'GROUP' and n_.node_tree:
                for nn_ in n_.node_tree.nodes:
                    for k_ in ('attribute_name', 'layer_name', 'uv_map'):
                        v_ = getattr(nn_, k_, None)
                        if v_: USED.add(v_)
print('SHADER_ATTRS', sorted(USED))
CORE = {'position', 'custom_normal', 'sharp_face', 'material_index', 'Col', 'sharp_edge'}
for me in bpy.data.meshes:
    uvn = {u.name for u in me.uv_layers}
    for an in [x.name for x in me.attributes if not x.name.startswith('.') and x.name not in CORE and x.name not in USED and x.name not in uvn]:
        try: me.attributes.remove(me.attributes[an])
        except Exception: pass
# UI-only attributes off every mesh
for me in bpy.data.meshes:
    for an in [x.name for x in me.attributes if x.name.startswith(('.select', '.uv_select', '.sculpt', '.vs.', '.es.')) or x.name == 'uv_seam']:
        try: me.attributes.remove(me.attributes[an])
        except Exception: pass
# textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.packed_file is not None and False: continue
    name = os.path.basename(im.filepath) or im.name
    low = name.lower()
    # dedup ONLY identical content (packed bytes hash / same absolute file). The old name key merged glTF 'Image_0', 'Image_0.001', ...
    # (different models, same generic name) and their temp files overwrote each other: props wore other props' textures (render check Dec 28)
    import hashlib
    key = ('pk', hashlib.md5(im.packed_file.data).hexdigest()) if im.packed_file else ('fp', bpy.path.abspath(im.filepath), tuple(im.size))
    if key in seen: im.user_remap(seen[key]); continue
    seen[key] = im
    uid = f'{len(seen):04d}_' + ''.join(ch if ch.isalnum() else '_' for ch in os.path.splitext(name)[0])[:40]
    w, h = im.size
    if w == 0: continue
    if low.endswith('.hdr'):
        if w > 512: im.scale(512, 256)
        p = os.path.join(TMP, uid + '_768.hdr'); im.file_format = 'HDR'; im.save(filepath=p)
        new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(new); continue
    char = any(k in low for k in ('main_', 'tex_', 'texture_', 'body', 'basecolor', 'normal')) and w >= 4096
    hero = char or (any(k in low for k in ('logo', 'sketch', 'snow_02', 'wood_floor_deck', 'old_wooden_floor', 'painted_plaster', 'wood_table')) and 'nor' not in low and 'rough' not in low)
    lim = 2048 if char else (1024 if hero else 512)
    alpha = low.endswith('.png') and im.alpha_mode != 'NONE' and im.depth in (32, 64, 128) and not any(k in low for k in ('nor', 'rough', 'disp', 'arm', '_ao', 'spec', 'metal', 'height'))
    if w > lim: im.scale(lim, int(h * lim / w))
    cs = im.colorspace_settings.name
    if alpha:
        p = os.path.join(TMP, uid + '.png'); im.file_format = 'PNG'; im.save(filepath=p)
    else:
        p = os.path.join(TMP, uid + '.jpg'); im.file_format = 'JPEG'; im.save(filepath=p, quality=88)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs
    if not alpha: new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = (im.name + '_p')[:60]
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
# display-space S-curve (view transform curve mapping, applied after the AgX look): the style-gate contrast lift.
# The preview assembly applies the identical curve: ffmpeg curves=all='0/0 0.2/0.17 0.5/0.53 0.8/0.86 1/1'.
vs_ = bpy.context.scene.view_settings; vs_.use_curve_mapping = True
cm_ = vs_.curve_mapping; c3_ = cm_.curves[3]
while len(c3_.points) > 2: c3_.points.remove(c3_.points[1])
c3_.points[0].location = (0.0, 0.0); c3_.points[1].location = (1.0, 1.0)
for _x, _y in ((0.2, 0.17), (0.5, 0.53), (0.8, 0.86)): c3_.points.new(_x, _y)
cm_.update()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
