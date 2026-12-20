"""FILM_004 rigged characters: Tripo GLB -> true height, decimated, body rig + face shape keys, PBR look -> .blend

    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/build_f004.py -- rowan [elara ...]
Out: 02_Characters/final/<name>.blend (+ final/textures/<name>_albedo.png)

Reuses the FILM_003 pipeline (FILM_003_THE_SHADOW_MARKET/tools/final/build_character.py): joint fitting from mesh
measurements, voxel-proxy weights, face shape keys driven by 'face' bone custom properties. Differences for FILM_004:
  * look = true stylised 3D (director 2026-12-20): the Tripo PBR material is kept (no painted shader); only a
    'mouth_mask' darkening is added to the base colour so an open jaw reads as a mouth on the fused Tripo lips.
  * multi-mesh GLBs are joined instead of keeping the first mesh only.
Conventions (same as FILM_003): collection <NAME> = <name>_rig + <name> mesh, feet z=0, facing +X, left = +Y.
"""
import os, sys
os.environ.setdefault("PAINT_VERSION", "1")
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(FILM)
F3 = os.path.join(REPO, "FILM_003_THE_SHADOW_MARKET", "tools")
sys.path.insert(0, F3); sys.path.insert(0, os.path.join(F3, "final"))
import build_character as B  # FILM_003 pipeline  # noqa: E402

RAW = os.path.join(FILM, "02_Characters", "raw")
FINAL = os.path.join(FILM, "02_Characters", "final")
TEX = os.path.join(FINAL, "textures")

ADULT = dict(eye=0.10, hr=0.07, eye_dy=0.30, eye_dz=0.0, eye_r=0.12, mouth=0.62)
C = {
    # heroes (4K textures where exported at 4K)
    "rowan": dict(glb=os.environ.get("ROWAN_GLB", "rowan_v2c_4k.glb"), h=1.50, eye=0.115, hr=0.078, eye_dy=0.32, eye_dz=0.0, eye_r=0.15, mouth=0.60),
    "elara": dict(glb="elara_v2_4k.glb", h=1.65, **ADULT),           # v3 refine rejected (read as a teenager)
    "varen": dict(glb="varen_v1_4k.glb", h=1.85, **ADULT),           # brief match: mantle, charcoal, big crest
    "varen_alt": dict(glb="varen_v2_4k.glb", h=1.85, **ADULT),       # v2 refine: older/realer face, green coat
    # guards
    "guard_gate": dict(glb="guard_gate_v2.glb", h=2.08, body_h=1.80, **ADULT),   # bbox includes the spear tip
    "guard_cavalry": dict(glb="guard_cavalry_2k.glb", h=1.78, **ADULT),
    "guard_veteran": dict(glb="guard_veteran_2k.glb", h=1.82, **ADULT),
}
TARGET_TRIS = 240000


def P(*a):
    print("[f004]", *a, flush=True)


