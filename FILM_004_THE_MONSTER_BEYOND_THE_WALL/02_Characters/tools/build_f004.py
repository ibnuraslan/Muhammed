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
    "varen": dict(glb="varen_v1_4k.glb", h=1.85, **ADULT),           # LOCKED by director 2026-12-20 (first version)
    "varen_alt": dict(glb="varen_v2_4k.glb", h=1.85, **ADULT),       # REJECTED by director (reference only)
    # guards
    "guard_gate": dict(glb="guard_gate_v2.glb", h=2.08, body_h=1.80, spear=True, eye_z_override=1.685, mouth_override=0.07, **ADULT),   # bbox includes the spear tip
    "guard_cavalry": dict(glb="guard_cavalry_2k.glb", h=1.78, mouth_override=0.075, **ADULT),
    "guard_veteran": dict(glb="guard_veteran_2k.glb", h=1.82, mouth_override=0.075, **ADULT),
}
TARGET_TRIS = 240000
# secondary cast: sec_<name> -> raw/sec_<name>.glb, height from prompts_secondary.json, lighter mesh
import json as _json
_SEC = _json.load(open(os.path.join(FILM, "02_Characters", "prompts_secondary.json")))
for _k, _v in _SEC.items():
    if not _k.startswith("_"):
        C["sec_" + _k] = dict(glb=f"sec_{_k}.glb", h=_v["h"], minor=True, **ADULT)
