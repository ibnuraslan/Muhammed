"""C27 stage 4: final render settings (1080x1920, 60 fps, Cycles), size reduction, pack every external file, save the delivery .blend.
blender -b world.blend --python b4_final.py -- <out.blend>"""
import bpy, sys, os, tempfile, random, bmesh
import numpy as np
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100; r.fps = 60; r.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, 3090; sc.frame_step = 1
r.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_quality = 'HIGH'
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; r.use_simplify = False; r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.compositor_device = "CPU"
for o in bpy.data.objects:      # source meshes parked out of view
    if o.name.endswith("Src") or o.name.startswith("Src"): o.hide_render = o.hide_viewport = True

# --- keep the packed file under GitHub's 100 MB (LFS is not reachable from the build containers)
# 1) thin the tree's leaf cards by 40% (whole cards, seeded)
tree = bpy.data.objects["Tree"]; me = tree.data
leaf_idx = [i for i, m in enumerate(me.materials) if "leaves" in m.name][0]
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set(); kill = []; rnd = random.Random(27)
for f in bm.faces:
    if f.material_index != leaf_idx or f.index in seen: continue
    isl = []; st = [f]; seen.add(f.index)
    while st:
        a = st.pop(); isl.append(a)
        for e in a.edges:
            for b in e.link_faces:
                if b.index not in seen and b.material_index == leaf_idx: seen.add(b.index); st.append(b)
    if rnd.random() < 0.40: kill += isl
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
print("LEAF faces removed", len(kill))
# 1b) the MPFB hand actor's hidden helper meshes (eyes, brows, teeth...) are never rendered: remove them
rig = bpy.data.objects.get("HandActor")
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.parent == rig and o.name != "HandActor.body": bpy.data.objects.remove(o)
# 2) Leo (never in close-up) decimated a little further
leo = bpy.data.objects["Leo"]; dm = leo.modifiers.new("Dec", 'DECIMATE'); dm.ratio = 0.66
bpy.context.view_layer.objects.active = leo; bpy.ops.object.modifier_apply(modifier="Dec")
print("LEO verts", len(leo.data.vertices))
# 3) pack, then big PNG/EXR maps become JPEG q92 (PNG when they carry alpha) and are re-packed
bpy.ops.file.pack_all()
tmp = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if not im.packed_file or im.packed_file.size < 1_000_000: continue
    keep2k = any(k in im.name.lower() for k in ("bark_brown", "tripo", "lightskinned", "leaves_diff"))
    if not keep2k and im.size[0] > 1024: im.scale(1024, max(1, im.size[1] * 1024 // im.size[0]))
    w, h = im.size; cs = im.colorspace_settings.name
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    if im.is_float and cs != 'Non-Color':
        rgb = px.reshape(-1, 4)[:, :3]
        px.reshape(-1, 4)[:, :3] = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(np.clip(rgb, 0, None), 1 / 2.4) - 0.055)
        cs = 'sRGB'
    has_alpha = bool((px.reshape(-1, 4)[:, 3] < 0.99).any())
    new = bpy.data.images.new(im.name + "_j", w, h, alpha=has_alpha, float_buffer=False)
    new.colorspace_settings.name = cs; new.pixels.foreach_set(np.clip(px, 0, 1))
    path = os.path.join(tmp, bpy.path.clean_name(im.name) + (".png" if has_alpha else ".jpg"))
    sc.render.image_settings.quality = 92
    new.filepath_raw = path; new.file_format = 'PNG' if has_alpha else 'JPEG'; new.save()
    bpy.data.images.remove(new)
    im.unpack(method='REMOVE'); im.filepath = path; im.source = 'FILE'; im.reload(); im.colorspace_settings.name = cs; im.pack()
    print("REPACK", im.name, "alpha" if has_alpha else "", os.path.getsize(path))
for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
r.image_settings.file_format = 'PNG'; r.filepath = "//render/FortyFruitTree_v101_"
unpacked = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
print("UNPACKED", unpacked or "none")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("FINAL_SAVED", OUT)
