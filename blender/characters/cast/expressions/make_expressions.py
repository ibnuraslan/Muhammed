"""Facial-expression shape keys for the Tripo cast (head region only).

Usage (headless):
  blender -b --python make_expressions.py -- --glb ../models/leo_hartley.glb --name leo [--out DIR] [--no-render]

What it does
  1. Imports the Tripo GLB (one fused, textured, unrigged mesh; Z up).
  2. Finds the head: top of the mesh down to the narrowest cross-section (the neck). Tripo models have no
     bones, so the "head bone" is a HEAD_PIVOT empty placed at the top of the neck; the edit mask is a smooth
     function of height above that pivot (1 at the chin, 0 at the neck) and of distance from the head centre.
     Nothing at or below the neck ever moves.
  3. Splits the mesh at a ring below the neck into <name>_HEAD and <name>_BODY (same UVs, same material, custom
     normals kept, so the seam is invisible). Shape keys then cost only the head's vertices.
  4. Renders unlit views of the head, runs MediaPipe Face Landmarker (detect_face.py, system python3) to find
     478 face landmarks, projects them back onto the mesh (eye corners and lids, mouth corners, inner lip line,
     brows, cheeks).
  5. Builds shape keys with smooth, local, sculpt-style displacement fields around those landmarks:
     NEUTRAL, REGRET_SAD, SURPRISE, ANGRY, BIG_SMILE, BLINK. UVs are untouched (the paint travels with the
     skin, it never swims). Every vertex move is capped at MAX_MM (real-world mm; the scale comes from the
     distance between the pupils, taken as 63 mm).
     v2: a TRUE NEUTRAL base (mouth closed/levelled, folds relaxed, texture copy inpainted) is built first;
     keys are deltas from it. See README.md.
  6. SURPRISE opens the jaw. The lip line is a painted crease on a closed surface, so the gap is darkened in
     the material by a 'mouth_gap' mask, driven by the SURPRISE value (no hole, no teeth).
  7. Saves <name>_expressions.blend and (unless --no-render) renders every key front and 3/4 at 1080 px on a
     sky-blue gradient, plus a labelled contact sheet.
"""
import argparse
import json
import math
import os
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector, kdtree

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_MM = 12.0
IPD_MM = 63.0
KEYS = ["NEUTRAL", "REGRET_SAD", "SURPRISE", "ANGRY", "BIG_SMILE", "BLINK"]


# ----------------------------------------------------------------------------------------------- utils
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--out", default=HERE)
    p.add_argument("--model", default=os.path.join(HERE, "face_landmarker.task"))
    p.add_argument("--python", default="python3", help="python with mediapipe installed")
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--res", type=int, default=1080)
    p.add_argument("--strength", type=float, default=1.0, help="global multiplier on all expressions")
    p.add_argument("--views", default="front,34")
    p.add_argument("--no-save", action="store_true")
    p.add_argument("--smooth-iters", type=int, default=70)
    return p.parse_args(argv)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def bump(t):
    """1 at t=0, 0 for t>=1, C2-smooth."""
    t = np.clip(t, 0.0, 1.0)
    return (1 - t * t) ** 3


def get_co(obj):
    n = len(obj.data.vertices)
    a = np.empty(n * 3, np.float32)
    obj.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def log(*a):
    print("[expr]", *a, flush=True)


