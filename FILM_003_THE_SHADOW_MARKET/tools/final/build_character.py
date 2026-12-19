"""FILM_003 final hero characters: 4K texture, texture fixes, rig, face shape keys, painted shader -> .blend

Run from the repo root (never from the scratchpad):
    python3 FILM_003_THE_SHADOW_MARKET/tools/final/build_character.py elias [mara merchant officer]
Out: 02_Characters/final/<name>.blend (+ textures/<name>_albedo*.png), review/final_checks/<name>_*.png

Pipeline per character
  1. import the Tripo 4K texture-upscale GLB (raw/<name>_tex4k.glb). Merchant: the grafted/shortened
     raw/merchant_v2_fixed.glb geometry is kept; its v2 part has the identical UV layout to the upscale
     (same 999 620-face source), so the 4K image is transferred by UV (verified visually in the checks).
  2. texture fixes in UV space (Officer green hair-mask leak -> hair brown; Merchant speckled skin -> median
     de-speckle on skin-hue texels of the head). Masks are rasterised from the head faces' UV triangles.
  3. true height, feet on z=0, facing +X (same convention as 06_Animatic / paint_look_test), decimated to
     ~240k tris for production.
  4. skeleton fitted from mesh measurements (T/A pose, arms along +-Y), weights from heat diffusion on a
     watertight voxel proxy, transferred to the render mesh.
  5. face shape keys (jaw_open, mouth_wide, mouth_O, smile, sad, blink_L/R, brows_up/down) + 'face' bone
     custom properties driving them (animators key the bone, lip-sync tools can key shape keys directly).
  6. painted shader = paint_look_test v1 look + streak fix (no stroke breakup / Kuwahara on faces,
     faces lifted so they stay bright and readable).
"""
import os, sys, math
os.environ.setdefault("PAINT_VERSION", "1")
import numpy as np
import bpy
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import paint_look_test as PL  # noqa: E402

FILM = PL.FILM
RAW = PL.RAW
FINAL = os.path.join(FILM, "02_Characters", "final")
TEX = os.path.join(FINAL, "textures")
CHECK = os.path.join(FILM, "review", "final_checks")

# glb, height, eye fraction from top, head radius fraction, face params
C = {
    "elias": dict(glb="elias_tex4k.glb", h=1.10, eye=0.15, hr=0.11, eye_dy=0.31, eye_dz=-0.02, eye_r=0.15, mouth=0.52),
    "mara": dict(glb="mara_tex4k.glb", h=1.65, eye=0.105, hr=0.07, eye_dy=0.31, eye_dz=-0.25, eye_r=0.14, mouth=0.59),
    "officer": dict(glb="officer_tex4k.glb", h=1.80, eye=0.10, hr=0.07, eye_dy=0.28, eye_dz=0.10, eye_r=0.10, mouth=0.69),
    "merchant": dict(glb="merchant_v2_fixed.glb", tex4k="merchant_tex4k.glb", h=2.00, eye=0.10, hr=0.07,
                     eye_dy=0.29, eye_dz=0.15, eye_r=0.12, mouth=0.83),
}
# minor characters (Tripo text_to_model, same prompt style) - 2K textures, lighter mesh
MINOR = {
    "baker": dict(glb="minor_baker.glb", h=1.62), "butcher": dict(glb="minor_butcher.glb", h=1.86),
    "pedestrian": dict(glb="minor_pedestrian.glb", h=1.76), "waiter": dict(glb="minor_waiter.glb", h=1.72),
    "crowd_a": dict(glb="minor_crowd_a.glb", h=1.60),
    # crowd variants: same body, re-coloured clothing (hue/value shift outside skin hue), different heights
    "crowd_b": dict(glb="minor_crowd_a.glb", h=1.68, hue=0.42, val=0.85),
    "crowd_c": dict(glb="minor_pedestrian.glb", h=1.70, hue=0.12, val=0.9),
    "crowd_d": dict(glb="minor_baker.glb", h=1.55, hue=0.30, val=0.9),
}
for k, v in MINOR.items():
    C[k] = dict(eye=0.10, hr=0.07, eye_dy=0.34, eye_r=0.17, mouth=0.62, minor=True, **v)
TARGET_TRIS = 240000


def P(*a):
    print("[build]", *a, flush=True)


# ----------------------------------------------------------------------------- import
def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    ob.parent = None
    return ob


def world_co(ob):
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def normalise(ob, height):
    """apply transforms, scale to height, feet at z=0, centred on x/y; Tripo glbs already face +X."""
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    co = world_co(ob)
    lo, hi = co.min(0), co.max(0)
    k = height / (hi[2] - lo[2])
    c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    ob.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-c))
    ob.data.update()


