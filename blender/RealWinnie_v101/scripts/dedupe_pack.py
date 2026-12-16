# dedupe_pack.py -- merge duplicate datablocks created by repeated glTF imports (bear x8, boy x2, crows), pack, save.
# blender -b in.blend --python dedupe_pack.py -- out.blend
import bpy, sys, re, hashlib
out = sys.argv[sys.argv.index("--") + 1]
base = lambda n: re.sub(r"\.\d{3}$", "", n)
def sig_img(im):
    if im.packed_file: return ("P", im.packed_file.size, hashlib.md5(im.packed_file.data[:65536]).hexdigest())
    return ("F", bpy.path.abspath(im.filepath))
def sig_mesh(m):
    v = m.vertices
    return (len(v), len(m.polygons), tuple(round(c, 5) for c in (v[0].co[:] + v[len(v) // 2].co[:])) if len(v) else ())
def sig_act(a):
    n = 0; s = 0.0
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    n += len(fc.keyframe_points)
                    if len(fc.keyframe_points): s += fc.keyframe_points[0].co[1]
    return (n, round(s, 4), tuple(int(x) for x in a.frame_range))
def sig_mat(m):
    if not m.get("blackened"): return None
    return ("B", base(m.name))
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.endswith("_body"):
        for sl in o.material_slots:
            m = sl.material; sl.link = 'OBJECT'; sl.material = m
tot = 0
for coll_, sig in ((bpy.data.images, sig_img), (bpy.data.meshes, sig_mesh), (bpy.data.actions, sig_act), (bpy.data.materials, sig_mat)):
    seen = {}
    for idb in sorted(coll_, key=lambda x: x.name):
        try: s = sig(idb)
        except Exception: s = None
        if s is None: continue
        k = (base(idb.name), s)
        if k in seen and seen[k] != idb:
            idb.user_remap(seen[k]); tot += 1
        else: seen[k] = idb
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
nsc = 0
import os, subprocess, tempfile
tmpd = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if not im.packed_file or im.size[0] < 1024 or "tripo" in im.name.lower(): continue
    data = bytes(im.packed_file.data)
    ext = ".png" if data[:4] == b"\x89PNG" else (".exr" if data[:4] == b"v/1\x01" else ".jpg")
    src = os.path.join(tmpd, f"i{nsc}{ext}"); open(src, "wb").write(data)
    hasa = subprocess.run(["identify", "-format", "%[opaque]", src], capture_output=True, text=True).stdout.strip().lower() == "false"
    dst = os.path.join(tmpd, f"o{nsc}" + (".png" if hasa else ".jpg"))
    cmd = ["convert", src, "-resize", "50%"] + (["-depth", "8"] if hasa else ["-depth", "8", "-quality", "88"]) + [dst]
    if subprocess.run(cmd, capture_output=True).returncode != 0 or not os.path.exists(dst): continue
    cs = im.colorspace_settings.name; am = im.alpha_mode
    new = bpy.data.images.load(dst); new.colorspace_settings.name = cs; new.alpha_mode = am
    im.user_remap(new); new.pack(); new.name = im.name + "_s"; nsc += 1
bpy.data.orphans_purge(do_recursive=True)
print("SCALED", nsc)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("DEDUPED", tot, "->", out)