# ------------------------------------------------------------------------------------------- import/split
def import_glb(path, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if len(meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
    obj = [o for o in bpy.data.objects if o.type == "MESH"][0]
    # bake transforms, drop empties
    mw = obj.matrix_world.copy()
    obj.parent = None
    obj.data.transform(mw)
    obj.matrix_world.identity()
    for o in list(bpy.data.objects):
        if o is not obj:
            bpy.data.objects.remove(o)
    obj.name = name
    return obj


def find_neck(co):
    z = co[:, 2]
    zmax, zmin = z.max(), z.min()
    H = zmax - zmin
    best = None
    for f in np.arange(0.07, 0.21, 0.0025):
        zi = zmax - f * H
        s = co[np.abs(z - zi) < 0.002 * H]
        if len(s) < 50:
            continue
        area = np.ptp(s[:, 0]) * np.ptp(s[:, 1])
        if best is None or area < best[0]:
            best = (area, zi)
    return best[1], zmax, H


def split_head(obj, split_z, name):
    me = obj.data
    sel = get_co(obj)[:, 2] > split_z
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="VERT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.vertices.foreach_set("select", sel)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")  # only faces with all verts selected
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    head = [o for o in bpy.context.selected_objects if o is not obj][0]
    head.name = name + "_HEAD"
    obj.name = name + "_BODY"
    # remove loose verts left on either side
    for o in (head, obj):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.delete_loose()
        bpy.ops.object.mode_set(mode="OBJECT")
    return head, obj


# -------------------------------------------------------------------------------------------- rendering
def unlit_material_override(objs):
    """Temporarily make the textured material emission-only (for landmark detection)."""
    saved = []
    for o in objs:
        for m in o.data.materials:
            if m is None or m.get("_unlit_done"):
                continue
            nt = m.node_tree
            tex = None
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and bsdf.inputs["Base Color"].links:
                tex = bsdf.inputs["Base Color"].links[0].from_socket
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            old = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
            em = nt.nodes.new("ShaderNodeEmission")
            if tex:
                nt.links.new(tex, em.inputs["Color"])
            nt.links.new(em.outputs[0], out.inputs["Surface"])
            m["_unlit_done"] = 1
            saved.append((m, em, old, out))
    return saved


def restore_material(saved):
    for m, em, old, out in saved:
        nt = m.node_tree
        nt.nodes.remove(em)
        if old:
            nt.links.new(old, out.inputs["Surface"])
        del m["_unlit_done"]


def ortho_camera(scene, center, fwd, up, scale):
    cam = bpy.data.objects.get("_detect_cam")
    if cam is None:
        cd = bpy.data.cameras.new("_detect_cam")
        cam = bpy.data.objects.new("_detect_cam", cd)
        scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    cam.data.clip_end = 10
    loc = Vector(center) + Vector(fwd) * 1.0
    cam.location = loc
    cam.rotation_euler = (-Vector(fwd)).to_track_quat("-Z", "Y").to_euler()
    # make sure camera "up" is world up
    scene.camera = cam
    return cam


def render_unlit_views(head, center, scale, dirs, outdir, res=768):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.5, 0.5, 0.5)
    hidden = [o for o in scene.objects if o.type == "MESH" and o is not head and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    saved = unlit_material_override([head])
    paths = []
    for i, d in enumerate(dirs):
        ortho_camera(scene, center, d, (0, 0, 1), scale)
        p = os.path.join(outdir, f"_detect_{i}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    restore_material(saved)
    for o in hidden:
        o.hide_render = False
    return paths


def run_detector(args, paths, outdir):
    js = os.path.join(outdir, "_landmarks.json")
    cmd = [args.python, os.path.join(HERE, "detect_face.py"), args.model, js] + paths
    log("detector:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    return json.load(open(js))


# -------------------------------------------------------------------------------------- landmark helpers
class Frame:
    """Face frame: u = character's left (+), v = up, w = forward (out of the face)."""

    def __init__(self, origin, fwd):
        self.o = np.asarray(origin, float)
        self.w = np.asarray(fwd, float) / np.linalg.norm(fwd)
        self.v = np.array([0, 0, 1.0])
        self.u = np.cross(self.v, self.w)  # left of the character when w points out of the face
        self.u /= np.linalg.norm(self.u)
        self.v = np.cross(self.w, self.u)

    def to_local(self, p):
        d = np.asarray(p) - self.o
        return np.stack([d @ self.u, d @ self.v, d @ self.w], -1)

    def to_world_vec(self, d):
        d = np.asarray(d)
        return d[..., :1] * self.u + d[..., 1:2] * self.v + d[..., 2:3] * self.w


def project_points_local(L, scale, res):
    """local coords -> pixel coords for the detection camera (camera right = +u, camera up = v)."""
    x = (L[:, 0] / scale + 0.5) * res
    y = (0.5 - L[:, 1] / scale) * res
    return np.stack([x, y], -1)


def landmarks_to_3d(lm_px, L, scale, res):
    """For each landmark pixel pick the head vertex whose depth best matches MediaPipe's predicted depth
    (relative to the nose tip, which is always front-most skin). Picking the front-most vertex instead
    snaps landmarks onto hair that hangs in front of the face."""
    lm_px = np.asarray(lm_px)
    pix = project_points_local(L, scale, res)
    front = L[:, 2] > np.percentile(L[:, 2], 40)
    idx = np.nonzero(front)[0]
    kd = kdtree.KDTree(len(idx))
    for j, i in enumerate(idx):
        kd.insert((pix[i, 0], pix[i, 1], 0.0), j)
    kd.balance()

    def candidates(x, y):
        for r in (1.5, 3, 6, 12):
            hits = kd.find_range((x, y, 0.0), r)
            if hits:
                return [idx[h[1]] for h in hits]
        return []
    nose = candidates(*lm_px[1, :2])
    w_nose = max(L[i, 2] for i in nose) if nose else L[:, 2].max()
    z_nose = lm_px[1, 2]
    out = np.zeros((len(lm_px), 3))
    for k, (x, y, z) in enumerate(lm_px):
        js = candidates(x, y)
        if not js:
            continue
        w_exp = w_nose + (z_nose - z) * scale / res
        best = min(js, key=lambda i: abs(L[i, 2] - w_exp))
        out[k] = L[best]
        out[k, 0] = (x / res - 0.5) * scale
        out[k, 1] = (0.5 - y / res) * scale
    return out


class HeightField:
    """Front surface depth w(u,v) of the face, for sliding vertices along the skin."""

    def __init__(self, L, cell):
        self.cell = cell
        self.u0, self.v0 = L[:, 0].min(), L[:, 1].min()
        nu = int((L[:, 0].max() - self.u0) / cell) + 2
        nv = int((L[:, 1].max() - self.v0) / cell) + 2
        g = np.full((nv, nu), -np.inf)
        iu = ((L[:, 0] - self.u0) / cell).astype(int)
        iv = ((L[:, 1] - self.v0) / cell).astype(int)
        np.maximum.at(g, (iv, iu), L[:, 2])
        # fill holes by repeated max-dilation
        for _ in range(6):
            m = ~np.isfinite(g)
            if not m.any():
                break
            p = np.pad(g, 1, constant_values=-np.inf)
            nb = np.max(np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]), 0)
            g[m] = nb[m]
        g[~np.isfinite(g)] = np.nanmin(g[np.isfinite(g)])
        # light blur
        p = np.pad(g, 1, mode="edge")
        g = (p[1:-1, 1:-1] * 4 + p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 8
        self.g = g

    def __call__(self, u, v):
        fu = np.clip((u - self.u0) / self.cell, 0, self.g.shape[1] - 1.001)
        fv = np.clip((v - self.v0) / self.cell, 0, self.g.shape[0] - 1.001)
        i, j = fv.astype(int), fu.astype(int)
        a, b = fv - i, fu - j
        g = self.g
        return (g[i, j] * (1 - a) * (1 - b) + g[i + 1, j] * a * (1 - b) + g[i, j + 1] * (1 - a) * b
                + g[i + 1, j + 1] * a * b)


# MediaPipe indices. "R" = the character's right side.
R_EYE_UP = [33, 246, 161, 160, 159, 158, 157, 173, 133]
R_EYE_LO = [33, 7, 163, 144, 145, 153, 154, 155, 133]
L_EYE_UP = [263, 466, 388, 387, 386, 385, 384, 398, 362]
L_EYE_LO = [263, 249, 390, 373, 374, 380, 381, 382, 362]
R_BROW = [70, 63, 105, 66, 107]      # outer -> inner (upper edge)
R_BROW_LO = [46, 53, 52, 65, 55]
L_BROW = [300, 293, 334, 296, 336]
L_BROW_LO = [276, 283, 282, 295, 285]
LIP_IN_UP = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
LIP_IN_LO = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
MOUTH_R, MOUTH_L = 61, 291
UPPER_LIP_TOP, LOWER_LIP_BOT = 0, 17
CHIN = 152
R_CHEEK, L_CHEEK = 50, 280
R_IRIS, L_IRIS = 468, 473


def curve_fn(P, idx):
    """v(u) along a landmark polyline (sorted by u), clamped beyond its ends."""
    pts = P[idx]
    o = np.argsort(pts[:, 0])
    uu, vv = pts[o, 0], pts[o, 1]
    return lambda u: np.interp(u, uu, vv)


# ------------------------------------------------------------------------------------- displacement fields
class Builder:
    def __init__(self, L, P, mm, hf, mask, value=None):
        self.L, self.P, self.mm, self.hf, self.mask = L, P, mm, hf, mask
        self.value = value   # per-vertex texture brightness (to keep hair locks out of brow moves)

    def handle(self, center, vec_mm, r_mm, down_squash=1.0, aniso=(1, 1, 1)):
        """Gaussian-like local push of the skin around a landmark (displacement in mm, face frame)."""
        d = (self.L - center) / (r_mm * self.mm)
        d = d * np.array(aniso)
        if down_squash != 1.0:
            d[:, 1] = np.where(d[:, 1] < 0, d[:, 1] * down_squash, d[:, 1])
        w = bump(np.sqrt((d ** 2).sum(1)))
        return w[:, None] * (np.array(vec_mm) * self.mm)[None, :]

    def slide(self, D, amount=1.0):
        """Keep moved skin on the face surface: depth follows the height field at the new (u,v)."""
        L = self.L
        moved = np.abs(D[:, :2]).sum(1) > 1e-9
        if amount and moved.any():
            m = moved
            dh = self.hf(L[m, 0] + D[m, 0], L[m, 1] + D[m, 1]) - self.hf(L[m, 0], L[m, 1])
            # never follow cliffs (silhouette, lid folds, nostrils): small corrections only
            dh = np.clip(dh, -0.8 * self.mm, 0.8 * self.mm)
            D[m, 2] += amount * dh
        return D

    # --- eyes ---------------------------------------------------------------------------------------
    def eyelids(self, side, upper=1.0, lower=1.0, close_frac=0.4):
        """upper/lower = 1 -> lids meet (blink). Negative upper widens a little."""
        P, L, mm = self.P, self.L, self.mm
        up_i, lo_i = (R_EYE_UP, R_EYE_LO) if side == "R" else (L_EYE_UP, L_EYE_LO)
        top, bot = curve_fn(P, up_i), curve_fn(P, lo_i)
        ucs = P[up_i][:, 0]
        u0, u1 = ucs.min(), ucs.max()
        width = u1 - u0
        u, v = L[:, 0], L[:, 1]
        t, b = top(u), bot(u)
        h = np.maximum(t - b, 0)
        c = t - np.minimum((1 - close_frac) * h, 5.6 * mm)   # upper lid travels at most 5.6 mm
        c = np.maximum(c, b)
        squeeze = 0.04
        brow_i = R_BROW_LO if side == "R" else L_BROW_LO
        brow_v = P[brow_i][:, 1].mean()
        Lup = max((brow_v - P[up_i][:, 1].max()) * 0.55, 3 * mm)  # keep the brow paint out of the lid
        Ldn = 4.0 * mm
        D = np.zeros_like(L)
        # upper lid (everything above the closing line)
        A = (t - c) * (1 - squeeze)
        inside = (v >= c) & (v <= t)
        above = v > t
        dv_up = np.where(inside, (c + (v - c) * squeeze) - v, 0.0)
        dv_up = np.where(above, -A * bump((v - t) / Lup), dv_up)
        # lower lid
        B = (c - b) * (1 - squeeze)
        inside_l = (v < c) & (v >= b)
        below = v < b
        dv_lo = np.where(inside_l, (c + (v - c) * squeeze) - v, 0.0)
        dv_lo = np.where(below, B * bump((b - v) / Ldn), dv_lo)
        # lateral containment: fade outside the eye corners, stay off the nose bridge and temple
        lat = 1 - smoothstep(0.5 * width, 0.5 * width + 5 * mm, np.abs(u - 0.5 * (u0 + u1)))
        # stay near the eye surface (exclude back of head, ears etc)
        eye_c = P[up_i + lo_i].mean(0)
        near = 1 - smoothstep(18 * mm, 24 * mm, np.linalg.norm(L - eye_c, axis=1))
        D[:, 1] = (upper * dv_up + lower * dv_lo) * lat * near
        return D  # pure vertical: the lid slides over the eyeball in front of it, folds are never flattened

    # --- brows --------------------------------------------------------------------------------------
    def brows(self, inner, mid, outer, inward_mm=0.0, r=22.0):
        """vertical moves in mm for inner/mid/outer brow points (both sides), inward pull toward the nose.
        Handle weights are normalised (no humps where handles overlap); hair locks above the brow stay put."""
        P, L, mm = self.P, self.L, self.mm
        D = np.zeros_like(L)
        for side, up_i, lo_i, s in (("R", R_BROW, R_BROW_LO, -1), ("L", L_BROW, L_BROW_LO, 1)):
            pts = 0.5 * (P[up_i] + P[lo_i])
            acc = np.zeros_like(L)
            wsum = np.zeros(len(L))
            for k, amt in ((4, inner), (2, mid), (0, outer)):
                inward = -s * inward_mm if k == 4 else 0.0
                d = (L - pts[k]) / (r * mm)
                d[:, 1] = np.where(d[:, 1] < 0, d[:, 1] * 2.2, d[:, 1])
                w = bump(np.sqrt((d ** 2).sum(1)))
                acc += w[:, None] * (np.array([inward, amt, 0.0]) * mm)[None, :]
                wsum += w
            # normalise only where handles overlap; keep the falloff to zero outside
            D += acc / np.maximum(wsum, 1.0)[:, None]
        # hair locks lying over the brow/forehead: a front layer with skin a few mm behind it -> never moves
        u, v, w = L[:, 0], L[:, 1], L[:, 2]
        top_r, top_l = curve_fn(P, R_BROW), curve_fn(P, L_BROW)
        top = np.where(u < 0.5 * (P[R_BROW[4]][0] + P[L_BROW[4]][0]), top_r(u), top_l(u))
        reg = np.nonzero((np.abs(D).sum(1) > 0) & (v > top - 3 * mm))[0]
        if len(reg):
            cell = 1.0 * mm
            cu = np.floor(u[reg] / cell).astype(np.int64)
            cv = np.floor(v[reg] / cell).astype(np.int64)
            key = (cu - cu.min()) * (cv.max() - cv.min() + 1) + (cv - cv.min())
            _, ci = np.unique(key, return_inverse=True)
            ci = ci.ravel()
            nc = ci.max() + 1
            cmax = np.full(nc, -np.inf)
            np.maximum.at(cmax, ci, w[reg])
            near = w[reg] > cmax[ci] - 10 * mm
            cmin = np.full(nc, np.inf)
            np.minimum.at(cmin, ci[near], w[reg][near])
            layered = (cmax - cmin) > 2.5 * mm
            lock = layered[ci] & (w[reg] > cmin[ci] + 1.5 * mm)
            lw = np.zeros(len(L))
            lw[reg[lock]] = 1.0
            # grow a little so the lock's edges move with it
            D *= (1 - lw)[:, None]
        if self.value is not None:
            u, v = L[:, 0], L[:, 1]
            top = np.where(u < 0.5 * (P[R_BROW[4]][0] + P[L_BROW[4]][0]), top_r(u), top_l(u))
            hair = smoothstep(0.36, 0.26, self.value) * smoothstep(top + 2 * mm, top + 5 * mm, v)
            D *= (1 - hair)[:, None]
        return self.slide(D, 0.5)

    # --- mouth --------------------------------------------------------------------------------------
    def mouth_geometry(self):
        P = self.P
        up, lo = curve_fn(P, LIP_IN_UP), curve_fn(P, LIP_IN_LO)
        cR, cL = P[MOUTH_R], P[MOUTH_L]
        uc = 0.5 * (cR[0] + cL[0])
        half = 0.5 * abs(cL[0] - cR[0])
        opening = P[13][1] - P[14][1]
        if opening > 2.5 * self.mm:
            # mouth sculpted/painted OPEN (teeth showing): split just above the lower lip, inside the dark
            # mouth interior, so the jaw drop stretches the shadow, never the teeth
            line = lambda u: lo(u) + 0.6 * self.mm
        else:
            line = lambda u: 0.5 * (up(u) + lo(u))
        return line, uc, half, cR, cL

    def corners(self, vec_R, vec_L, r=21.0):
        """vec in mm (u toward character's left, v up, w forward) for each mouth corner."""
        P = self.P
        D = self.handle(P[MOUTH_R], vec_R, r, aniso=(1, 1.1, 1)) + self.handle(P[MOUTH_L], vec_L, r, aniso=(1, 1.1, 1))
        return D

    def neutralize(self):
        """Relax the sculpted grin: both corners to a common, slightly lowered height and a common width."""
        line, uc, half, cR, cL = self.mouth_geometry()
        mid_v = 0.5 * (self.P[13][1] + self.P[14][1])
        relR, relL = cR[1] - mid_v, cL[1] - mid_v
        target = min(relR, relL, 0.0) - 0.4 * self.mm
        hw = [uc - cR[0], cL[0] - uc]
        hw_t = min(np.mean(hw), min(hw) * 1.04)
        # Sculpted grins can be ~15 mm lopsided over deep folds; relax only part of it (folds flap otherwise)
        dvR = np.clip(0.5 * (target - relR) / self.mm, -3.5, 1.0)
        dvL = np.clip(0.5 * (target - relL) / self.mm, -3.5, 1.0)
        duR = np.clip((hw[0] - hw_t) / self.mm, -2, 2)   # + moves the right corner toward the centre (+u)
        duL = np.clip(-(hw[1] - hw_t) / self.mm, -2, 2)
        log(f"neutral corners: R dv={dvR:.2f} du={duR:.2f}  L dv={dvL:.2f} du={duL:.2f} (mm)")
        return self.corners((duR, dvR, -0.3 * abs(dvR)), (duL, dvL, -0.3 * abs(dvL)))

    def lips_press(self, mm_each=0.8):
        line, uc, half, cR, cL = self.mouth_geometry()
        L, mm = self.L, self.mm
        u, v = L[:, 0], L[:, 1]
        lv = line(u)
        lat = 1 - smoothstep(0.8 * half, 1.15 * half, np.abs(u - uc))
        top_h = self.P[UPPER_LIP_TOP][1] - lv
        bot_h = lv - self.P[LOWER_LIP_BOT][1]
        ramp = smoothstep(0.0, 1.5 * mm, np.abs(v - lv))   # zero at the lip line: no tearing
        w_up = np.where(v >= lv, bump((v - lv) / (top_h + 3 * mm)), 0) * ramp
        w_lo = np.where(v < lv, bump((lv - v) / (bot_h + 3 * mm)), 0) * ramp
        near = (np.abs(L[:, 2] - self.P[13][2]) < 12 * mm)
        D = np.zeros_like(L)
        D[:, 1] = (-w_up + w_lo) * lat * near * mm_each * mm
        D[:, 2] = -(w_up + w_lo) * lat * near * 0.4 * mm_each * mm
        return D

    def jaw_open(self, open_mm=5.0):
        """Rotate the lower face about a hinge under the ears; the lip line is the (soft) split."""
        P, L, mm = self.P, self.L, self.mm
        line, uc, half, cR, cL = self.mouth_geometry()
        u, v, w = L[:, 0], L[:, 1], L[:, 2]
        lv = line(u)
        du = np.abs(u - uc)
        # transition half-width: razor-thin inside the lips, wide on the cheeks past the corners
        tw = (0.5 + 8.0 * smoothstep(0.85 * half, 1.6 * half, du)) * mm
        below = 1 - smoothstep(lv - tw, lv + tw, v)
        lat = 1 - smoothstep(1.3 * half, 2.6 * half, du)
        # hinge: eye level minus a bit, ~75 mm behind the lips
        hv = P[[33, 263]][:, 1].mean() - 25 * mm
        hw = P[13][2] - 75 * mm
        lip = np.array([P[14][1] - hv, P[14][2] - hw])
        ang = open_mm * mm / np.linalg.norm(lip)
        # fade out before the underside of the chin so the chin never slides over the neck/double chin
        chin_v = P[CHIN][1]
        wt = below * lat * smoothstep(chin_v - 12 * mm, chin_v + 10 * mm, v)   # soft fade over the jaw underside
        a = ang * wt
        rv, rw = v - hv, w - hw
        nv = rv * np.cos(a) - rw * np.sin(a)   # front-below points swing down and back
        nw = rv * np.sin(a) + rw * np.cos(a)
        D = np.zeros_like(L)
        D[:, 1] = nv - rv
        D[:, 2] = nw - rw
        gap = (1 - smoothstep(1.2 * mm, 2.2 * mm, np.abs(v - lv))) * (1 - smoothstep(0.55 * half, 0.9 * half, du))
        return D, gap

    def nose_protect(self):
        P, L, mm = self.P, self.L, self.mm
        d = np.min(np.stack([np.linalg.norm(L - P[i], axis=1) for i in (1, 2, 4, 5, 98, 327, 129, 358, 195)]), 0)
        return smoothstep(3 * mm, 9 * mm, d)

    def true_neutral(self):
        """Close a sculpted-open mouth, level a lopsided mouth line, bring the corners to rest, narrow a
        grinning mouth, relax the cheeks. Returns (D, smooth_w, w_inpaint, w_mid)."""
        P, L, mm = self.P, self.L, self.mm
        u, v = L[:, 0], L[:, 1]
        up, lo = curve_fn(P, LIP_IN_UP), curve_fn(P, LIP_IN_LO)
        cR, cL = P[MOUTH_R], P[MOUTH_L]
        uc = 0.5 * (cR[0] + cL[0])
        half = 0.5 * abs(cL[0] - cR[0])
        du_c = np.abs(u - uc)
        prot = self.nose_protect()
        front = np.abs(L[:, 2] - P[13][2]) < 25 * mm
        D = np.zeros_like(L)
        t, b = up(u), lo(u)
        h = np.maximum(t - b, 0)
        opening = P[13][1] - P[14][1]
        w_in = np.zeros(len(L))
        w_mid = np.zeros(len(L))
        lat_m = 1 - smoothstep(half, half + 6 * mm, du_c)
        if opening > 1.5 * mm:
            sq = 0.03
            c = t - 0.35 * h          # upper lip comes down a third, the jaw closes the rest
            inside = (v <= t) & (v >= b)
            dv = np.where(inside, c + (v - c) * sq - v, 0.0)
            A, Bv = (t - c) * (1 - sq), (c - b) * (1 - sq)
            dv = np.where(v > t, -A * bump((v - t) / (12 * mm)), dv)
            dv = np.where(v < b, Bv * bump((b - v) / (30 * mm)), dv)
            D[:, 1] += dv * lat_m * front
            m = 1.0 * mm
            tt_, bb_ = up(np.clip(u, uc - half, uc + half)), lo(np.clip(u, uc - half, uc + half))
            # generous mouth REGION; retexture.py only replaces teeth-white and interior-dark texels inside it
            w_in = ((v < tt_ + 3.0 * mm) & (v > bb_ - 3.0 * mm) & (du_c < half * 1.25) & front).astype(float)
            for cor in (MOUTH_R, MOUTH_L, 78, 308):   # dark painted corner wedges of the open grin
                w_in = np.maximum(w_in, (np.linalg.norm(L - P[cor], axis=1) < 9 * mm) & front)
            w_mid = w_in * bump(np.abs(v - c) / np.maximum(0.5 * h, 0.5 * mm))
            cur_fn = lambda uu: up(uu) - 0.35 * (up(uu) - lo(uu))
            log(f"closing mouth: opening {opening / mm:.1f} mm")
        else:
            cur_fn = lambda uu: 0.5 * (up(uu) + lo(uu))
        # level the mouth line: straight through the centre, corners 1 mm lower
        cur = cur_fn(u)
        vc = float(cur_fn(np.array([uc]))[0])
        x = np.clip((u - uc) / half, -1, 1)
        target = vc - 1.0 * mm * x * x
        dvl = target - cur
        beyond = du_c > half
        corner_val = np.where(u > uc, (vc - 1 * mm) - cur_fn(np.array([cL[0]]))[0], (vc - 1 * mm) - cur_fn(np.array([cR[0]]))[0])
        dvl = np.where(beyond, corner_val * bump((du_c - half) / (18 * mm)), dvl)
        vy = v + D[:, 1]
        dist = vy - cur
        wv = np.where(dist > 0, bump(dist / (19 * mm)), bump(-dist / (26 * mm)))
        D[:, 1] += dvl * wv * prot
        # narrow a grin to a resting width (half-width ~0.40 x pupil distance)
        hw_t = 0.40 * IPD_MM * mm
        excess = float(np.clip(half - hw_t, 0, 8 * mm))
        if excess > 0:
            sgn = np.sign(u - uc)
            dun = np.where(beyond, -sgn * excess * bump((du_c - half) / (18 * mm)), -(u - uc) / half * excess)
            D[:, 0] += dun * wv * prot
        rise = max(cR[1], cL[1]) - vc
        log(f"neutral: corner rise {rise / mm:.1f} mm, half-width {half / mm:.1f} -> {(half - excess) / mm:.1f} mm")
        # relax raised cheeks
        if rise > 3 * mm:
            amt = min(rise / mm * 0.35, 5.0)
            D += self.handle(P[205], (0, -amt, -0.3 * amt), 20.0) + self.handle(P[425], (0, -amt, -0.3 * amt), 20.0)
        # smoothing weight: nasolabial folds and the corner pockets
        sw = np.zeros(len(L))
        for wing, cor, sgn in ((129, MOUTH_R, -1), (358, MOUTH_L, 1)):
            a = P[wing]
            bpt = P[cor] + np.array([sgn * 4 * mm, -4 * mm, 0])
            ab = bpt - a
            tt = np.clip(((L - a) @ ab) / (ab @ ab), 0, 1)
            dd = np.linalg.norm(L - (a + tt[:, None] * ab), axis=1)
            sw = np.maximum(sw, bump(dd / (18 * mm)))
        sw *= prot * front
        sw_tex = sw.copy()
        # geometry only: fill the corner pockets and iron out the squeezed lip line (no texture blur there)
        sw_geo = sw.copy()
        for cor in (MOUTH_R, MOUTH_L):
            sw_geo = np.maximum(sw_geo, bump(np.linalg.norm(L - P[cor], axis=1) / (7 * mm)) * front)
        if opening > 1.5 * mm:
            band = bump(np.abs(v - cur) / (2.5 * mm)) * (1 - smoothstep(0.9 * half, 1.15 * half, du_c)) * front
            sw_geo = np.maximum(sw_geo, 0.7 * band)
        n = np.linalg.norm(D, axis=1)
        cap = 25 * mm
        D *= np.where(n > cap, cap / np.maximum(n, 1e-12), 1.0)[:, None]
        D *= (self.mask * self.hair_protect())[:, None]
        sw_geo = sw_geo * self.hair_protect()
        if self.value is not None and getattr(vertex_value, "saturation", None) is not None \
                and len(vertex_value.saturation) == len(L):
            # facial hair (white/grey moustache or dark beard): never smooth or blur it
            sat = vertex_value.saturation
            fh = smoothstep(0.22, 0.12, sat) * np.maximum(smoothstep(0.50, 0.62, self.value),
                                                           smoothstep(0.30, 0.18, self.value))
            sw_geo = sw_geo * (1 - fh)
            sw_tex = sw_tex * (1 - fh)
        return D, (sw_geo * self.mask, sw_tex * self.mask), w_in * self.mask, w_mid * self.mask

    def hair_protect(self):
        """1 = may move, 0 = dark hair away from eyes, brows and lips (never drag hair with the face)."""
        if self.value is None:
            return np.ones(len(self.L))
        if getattr(self, "_hp", None) is None:
            keep = R_EYE_UP + R_EYE_LO + L_EYE_UP + L_EYE_LO + R_BROW + L_BROW + R_BROW_LO + L_BROW_LO \
                + LIP_IN_UP + LIP_IN_LO + [0, 17, 61, 291]
            d = np.full(len(self.L), np.inf)
            for i in keep:
                d = np.minimum(d, np.linalg.norm(self.L - self.P[i], axis=1))
            hair = smoothstep(0.30, 0.18, self.value) * smoothstep(7 * self.mm, 11 * self.mm, d)
            self._hp = 1 - hair
        return self._hp

    def finish(self, D):
        """head mask + hair protection + per-vertex cap."""
        D = D * (self.mask * self.hair_protect())[:, None]
        n = np.linalg.norm(D, axis=1)
        cap = MAX_MM * self.mm
        f = np.where(n > cap, cap / np.maximum(n, 1e-12), 1.0)
        return D * f[:, None]


# ------------------------------------------------------------------------------------------------ scene
def build_render_scene(head, body, frame, P_world, args):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    os.makedirs(os.path.join(args.out, "renders"), exist_ok=True)
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = args.res
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.use_persistent_data = True

    w = bpy.data.worlds.get("SkyGradient") or bpy.data.worlds.new("SkyGradient")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.62, 0.82, 0.96, 1)
    ramp.color_ramp.elements[1].color = (0.20, 0.52, 0.88, 1)
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_amb = nt.nodes.new("ShaderNodeBackground")
    bg_amb.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
    bg_amb.inputs["Strength"].default_value = 0.25
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg_cam.inputs["Color"])
    nt.links.new(bg_amb.outputs[0], mix.inputs[1])
    nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(mix.outputs[0], out.inputs[0])

    c = Vector(frame.o)
    U, V, W = Vector(frame.u), Vector(frame.v), Vector(frame.w)

    def light(name, pos, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = energy, size, color
        o = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
        if o.name not in scene.collection.objects:
            scene.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (c - pos).to_track_quat("-Z", "Y").to_euler()
        return o

    light("Key", c + W * 0.6 - U * 0.35 + V * 0.35, 12, 0.45)
    light("Fill", c + W * 0.6 + U * 0.45 + V * 0.05, 5, 0.6, (0.9, 0.95, 1.0))
    light("Rim", c - W * 0.5 + U * 0.3 + V * 0.4, 8, 0.3)

    cd = bpy.data.cameras.get("ExprCam") or bpy.data.cameras.new("ExprCam")
    cd.lens = 85
    cd.clip_start = 0.005
    cam = bpy.data.objects.get("ExprCam") or bpy.data.objects.new("ExprCam", cd)
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def place_camera(cam, frame, head_h, yaw_deg):
    c = Vector(frame.o)
    U, V, W = Vector(frame.u), Vector(frame.v), Vector(frame.w)
    a = math.radians(yaw_deg)
    d = W * math.cos(a) + U * math.sin(a)
    dist = head_h * 1.2 / (2 * math.tan(cam.data.angle / 2))
    cam.location = c + d * dist + V * head_h * 0.02
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()


def add_mouth_gap_shading(head):
    """Darken the stretched lip line when SURPRISE opens the jaw (driven by the key value)."""
    for m in head.data.materials:
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None or not bsdf.inputs["Base Color"].links or "MouthGap" in nt.nodes:
            continue
        src = bsdf.inputs["Base Color"].links[0].from_socket
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "mouth_gap"
        attr.attribute_type = "GEOMETRY"
        val = nt.nodes.new("ShaderNodeValue")
        val.name = val.label = "MouthOpen"
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.name = "MouthGap"
        mix.data_type = "RGBA"
        mix.blend_type = "MIX"
        mix.inputs[7].default_value = (0.06, 0.018, 0.018, 1)   # colour B
        nt.links.new(attr.outputs["Fac"], mul.inputs[0])
        nt.links.new(val.outputs[0], mul.inputs[1])
        nt.links.new(mul.outputs[0], mix.inputs[0])
        nt.links.new(src, mix.inputs[6])                         # colour A
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        fc = val.outputs[0].driver_add("default_value")
        drv = fc.driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "s"
        var.targets[0].id_type = "KEY"
        var.targets[0].id = head.data.shape_keys
        var.targets[0].data_path = 'key_blocks["SURPRISE"].value'
        drv.expression = "0.95*min(1.0, s)"


# ------------------------------------------------------------------------------------------------- main
def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    work = os.path.join(args.out, f"_{args.name}_work")
    os.makedirs(work, exist_ok=True)

    obj = import_glb(args.glb, args.name)
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups (after read_factory_settings)
    co = get_co(obj)
    neck_z, zmax, H = find_neck(co)
    log(f"height {H:.3f}  narrowest slice z {neck_z:.3f}")
    head_h = max(zmax - neck_z, 0.13 * H)   # chubby / collared necks can fool the slice test
    hc = co[co[:, 2] > zmax - head_h]
    center = 0.5 * (hc.min(0) + hc.max(0))
    scale = head_h * 1.25
    hco = co
    head = obj

    # 1) which way does the face look? try 4 horizontal views
    dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
    paths = render_unlit_views(head, center, scale, dirs, work, 640)
    det = run_detector(args, paths, work)
    best = None
    for d, p in zip(dirs, paths):
        lm = det.get(p)
        if lm:
            lm = np.array(lm)
            eye = np.linalg.norm(lm[R_IRIS, :2] - lm[L_IRIS, :2])
            if best is None or eye > best[0]:
                best = (eye, d)
    if best is None:
        raise SystemExit("no face found in any view")
    fwd = np.array(best[1], float)
    log("face looks along", fwd)

    # 2) refine yaw from the eye corners, then a high-res frontal pass
    for it in range(2):
        fr = Frame(center, fwd)
        res = 1024
        p = render_unlit_views(head, center, scale, [tuple(fr.w)], work, res)[0]
        lm = run_detector(args, [p], work)[p]
        if lm is None:
            raise SystemExit("frontal detection failed")
        lm = np.array(lm)
        L = fr.to_local(hco)
        P = landmarks_to_3d(lm, L, scale, res)
        # yaw from MediaPipe's own depth of the eye corners (immune to hair over one eye)
        eR, eL = lm[[33, 133]].mean(0), lm[[263, 362]].mean(0)
        dx, dz = eL[0] - eR[0], eL[2] - eR[2]
        yaw = math.atan2(-dz, dx)   # MediaPipe z is negative toward the camera
        log(f"pass {it}: residual yaw {math.degrees(yaw):.2f} deg")
        if abs(math.degrees(yaw)) < 1.0:
            break
        # rotate fwd about z by -yaw
        u_new = fr.u * math.cos(yaw) + fr.w * math.sin(yaw)
        fwd = np.cross(u_new, [0, 0, 1.0])
        fwd /= np.linalg.norm(fwd)

    ipd = np.linalg.norm(P[R_IRIS] - P[L_IRIS])
    mm = ipd / IPD_MM
    log(f"ipd {ipd:.4f} model units -> 1 mm = {mm:.6f}")
    # face-centred frame (origin between the eyes, on the surface)
    origin = fr.o + fr.to_world_vec(0.5 * (P[R_IRIS] + P[L_IRIS]))
    fr2 = Frame(origin, fr.w)
    shift = fr.to_local(origin)
    P = P - shift

    # the neck pivot must sit below the chin; then split the head off
    chin_z = (fr2.o + fr2.to_world_vec(P[CHIN]))[2]
    neck_z = min(neck_z, chin_z - 12 * mm)
    head_h = zmax - neck_z
    split_z = neck_z - 0.025 * H
    log(f"chin z {chin_z:.3f}  neck pivot z {neck_z:.3f}  split z {split_z:.3f}")
    head, body = split_head(obj, split_z, args.name)
    log("head verts", len(head.data.vertices), "body verts", len(body.data.vertices))
    hco = get_co(head)
    L = fr2.to_local(hco)

    # head mask: 1 from the chin up, 0 at the neck pivot; also limited to the head sphere
    chin_v = P[CHIN][1]
    z_neck_local = (np.array([0, 0, neck_z]) - fr2.o)[2]
    zl = L[:, 1]
    mask = smoothstep(z_neck_local + 2 * mm, max(chin_v - 4 * mm, z_neck_local + 8 * mm), zl)
    mask *= 1 - smoothstep(120 * mm, 140 * mm, np.linalg.norm(L - [0, -30 * mm, -40 * mm], axis=1))

    # pivot empty ("head bone") + parenting so the head follows the body
    piv = bpy.data.objects.new("HEAD_PIVOT", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = (center[0], center[1], neck_z)
    piv.empty_display_size = 0.03
    head.parent = body

    cam = build_render_scene(head, body, fr2, P, args)
    fr_r = Frame(fr2.o + fr2.to_world_vec(np.array([0, -18 * mm, 0])), fr2.w)
    views = [(v, {"front": 0, "34": 35}[v]) for v in args.views.split(",")]
    rdir = os.path.join(args.out, "renders")

    def render_set(keys, set_key):
        for view, yaw in views:
            place_camera(cam, fr_r, head_h, yaw)
            for k in keys:
                set_key(k)
                bpy.context.view_layer.update()
                p = os.path.join(rdir, f"{args.name}_{k}_{view}.png")
                bpy.context.scene.render.filepath = p
                bpy.ops.render.render(write_still=True)
                log("rendered", p)

    if not args.no_render:
        render_set(["ORIGINAL"], lambda k: None)   # the untouched Tripo model, for comparison

    # ---------------------------------------------------------------- 1) TRUE NEUTRAL base
    hf = HeightField(L[L[:, 2] > -60 * mm], 0.5 * mm)
    B0 = Builder(L, P, mm, hf, mask, vertex_value(head))
    Dn, (sw, sw_tex), w_in, w_mid = B0.true_neutral()
    Ln = L + Dn
    # relax sculpted smile folds: Laplacian smoothing weighted by sw
    me = head.data
    ed = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=len(Ln)).astype(float)
    wsm = np.clip(sw, 0, 1) * 0.6
    # glTF splits vertices along UV seams: weld coincident copies so they always move together (no cracks)
    _, grp = np.unique(np.round(L / (0.01 * mm)).astype(np.int64), axis=0, return_inverse=True)
    grp = grp.ravel()
    gcount = np.bincount(grp).astype(float)
    # neighbours of the whole weld group
    eg = grp[ed]
    gdeg = np.bincount(eg.ravel(), minlength=len(gcount)).astype(float)
    G = np.zeros((len(gcount), 3))
    np.add.at(G, grp, Ln)
    G /= gcount[:, None]
    gw = np.zeros(len(gcount))
    np.maximum.at(gw, grp, wsm)
    for _ in range(args.smooth_iters):
        acc = np.zeros_like(G)
        np.add.at(acc, eg[:, 0], G[eg[:, 1]])
        np.add.at(acc, eg[:, 1], G[eg[:, 0]])
        avg = acc / np.maximum(gdeg, 1)[:, None]
        G = G + gw[:, None] * (avg - G)
    Ln = np.where((gw[grp] > 0)[:, None], G[grp], Ln)
    # mouth corners of a sculpted-open grin keep a deep pocket (the mouth bag): collapse it with a strong,
    # very local extra smoothing pass
    if P[13][1] - P[14][1] > 1.5 * mm:
        cw = np.zeros(len(L))
        for cor in (MOUTH_R, MOUTH_L, 78, 308):
            cw = np.maximum(cw, bump(np.linalg.norm(L - P[cor], axis=1) / (8 * mm)))
        cw *= mask
        gc = np.zeros(len(gcount))
        np.maximum.at(gc, grp, cw * 0.9)
        G = np.zeros((len(gcount), 3))
        np.add.at(G, grp, Ln)
        G /= gcount[:, None]
        for _ in range(200):
            acc = np.zeros_like(G)
            np.add.at(acc, eg[:, 0], G[eg[:, 1]])
            np.add.at(acc, eg[:, 1], G[eg[:, 0]])
            G = G + gc[:, None] * (acc / np.maximum(gdeg, 1)[:, None] - G)
        Ln = np.where((gc[grp] > 0)[:, None], G[grp], Ln)
    dn = np.linalg.norm(Ln - L, axis=1)
    log(f"TRUE NEUTRAL max {dn.max() / mm:.1f} mm, moved verts {(dn > 0.05 * mm).sum()}")
    hco_n = fr2.o + fr2.to_world_vec(Ln)
    me.vertices.foreach_set("co", hco_n.astype(np.float32).ravel())
    me.update()

    # texture copy: inpaint the painted mouth interior, soften painted smile creases
    retexture(head, args, work, w_in, w_mid, sw_tex)

    # ---------------------------------------------------------------- 2) landmarks again, on the neutral
    p = render_unlit_views(head, center, scale, [tuple(fr.w)], work, 1024)[0]
    lm2 = run_detector(args, [p], work)[p]
    if lm2 is None:
        log("WARNING: no face found on the neutral, keeping the first landmarks (shifted)")
        P2 = P.copy()
    else:
        P2 = landmarks_to_3d(np.array(lm2), fr.to_local(hco_n), scale, 1024) - shift
    hco = hco_n
    L = Ln

    hf = HeightField(L[L[:, 2] > -60 * mm], 0.5 * mm)
    B = Builder(L, P2, mm, hf, mask, vertex_value(head))
    s = args.strength
    blink = B.eyelids("R") + B.eyelids("L")
    lower_lids = B.eyelids("R", upper=0.4, lower=0.0) + B.eyelids("L", upper=0.4, lower=0.0)
    squint = B.eyelids("R", upper=0.15, lower=0.6) + B.eyelids("L", upper=0.15, lower=0.6)
    widen = B.eyelids("R", upper=-0.15, lower=0.0) + B.eyelids("L", upper=-0.15, lower=0.0)
    jaw, gap = B.jaw_open(8.0 * s)

    D = {}
    D["NEUTRAL"] = np.zeros_like(L)
    D["REGRET_SAD"] = s * (B.corners((1.5, -8.0, -1.0), (-1.5, -8.0, -1.0), r=23.0)
                           + B.brows(inner=7.0, mid=2.0, outer=-0.5, inward_mm=0.5)
                           + B.handle(P2[LOWER_LIP_BOT], (0, 1.5, 0.8), 10.0) + lower_lids)
    D["SURPRISE"] = s * (B.brows(inner=7.0, mid=7.0, outer=6.0) + widen
                         + B.corners((2.0, 0, 0), (-2.0, 0, 0))) + jaw
    D["ANGRY"] = s * (B.brows(inner=-6.5, mid=-3.5, outer=0.0, inward_mm=1.2)
                      + B.lips_press(1.5) + B.corners((1.2, -1.5, 0), (-1.2, -1.5, 0))
                      + B.eyelids("R", upper=0.25, lower=0.35) + B.eyelids("L", upper=0.25, lower=0.35))
    D["BIG_SMILE"] = s * (B.corners((-5.0, 10.0, -2.5), (5.0, 10.0, -2.5), r=24.0)
                          + B.handle(P2[R_CHEEK], (0, 6.0, 1.5), 20.0)
                          + B.handle(P2[L_CHEEK], (0, 6.0, 1.5), 20.0)
                          + B.brows(inner=1.0, mid=1.0, outer=0.6) + squint)
    D["BLINK"] = blink
    for k in D:
        D[k] = B.finish(D[k])
        n = np.linalg.norm(D[k], axis=1)
        log(f"{k:11s} max {n.max() / mm:.2f} mm, moved verts {(n > 0.05 * mm).sum()}")

    # shape keys on the neutral basis (local face frame -> world deltas)
    head.shape_key_add(name="Basis", from_mix=False)
    for k in KEYS:
        kb = head.shape_key_add(name=k, from_mix=False)
        new = hco + fr2.to_world_vec(D[k])
        kb.data.foreach_set("co", new.astype(np.float32).ravel())
        kb.slider_min, kb.slider_max = 0.0, 1.0
    head.data.shape_keys.use_relative = True
    a = head.data.attributes.get("mouth_gap") or head.data.attributes.new("mouth_gap", "FLOAT", "POINT")
    a.data.foreach_set("value", (gap * mask).astype(np.float32))
    add_mouth_gap_shading(head)
    o = bpy.data.objects.get("_detect_cam")
    if o:
        bpy.data.objects.remove(o)
    cam = build_render_scene(head, body, fr2, P2, args)   # detection passes changed the render settings

    lm_world = [list(map(float, fr2.o + fr2.to_world_vec(p_))) for p_ in P2]
    json.dump({"mm_per_model_unit": 1.0 / mm, "forward": list(map(float, fr2.w)), "neck_z": float(neck_z),
               "landmarks_world_neutral": lm_world}, open(os.path.join(args.out, f"{args.name}_landmarks.json"), "w"))

    place_camera(cam, fr_r, head_h, 0)
    blend = os.path.join(args.out, f"{args.name}_expressions.blend")
    if not args.no_save:
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
        log("saved", blend)
    if args.no_render:
        return
    kbs = head.data.shape_keys.key_blocks

    def setk(k):
        for kb in kbs[1:]:
            kb.value = 1.0 if kb.name == k else 0.0

    render_set(KEYS, setk)
    setk("")
    place_camera(cam, fr_r, head_h, 0)
    if not args.no_save:
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    sheet = os.path.join(args.out, f"{args.name}_contact_sheet.png")
    subprocess.run([args.python, os.path.join(HERE, "contact_sheet.py"), sheet, args.name, rdir]
                   + ["ORIGINAL"] + KEYS, check=True)
    log("contact sheet", sheet)


def vertex_value(head):
    """Brightness (max RGB) of the base-colour texture under each vertex."""
    me = head.data
    nl = len(me.loops)
    uv = np.empty(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    vi = np.empty(nl, np.int64)
    me.loops.foreach_get("vertex_index", vi)
    vuv = np.zeros((len(me.vertices), 2), np.float32)
    vuv[vi] = uv
    bnode, _ = find_tex_nodes(me.materials[0])
    px = image_np(bnode.image)
    h, w = px.shape[:2]
    x = np.clip((vuv[:, 0] % 1.0) * (w - 1), 0, w - 1).astype(int)
    y = np.clip((vuv[:, 1] % 1.0) * (h - 1), 0, h - 1).astype(int)
    rgb = px[y, x, :3]
    mx, mn = rgb.max(1), rgb.min(1)
    vertex_value.saturation = (mx - mn) / np.maximum(mx, 1e-4)
    return mx


def find_tex_nodes(mat):
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    base = normal = None

    def upstream_image(sock):
        seen = set()
        stack = [l.from_node for l in sock.links]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            if n.type == "TEX_IMAGE":
                return n
            for i in n.inputs:
                stack += [l.from_node for l in i.links]
        return None
    if bsdf:
        base = upstream_image(bsdf.inputs["Base Color"])
        normal = upstream_image(bsdf.inputs["Normal"])
    return base, normal


def image_np(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def retexture(head, args, work, w_in, w_mid, w_soft):
    """Edit a COPY of the head's base-colour and normal textures in UV space (mouth region only)."""
    me = head.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tv = np.empty(nt * 3, np.int64)
    tl = np.empty(nt * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tv)
    me.loop_triangles.foreach_get("loops", tl)
    tv, tl = tv.reshape(-1, 3), tl.reshape(-1, 3)
    wi, wm, ws = w_in[tv].mean(1), w_mid[tv].mean(1), w_soft[tv].mean(1)
    sel = (wi > 0.02) | (wm > 0.02) | (ws > 0.02)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    tris = uv[tl[sel]]
    mat = head.data.materials[0]
    bnode, nnode = find_tex_nodes(mat)
    base = image_np(bnode.image)
    normal = image_np(nnode.image) if nnode else np.zeros((0,), np.float32)
    src = os.path.join(work, "_tex_in.npz")
    dst = os.path.join(work, "_tex_out.npz")
    np.savez(src, base=base, normal=normal, tris=tris, w_inpaint=wi[sel], w_mid=wm[sel], w_soften=ws[sel],
             all_tris=uv[tl].astype(np.float32))
    subprocess.run([args.python, os.path.join(HERE, "retexture.py"), src, dst], check=True)
    r = np.load(dst)
    for node, key, suffix in ((bnode, "base", "basecolor"), (nnode, "normal", "normal")):
        if node is None:
            continue
        old = node.image
        img = old.copy()
        img.name = f"{args.name}_{suffix}_neutral"
        img.pixels.foreach_set(r[key].astype(np.float32).ravel())
        img.update()
        img.filepath_raw = os.path.join(args.out, f"{args.name}_{suffix}_neutral.png")
        img.file_format = "PNG"
        img.save()
        img.pack()
        node.image = img   # shared material: only mouth/cheek texels changed, body UVs untouched
    log("texture copy edited (mouth interior inpainted, smile creases softened)")


if __name__ == "__main__":
    main()