def img_of(mat):
    return next((n.image for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage"), None)


def img_np(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def np_to_image(arr, name, path):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    im.filepath_raw = path; im.file_format = "PNG"
    im.save()
    return im


# ----------------------------------------------------------------------------- UV-space masks
def uv_mask(ob, poly_sel, size, mat_index=None):
    """rasterise UV triangles of the selected polygons into a size x size bool mask."""
    from PIL import Image, ImageDraw
    me = ob.data
    uv = me.uv_layers.active.data
    uvs = np.empty(len(uv) * 2, np.float32); uv.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    m = Image.new("L", (size, size), 0); d = ImageDraw.Draw(m)
    for p in me.polygons:
        if not poly_sel[p.index]:
            continue
        if mat_index is not None and p.material_index != mat_index:
            continue
        pts = [(uvs[li, 0] * size, (1 - uvs[li, 1]) * size) for li in p.loop_indices]
        d.polygon(pts, fill=255)
    a = np.array(m)[::-1] > 0   # flip to blender pixel order (row 0 = bottom)
    return a


def poly_centres(ob):
    me = ob.data
    c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("center", c)
    return c.reshape(-1, 3)


def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a[..., :3].max(-1); mn = a[..., :3].min(-1); d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    s = np.where(mx > 0, d / (mx + 1e-6), 0)
    return h, s, mx


def fix_officer_hair(ob, img, spec):
    """the Tripo hair mask leaked green into the hair/scalp texels. Inside the head-region UV mask, push
    green-hue texels to the surrounding hair brown (keep value variation so the paint strokes survive)."""
    H = spec["h"]
    pc = poly_centres(ob)
    sel = pc[:, 2] > H * (1 - 0.15)
    a = img_np(img)
    m = uv_mask(ob, sel, img.size[0])
    hh, s, v = rgb_to_hsv(a)
    green = m & (hh > 0.14) & (hh < 0.50) & (s > 0.12)
    grey = m & ~green & (s < 0.25) & (v > 0.15)
    ref = np.median(a[grey][:, :3], 0) if grey.any() else np.array([0.45, 0.42, 0.40])  # the officer's grey hair
    refv = ref.max() + 1e-6
    lum = a[..., :3].max(-1, keepdims=True)
    tgt = ref[None, None, :] * (lum / refv)
    a[..., :3] = np.where(green[..., None], np.clip(tgt, 0, 1), a[..., :3])
    P("officer hair: recoloured", int(green.sum()), "green texels; hair ref", ref.round(3))
    return a


def fix_merchant_skin(ob, img, spec, mat_index):
    """speckled skin -> 7px median on skin-hue texels of the head; keeps eyes/brows/lips (non-skin hue)."""
    from PIL import Image, ImageFilter
    H = spec["h"]
    pc = poly_centres(ob)
    sel = pc[:, 2] > H * (1 - 0.16)
    a = img_np(img)
    m = uv_mask(ob, sel, img.size[0], mat_index)
    hh, s, v = rgb_to_hsv(a)
    skin = m & (((hh < 0.12) | (hh > 0.95)) & (s > 0.12) & (s < 0.75) & (v > 0.18))
    rgb8 = (np.clip(a[..., :3], 0, 1) * 255).astype(np.uint8)
    med = np.asarray(Image.fromarray(rgb8).filter(ImageFilter.MedianFilter(7))).astype(np.float32) / 255
    sm = np.asarray(Image.fromarray(rgb8).filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) / 255
    clean = 0.6 * med + 0.4 * sm
    # feather the mask so no hard UV edges
    soft = np.asarray(Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))) / 255.0
    a[..., :3] = a[..., :3] * (1 - soft[..., None]) + clean * soft[..., None]
    P("merchant skin: de-speckled", int(skin.sum()), "texels")
    return a


# ----------------------------------------------------------------------------- decimate
def decimate(ob, target):
    n = len(ob.data.polygons)
    if n <= target:
        return
    md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = target / n
    md.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=md.name)
    P("decimated", n, "->", len(ob.data.polygons))