# per-character fixes found in review/final_checks (metres below the eye line)
C["sec_woman_friend"]["mouth_override"] = 0.095
C["sec_elder_healer"]["mouth_override"] = 0.09
C["sec_musician"]["mouth_override"] = 0.125
# measured by hand from the sclera hits printed by auto_face (braid biases the child's centre line; musician winks)
C["sec_child_refugee"].update(eye_z_override=1.016, half_override=0.034, face_y_override=0.0, mouth_override=0.06)
C["sec_musician"].update(eye_z_override=1.50, half_override=0.0575, face_y_override=-0.0035)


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
    """measure the face frame from the albedo instead of trusting bbox fractions (hair spikes, hats, grey hair):
    1. skin box: skin-hued texels on the front of the head column -> face z-range and centre line
    2. sclera: bright unsaturated texels INSIDE the skin box's eye band, split left/right of the centre line
    3. mouth: darkest / reddest band on the centre line between nose and chin
    Implausible results fall back to standard proportions of the skin box."""
    H = spec["h"]; bh = spec.get("body_h", H)
    V = B.world_co(ob)
    col = vertex_albedo(ob)
    hh, ss, vv = B.rgb_to_hsv(col)
    top = V[:, 2] > bh * 0.78
    cy = np.median(V[top, 1])
    col_ = top & (np.abs(V[:, 1] - cy) < 0.07 * bh)
    xf = np.percentile(V[col_, 0], 97)
    front = col_ & (V[:, 0] > xf - 0.05 * bh)
    skin = front & ((hh < 0.11) | (hh > 0.96)) & (ss > 0.18) & (ss < 0.78) & (vv > 0.22)
    if skin.sum() < 50:
        P("auto_face: no skin found - keeping spec"); return spec
    sz = V[skin, 2]
    lo, hi = np.percentile(sz, 4), np.percentile(sz, 97)
    R = hi - lo
    ycen = np.median(V[skin & (V[:, 2] > lo + 0.5 * R), 1])
    white = front & (vv > 0.72) & (ss < 0.22) & (V[:, 2] > lo + 0.35 * R) & (V[:, 2] < hi - 0.08 * R)
    out, rads = {}, []
    for sg, s in ((1, "L"), (-1, "R")):
        w = white & ((V[:, 1] - ycen) * sg > 0.004 * bh) & ((V[:, 1] - ycen) * sg < 0.045 * bh)
        if w.sum() >= 6:
            Wv = V[w]; out[s] = np.median(Wv, 0)
            rads.append(0.5 * max(np.percentile(Wv[:, 1], 92) - np.percentile(Wv[:, 1], 8),
                                  np.percentile(Wv[:, 2], 92) - np.percentile(Wv[:, 2], 8)))
    if len(out) == 1:   # one eye hidden (hair, wink): mirror the found one across the skin centre line
        (s1, e1), = out.items()
        e2 = e1.copy(); e2[1] = 2 * ycen - e1[1]
        out["R" if s1 == "L" else "L"] = e2
        rads = rads * 2
        P("auto_face: one eye found (%s) - mirrored" % s1)
    ok = len(out) == 2
    if ok:
        ez = 0.5 * (out["L"][2] + out["R"][2]); half = 0.5 * abs(out["L"][1] - out["R"][1])
        ey_mid = 0.5 * (out["L"][1] + out["R"][1])
        ok = (0.010 * bh < half < (0.05 if bh < 1.4 else 0.034) * bh) and abs(out["L"][2] - out["R"][2]) < 0.012 * bh and \
            abs(ey_mid - ycen) < 0.022 * bh
    if "eye_z_override" in spec:   # metres, measured by eye where the sclera can't be found (tiny eyes)
        ok = False
    if not ok:
        P("auto_face: sclera implausible", {k: np.round(v, 3).tolist() for k, v in out.items()}, "-> skin-box proportions")
        ez = spec.get("eye_z_override", lo + 0.60 * R); half = spec.get("half_override", 0.018 * bh)
        ey_mid = ycen = spec.get("face_y_override", ycen); rads = [0.45 * half]
    band = V[(np.abs(V[:, 2] - ez) < 0.01 * bh) & (np.abs(V[:, 1] - ycen) < 0.12 * bh) & (V[:, 0] > xf - 0.2 * bh)]
    hw = 0.5 * (np.percentile(band[:, 1], 97) - np.percentile(band[:, 1], 3))
    hr = 0.88 * hw
    er = float(np.median(rads))
    ipd = 2 * half
    # nose tip = most forward point on the centre line below the eyes; the mouth is searched below it
    # (nostril shadows are the darkest band otherwise - Varen)
    col_c = front & (np.abs(V[:, 1] - ey_mid) < 0.35 * half) & (V[:, 2] < ez - 0.2 * ipd) & (V[:, 2] > ez - 0.95 * ipd)
    nose_z = float(V[col_c][np.argmax(V[col_c, 0]), 2]) if col_c.sum() > 10 else ez - 0.45 * ipd
    cen = front & (np.abs(V[:, 1] - ey_mid) < 0.45 * half) & (V[:, 2] < nose_z - 0.2 * ipd) & (V[:, 2] > nose_z - 0.9 * ipd)
    zs = V[cen, 2]; val = vv[cen] - 0.5 * ss[cen] * ((hh[cen] < 0.06) | (hh[cen] > 0.92))
    mz = None
    if len(zs) > 30:
        bins = np.linspace(zs.min(), zs.max(), 20)
        best = None
        for i in range(len(bins) - 1):
            m = (zs >= bins[i]) & (zs < bins[i + 1])
            if m.sum() >= 4:
                v_ = np.percentile(val[m], 20)
                if best is None or v_ < best[0]:
                    best = (v_, 0.5 * (bins[i] + bins[i + 1]))
        mz = best[1] if best else None
    if mz is None:
        mz = nose_z - 0.45 * ipd
    if "mouth_override" in spec:   # metres below the eye line, measured by eye where detection fails
        mz = ez - spec["mouth_override"]
    spec["mouth"] = float((ez - mz) / hr)
    lips = front & (np.abs(V[:, 2] - mz) < 0.12 * ipd) & (np.abs(V[:, 1] - ey_mid) < 0.9 * half)
    if lips.sum() > 20:
        lv_ = vv[lips] - 0.5 * ss[lips]
        dark = lips.copy(); dark[lips] = lv_ < np.percentile(lv_, 35)
        my = float(np.median(V[dark, 1]))
        spec["mouth_dy"] = float(np.clip(my - ey_mid, -0.35 * half, 0.35 * half))
    else:
        spec["mouth_dy"] = 0.0
    xe = np.percentile(V[front & (np.abs(V[:, 2] - ez) < 0.01 * bh) & (np.abs(V[:, 1] - ey_mid) < half), 0], 98)
    spec["eye_pt"] = [float(xe), float(ey_mid), float(ez)]
    spec["eye"] = float((H - ez) / H)
    spec["hr"] = float(hr / H)
    spec["eye_dy"] = float(half / hr)
    spec["eye_dz"] = 0.0
    spec["eye_r"] = float(min(0.24, max(0.1, 1.55 * er / hr)))
    P("auto_face: skin z %.3f-%.3f eye z %.3f half %.3f hr %.3f -> eye_dy %.2f eye_r %.2f mouth %.2f mouth_dy %.3f%s" % (
        lo, hi, ez, half, hr, spec["eye_dy"], spec["eye_r"], spec["mouth"], spec["mouth_dy"], "" if ok else " (FALLBACK)"))
    return spec


_orig_face_frame = B.face_frame


def face_frame(ob, spec):
    if "eye_pt" in spec:
        from mathutils import Vector
        return Vector(spec["eye_pt"]), spec["h"] * spec["hr"]
    return _orig_face_frame(ob, spec)


B.face_frame = face_frame