def import_joined(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def pbr_look(ob, rig):
    """keep the Tripo PBR material; soften spec; add mouth_mask darkening driven by jaw_open / mouth_O."""
    for i, m in enumerate(ob.data.materials):
        nt = m.node_tree; N, L = nt.nodes, nt.links
        bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = 0.7
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.3
        bc = bsdf.inputs["Base Color"]
        if not bc.is_linked:
            continue
        src = bc.links[0].from_socket
        mm = N.new("ShaderNodeAttribute"); mm.attribute_name = "mouth_mask"; mm.attribute_type = "GEOMETRY"
        ov = N.new("ShaderNodeValue"); ov.name = "mouth_open"; ov.label = "mouth_open (driven)"
        f1 = N.new("ShaderNodeMath"); f1.operation = "MULTIPLY"; f1.use_clamp = True
        L.new(mm.outputs["Fac"], f1.inputs[0]); L.new(ov.outputs[0], f1.inputs[1])
        f2 = N.new("ShaderNodeMath"); f2.operation = "MULTIPLY"; f2.inputs[1].default_value = 4.0; f2.use_clamp = True
        L.new(f1.outputs[0], f2.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(f2.outputs[0], mx.inputs["Factor"]); L.new(src, mx.inputs["A"])
        mx.inputs["B"].default_value = (0.06, 0.015, 0.02, 1)
        L.new(mx.outputs["Result"], bc)
        fc = ov.outputs[0].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
        d.expression = "min(1, j + 0.6 * o)"
        for vn, key in (("j", "jaw_open"), ("o", "mouth_O")):
            var = d.variables.new(); var.name = vn; var.type = "SINGLE_PROP"
            var.targets[0].id = rig; var.targets[0].data_path = f'pose.bones["face"]["{key}"]'


def vertex_albedo(ob):
    """per-vertex albedo sampled from the largest texture via UVs (first loop wins)."""
    me = ob.data
    img = None
    for m in me.materials:
        im = B.img_of(m)
        if im and (img is None or im.size[0] > img.size[0]):
            img = im
    a = B.img_np(img); Hh, Ww = a.shape[:2]
    uv = me.uv_layers.active.data
    uvs = np.empty(len(uv) * 2, np.float32); uv.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    vuv = np.zeros((len(me.vertices), 2), np.float32); vuv[lv] = uvs
    px = np.clip((vuv[:, 0] % 1) * Ww, 0, Ww - 1).astype(int); py = np.clip((vuv[:, 1] % 1) * Hh, 0, Hh - 1).astype(int)
    return a[py, px, :3]


def auto_face(ob, spec):
    """measure eye level / spacing / head radius from the sclera (bright, unsaturated texels on the front of the
    head). Hair spikes and hats make bbox-relative eye fractions wrong (Rowan v2c), so measure instead."""
    H = spec["h"]; bh = spec.get("body_h", H)
    V = B.world_co(ob)
    col = vertex_albedo(ob)
    hh, ss, vv = B.rgb_to_hsv(col)
    top = V[:, 2] > bh * 0.80
    # face front: within the head column (median y of the top region +- 0.08 body heights)
    cy = np.median(V[top, 1])
    col_ = top & (np.abs(V[:, 1] - cy) < 0.07 * bh)
    xf = np.percentile(V[col_, 0], 97)
    front = col_ & (V[:, 0] > xf - 0.06 * bh)
    white = front & (vv > 0.70) & (ss < 0.22)
    out = {}
    for sg, s in ((1, "L"), (-1, "R")):
        w = white & ((V[:, 1] - cy) * sg > 0.006 * bh) & ((V[:, 1] - cy) * sg < 0.06 * bh)
        if w.sum() >= 8:
            out[s] = np.median(V[w], 0)
    if len(out) < 2:
        P("auto_face: sclera not found (", {k: int(v.sum()) for k, v in [("white", white)]}, ") - keeping spec")
        return spec
    ez = 0.5 * (out["L"][2] + out["R"][2])
    half = 0.5 * abs(out["L"][1] - out["R"][1])
    # head radius from the head width at eye level (skin + hair), trimmed
    band = V[(np.abs(V[:, 2] - ez) < 0.01 * bh) & (np.abs(V[:, 1] - cy) < 0.12 * bh) & (V[:, 0] > xf - 0.2 * bh)]
    hw = 0.5 * (np.percentile(band[:, 1], 97) - np.percentile(band[:, 1], 3))
    hr = 0.88 * hw
    ey_mid = 0.5 * (out["L"][1] + out["R"][1])
    # eye radius from the sclera cluster extent (median of both eyes)
    rads = []
    for sg, s in ((1, "L"), (-1, "R")):
        w = white & ((V[:, 1] - cy) * sg > 0.006 * bh) & ((V[:, 1] - cy) * sg < 0.06 * bh)
        Wv = V[w]
        rads.append(0.5 * max(np.percentile(Wv[:, 1], 95) - np.percentile(Wv[:, 1], 5),
                              np.percentile(Wv[:, 2], 95) - np.percentile(Wv[:, 2], 5)))
    er = float(np.median(rads))
    # mouth line: darkest / reddest band on the face centre line below the eyes
    cen = front & (np.abs(V[:, 1] - ey_mid) < 0.5 * half) & (V[:, 2] < ez - 0.45 * hr) & (V[:, 2] > ez - 1.3 * hr)
    zs = V[cen, 2]; val = vv[cen] - 0.5 * ss[cen] * ((hh[cen] < 0.06) | (hh[cen] > 0.92))
    mz = None
    if len(zs) > 30:
        bins = np.linspace(zs.min(), zs.max(), 24)
        best = None
        for i in range(len(bins) - 1):
            m = (zs >= bins[i]) & (zs < bins[i + 1])
            if m.sum() >= 4:
                v_ = np.percentile(val[m], 20)
                if best is None or v_ < best[0]:
                    best = (v_, 0.5 * (bins[i] + bins[i + 1]))
        mz = best[1] if best else None
    spec["mouth"] = float((ez - mz) / hr) if mz is not None else spec["mouth"]
    xe = np.percentile(V[front & (np.abs(V[:, 2] - ez) < 0.01 * bh) & (np.abs(V[:, 1] - ey_mid) < half), 0], 98)
    spec["eye_pt"] = [float(xe), float(ey_mid), float(ez)]
    spec["eye_r_abs"] = er
    spec["eye"] = float((H - ez) / H)
    spec["hr"] = float(hr / H)
    spec["eye_dy"] = float(half / hr)
    spec["eye_dz"] = 0.0
    spec["eye_r"] = float(min(0.32, max(0.1, 1.55 * er / hr)))
    P("auto_face: eye z %.3f (frac %.3f) half-spacing %.3f hr %.3f -> eye_dy %.2f eye_r %.2f mouth %.2f" % (
        ez, spec["eye"], half, hr, spec["eye_dy"], spec["eye_r"], spec["mouth"]))
    return spec


_orig_face_frame = B.face_frame


def face_frame(ob, spec):
    if "eye_pt" in spec:
        from mathutils import Vector
        return Vector(spec["eye_pt"]), spec["h"] * spec["hr"]
    return _orig_face_frame(ob, spec)


B.face_frame = face_frame


def build(name):
    spec = dict(C[name])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ob = import_joined(os.path.join(RAW, spec["glb"]))
    ob.name = name; ob.data.name = name + "_mesh"
    H = spec["h"]
    B.normalise(ob, H)
    if "body_h" in spec:   # e.g. spear in hand: rig/face measure from the body height, not the bbox
        spec["eye"] = spec["eye"] * spec["body_h"] / H
        spec["hr"] = spec["hr"] * spec["body_h"] / H
    os.makedirs(TEX, exist_ok=True)
    for i, m in enumerate(ob.data.materials):
        n = next((x for x in m.node_tree.nodes if x.bl_idname == "ShaderNodeTexImage"), None)
        if n and n.image:
            a = B.img_np(n.image)
            n.image = B.np_to_image(a, f"{name}_albedo_{i}", os.path.join(TEX, f"{name}_albedo_{i}.png"))
    B.decimate(ob, TARGET_TRIS)
    bpy.ops.object.shade_smooth()
    B.C[name] = spec  # FILM_003 helpers look the spec up by name in places
    spec = auto_face(ob, spec); B.C[name] = spec
    J = B.fit_joints(ob, spec)
    rig = B.build_armature(name, J, H)
    B.skin(ob, rig, H)
    B.add_shape_keys(ob, spec, rig)
    pbr_look(ob, rig)
    col = bpy.data.collections.new(name.upper()); sc.collection.children.link(col)
    for o in (rig, ob):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for im in bpy.data.images:
        if im.filepath_raw and im.filepath_raw.startswith(TEX):
            im.filepath = bpy.path.relpath(im.filepath_raw, start=FINAL)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
    ob["height_m"] = spec.get("body_h", H); ob["facing"] = "+X"
    ob["eye_world"] = list(B.face_frame(ob, spec)[0]); ob["head_r"] = spec["hr"] * H
    sc.view_settings.view_transform = "Standard"
    os.makedirs(FINAL, exist_ok=True)
    path = os.path.join(FINAL, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    P("SAVED", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in args:
        build(n)