# ----------------------------------------------------------------------------- skeleton fitting
def fit_joints(ob, spec):
    """measure joints from the mesh (facing +X, left = +Y, arms out along +-Y)."""
    V = world_co(ob)
    H = spec["h"]
    x0 = np.median(V[:, 0])
    # crotch: highest z (below 0.6H) where the slice near y=0 is empty between two legs
    crotch = 0.3 * H
    for z in np.linspace(0.05 * H, 0.62 * H, 120):
        sl = V[np.abs(V[:, 2] - z) < 0.006 * H]
        if len(sl) < 20:
            continue
        mid = np.abs(sl[:, 1]) < 0.012 * H
        if mid.sum() == 0 and (sl[:, 1] > 0.02 * H).any() and (sl[:, 1] < -0.02 * H).any():
            crotch = z
    # (long coats close the gap: then the leg split is under the coat; fall back to 0.45H)
    if crotch < 0.38 * H:   # coat / dress / apron hides the split, or legs touch: use the anatomical ratio
        crotch = (0.42 if H < 1.3 else 0.46) * H
    # arm polyline per side: slices along |y|
    ymax = np.abs(V[:, 1]).max()
    chest_z = crotch + 0.5 * (H * (1 - spec["eye"]) - crotch)
    joints = {}
    for sg, side in ((1, "L"), (-1, "R")):
        sv = V[(V[:, 1] * sg > 0) & (V[:, 2] > crotch)]
        ys = np.linspace(0.02 * H, np.abs(sv[:, 1]).max() - 0.005 * H, 60)
        cent, zr = [], []
        for y in ys:
            s = sv[np.abs(np.abs(sv[:, 1]) - y) < 0.006 * H]
            if len(s) < 5:
                cent.append(None); zr.append(9); continue
            zr.append(np.percentile(s[:, 2], 98) - np.percentile(s[:, 2], 2))
            # arm centroid: verts nearest the upper cluster (arm is above the hip at those y)
            top = s[s[:, 2] > np.percentile(s[:, 2], 40)]
            cent.append(np.array([np.median(top[:, 0]), sg * y, np.median(top[:, 2])]))
        zr = np.array(zr)
        k0 = next((i for i in range(len(ys)) if zr[i] < 0.16 * H and ys[i] > 0.05 * H), len(ys) // 3)
        tip_y = np.abs(sv[:, 1]).max()
        sh_y = ys[k0]
        # shoulder joint a little inboard of where the torso ends
        sh_y_j = max(sh_y - 0.035 * H, 0.06 * H)
        def at(y):
            i = int(np.argmin(np.abs(ys - y)))
            for j in list(range(i, len(ys))) + list(range(i, -1, -1)):
                if cent[j] is not None:
                    return cent[j].copy()
        hand = 0.105 * H if H > 1.3 else 0.12 * H
        S = at(sh_y); S[1] = sg * sh_y_j
        Wr = at(tip_y - hand)
        T = at(tip_y - 0.01 * H); T[1] = sg * tip_y
        E = at((sh_y_j + abs(Wr[1])) / 2)
        joints["shoulder." + side] = S; joints["elbow." + side] = E
        joints["wrist." + side] = Wr; joints["tip." + side] = T
        joints["clav." + side] = np.array([S[0], sg * 0.025 * H, S[2] + 0.005 * H])
        # legs
        lv = V[(V[:, 1] * sg > 0.01 * H) & (V[:, 2] < crotch)]
        def leg_c(z):
            s = lv[np.abs(lv[:, 2] - z) < 0.01 * H]
            return np.array([np.median(s[:, 0]), np.median(s[:, 1]), z]) if len(s) else np.array([x0, sg * 0.08 * H, z])
        hip = leg_c(crotch - 0.03 * H); hip[2] = crotch + 0.02 * H
        ank = leg_c(0.06 * H); ank[2] = 0.055 * H
        knee = leg_c(0.5 * (hip[2] + ank[2]))
        knee[0] += 0.01 * H  # slight forward bias so the IK-free bend direction is unambiguous
        foot = lv[lv[:, 2] < 0.04 * H]
        toe = np.array([np.percentile(foot[:, 0], 97), ank[1], 0.02 * H]) if len(foot) else ank + [0.1 * H, 0, 0]
        ball = ank + 0.65 * (toe - ank); ball[2] = 0.025 * H
        joints["hip." + side] = hip; joints["knee." + side] = knee; joints["ankle." + side] = ank
        joints["ball." + side] = ball; joints["toe." + side] = toe
    sh_z = 0.5 * (joints["shoulder.L"][2] + joints["shoulder.R"][2])
    eye_z = H * (1 - spec["eye"])
    tv = V[np.abs(V[:, 1]) < 0.05 * H]
    def spine_x(z):
        s = tv[np.abs(tv[:, 2] - z) < 0.01 * H]
        return 0.5 * (np.percentile(s[:, 0], 5) + np.percentile(s[:, 0], 95)) if len(s) else x0
    pel = crotch + 0.06 * H
    neck = sh_z + 0.025 * H
    head = neck + 0.35 * (eye_z - neck) + 0.02 * H
    for nm, z in (("pelvis", pel), ("spine1", pel + 0.33 * (neck - pel)), ("spine2", pel + 0.66 * (neck - pel)),
                  ("neck", neck), ("head", head), ("top", H)):
        joints[nm] = np.array([spine_x(z) if nm != "top" else spine_x(head), 0.0, z])
    joints["root"] = np.array([joints["pelvis"][0], 0, 0])
    P("joints crotch %.3f shoulder %.3f wristL %s" % (crotch, sh_z, joints["wrist.L"].round(3)))
    return joints


BONES = [  # name, head joint, tail joint, parent, deform
    ("root", "root", "pelvis*", None, False),
    ("hips", "pelvis", "spine1", "root", True),
    ("spine", "spine1", "spine2", "hips", True),
    ("chest", "spine2", "neck", "spine", True),
    ("neck", "neck", "head", "chest", True),
    ("head", "head", "top", "neck", True),
]
for s in "LR":
    BONES += [
        (f"shoulder.{s}", f"clav.{s}", f"shoulder.{s}", "chest", True),
        (f"upper_arm.{s}", f"shoulder.{s}", f"elbow.{s}", f"shoulder.{s}", True),
        (f"forearm.{s}", f"elbow.{s}", f"wrist.{s}", f"upper_arm.{s}", True),
        (f"hand.{s}", f"wrist.{s}", f"tip.{s}", f"forearm.{s}", True),
        (f"thigh.{s}", f"hip.{s}", f"knee.{s}", "hips", True),
        (f"shin.{s}", f"knee.{s}", f"ankle.{s}", f"thigh.{s}", True),
        (f"foot.{s}", f"ankle.{s}", f"ball.{s}", f"shin.{s}", True),
        (f"toe.{s}", f"ball.{s}", f"toe.{s}", f"foot.{s}", True),
    ]


def build_armature(name, J, H):
    arm = bpy.data.armatures.new(name + "_rig")
    rig = bpy.data.objects.new(name + "_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    for nm, a, b, par, deform in BONES:
        e = eb.new(nm)
        e.head = Vector(J[a])
        e.tail = Vector(J[b.rstrip("*")]) if not b.endswith("*") else Vector(J[a]) + Vector((0, 0, 0.12 * H))
        if (e.tail - e.head).length < 1e-3:
            e.tail = e.head + Vector((0, 0, 0.02 * H))
        e.use_deform = deform
        if par:
            e.parent = eb[par]
            e.use_connect = (Vector(J[a]) - eb[par].tail).length < 1e-4
        # rolls: limbs bend about local X with the Z axis pointing forward/up consistently
        e.align_roll(Vector((1, 0, 0)) if nm.startswith(("thigh", "shin", "hips", "spine", "chest", "neck", "head"))
                     else Vector((0, 0, 1)))
    # face control bone (not deforming) carrying the shape-key driver properties
    f = eb.new("face"); f.head = Vector(J["top"]) + Vector((0.12 * H, 0, 0)); f.tail = f.head + Vector((0, 0, 0.05 * H))
    f.parent = eb["head"]; f.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    return rig


def skin(ob, rig, H):
    """heat weights on a watertight voxel proxy, transferred to the render mesh."""
    prx = ob.copy(); prx.data = ob.data.copy(); prx.name = ob.name + "_proxy"
    bpy.context.scene.collection.objects.link(prx)
    prx.data.shape_keys and prx.shape_key_clear()
    rm = prx.modifiers.new("vox", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = H / 170
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = prx; prx.select_set(True)
    bpy.ops.object.modifier_apply(modifier="vox")
    dm = prx.modifiers.new("dec", "DECIMATE"); dm.ratio = min(1.0, 40000 / max(len(prx.data.polygons), 1))
    bpy.ops.object.modifier_apply(modifier="dec")
    # weights on the proxy: nearest-bone segment (distance-scaled) then diffusion over the proxy surface
    # (heat weighting is not available headless in the bpy module - it silently returns empty groups)
    pv = prx.data.vertices
    PV = np.empty(len(pv) * 3, np.float32); pv.foreach_get("co", PV); PV = PV.reshape(-1, 3)
    bones = [b for b in rig.data.bones if b.use_deform]
    D = np.zeros((len(PV), len(bones)), np.float32)
    for j, b in enumerate(bones):
        A = np.array(b.head_local); B = np.array(b.tail_local); d = B - A
        t = np.clip(((PV - A) @ d) / (d @ d), 0, 1)
        D[:, j] = np.linalg.norm(PV - (A + t[:, None] * d), axis=1)
    near = D.argmin(1)
    W = np.zeros_like(D); W[np.arange(len(PV)), near] = 1
    ed = np.empty(len(prx.data.edges) * 2, np.int32); prx.data.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    a, b_ = ed[:, 0], ed[:, 1]
    cnt = np.zeros(len(PV)); np.add.at(cnt, a, 1); np.add.at(cnt, b_, 1)
    for _ in range(int(os.environ.get("WEIGHT_SMOOTH", "25"))):
        S = np.zeros_like(W); np.add.at(S, a, W[b_]); np.add.at(S, b_, W[a])
        W = 0.5 * W + 0.5 * S / np.maximum(cnt, 1)[:, None]
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    for j, bn in enumerate(bones):
        g = prx.vertex_groups.new(name=bn.name)
        nz = np.nonzero(W[:, j] > 0.002)[0]
        for vi, w in zip(nz.tolist(), W[nz, j].tolist()):
            g.add([vi], w, "REPLACE")
    ng = len(prx.vertex_groups)
    P("proxy", len(prx.data.vertices), "verts, groups", ng)
    # transfer: nearest proxy vertex (KD tree), weights copied per bone
    from mathutils.kdtree import KDTree
    pw = {}
    pv = prx.data.vertices
    kd = KDTree(len(pv))
    for v in pv:
        kd.insert(v.co, v.index)
    kd.balance()
    names = [g.name for g in prx.vertex_groups]
    W = np.zeros((len(pv), len(names)), np.float32)
    for v in pv:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    P("proxy weighted verts", int((W.sum(1) > 0).sum()), "/", len(pv))
    if (W.sum(1) > 0).mean() < 0.9:
        raise SystemExit("heat weighting failed on proxy")
    groups = {n: ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n) for n in names}
    co = world_co(ob)
    idx = np.empty(len(co), np.int64); acc = np.zeros((len(co), len(names)), np.float32)
    for i, c in enumerate(co):
        hits = kd.find_n(Vector(c), 4)
        ws = np.array([1.0 / (h[2] + 1e-4) for h in hits]); ws /= ws.sum()
        for (hco, hi, hd), w in zip(hits, ws):
            acc[i] += w * W[hi]
    acc /= np.maximum(acc.sum(1, keepdims=True), 1e-6)
    for j, n in enumerate(names):
        g = groups[n]
        nz = np.nonzero(acc[:, j] > 0.002)[0]
        vals = acc[nz, j]
        for vi, w in zip(nz.tolist(), vals.tolist()):
            g.add([vi], w, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    # smooth + normalise
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=2)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.data.objects.remove(prx)
    ob.parent = rig
    am = ob.modifiers.new("rig", "ARMATURE"); am.object = rig
    # unweighted verts -> nearest bone fallback (should be none)
    return am


# ----------------------------------------------------------------------------- face shape keys
def face_frame(ob, spec):
    H = spec["h"]
    PL.CHARS[ob.name] = (None, H, spec["eye"], spec["hr"])
    eye = PL.head_point(ob, ob.name)
    return eye, H * spec["hr"]


def find_eyes(ob, rel, hr, spec):
    me = ob.data
    img = None
    for m in me.materials:
        im = img_of(m)
        if im and (img is None or im.size[0] > img.size[0]):
            img = im
    a = img_np(img); Hh, Ww = a.shape[:2]
    # per-vertex UV (first loop wins)
    uv = me.uv_layers.active.data
    uvs = np.empty(len(uv) * 2, np.float32); uv.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    vuv = np.zeros((len(me.vertices), 2), np.float32); vuv[lv] = uvs
    px = np.clip((vuv[:, 0] % 1) * Ww, 0, Ww - 1).astype(int); py = np.clip((vuv[:, 1] % 1) * Hh, 0, Hh - 1).astype(int)
    col = a[py, px, :3]
    hh, ss, vv = rgb_to_hsv(col)
    fx, fy, fz = rel[:, 0], rel[:, 1], rel[:, 2]
    zone = (fx > -0.7 * hr) & (np.abs(fz) < 0.45 * hr) & (np.abs(fy) < 0.75 * hr)
    white = zone & (vv > 0.62) & (ss < 0.30)
    out = {}
    for sg, s in ((1, "L"), (-1, "R")):
        w = white & (fy * sg > 0.04 * hr)
        if w.sum() >= 6:
            ey, ez = np.median(fy[w]), np.median(fz[w])
            er = spec["eye_r"] * hr          # spread of sclera texels is too noisy for the radius
            if abs(ez) < 0.15 * hr and 0.2 * hr < abs(ey) < 0.5 * hr:
                out[s] = (ey, ez, er)
            else:
                out[s] = (sg * spec["eye_dy"] * hr, 0.0, er)
        else:
            out[s] = (sg * spec["eye_dy"] * hr, 0.0, spec["eye_r"] * hr)
    P("eyes", {k: tuple(round(float(x / hr), 2) for x in v) for k, v in out.items()}, "(in head radii)")
    return out


def add_shape_keys(ob, spec, rig):
    eye, hr = face_frame(ob, spec)
    V = world_co(ob)  # mesh is in world==object space (rig at identity)
    me = ob.data
    if not me.shape_keys:
        ob.shape_key_add(name="Basis")
    rel = V - np.array(eye)
    fx, fy, fz = rel[:, 0], rel[:, 1], rel[:, 2]
    front = fx > -0.55 * hr                       # front half of the head only
    near = np.linalg.norm(rel * [0.6, 1, 1], axis=1)
    keys = {}

    def sk(name, D):
        k = ob.shape_key_add(name=name, from_mix=False)
        co = (V + D).astype(np.float32).ravel()
        k.data.foreach_set("co", co)
        keys[name] = k

    def fall(d, r):  # smooth falloff 1 at 0 -> 0 at r
        t = np.clip(d / r, 0, 1); return (1 - t * t) ** 2

    mz = -spec["mouth"] * hr + spec.get("eye_dz", 0.0) * hr                    # mouth line relative to eye level
    # jaw: rotate lower face about a pivot behind/below the ears
    piv = np.array([-0.55 * hr, 0, -0.30 * hr])
    jaw_w = front & (fz < mz + 0.08 * hr) & (np.abs(fy) < 0.85 * hr) & (fz > mz - 0.85 * hr) & (fx > -0.3 * hr)
    wj = jaw_w * np.clip((mz + 0.08 * hr - fz) / (0.35 * hr), 0, 1) ** 1.5 * fall(np.abs(fy), 0.95 * hr)
    ang = math.radians(9)
    R = np.array([[math.cos(ang), 0, math.sin(ang)], [0, 1, 0], [-math.sin(ang), 0, math.cos(ang)]])
    rp = rel - piv
    D = ((rp @ R.T) - rp) * wj[:, None]
    sk("jaw_open", D)
    # mouth corners
    mouth_d = np.sqrt((fy / (0.45 * hr)) ** 2 + ((fz - mz) / (0.22 * hr)) ** 2)
    mw = front * fall(mouth_d, 1.0)
    corner = np.clip(np.abs(fy) / (0.30 * hr), 0, 1)
    D = np.zeros_like(V)
    D[:, 1] = np.sign(fy) * 0.10 * hr * mw * corner; D[:, 2] = -0.02 * hr * mw
    sk("mouth_wide", D)
    D = np.zeros_like(V)
    D[:, 1] = -np.sign(fy) * 0.08 * hr * mw * corner; D[:, 0] = 0.06 * hr * mw * (1 - corner)
    D[:, 2] = -0.04 * hr * mw * (1 - corner)
    sk("mouth_O", D)
    D = np.zeros_like(V)
    D[:, 2] = 0.14 * hr * mw * corner ** 1.5; D[:, 1] = np.sign(fy) * 0.06 * hr * mw * corner
    cheek = front * fall(np.sqrt((np.abs(fy) - 0.38 * hr) ** 2 + (fz - (mz * 0.45)) ** 2), 0.3 * hr)
    D[:, 2] += 0.035 * hr * cheek; D[:, 0] += 0.02 * hr * cheek
    sk("smile", D)
    D = np.zeros_like(V)
    D[:, 2] = -0.13 * hr * mw * corner ** 1.5
    # inner brows up for sad
    brow_z = 0.30 * hr
    inner = front * fall(np.sqrt(((np.abs(fy) - 0.18 * hr) / 0.25) ** 2 + ((fz - brow_z) / 0.12) ** 2), hr)
    D[:, 2] += 0.06 * hr * inner
    sk("sad", D)
    # eye centres: measured from the albedo (near-white, unsaturated sclera texels on the front of the head)
    # eye centres measured once from the sclera texels (tools/final/_eyes.py) and stored in C[...]
    dz = spec.get("eye_dz", 0.0) * hr
    eyes = {s_: (sg_ * spec["eye_dy"] * hr, dz, spec["eye_r"] * hr) for sg_, s_ in ((1, "L"), (-1, "R"))}
    # brows: band above each measured eye
    brow = np.zeros(len(V))
    for s_ in "LR":
        ey, ez, er_ = eyes[s_]
        bz = ez + 1.5 * er_
        brow = np.maximum(brow, front * fall(np.sqrt(((fy - ey) / 1.6) ** 2 + ((fz - bz) / 0.7) ** 2), 1.6 * er_))
    D = np.zeros_like(V); D[:, 2] = 0.07 * hr * brow; sk("brows_up", D)
    D = np.zeros_like(V); D[:, 2] = -0.05 * hr * brow; D[:, 0] = 0.01 * hr * brow; sk("brows_down", D)
    # blink: lid skin slides down over the painted eye, eye texels compress onto the lower lid line
    er = spec["eye_r"] * hr
    for sg, s in ((1, "L"), (-1, "R")):
        ey, ez, er = eyes[s]
        dy = (fy - ey) / (er * 1.25)
        fz_ = fz - ez
        lower = -0.55 * er
        upper = 0.65 * er
        lid_top = upper + 0.45 * er
        wy = fall(np.abs(dy), 1.0)
        reg = (fx > -0.8 * hr) & (fz_ > lower) & (fz_ < lid_top) & (wy > 0)
        # map z in [lower, lid_top] -> [lower, lid_top] with everything in [lower, upper] squashed to lower
        t = np.clip((fz_ - lower) / (lid_top - lower), 0, 1)
        zc = lower + (lid_top - lower) * (np.clip((t - 0.62) / 0.38, 0, 1) ** 1.6)
        D = np.zeros_like(V)
        D[:, 2] = np.where(reg, (zc - fz_) * wy, 0)
        D[:, 0] = np.where(reg, 0.04 * er * wy * np.sin(np.pi * t), 0)   # lids bulge over the eyeball
        sk(f"blink_{s}", D)
    # mouth-line mask: fused Tripo lips have no cavity, so the material darkens this band as the jaw opens
    mm = front * np.clip(1 - np.sqrt((fy / (0.36 * hr)) ** 2 + ((fz - mz) / (0.10 * hr)) ** 2), 0, 1)
    at = me.attributes.get("mouth_mask") or me.attributes.new("mouth_mask", "FLOAT", "POINT")
    at.data.foreach_set("value", mm.astype(np.float32))
    # drivers from the face bone custom properties
    pb = rig.pose.bones["face"]
    for nm in keys:
        pb[nm] = 0.0
        pb.id_properties_ui(nm).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)
        fc = keys[nm].driver_add("value")
        drv = fc.driver; drv.type = "AVERAGE"
        var = drv.variables.new(); var.name = "v"; var.type = "SINGLE_PROP"
        var.targets[0].id = rig; var.targets[0].data_path = f'pose.bones["face"]["{nm}"]'
    P("shape keys:", list(keys))
    return keys


# ----------------------------------------------------------------------------- painted material (v1 + streak fix)
def paint_material_final(ob, mat_index, src, head_world, head_r):
    """paint_look_test.paint_material for one material slot, with the face streak fix:
    stroke-driven terminator breakup and soft-light stroke modulation are fully off on the face, the face
    shadow band is lifted toward the mid tone and a little albedo is screened back in -> clean, bright face."""
    img = img_of(src)
    tmp = bpy.data.meshes.new("tmp"); tmp_ob = bpy.data.objects.new("tmp", tmp)
    tmp.materials.append(src)
    tmp_ob.matrix_world = ob.matrix_world
    m = PL.paint_material(tmp_ob, head_world, head_r)  # builds node tree from src's image
    bpy.data.objects.remove(tmp_ob); bpy.data.meshes.remove(tmp)
    m.name = f"{ob.name}_paint_{mat_index}"
    nt = m.node_tree; N, L = nt.nodes, nt.links
    face = next(n for n in N if n.bl_idname == "ShaderNodeMapRange" and n.inputs["To Min"].default_value == 1.0
                and n.inputs["To Max"].default_value == 0.0).outputs["Result"]
    # the 'face * 0.7' / 'face * 0.6' reducers -> 1.0 (full suppression on the face)
    for n in N:
        if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and n.inputs[0].links and \
                n.inputs[0].links[0].from_socket == face and round(n.inputs[1].default_value, 2) in (0.7, 0.6):
            n.inputs[1].default_value = 1.0
    # rest-pose coordinates: Object coords follow the armature deformation, which made the face mask and the
    # stroke field swim (sit/kneel lost the face mask) -> use a baked 'rest_co' attribute instead
    tc = next(n for n in N if n.bl_idname == "ShaderNodeTexCoord")
    ra = N.new("ShaderNodeAttribute"); ra.attribute_name = "rest_co"
    for lk in list(tc.outputs["Object"].links):
        L.new(ra.outputs["Vector"], lk.to_socket)
        L.remove(lk)
    em = next(n for n in N if n.bl_idname == "ShaderNodeEmission")
    col = em.inputs["Color"].links[0].from_socket
    tex = next((n for n in N if n.bl_idname == "ShaderNodeTexImage"), None)
    # lift: on the face, mix 30% toward albedo*mid-light and screen 12% albedo
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
    f30 = N.new("ShaderNodeMath"); f30.operation = "MULTIPLY"; f30.inputs[1].default_value = 0.30
    L.new(face, f30.inputs[0]); L.new(f30.outputs[0], mx.inputs["Factor"])
    L.new(col, mx.inputs["A"])
    lit = N.new("ShaderNodeMix"); lit.data_type = "RGBA"; lit.blend_type = "MULTIPLY"
    lit.inputs["Factor"].default_value = 1.0; lit.inputs["B"].default_value = (0.95, 0.86, 0.80, 1)
    if tex:
        L.new(tex.outputs["Color"], lit.inputs["A"])
    L.new(lit.outputs["Result"], mx.inputs["B"])
    sc = N.new("ShaderNodeMix"); sc.data_type = "RGBA"; sc.blend_type = "SCREEN"
    f12 = N.new("ShaderNodeMath"); f12.operation = "MULTIPLY"; f12.inputs[1].default_value = 0.12
    L.new(face, f12.inputs[0]); L.new(f12.outputs[0], sc.inputs["Factor"])
    L.new(mx.outputs["Result"], sc.inputs["A"])
    if tex:
        L.new(tex.outputs["Color"], sc.inputs["B"])
    mmask = N.new("ShaderNodeAttribute"); mmask.attribute_name = "mouth_mask"; mmask.attribute_type = "GEOMETRY"
    open_v = N.new("ShaderNodeValue"); open_v.name = "mouth_open"; open_v.label = "mouth_open (driven)"
    fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; fac.use_clamp = True
    L.new(mmask.outputs["Fac"], fac.inputs[0]); L.new(open_v.outputs[0], fac.inputs[1])
    fac2 = N.new("ShaderNodeMath"); fac2.operation = "MULTIPLY"; fac2.inputs[1].default_value = 4.0; fac2.use_clamp = True
    L.new(fac.outputs[0], fac2.inputs[0])
    dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MIX"
    L.new(fac2.outputs[0], dk.inputs["Factor"]); L.new(sc.outputs["Result"], dk.inputs["A"])
    dk.inputs["B"].default_value = (0.09, 0.02, 0.03, 1)
    L.new(dk.outputs["Result"], em.inputs["Color"])
    return m


def apply_paint(ob, spec):
    eye, hr = face_frame(ob, spec)
    PL.bake_curvature(ob)
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    at = me.attributes.get("rest_co") or me.attributes.new("rest_co", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", co)
    srcs = list(ob.data.materials)
    new = [paint_material_final(ob, i, s, eye, hr) for i, s in enumerate(srcs)]
    for i, m in enumerate(new):
        ob.data.materials[i] = m
    rig = ob.parent
    for m in new:
        v = m.node_tree.nodes.get("mouth_open")
        fc = v.outputs[0].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"
        d.expression = "min(1, j + 0.6 * o)"
        for vn, key in (("j", "jaw_open"), ("o", "mouth_O")):
            var = d.variables.new(); var.name = vn; var.type = "SINGLE_PROP"
            var.targets[0].id = rig; var.targets[0].data_path = f'pose.bones["face"]["{key}"]'
    for s in srcs:  # keep the raw PBR materials for reference (fake user) - useful for lookdev
        s.use_fake_user = True
        s.name = s.name if s.name.startswith("raw_") else "raw_" + ob.name + "_" + s.name[-6:]
    return eye, hr


# ----------------------------------------------------------------------------- main build
def build(name):
    spec = C[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ob = import_glb(os.path.join(RAW, spec["glb"]))
    ob.name = name; ob.data.name = name + "_mesh"
    os.makedirs(TEX, exist_ok=True)
    H = spec["h"]
    normalise(ob, H)
    mats = list(ob.data.materials)
    if name == "merchant":
        up = import_glb(os.path.join(RAW, spec["tex4k"]))
        img4 = img_of(up.data.materials[0])
        i_v2 = next(i for i, m in enumerate(mats) if "01a28de0-a223" in m.name)
        a = img_np(img4)
        bpy.data.objects.remove(up)
        n = next(n for n in mats[i_v2].node_tree.nodes if n.bl_idname == "ShaderNodeTexImage")
        n.image = np_to_image(a, name + "_albedo_4k_raw", os.path.join(TEX, f"{name}_albedo_4k_src.png"))
        a = fix_merchant_skin(ob, n.image, spec, i_v2)
        n.image = np_to_image(a, name + "_albedo_4k", os.path.join(TEX, f"{name}_albedo_4k.png"))
        # the other two slots (v1 lower legs, trouser extension) keep their 2K images - save them out
        for i, m in enumerate(mats):
            if i == i_v2:
                continue
            nn = next(x for x in m.node_tree.nodes if x.bl_idname == "ShaderNodeTexImage")
            nn.image = np_to_image(img_np(nn.image), f"{name}_albedo_{i}", os.path.join(TEX, f"{name}_albedo_slot{i}.png"))
    else:
        n = next(n for n in mats[0].node_tree.nodes if n.bl_idname == "ShaderNodeTexImage")
        a = img_np(n.image)
        if name == "officer":
            a = fix_officer_hair(ob, n.image, spec)
        if spec.get("hue"):
            hh, ss, vv = rgb_to_hsv(a)
            notskin = ~((hh < 0.12) & (ss > 0.2) & (vv > 0.3))
            import colorsys  # vectorised hue rotation via numpy
            h2 = (hh + spec["hue"]) % 1.0
            i = np.floor(h2 * 6).astype(int) % 6; f = h2 * 6 - np.floor(h2 * 6)
            v2 = np.clip(vv * spec.get("val", 1.0), 0, 1)
            p_ = v2 * (1 - ss); q = v2 * (1 - f * ss); t = v2 * (1 - (1 - f) * ss)
            rgb = np.stack([np.choose(i, [v2, q, p_, p_, t, v2]), np.choose(i, [t, v2, v2, q, p_, p_]),
                            np.choose(i, [p_, p_, t, v2, v2, q])], -1)
            a[..., :3] = np.where(notskin[..., None], rgb, a[..., :3])
        tag = "2k" if spec.get("minor") else "4k"
        n.image = np_to_image(a, f"{name}_albedo_{tag}", os.path.join(TEX, f"{name}_albedo_{tag}.png"))
    decimate(ob, 120000 if spec.get("minor") else TARGET_TRIS)
    bpy.ops.object.shade_smooth()
    J = fit_joints(ob, spec)
    rig = build_armature(name, J, H)
    skin(ob, rig, H)
    add_shape_keys(ob, spec, rig)
    apply_paint(ob, spec)
    # tidy: packed images (relative external paths), collection
    col = bpy.data.collections.new(name.upper()); sc.collection.children.link(col)
    for o in (rig, ob):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for im in bpy.data.images:
        if im.filepath_raw and im.filepath_raw.startswith(TEX):
            im.filepath = bpy.path.relpath(im.filepath_raw, start=FINAL)
    ob["height_m"] = H; ob["facing"] = "+X"; ob["eye_world"] = list(face_frame(ob, spec)[0])
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
    os.makedirs(FINAL, exist_ok=True)
    path = os.path.join(FINAL, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    P("SAVED", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if a in C]:
        build(n)