def _patch_shape_keys():
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(B.add_shape_keys))
    a = "    fx, fy, fz = rel[:, 0], rel[:, 1], rel[:, 2]\n"
    b = "    # eye centres: measured from the albedo"
    assert a in src and b in src, "FILM_003 add_shape_keys changed - update the patch"
    src = src.replace(a, a + "    fye = fy; fy = fy - spec.get('mouth_dy', 0.0)\n", 1)
    src = src.replace(b, "    fy = fye\n" + b, 1)
    c = "mm = front * np.clip(1 - np.sqrt((fy / (0.36 * hr))"
    assert c in src, "FILM_003 mouth_mask line changed - update the patch"
    src = src.replace(c, "mm = front * np.clip(1 - np.sqrt(((fy - spec.get('mouth_dy', 0.0)) / (0.36 * hr))", 1)
    ns = dict(B.__dict__)
    exec(compile(src, "add_shape_keys_f004", "exec"), ns)
    return ns["add_shape_keys"]


add_shape_keys = _patch_shape_keys()


def split_spear(ob, rig, J, spec):
    """the spear is fused into the Tripo mesh. Cut it out (thin cylinder round the axis found from the verts above the
    head) into its own object, bone-parented to the nearest hand: a rigid prop (no whip bending, no stretched faces),
    and animators can unparent / hide it. Must run BEFORE skinning so the body weights ignore it."""
    import bmesh
    V = B.world_co(ob)
    bh = spec["body_h"]
    tip = V[V[:, 2] > bh * 1.02]
    if len(tip) < 20:
        P("spear: no verts above the head - skipped"); return None
    ax_top = np.median(tip[:, :2], 0)
    # track the shaft downward slice by slice (thin cluster near the previous centre), then fit xy(z) linearly
    xy = ax_top.copy(); pts = []
    for z in np.arange(bh * 1.05, bh * 0.08, -0.025 * bh):
        sl = V[np.abs(V[:, 2] - z) < 0.006 * bh]
        near = sl[np.linalg.norm(sl[:, :2] - xy, axis=1) < 0.035 * bh]
        if len(near) >= 8 and np.ptp(near[:, 0]) < 0.05 * bh and np.ptp(near[:, 1]) < 0.05 * bh:
            xy = np.median(near[:, :2], 0); pts.append((z, xy[0], xy[1]))
    pts = np.array(pts)
    if len(pts) >= 6:
        A = np.c_[pts[:, 0], np.ones(len(pts))]
        cx = np.linalg.lstsq(A, pts[:, 1], rcond=None)[0]; cy = np.linalg.lstsq(A, pts[:, 2], rcond=None)[0]
        axis = np.c_[V[:, 2] * cx[0] + cx[1], V[:, 2] * cy[0] + cy[1]]
    else:
        axis = np.tile(ax_top, (len(V), 1))
    r = np.linalg.norm(V[:, :2] - axis, axis=1)
    P("spear: tracked %d slices; axis at z=0.3 %s, at top %s" % (len(pts), np.round([0.3 * cx[0] + cx[1], 0.3 * cy[0] + cy[1]], 3) if len(pts) >= 6 else "-", np.round(ax_top, 3)))
    ax = ax_top
    sel = (r < 0.022 * bh) | ((r < 0.07 * bh) & (V[:, 2] > bh * 0.92))
    side = min(("L", "R"), key=lambda s_: np.linalg.norm(np.array(J["wrist." + s_][:2]) - ax))
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="VERT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bm = bmesh.from_edit_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        v.select = bool(sel[v.index])
    bm.select_flush_mode()
    bmesh.update_edit_mesh(ob.data)
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    sp = next(o for o in bpy.context.selected_objects if o is not ob)
    assert len(ob.data.vertices) > 10 * len(sp.data.vertices), "spear split took too much of the body"
    sp.name = ob.name + "_spear"
    mw = sp.matrix_world.copy()
    sp.parent = rig; sp.parent_type = "BONE"; sp.parent_bone = "hand." + side
    sp.matrix_world = mw
    P("spear: %d verts split into %s, parented to hand.%s" % (int(sel.sum()), sp.name, side))
    return sp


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
    if not os.environ.get("MEASURE_ONLY"):
        B.decimate(ob, 120000 if spec.get("minor") else TARGET_TRIS)
    bpy.ops.object.shade_smooth()
    B.C[name] = spec  # FILM_003 helpers look the spec up by name in places
    spec = auto_face(ob, spec); B.C[name] = spec
    if os.environ.get("MEASURE_ONLY"):
        return
    J = B.fit_joints(ob, spec)
    rig = B.build_armature(name, J, H)
    spear = split_spear(ob, rig, J, spec) if spec.get("spear") else None
    B.skin(ob, rig, H)
    add_shape_keys(ob, spec, rig)
    pbr_look(ob, rig)
    col = bpy.data.collections.new(name.upper()); sc.collection.children.link(col)
    for o in [x for x in (rig, ob, spear) if x]:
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
