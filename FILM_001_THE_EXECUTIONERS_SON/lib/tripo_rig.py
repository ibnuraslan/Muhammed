"""Tripo text-to-3D character -> restyled, rigged, painted studio character.

Generic stages (each driven by a small per-character config, see FILM_002 02_Characters/tripo_pipeline.py):
  import_tripo        glTF import, join, weld UV-seam splits, face -Y, feet on z=0, scale to height
  landmarks           body joints from mesh slices (neck, chin, shoulders, arm march, wrists, hips, knees, ankles)
  reproportion        shrink head about the neck, lengthen legs between ankle and hip, re-normalise height
  sculpt              region edits (scale / move with smooth falloff) around face landmarks
  fit_rig             MPFB 'default' rig (bone names/hierarchy lib/mocap.py expects) fitted to the landmarks
  skin                bone-heat weights on a voxel-remeshed proxy -> Data Transfer -> smooth; finger weights
                      from bone-segment distance; robe/skirt treatment so cloth between the legs does not tear
  painted_material    Tripo base texture through the studio painted cel treatment + procedural stylised eyes
  face_rig            shape keys (jaw, visemes, blink, brows, smile/frown, sneer) driven by custom properties
                      on the 'face' control bone; eye look from the 'eye_target' bone
  paint_texture       scars / stubble painted into a copy of the base texture via a UV->3D position map

Coordinates: metres, character faces -Y, character's left is +X, feet at z = 0.
Only Blender + numpy (+ scipy for image filters) are used.
"""
import math
import os

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


# ============================================================================================ import
def import_tripo(path, height, yaw=-90.0, name="char", weld=1e-5):
    """Import a Tripo GLB as one mesh object facing -Y, feet at z=0, scaled to `height` metres."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in meshes:
        o.data.transform(o.matrix_world)
    for o in new:
        if o.type != "MESH":
            for c in o.children:
                c.parent = None
    for o in meshes:
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    obj = meshes[0]
    if len(meshes) > 1:
        with bpy.context.temp_override(active_object=obj, selected_editable_objects=meshes):
            bpy.ops.object.join()
    obj.name = name
    obj.data.name = name
    me = obj.data
    me.transform(Matrix.Rotation(math.radians(yaw), 4, "Z"))
    co = _co(obj)
    lo, hi = co.min(0), co.max(0)
    s = height / (hi[2] - lo[2])
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld * height)
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:
        with bpy.context.temp_override(object=obj, active_object=obj):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for p in me.polygons:
        p.use_smooth = True
    me.update()
    return obj


def _co(obj):
    me = obj.data
    a = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def _set_co(obj, co):
    obj.data.vertices.foreach_set("co", np.asarray(co, dtype=np.float64).ravel())
    obj.data.update()


def _intervals(vals, gap):
    """Sorted 1-D values -> list of (lo, hi) clusters separated by more than `gap`."""
    if len(vals) == 0:
        return []
    v = np.sort(vals)
    cut = np.where(np.diff(v) > gap)[0]
    starts = np.r_[0, cut + 1]
    ends = np.r_[cut, len(v) - 1]
    return [(v[a], v[b]) for a, b in zip(starts, ends)]


def _central(vals, gap, at=0.0):
    for lo, hi in _intervals(vals, gap):
        if lo - gap <= at <= hi + gap:
            return lo, hi
    return None


# ============================================================================================ landmarks
def landmarks(obj, over=None):
    """Detect body joints. Returns dict name -> Vector. `over` overrides any entry (tuples, metres, or
    fractions of height for z-only keys ending in '_zf'). Symmetric pairs end in '.L'/'.R'."""
    over = over or {}
    P = _co(obj)
    H = P[:, 2].max()
    g = 0.012 * H
    L = {}

    def slab(z, half=0.006):
        return P[np.abs(P[:, 2] - z) < half * H]

    # ---- neck: narrowest central cross-section (x) between shoulders and head
    zs = np.linspace(0.70 * H, 0.93 * H, 70)
    widths = []
    for z in zs:
        s = slab(z)
        c = _central(s[:, 0], g) if len(s) else None
        widths.append((c[1] - c[0]) if c else 9)
    widths = np.array(widths)
    z_neck = over.get("neck_zf", None)
    z_neck = z_neck * H if z_neck else zs[int(np.argmin(widths))]
    # head top
    top = P[:, 2].max()
    # chin: front profile (min y of central verts) - the largest step back going down from the face
    cen = P[np.abs(P[:, 0]) < 0.02 * H]
    zz = np.linspace(z_neck, z_neck + 0.10 * H, 40)
    fy = np.array([cen[np.abs(cen[:, 2] - z) < 0.004 * H][:, 1].min() if np.any(np.abs(cen[:, 2] - z) < 0.004 * H) else 0
                   for z in zz])
    dy = np.diff(fy)                      # >0: the profile retreats going down... (we go up: z increasing)
    k = int(np.argmin(dy))                # biggest move forward going up = under the chin
    z_chin = over.get("chin_zf", None)
    z_chin = z_chin * H if z_chin else zz[k + 1]
    L["neck"] = Vector((0, _mid_y(P, z_neck, 0.03 * H), z_neck))
    L["chin"] = Vector((0, fy[min(k + 1, len(fy) - 1)], z_chin))
    L["top"] = Vector((0, _mid_y(P, top - 0.03 * H, 0.06 * H), top))

    # ---- feet / ankles
    feet = P[P[:, 2] < 0.035 * H]
    for S, sg in (("L", 1), ("R", -1)):
        f = feet[feet[:, 0] * sg > 0.01 * H]
        heel, toe = f[:, 1].max(), f[:, 1].min()
        ax = np.median(f[:, 0])
        L["toe." + S] = Vector((ax, toe + 0.15 * (heel - toe), 0.02 * H))
        L["ankle." + S] = Vector((ax, heel - 0.28 * (heel - toe), 0.048 * H))
        L["heel." + S] = Vector((ax, heel, 0.0))

    # ---- crotch: legs separate below it; a big width jump at the merge means a garment hem instead
    zc = np.linspace(0.08 * H, 0.62 * H, 110)
    crotch = None
    prev_w = None
    for z in zc:
        s = slab(z, 0.004)
        s = s[np.abs(s[:, 0]) < 0.16 * H]
        iv = [iv for iv in _intervals(s[:, 0], 0.006 * H) if iv[1] - iv[0] > 0.02 * H]
        w = sum(b - a for a, b in iv)
        if any(a < 0 < b for a, b in iv):
            if prev_w is not None and crotch is None:
                crotch = (z, w / max(prev_w, 1e-6))
            break
        prev_w = w
    hip_z = over.get("hip_zf", None)
    if hip_z:
        hip_z *= H
    elif crotch and crotch[1] < 1.35:
        hip_z = crotch[0] + 0.035 * H
    else:
        hip_z = L["ankle.L"].z + 0.50 * (z_neck - L["ankle.L"].z) * 0.98
    L["crotch_z"] = Vector((0, 0, crotch[0] if crotch else hip_z - 0.035 * H))
    hx = over.get("hip_x", None)
    for S, sg in (("L", 1), ("R", -1)):
        a = L["ankle." + S]
        hip_x = hx if hx else max(0.045 * H, abs(a.x) * 0.9)
        hy = _mid_y(P[np.abs(P[:, 0] - sg * hip_x) < 0.03 * H], hip_z, 0.04 * H)
        L["hip." + S] = Vector((sg * hip_x, hy, hip_z))
        kz = a.z + 0.52 * (hip_z - a.z)
        kx = a.x + 0.52 * (sg * hip_x - a.x)
        sk = P[(np.abs(P[:, 2] - kz) < 0.01 * H) & (np.abs(P[:, 0] - kx) < 0.035 * H)]
        ky = (sk[:, 1].min() + sk[:, 1].max()) / 2 if len(sk) else (a.y + hy) / 2
        L["knee." + S] = Vector((kx, ky - 0.004 * H, kz))
    L["pelvis"] = Vector((0, (L["hip.L"].y + L["hip.R"].y) / 2, hip_z + 0.02 * H))

    # ---- arms: march from the hand tip back to the shoulder
    sh_z = z_neck - 0.055 * H
    for S, sg in (("L", 1), ("R", -1)):
        side = P[(P[:, 0] * sg > 0.05 * H) & (P[:, 2] > hip_z - 0.12 * H)]
        tip = side[np.argmax(side[:, 0] * sg)]
        path, radii = _march(P, Vector(tip), Vector((sg * 0.04 * H, 0, sh_z)), H)
        L["_arm." + S] = path
        L["_armr." + S] = radii
        L["handtip." + S] = path[0]
        # wrist: narrowest section 0.06-0.16 H from the tip
        dist = np.r_[0, np.cumsum([(path[i + 1] - path[i]).length for i in range(len(path) - 1)])]
        cand = [i for i in range(len(path)) if 0.06 * H < dist[i] < 0.15 * H]
        hand_len = over.get("hand_len", None)
        if hand_len:
            iw = int(np.argmin(np.abs(dist - hand_len * H)))
        else:
            iw = min(cand, key=lambda i: radii[i]) if cand else int(np.argmin(np.abs(dist - 0.10 * H)))
        L["wrist." + S] = path[iw]
        # shoulder: the march stops where the arm blob merges into the torso; the joint sits ~half an
        # arm radius further in
        ish = len(path) - 1
        dd = (path[ish] - path[max(0, ish - 3)]).normalized()
        shp = path[ish] + dd * 0.5 * float(np.median(radii[iw:]))
        L["shoulder." + S] = shp
        # elbow: 54 % of the way wrist -> shoulder along the path (upper arm is longer)
        tot = dist[ish] - dist[iw]
        ie = int(np.argmin(np.abs(dist - (dist[iw] + 0.46 * tot))))
        L["elbow." + S] = path[ie]
    L["H"] = H
    # ---- overrides (absolute positions)
    for k, v in over.items():
        if k.endswith("_zf") or k in ("hip_x", "hand_len"):
            continue
        if isinstance(v, (tuple, list)) and len(v) == 3:
            L[k] = Vector(v)
            if k.endswith(".L") and (k[:-2] + ".R") not in over:
                L[k[:-2] + ".R"] = Vector((-v[0], v[1], v[2]))
    return L


def _mid_y(P, z, half):
    s = P[np.abs(P[:, 2] - z) < half]
    if len(s) == 0:
        return 0.0
    return float((s[:, 1].min() + s[:, 1].max()) / 2)


def _march(P, tip, goal, H, step_f=0.012, R_f=0.12, cell_f=0.007):
    """Walk from `tip` toward `goal` through a limb. Each step takes the cross-section slab, keeps only
    the 2-D connected blob (grid flood fill) under the current centre - so a torso or hanging sleeve close
    to the arm is not mixed in - and re-centres on it. Stops when the blob suddenly widens (torso)."""
    step = step_f * H
    R = R_f * H
    cell = cell_f * H
    d = (goal - tip).normalized()
    p = tip.copy()
    path, radii = [tip.copy()], [0.0]
    Pn = np.asarray(P)
    for it in range(220):
        q = p + d * step
        rel = Pn - np.array(q)
        along = rel @ np.array(d)
        m = np.abs(along) < step * 0.6
        if m.sum() < 4:
            p = q
            path.append(p.copy()); radii.append(radii[-1])
            continue
        e1 = Vector((0, 0, 1)).cross(d)
        if e1.length < 1e-3:
            e1 = Vector((1, 0, 0))
        e1.normalize()
        e2 = d.cross(e1).normalized()
        r2 = rel[m]
        uv = np.stack([r2 @ np.array(e1), r2 @ np.array(e2)], 1)
        keep = np.linalg.norm(uv, axis=1) < R
        uv, r2 = uv[keep], r2[keep]
        if len(uv) < 4:
            p = q
            path.append(p.copy()); radii.append(radii[-1])
            continue
        ij = np.floor(uv / cell).astype(int)
        cells = {}
        for k, key in enumerate(map(tuple, ij)):
            cells.setdefault(key, []).append(k)
        start = (0, 0)
        if start not in cells:
            start = min(cells, key=lambda c: c[0] ** 2 + c[1] ** 2)
        seen = {start}
        stack = [start]
        while stack:
            c = stack.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (c[0] + dx, c[1] + dy)
                    if n in cells and n not in seen:
                        seen.add(n); stack.append(n)
        idx = [k for c in seen for k in cells[c]]
        blob = uv[idx]
        c2 = (blob.min(0) + blob.max(0)) / 2
        rad = float(np.max(blob.max(0) - blob.min(0)) / 2)
        if it > 6 and rad > 2.2 * np.median(radii[max(1, len(radii) - 8):]):
            break                                    # reached the torso
        c = q + e1 * float(c2[0]) + e2 * float(c2[1])
        nd = (c - p).normalized()
        d = (d * 0.6 + nd * 0.4).normalized()
        p = c
        path.append(c.copy())
        radii.append(rad)
        if (goal - c).dot(d) < 0:
            break
    radii[0] = radii[1] if len(radii) > 1 else 0
    return path, np.array(radii)


def ortho_render(objs, path, view="front", zrange=None, size=900, xr=None, center_x=0.0, shading="TEXTURE"):
    """Fast Workbench orthographic still. Returns a function world->pixel for overlays."""
    sc = bpy.context.scene
    z0, z1 = zrange
    span = (z1 - z0)
    xr = xr or span * 0.5
    cam = bpy.data.objects.get("_ortho_cam") or bpy.data.objects.new("_ortho_cam", bpy.data.cameras.new("_ortho_cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    W = int(size * 2 * xr / span)
    sc.render.resolution_x, sc.render.resolution_y = W, size
    sc.render.resolution_percentage = 100
    cam.data.ortho_scale = max(2 * xr, span)
    cz = (z0 + z1) / 2
    if view == "front":
        cam.location = (center_x, -10, cz)
        cam.rotation_euler = (math.pi / 2, 0, 0)
    elif view == "side":                      # character's left side (camera on +X looking -X)
        cam.location = (10, center_x, cz)
        cam.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    cam.data.clip_end = 50
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "FLAT" if shading == "TEXTURE" else "STUDIO"
    sh.color_type = shading
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    pxm = size / span

    def to_px(p):
        h = p[0] if view == "front" else p[1]
        return W / 2 + (h - center_x) * pxm, size / 2 - (p[2] - cz) * pxm
    return to_px


def debug_landmarks(obj, L, path, zrange=None, size=900):
    """Textured front + side ortho renders with landmarks, arm paths and a 5 cm grid."""
    from PIL import Image, ImageDraw
    H = L["H"]
    zr = zrange or (-0.02, H + 0.02)
    P = _co(obj)
    P = P[(P[:, 2] > zr[0]) & (P[:, 2] < zr[1])]
    xr = max(float(np.abs(P[:, 0]).max()) + 0.03, (zr[1] - zr[0]) * 0.25)
    ims = []
    for view in ("front", "side"):
        f = path.replace(".png", f"_{view}.png")
        to_px = ortho_render([obj], f, view, zr, size, xr if view == "front" else (zr[1] - zr[0]) * 0.3)
        im = Image.open(f).convert("RGB")
        d = ImageDraw.Draw(im)
        Wd = im.width
        g = math.floor(zr[0] * 20) / 20
        while g <= zr[1]:
            x, y = to_px(Vector((0, 0, g)))
            d.line((0, y, 12, y), fill=(0, 255, 0))
            if abs(g * 10 - round(g * 10)) < 1e-6:
                d.text((14, y - 6), f"{g:.1f}", fill=(0, 255, 0))
            g = round(g + 0.05, 3)
        for k in range(-40, 41):
            hx = k * 0.05
            x, y = to_px(Vector((hx, hx, 0)))
            if 0 < x < Wd:
                d.line((x, im.height - 10, x, im.height), fill=(0, 255, 0))
                if k % 2 == 0:
                    d.text((x - 8, im.height - 22), f"{hx:+.1f}", fill=(0, 255, 0))
        for k, v in L.items():
            if isinstance(v, list):
                for q in v:
                    x, y = to_px(q)
                    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 200, 0))
            elif isinstance(v, Vector):
                if view == "side" and k.endswith(".R"):
                    continue
                x, y = to_px(v)
                d.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(255, 0, 0), width=2)
                if not k.endswith(".R"):
                    d.text((x + 6, y - 6), k, fill=(255, 60, 60))
        ims.append(im)
    out = Image.new("RGB", (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width
    out.save(path)


# ============================================================================================ proportions
def _smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=np.float64) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _seg_dist(P, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(P - (a + np.outer(t, ab)), axis=1)


def arm_weight(P, L, radius_f=0.055):
    """1 for arm/hand vertices, 0 elsewhere (soft), from the distance to the detected arm chain."""
    H = L["H"]
    w = np.zeros(len(P))
    for S, sg in (("L", 1), ("R", -1)):
        ch = [L["shoulder." + S], L["elbow." + S], L["wrist." + S], L["handtip." + S]]
        d = np.min([_seg_dist(P, ch[i], ch[i + 1]) for i in range(3)], axis=0)
        r = radius_f * H
        side = _smoothstep(abs(L["shoulder." + S].x) * 0.75, abs(L["shoulder." + S].x) * 1.0, P[:, 0] * sg)
        w = np.maximum(w, (1 - _smoothstep(r, 1.6 * r, d)) * side)
    return w


class Reproportion:
    """Head shrink about a neck pivot + leg stretch between ankle top and hip, then re-scale to height.
    The same mapping is applied to landmarks (call .point())."""

    def __init__(self, L, head_scale=1.0, leg_scale=1.0, height=None, pivot_f=0.5, blend_f=0.035,
                 cranium_scale=1.0, torso_scale=1.0, arm_scale=1.0):
        H = L["H"]
        self.H = H
        self.hs, self.ls = head_scale, leg_scale
        zp = L["neck"].z + pivot_f * (L["chin"].z - L["neck"].z)
        self.c = np.array((0.0, L["neck"].y, zp))
        self.b = blend_f * H
        self.a = max(L["ankle.L"].z, L["ankle.R"].z) + 0.02 * H
        self.hip = L["hip.L"].z
        self.d = (self.hip - self.a) * (leg_scale - 1)
        # torso stretch: hip .. lower chest (the ribcage/shoulders stay rigid)
        self.chest = self.hip + 0.62 * (L["neck"].z - self.hip)
        self.d2 = (self.chest - self.hip) * (torso_scale - 1)
        # arm stretch along shoulder -> wrist (hand moves rigidly)
        self.arm_s = arm_scale
        self.arm = {}
        for S, sg in (("L", 1), ("R", -1)):
            sh, wr = np.array(L["shoulder." + S]), np.array(L["wrist." + S])
            ln = np.linalg.norm(wr - sh)
            self.arm[sg] = (sh, (wr - sh) / ln, ln)
        self.cs = cranium_scale
        self.brow_z = L.get("brow_z", None)
        self.target = height or H
        self.post = 1.0

    def _map(self, P, warm):
        P = np.array(P, dtype=np.float64)
        if self.arm_s != 1.0:
            for sg, (sh, ax, ln) in self.arm.items():
                m = warm * (P[:, 0] * sg > 0)
                t = np.clip((P - sh) @ ax, 0, ln)
                P = P + (m * (self.arm_s - 1) * t)[:, None] * ax
        z = P[:, 2].copy()
        # head
        wh = _smoothstep(self.c[2] - self.b, self.c[2] + self.b, z)
        s = 1 + (self.hs - 1) * wh
        Q = self.c + (P - self.c) * s[:, None]
        # legs: smooth ramp 0..1 between ankle top and hip (C1 blended ends), arms ride rigidly
        t = np.clip((z - self.a) / (self.hip - self.a), 0, 1)
        e = 0.12                              # C1 ramp: quadratic ends, linear middle, g(0)=0, g(1)=1
        k = 1 / (1 - e)
        g = k * (t - e / 2)
        lo = t < e
        g[lo] = k * t[lo] ** 2 / (2 * e)
        hi = t > 1 - e
        g[hi] = 1 - k * (1 - t[hi]) ** 2 / (2 * e)
        dz = self.d * g
        if self.d2:
            t2 = np.clip((z - self.hip) / (self.chest - self.hip), 0, 1)
            g2 = k * (t2 - e / 2)
            lo2, hi2 = t2 < e, t2 > 1 - e
            g2[lo2] = k * t2[lo2] ** 2 / (2 * e)
            g2[hi2] = 1 - k * (1 - t2[hi2]) ** 2 / (2 * e)
            dz = dz + self.d2 * g2
        dz = dz * (1 - warm) + (self.d + self.d2) * warm
        Q[:, 2] += dz
        return Q

    def fit(self, P, warm):
        Q = self._map(P, warm)
        self.post = self.target / (Q[:, 2].max() - Q[:, 2].min())
        self.z0 = Q[:, 2].min()
        return self.point(P, warm)

    def point(self, P, warm):
        Q = self._map(P, warm)
        Q[:, 2] -= self.z0
        return Q * self.post


def reproportion(obj, L, head_scale=1.0, leg_scale=1.0, height=None, pivot_f=0.5, torso_scale=1.0, arm_scale=1.0):
    """Apply Reproportion to the mesh and return updated landmarks."""
    P = _co(obj)
    warm = arm_weight(P, L)
    R = Reproportion(L, head_scale, leg_scale, height, pivot_f, torso_scale=torso_scale, arm_scale=arm_scale)
    _set_co(obj, R.fit(P, warm))
    L["_R"] = R
    L2 = {}
    for k, v in L.items():
        if isinstance(v, Vector):
            aw = 1.0 if any(k.startswith(p) for p in ("shoulder", "elbow", "wrist", "handtip")) else 0.0
            L2[k] = Vector(R.point(np.array([v]), np.array([aw]))[0])
        elif isinstance(v, list):
            L2[k] = [Vector(q) for q in R.point(np.array([tuple(q) for q in v]), np.ones(len(v)))]
        elif k != "_R":
            L2[k] = v
    L2["H"] = height or L["H"]
    return L2, R


def map_face(F, R):
    """Carry face landmarks (detected on the original mesh) through a Reproportion."""
    F2 = {}
    k_s = R.hs * R.post
    for k, v in F.items():
        if isinstance(v, Vector):
            F2[k] = Vector(R.point(np.array([tuple(v)]), np.zeros(1))[0])
        elif isinstance(v, float) and (k.startswith(("eye_w", "eye_h", "mouth_w", "brow_w"))):
            F2[k] = v * k_s
        elif k == "_mouthline":
            xs, zs = v
            q = R.point(np.stack([xs, np.full(len(xs), F["mouth"].y), zs], 1), np.zeros(len(xs)))
            F2[k] = (q[:, 0], q[:, 2])
        else:
            F2[k] = v
    return F2


# ============================================================================================ texture <-> 3D
def tri_data(obj):
    """Loop triangles: (T,3) vertex indices, (T,3,2) uvs, (T,) polygon index."""
    me = obj.data
    me.calc_loop_triangles()
    lt = me.loop_triangles
    n = len(lt)
    vi = np.empty(n * 3, dtype=np.int64)
    li = np.empty(n * 3, dtype=np.int64)
    lt.foreach_get("vertices", vi)
    lt.foreach_get("loops", li)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    return vi.reshape(-1, 3), uv[li].reshape(-1, 3, 2)


def texel_map(obj, res, tri_mask=None, P=None):
    """Rasterise (selected) triangles into UV space at `res`. Returns (py, px, pos(K,3), tri(K,)) for the
    centre of every covered texel - the 3-D surface point it shows."""
    P = _co(obj) if P is None else P
    V, UV = tri_data(obj)
    ids = np.arange(len(V)) if tri_mask is None else np.where(tri_mask)[0]
    out_y, out_x, out_p, out_t = [], [], [], []
    for t in ids:
        uv = UV[t] * res - 0.5
        x0, y0 = np.floor(uv.min(0)).astype(int)
        x1, y1 = np.ceil(uv.max(0)).astype(int)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        xs, ys = xs.ravel(), ys.ravel()
        a, b, c = uv
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
        l3 = 1 - l1 - l2
        m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not m.any():
            continue
        pv = P[V[t]]
        pos = np.outer(l1[m], pv[0]) + np.outer(l2[m], pv[1]) + np.outer(l3[m], pv[2])
        out_y.append(ys[m]); out_x.append(xs[m]); out_p.append(pos); out_t.append(np.full(m.sum(), t))
    py = np.clip(np.concatenate(out_y), 0, res - 1)
    px = np.clip(np.concatenate(out_x), 0, res - 1)
    return py, px, np.concatenate(out_p), np.concatenate(out_t)


def image_array(img):
    """Blender image -> float array (H, W, 4), row 0 = bottom (Blender convention, matches UV v)."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def array_image(a, name):
    h, w = a.shape[:2]
    img = bpy.data.images.get(name) or bpy.data.images.new(name, w, h, alpha=True)
    if tuple(img.size) != (w, h):
        img.scale(w, h)
    img.pixels.foreach_set(np.ascontiguousarray(a, dtype=np.float32).ravel())
    img.update()
    return img


def _tri_normals(P, V):
    n = np.cross(P[V[:, 1]] - P[V[:, 0]], P[V[:, 2]] - P[V[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def _hsv(rgb):
    mx = rgb.max(1)
    mn = rgb.min(1)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return mx, s


def face_texels(obj, L, img, res=None):
    """Texels of the front of the head: (pos, rgb, normal)."""
    P = _co(obj)
    V, _ = tri_data(obj)
    zmin = L["chin"].z - 0.03 * L["H"]
    tm = P[V][:, :, 2].min(1) > zmin
    tm &= np.abs(P[V][:, :, 0]).max(1) < 0.12 * L["H"]
    res = res or img.size[0]
    py, px, pos, tri = texel_map(obj, res, tm, P)
    A = image_array(img)
    if A.shape[0] != res:
        sy = A.shape[0] / res
        py2, px2 = (py * sy).astype(int), (px * sy).astype(int)
    else:
        py2, px2 = py, px
    rgb = A[py2, px2, :3]
    nrm = _tri_normals(P, V)[tri]
    return pos, rgb, nrm, (py, px)


def face_landmarks(obj, L, img, over=None, debug=None):
    """Eyes (centre, half width/height), brows, nose tip, mouth line + corners, jaw pivot from the
    texture (sclera, dark lip line, brow hair) and the geometry. `over` overrides entries."""
    over = over or {}
    pos, rgb, nrm, _ = face_texels(obj, L, img)
    H = L["H"]
    top, chin = L["top"].z, L["chin"].z
    hh = top - chin
    front = nrm[:, 1] < -0.2
    val, sat = _hsv(rgb)
    lum = rgb @ np.array([0.3, 0.59, 0.11])
    F = {}
    # ---- eyes: sclera = bright, unsaturated texels in the eye band
    band = (pos[:, 2] > chin + 0.30 * hh) & (pos[:, 2] < chin + 0.70 * hh) & front
    # face front at eye level: eyes sit just behind it (hair highlights at the temples are further back)
    P0 = _co(obj)
    cb = P0[(np.abs(P0[:, 0]) < 0.012 * H) & (P0[:, 2] > chin + 0.35 * hh) & (P0[:, 2] < chin + 0.65 * hh)]
    yf = float(cb[:, 1].min()) if len(cb) else -1.0
    scl = band & (val > 0.62) & (sat < 0.25) & (np.abs(pos[:, 0]) > 0.006 * H) & (np.abs(pos[:, 0]) < 0.036 * H) \
        & (pos[:, 1] < yf + 0.026 * H)
    for S, sg in (("L", 1), ("R", -1)):
        if "eye.L" in over or "eye.R" in over:
            continue
        s = pos[scl & (pos[:, 0] * sg > 0)]
        if len(s) < 10:
            continue
        # keep the dominant blob around the median
        med = np.median(s, 0)
        s = s[np.linalg.norm(s - med, axis=1) < 0.025 * H]
        lo, hi = np.percentile(s, 3, 0), np.percentile(s, 97, 0)
        c = (lo + hi) / 2
        F["eye." + S] = Vector((c[0], s[:, 1].min(), c[2]))
        F["eye_w." + S] = float(hi[0] - lo[0]) / 2
        F["eye_h." + S] = float(hi[2] - lo[2]) / 2
    P0 = _co(obj)
    for k, v in over.items():
        if k.startswith("eye"):
            if isinstance(v, (tuple, list)) and len(v) == 2:          # (x, z): y from the surface
                m = (np.abs(P0[:, 0] - v[0]) < 0.004 * H) & (np.abs(P0[:, 2] - v[1]) < 0.004 * H)
                v = (v[0], float(P0[m][:, 1].min()), v[1])
            F[k] = Vector(v) if isinstance(v, (tuple, list)) else v
    if "eye.L" in F and "eye.R" not in F:
        e = F["eye.L"]; F["eye.R"] = Vector((-e.x, e.y, e.z))
        F["eye_w.R"], F["eye_h.R"] = F["eye_w.L"], F["eye_h.L"]
    if "eye.R" in F and "eye.L" not in F:
        e = F["eye.R"]; F["eye.L"] = Vector((-e.x, e.y, e.z))
        F["eye_w.L"], F["eye_h.L"] = F["eye_w.R"], F["eye_h.R"]
    # symmetrise
    eL, eR = F["eye.L"], F["eye.R"]
    ex = (eL.x - eR.x) / 2
    ez = (eL.z + eR.z) / 2
    ey = (eL.y + eR.y) / 2
    F["eye.L"], F["eye.R"] = Vector((ex, ey, ez)), Vector((-ex, ey, ez))
    ew = (F["eye_w.L"] + F["eye_w.R"]) / 2
    eh = max((F["eye_h.L"] + F["eye_h.R"]) / 2, 0.45 * ew)
    F["eye_w"], F["eye_h"] = ew, eh
    # ---- nose tip: most forward point between the eyes and the mouth
    P = _co(obj)
    m = (np.abs(P[:, 0]) < 0.25 * ex) & (P[:, 2] < ez - 0.3 * eh) & (P[:, 2] > chin)
    nt = P[m][np.argmin(P[m][:, 1])]
    F["nose"] = Vector(over.get("nose", nt))
    # ---- mouth: darkest horizontal line between nose and chin
    nz = F["nose"].z
    mz0, mz1 = chin + 0.12 * (nz - chin), nz - 0.30 * (nz - chin)
    mr = front & (pos[:, 2] > mz0) & (pos[:, 2] < mz1) & (np.abs(pos[:, 0]) < 1.1 * ex)
    xs = np.arange(-1.1 * ex, 1.1 * ex, 0.002)
    zline, contrast = [], []
    for x in xs:
        c = mr & (np.abs(pos[:, 0] - x) < 0.0015)
        if c.sum() < 5:
            zline.append(np.nan); contrast.append(0); continue
        cz, cl = pos[c, 2], lum[c]
        k = np.argsort(cl)[:max(2, len(cl) // 20)]
        zline.append(float(np.median(cz[k])))
        contrast.append(float(np.median(cl) - cl[k].mean()))
    zline, contrast = np.array(zline), np.array(contrast)
    ok = ~np.isnan(zline)
    zc = float(np.median(zline[ok & (np.abs(xs) < 0.3 * ex)])) if (ok & (np.abs(xs) < 0.3 * ex)).any() else (nz + chin) / 2
    thr = 0.45 * np.nanmax(contrast[np.abs(xs) < 0.3 * ex]) if ok.any() else 0
    # corners: walk outward from the centre while the line stays dark and near zc
    cw = 0.0
    for i in np.argsort(np.abs(xs)):
        if abs(xs[i]) < 0.2 * ex:
            continue
        if contrast[i] < thr or abs(zline[i] - zc) > 0.012 * H:
            break
        cw = max(cw, abs(xs[i]))
    mw = over.get("mouth_w", max(cw, 0.62 * ex))
    F["mouth_w"] = mw
    F["mouth"] = Vector((0, 0, over.get("mouth_z", zc)))
    # y of the mouth: surface in front
    mm = (np.abs(P[:, 0]) < 0.004 * H) & (np.abs(P[:, 2] - F["mouth"].z) < 0.004 * H)
    F["mouth"].y = float(P[mm][:, 1].min()) if mm.any() else nt[1] + 0.01 * H
    for S, sg in (("L", 1), ("R", -1)):
        cz = np.interp(sg * mw, xs[ok], zline[ok]) if ok.sum() > 3 else zc
        cz = zc + float(np.clip(cz - zc, -0.003 * H, 0.003 * H))
        cz = over.get("mouth_z", cz)
        cm = (np.abs(P[:, 0] - sg * mw) < 0.004 * H) & (np.abs(P[:, 2] - cz) < 0.006 * H) & (P[:, 1] < F["mouth"].y + 0.05 * H)
        cy = float(P[cm][:, 1].min()) if cm.any() else F["mouth"].y + 0.01 * H
        F["mouth." + S] = Vector((sg * mw, cy, float(cz)))
    F["_mouthline"] = (xs[ok], zline[ok])
    # ---- brows: dark texels above the eyes
    for S, sg in (("L", 1), ("R", -1)):
        e = F["eye." + S]
        bm = front & (pos[:, 2] > e.z + 0.6 * eh) & (pos[:, 2] < e.z + 0.6 * eh + 0.06 * hh * 1.0 + 2.5 * eh) \
            & (np.abs(pos[:, 0] - e.x) < 1.6 * ew) & (lum < np.percentile(lum[front], 25))
        if bm.sum() > 10:
            b = pos[bm]
            F["brow." + S] = Vector(np.median(b, 0))
            F["brow_w"] = float(np.percentile(np.abs(b[:, 0] - e.x), 90))
        else:
            F["brow." + S] = e + Vector((0, 0, 2.2 * eh))
    F["brow.L"].y = F["brow.R"].y = min(F["brow.L"].y, F["brow.R"].y)
    bz = (F["brow.L"].z + F["brow.R"].z) / 2
    F["brow.L"].z = F["brow.R"].z = bz
    F["brow.R"].x = -F["brow.L"].x
    for k in ("nose", "mouth.L", "brow.L"):
        if k in over:
            v = over[k]
            if len(v) == 2:                                  # (x, z): y from the surface
                m = (np.abs(P[:, 0] - v[0]) < 0.004 * H) & (np.abs(P[:, 2] - v[1]) < 0.004 * H) & (P[:, 1] < yf + 0.03 * H)
                v = (v[0], float(P[m][:, 1].min()) if m.any() else yf + 0.01, v[1])
            F[k] = Vector(v)
            if k.endswith(".L"):
                F[k[:-2] + ".R"] = Vector((-v[0], v[1], v[2]))
    # ---- jaw pivot (TMJ): behind the cheek at about nose level
    F["jaw"] = Vector(over.get("jaw", (0, F["eye.L"].y + 0.38 * hh, F["nose"].z - 0.02 * hh)))
    F["chin"] = L["chin"]
    F["top"] = L["top"]
    return F


# ============================================================================================ driver
def base_image(obj):
    for m in obj.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    return n.image
    return None


def build_character(name, glb, cfg, out_dir=None, stages=None, debug_dir=None):
    """Run the whole pipeline for one character. Returns a context dict (obj, rig, L, F ...)."""
    stages = stages or ["body", "face", "texture", "material", "rig", "facerig"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ctx = {"name": name, "cfg": cfg}
    # landmark overrides are in metres at the import scale ('import_height', default = height); the final
    # height is set by the reproportion step
    obj = import_tripo(glb, cfg.get("import_height", cfg["height"]), cfg.get("yaw", -90.0), name=name)
    ctx["obj"] = obj
    L = landmarks(obj, cfg.get("over"))
    ctx["L0"] = L
    img = base_image(obj)
    ctx["img"] = ctx["img0"] = img
    F0 = face_landmarks(obj, L, img, cfg.get("face_over"))
    L, R = reproportion(obj, L, cfg.get("head_scale", 1.0), cfg.get("leg_scale", 1.0), cfg["height"],
                        cfg.get("pivot_f", 0.5), cfg.get("torso_scale", 1.0), cfg.get("arm_scale", 1.0))
    ctx["L"] = L
    F = map_face(F0, R)
    F["chin"], F["top"] = L["chin"], L["top"]
    ctx["F"] = F
    if debug_dir:
        os.makedirs(debug_dir, exist_ok=True)
        debug_landmarks(obj, L, os.path.join(debug_dir, f"{name}_body.png"))
        F2 = dict(F)
        F2["H"] = L["H"]
        debug_landmarks(obj, F2, os.path.join(debug_dir, f"{name}_face.png"),
                        zrange=(F["chin"].z - 0.06, F["top"].z + 0.01), size=700)
    if "face" in stages:
        sculpt(obj, F, L, cfg.get("sculpt", []))
    mhf = cfg.get("mh_face")              # MakeHuman animation head replaces the Tripo face skin (lib/mh_face.py)
    if "facerig" in stages and cfg.get("face_rig", True) and not mhf:
        mouth_rip(obj, F)
    store_rest(obj)
    if "texture" in stages:
        ctx["img"] = img = paint_texture(obj, F, L, img, None if mhf else cfg.get("eyes"), cfg.get("scars"),
                                         cfg.get("stubble"), out_name=name + "_paint", tints=cfg.get("tints"),
                                         mouth_line=cfg.get("mouth_line", True) and not mhf,
                                         mouth_line_col=cfg.get("mouth_line_col", (0.36, 0.17, 0.14)))
    if "material" in stages:
        ctx["mat"], ctx["looks"] = painted_material(obj, img, None if mhf else F, None if mhf else cfg.get("eyes"),
                                                    **cfg.get("material", {}))
    if "rig" in stages:
        rig = fit_rig(obj, L, F, name + "_rig", hands=cfg.get("hands"))
        ctx["rig"] = rig
        skin(obj, rig, L, cfg.get("voxel", 0.006), cfg.get("robe", False))
        if cfg.get("hands"):
            replace_hands(obj, rig, L, cfg.get("hands"))
        rig["head_h"] = F["top"].z - F["chin"].z
        rig["face_lm"] = {k: (list(v) if isinstance(v, Vector) else v) for k, v in F.items()
                          if isinstance(v, (Vector, float)) and not k.startswith("_")}
        rig["body_lm"] = {k: list(v) for k, v in L.items() if isinstance(v, Vector)}
        if "facerig" in stages and mhf:
            import mh_face
            ctx["mh"] = mh_face.install(name, obj, rig, F, dict(mhf), ctx["img0"])
        elif "facerig" in stages:
            face_rig(obj, rig, F, cfg.get("eyes") or {}, ctx.get("looks"), cfg.get("jaw_deg", 20.0),
                     simple=not cfg.get("face_rig", True), teeth=cfg.get("teeth", True),
                     mouth_depth=cfg.get("mouth_depth", 0.0), beard=cfg.get("beard"), img=ctx.get("img0"))
        rig["hand_rest_curl"] = cfg.get("hand_rest_curl", 0.0)
    if cfg.get("armour") and "rig" in stages:
        cm = cloth_mask(obj, ctx["rig"], cfg.get("cloth"))[0] if cfg.get("cloth") else None
        rigid_armour(obj, ctx["rig"], ctx.get("img0"), cfg.get("armour"), exclude=cm)
    if cfg.get("cloth") and "rig" in stages:
        ctx["cage"] = setup_cloth(obj, ctx["rig"], cfg.get("cloth"))
    obj["ink_char"] = True
    for o in bpy.data.objects:
        if o.name.endswith("_mouth"):
            o["ink_char"] = True
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        for o in list(bpy.data.objects):
            if o.name.startswith("_ortho"):
                bpy.data.objects.remove(o, do_unlink=True)
        path = os.path.join(out_dir, name + ".blend")
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
        ctx["path"] = path
        print("SAVED", path)
    return ctx


# ============================================================================================ face sculpt
def _anchor(F, at, sg=1):
    """Landmark name (side-aware) -> Vector."""
    if at in F and isinstance(F[at], Vector):
        v = F[at].copy()
    elif at + (".L" if sg > 0 else ".R") in F:
        v = F[at + (".L" if sg > 0 else ".R")].copy()
    else:
        raise KeyError(at)
    return v


def ellip_w(P, c, r, power=1.0):
    """Smooth ellipsoidal falloff: 1 at c, 0 at the ellipsoid of radii r."""
    d = np.linalg.norm((P - np.array(c)) / np.array(r), axis=1)
    return _smoothstep(1.0, 0.0, d) ** power


def sculpt(obj, F, L, ops):
    """Region edits with smooth falloff (proportional-editing style). Each op:
       dict(at='nose', off=(x,y,z), r=(rx,ry,rz), scale=(sx,sy,sz)) - scale about at+off
       dict(at='eye', off=..., r=..., move=(dx,dy,dz), sym=True)   - translate (mirrored for .R)
    Offsets/radii/moves are in units of the head height (crown-chin), so configs survive a re-scale.
    Applied in order; landmarks are moved along with the mesh."""
    P = _co(obj)
    hh = F["top"].z - F["chin"].z
    for op in ops:
        sides = (1, -1) if op.get("sym") else (1,)
        for sg in sides:
            c = _anchor(F, op["at"], sg) + Vector(op.get("off", (0, 0, 0))) * hh * Vector((sg, 1, 1))
            r = np.array(op["r"]) * hh
            w = ellip_w(P, c, r, op.get("power", 1.0))
            if op.get("front_only", True):
                w *= _smoothstep(F["eye.L"].y + 0.45 * hh, F["eye.L"].y + 0.15 * hh, P[:, 1])
            if "scale" in op:
                s = np.array(op["scale"])
                P = P + w[:, None] * ((P - np.array(c)) * (s - 1))
            if "move" in op:
                m = np.array(op["move"]) * hh * np.array((sg, 1, 1))
                P = P + w[:, None] * m
            if "smooth" in op:
                P = laplacian(obj, P, w * op.get("amt", 0.5), op["smooth"])
            # carry landmarks
            for k, v in list(F.items()):
                if isinstance(v, Vector) and k not in ("top", "chin", "jaw"):
                    q = np.array([tuple(v)])
                    ww = ellip_w(q, c, r, op.get("power", 1.0))[0]
                    if "scale" in op:
                        q = q + ww * ((q - np.array(c)) * (np.array(op["scale"]) - 1))
                    if "move" in op:
                        q = q + ww * np.array(op["move"]) * hh * np.array((sg, 1, 1))
                    F[k] = Vector(q[0])
    _set_co(obj, P)


def edges_array(obj):
    me = obj.data
    e = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def laplacian(obj, P, w, iters, E=None):
    """Weighted Laplacian smoothing of positions P (w per vertex, 0..1)."""
    E = edges_array(obj) if E is None else E
    n = len(P)
    deg = np.bincount(E.ravel(), minlength=n).astype(np.float64)
    deg[deg == 0] = 1
    for _ in range(iters):
        acc = np.zeros_like(P)
        np.add.at(acc, E[:, 0], P[E[:, 1]])
        np.add.at(acc, E[:, 1], P[E[:, 0]])
        avg = acc / deg[:, None]
        P = P + (avg - P) * w[:, None]
    return P


# ============================================================================================ texture edits
def skin_tone(pos, rgb, F):
    e = F["eye.L"]
    eh = F["eye_h"]
    m = (np.abs(np.abs(pos[:, 0]) - e.x) < 1.2 * F["eye_w"]) & (pos[:, 2] < e.z - 2.0 * eh) & (pos[:, 2] > e.z - 4.0 * eh) \
        & (pos[:, 1] < e.y + 0.02)
    return np.median(rgb[m], 0) if m.sum() > 20 else np.array((0.8, 0.6, 0.5))


def paint_texture(obj, F, L, img, eyes_cfg=None, scars=None, stubble=None, out_name=None, res=None, tints=None, mouth_line=True,
                  mouth_line_col=(0.36, 0.17, 0.14)):
    """Copy the base texture and edit it via the UV->3D texel map:
       - erase the original painted eyes (replaced by the procedural eyes of the material)
       - paint scars (polylines given in face space) and optional stubble darkening
    Returns the new image (packed)."""
    from scipy import ndimage
    A = image_array(img).copy()
    res = A.shape[0]
    P = _co(obj)
    pos, rgb, nrm, (py, px) = face_texels(obj, L, img)
    skin = skin_tone(pos, rgb, F)
    _SKIN["rgb"] = tuple(float(c) for c in skin)
    hh = F["top"].z - F["chin"].z
    paint = np.zeros(A.shape[:2], dtype=np.float32)        # mask of edited texels
    newc = np.zeros(A.shape[:2] + (3,), dtype=np.float32)
    rng = np.random.default_rng(1)
    erase_m = None
    if eyes_cfg is not None and eyes_cfg.get("erase", True):
        erase_m = np.zeros(A.shape[:2], np.float32)
        erase_shade = np.ones(A.shape[:2], np.float32)
        ew, eh = F["eye_w"], F["eye_h"]
        er = eyes_cfg.get("erase_r", (1.55, 1.9))
        brow_z = F["brow.L"].z - eyes_cfg.get("brow_keep", 0.35) * (F["brow.L"].z - F["eye.L"].z)
        for S, sg in (("L", 1), ("R", -1)):
            e = F["eye." + S]
            d = np.sqrt(((pos[:, 0] - e.x) / (er[0] * ew)) ** 2 + ((pos[:, 2] - e.z) / (er[1] * eh)) ** 2)
            m = _smoothstep(1.0, 0.75, d) * (nrm[:, 1] < 0.3) * _smoothstep(brow_z + 0.002, brow_z - 0.002, pos[:, 2]) \
                * (pos[:, 1] < e.y + 0.25 * hh)
            cd = np.linalg.norm(rgb - skin, axis=1)
            nonskin = _smoothstep(0.05, 0.16, cd)
            w = m * np.maximum(nonskin, _smoothstep(1.0, 0.55, d))
            # skin with a soft shadow toward the upper lid (keeps the socket readable)
            shade = 1.0 - 0.10 * _smoothstep(e.z - eh, e.z + 1.5 * eh, pos[:, 2])
            col = skin[None, :] * shade[:, None]
            cur = paint[py, px]
            upd = w > cur
            paint[py[upd], px[upd]] = w[upd]
            newc[py[upd], px[upd]] = col[upd]
            erase_m[py[upd], px[upd]] = w[upd]
            erase_shade[py[upd], px[upd]] = shade[upd]
    # eye erase: fill with the surrounding texture (normalised convolution in UV space) instead of one flat
    # skin colour - no grey/odd patches around the new eyes
    if erase_m is not None and erase_m.any():
        cov = np.zeros(A.shape[:2], np.float32)
        cov[py, px] = 1.0                                    # face texels only (no UV gutter / other parts)
        valid = cov * (erase_m < 0.02)
        fill = np.zeros(A.shape[:2] + (3,), np.float32)
        wsum = np.zeros(A.shape[:2], np.float32)
        for sig in (res / 256, res / 128, res / 64):
            wv = ndimage.gaussian_filter(valid, sig)
            fc = np.stack([ndimage.gaussian_filter(A[..., c] * valid, sig) for c in range(3)], -1)
            take = (wsum < 0.05) & (wv > 0.05)
            fill[take] = fc[take] / wv[take][:, None]
            wsum[take] = 1
        sel = erase_m > 0
        shade_t = erase_shade[sel]
        newc[sel] = fill[sel] * shade_t[:, None]
    scars = list(scars or [])
    if mouth_line:
        mw = F["mouth_w"]
        scars.insert(0, dict(pts=[("mouth.R", (0.0, 0.0)), ("mouth", (-0.5 * mw / hh, 0.0)), ("mouth", (0.5 * mw / hh, 0.0)),
                                  ("mouth.L", (0.0, 0.0))], width=0.006, color=mouth_line_col, edge_color=mouth_line_col))
    for sc in scars:
        # polyline points in face space: (anchor, (dx, dz)) in head-height units, projected onto the face
        pts = []
        for at, (dx, dz) in sc["pts"]:
            a = _anchor(F, at, 1) if not at.endswith((".L", ".R")) else F[at]
            pts.append(np.array((a.x + dx * hh, a.z + dz * hh)))
        side = sc.get("side", 1)
        width = sc.get("width", 0.012) * hh
        d = np.full(len(pos), 9.0)
        tpar = np.zeros(len(pos))
        q = np.stack([pos[:, 0], pos[:, 2]], 1)
        acc = 0
        tot = sum(np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ab = b - a
            t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1)
            dd = np.linalg.norm(q - (a + t[:, None] * ab), axis=1)
            better = dd < d
            d[better] = dd[better]
            tpar[better] = (acc + t[better] * np.linalg.norm(ab)) / tot
            acc += np.linalg.norm(ab)
        frontm = (nrm[:, 1] < 0.2) & (pos[:, 1] < F["eye.L"].y + 0.25 * hh)
        taper = np.sin(np.clip(tpar, 0, 1) * math.pi) ** 0.5
        wv = width * (0.35 + 0.65 * taper)
        core = _smoothstep(1.0, 0.35, d / np.maximum(wv, 1e-6)) * frontm
        edge = _smoothstep(1.0, 0.0, d / np.maximum(1.9 * wv, 1e-6)) * frontm
        pale = np.array(sc.get("color", (0.80, 0.62, 0.56)))
        dark = np.array(sc.get("edge_color", (0.55, 0.32, 0.30)))
        base = np.where(paint[py, px][:, None] > 0, newc[py, px], rgb)
        col = base * (1 - 0.6 * np.clip(edge - core, 0, 1)[:, None]) + dark * 0.6 * np.clip(edge - core, 0, 1)[:, None]
        col = col * (1 - core[:, None]) + pale * core[:, None]
        w = np.maximum(edge, core)
        upd = w > 0.01
        newc[py[upd], px[upd]] = col[upd]
        paint[py[upd], px[upd]] = np.maximum(paint[py[upd], px[upd]], 1.0)
    for tn in (tints or []):
        c = _anchor(F, tn["at"], 1) + Vector(tn.get("off", (0, 0, 0))) * hh
        w = ellip_w(pos, c, np.array(tn["r"]) * hh) * tn.get("amt", 1.0)
        base = np.where(paint[py, px][:, None] > 0, newc[py, px], rgb)
        g = base @ np.array([0.3, 0.59, 0.11])
        col = g[:, None] + (base - g[:, None]) * tn.get("sat", 1.0)
        col = col * tn.get("val", 1.0)
        if "color" in tn:
            col = col * (1 - tn.get("mixc", 0.5)) + np.array(tn["color"]) * tn.get("mixc", 0.5)
        col = base * (1 - w[:, None]) + col * w[:, None]
        upd = w > 0.005
        newc[py[upd], px[upd]] = col[upd]
        paint[py[upd], px[upd]] = 1.0
    if stubble:
        # darken the beard area with fine noise (young-man stubble)
        m = (pos[:, 2] < F["mouth"].z + stubble.get("up", 0.12) * hh) & (pos[:, 2] > F["chin"].z - 0.10 * hh) \
            & (np.abs(pos[:, 0]) < stubble.get("x", 0.42) * hh) & (nrm[:, 1] < 0.6)
        lipm = ellip_w(pos, F["mouth"] + Vector((0, 0, 0)), np.array((F["mouth_w"] * 1.05, 0.2, 0.035 * hh)))
        n = rng.random(len(pos))
        amt = stubble.get("amount", 0.18) * m * (1 - lipm) * (0.6 + 0.4 * n)
        base = np.where(paint[py, px][:, None] > 0, newc[py, px], rgb)
        col = base * (1 - amt[:, None]) + np.array(stubble.get("color", (0.25, 0.2, 0.2))) * amt[:, None]
        upd = amt > 0.005
        newc[py[upd], px[upd]] = col[upd]
        paint[py[upd], px[upd]] = 1.0
    # soften the paint mask edge a little (texel space) and composite
    pm = ndimage.gaussian_filter(paint, 0.8)
    pm = np.where(paint > 0, np.maximum(pm, paint * 0.9), 0)
    nc = newc.copy()
    A[..., :3] = A[..., :3] * (1 - pm[..., None]) + nc * pm[..., None]
    out = array_image(A, out_name or (img.name + "_paint"))
    out.pack()
    return out


# ============================================================================================ material
class _NB:
    """Tiny shader-node builder: values may be sockets or numbers."""

    def __init__(self, nt):
        self.nt = nt
        self.n = nt.nodes
        self.l = nt.links

    def _in(self, sock, v):
        if v is None:
            return
        if hasattr(v, "is_output") or hasattr(v, "links"):
            self.l.new(v, sock)
        else:
            sock.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        nd = self.n.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        self._in(nd.inputs[0], a)
        if b is not None:
            self._in(nd.inputs[1], b)
        if c is not None:
            self._in(nd.inputs[2], c)
        return nd.outputs[0]

    def sep(self, v):
        nd = self.n.new("ShaderNodeSeparateXYZ")
        self._in(nd.inputs[0], v)
        return nd.outputs

    def mix(self, fac, a, b, blend="MIX"):
        nd = self.n.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        nd.blend_type = blend
        nd.clamp_factor = True
        self._in(nd.inputs["Factor"], fac)
        self._in(nd.inputs["A"], a)
        self._in(nd.inputs["B"], b)
        return nd.outputs["Result"]

    def value(self, v, name=None):
        nd = self.n.new("ShaderNodeValue")
        nd.outputs[0].default_value = v
        if name:
            nd.name = nd.label = name
        return nd.outputs[0]

    def step(self, e0, e1, x):
        """smoothstep(e0, e1, x) via Map Range (smoothstep mode)."""
        nd = self.n.new("ShaderNodeMapRange")
        nd.interpolation_type = "SMOOTHSTEP"
        self._in(nd.inputs["Value"], x)
        self._in(nd.inputs["From Min"], e0)
        self._in(nd.inputs["From Max"], e1)
        return nd.outputs[0]


def _eye_layer(B, base_col, F, E):
    """Procedural stylised eyes over the base colour, in rest-position space (moves with the blink
    squash). Look direction from the 'look_x'/'look_z' value nodes (driven by the rig)."""
    attr = B.n.new("ShaderNodeAttribute")
    attr.attribute_type = "GEOMETRY"
    attr.attribute_name = "rest"
    x, y, z = B.sep(attr.outputs["Vector"])
    e = F["eye.L"]
    ew, eh = F["eye_w"], F["eye_h"]
    a = E.get("w", 0.85) * ew                      # almond half width
    bt = E.get("h_top", 0.62) * eh                 # upper lid height above centre
    bb = E.get("h_bot", 0.42) * eh
    cx = e.x + E.get("dx", 0.0) * ew
    cz = e.z + E.get("dz", 0.0) * eh
    tilt = math.radians(E.get("tilt", 6.0))
    sgn = B.m("SIGN", x)
    ax = B.m("ABSOLUTE", x)
    u0 = B.m("SUBTRACT", ax, cx)
    v0 = B.m("SUBTRACT", z, cz)
    # rotate (outer corner up)
    u = B.m("ADD", B.m("MULTIPLY", u0, math.cos(tilt)), B.m("MULTIPLY", v0, math.sin(tilt)))
    v = B.m("SUBTRACT", B.m("MULTIPLY", v0, math.cos(tilt)), B.m("MULTIPLY", u0, math.sin(tilt)))
    t = B.m("DIVIDE", u, a)
    q = B.m("SUBTRACT", 1.0, B.m("MULTIPLY", t, t), clamp=True)
    # upper lid peak shifted toward the inner corner (t<0): skew factor
    skew = B.m("ADD", 1.0, B.m("MULTIPLY", t, -E.get("skew", 0.18)))
    up = B.m("MULTIPLY", B.m("MULTIPLY", B.m("POWER", q, 0.75), bt), skew)
    lo = B.m("MULTIPLY", B.m("POWER", q, 0.9), -bb)
    # animated lids (driven by the rig): per-side values picked by the sign of x
    left = B.m("GREATER_THAN", x, 0.0)

    def side_val(nm, lo_v=0.0):
        vl, vr = B.value(lo_v, nm + "_L"), B.value(lo_v, nm + "_R")
        return B.m("ADD", vr, B.m("MULTIPLY", B.m("SUBTRACT", vl, vr), left))
    lu = side_val("lid_up")
    ll = side_val("lid_lo")
    slant = B.value(0.0, "lid_slant")
    span = B.m("SUBTRACT", up, lo)
    fu = B.m("ADD", lu, B.m("MULTIPLY", B.m("MULTIPLY", slant, t), -0.6))
    fu = B.m("MINIMUM", B.m("MAXIMUM", fu, -0.45), 1.0)
    up = B.m("SUBTRACT", up, B.m("MULTIPLY", span, fu))
    lo = B.m("ADD", lo, B.m("MULTIPLY", B.m("MULTIPLY", span, B.m("MINIMUM", ll, 1.0)), B.m("POWER", q, 0.4)))
    aa = 0.0005
    inside = B.m("MULTIPLY", B.step(aa, -aa, B.m("SUBTRACT", v, up)), B.step(-aa, aa, B.m("SUBTRACT", v, lo)))
    # look offsets (u outward for each eye -> multiply by sign of x)
    lx = B.value(0.0, "look_x")
    lz = B.value(0.0, "look_z")
    ri = E.get("iris", 1.1) * (bt + bb) / 2
    icx = B.m("MULTIPLY", B.m("MULTIPLY", lx, sgn), a * 0.55)
    icz = B.m("ADD", B.m("MULTIPLY", lz, bt * 0.5), E.get("iris_dz", 0.12) * bt)
    du = B.m("SUBTRACT", u, icx)
    dv = B.m("SUBTRACT", v, icz)
    # undo the tilt for a round iris
    r = B.m("SQRT", B.m("ADD", B.m("MULTIPLY", du, du), B.m("MULTIPLY", dv, dv)))
    iris = B.step(ri + aa, ri - aa, r)
    pupil = B.step(ri * 0.45 + aa, ri * 0.45 - aa, r)
    ring = B.step(ri * 0.6, ri, r)
    hu = B.m("SUBTRACT", du, -0.32 * ri)
    hv = B.m("SUBTRACT", dv, 0.34 * ri)
    hl = B.step(0.2 * ri + aa, 0.2 * ri - aa, B.m("SQRT", B.m("ADD", B.m("MULTIPLY", hu, hu), B.m("MULTIPLY", hv, hv))))
    sclera = E.get("sclera", (0.78, 0.74, 0.70))
    irc = E.get("iris_col", (0.16, 0.09, 0.05))
    shadow_top = B.step(lo, up, v)                       # 0 bottom -> 1 top: lid shadow on the eyeball
    scl_col = B.mix(B.m("MULTIPLY", shadow_top, 0.55), (*sclera, 1), (sclera[0] * 0.45, sclera[1] * 0.38, sclera[2] * 0.40, 1))
    corner = B.step(0.55, 1.0, B.m("ABSOLUTE", t))
    scl_col = B.mix(B.m("MULTIPLY", corner, 0.5), scl_col, (0.55, 0.36, 0.33, 1))
    col = B.mix(inside, base_col, scl_col)
    ir = B.mix(ring, (*[c * 1.5 for c in irc], 1), (*[c * 0.6 for c in irc], 1))
    ir = B.mix(B.m("MULTIPLY", shadow_top, 0.5), ir, (0.02, 0.015, 0.012, 1))
    col = B.mix(B.m("MULTIPLY", inside, iris), col, ir)
    col = B.mix(B.m("MULTIPLY", inside, pupil), col, (0.012, 0.008, 0.008, 1))
    col = B.mix(B.m("MULTIPLY", B.m("MULTIPLY", inside, hl), 0.85), col, (0.95, 0.92, 0.85, 1))
    # upper lash line (thicker toward the outer corner, small wing), lid crease, lower lid line
    lw = E.get("lash", 0.16) * bt
    tq = B.m("DIVIDE", u, a * 1.12)
    q2 = B.m("SUBTRACT", 1.0, B.m("MULTIPLY", tq, tq), clamp=True)
    lash_w = B.m("MULTIPLY", lw, B.m("ADD", 0.35, B.m("MULTIPLY", B.m("ADD", t, 1.0), 0.45)))
    up2 = B.m("MULTIPLY", B.m("MULTIPLY", B.m("POWER", q2, 0.75), bt), skew)
    up2_o = up2
    up2 = B.m("SUBTRACT", up2, B.m("MULTIPLY", B.m("SUBTRACT", up2, B.m("MULTIPLY", B.m("POWER", q2, 0.9), -bb)), fu))
    dl = B.m("SUBTRACT", v, up2)
    lash = B.m("MULTIPLY", B.m("MULTIPLY", B.step(-aa * 2, aa, dl), B.step(B.m("ADD", lash_w, aa), lash_w, dl)),
               B.step(0.0, 0.05, q2))
    col = B.mix(lash, col, (*E.get("lash_col", (0.06, 0.035, 0.03)), 1))
    cr_d = E.get("crease", 0.75) * bt
    dc = B.m("ABSOLUTE", B.m("SUBTRACT", B.m("SUBTRACT", v, up2_o), B.m("ADD", cr_d, B.m("MULTIPLY", q2, cr_d * 0.4))))
    crease = B.m("MULTIPLY", B.m("MULTIPLY", B.step(0.0012, 0.0, dc), B.step(0.1, 0.5, q2)), E.get("crease_amt", 0.45))
    col = B.mix(crease, col, (0.32, 0.17, 0.14, 1), "MULTIPLY")
    dlow = B.m("SUBTRACT", lo, v)
    lowl = B.m("MULTIPLY", B.m("MULTIPLY", B.step(-aa, aa, dlow), B.step(0.0012, 0.0004, dlow)), B.m("MULTIPLY", B.step(0.0, 0.3, q), 0.6))
    col = B.mix(lowl, col, (0.30, 0.15, 0.13, 1))
    B.eye_inside = inside
    return col, (lx, lz)


def painted_material(obj, img, F=None, eyes=None, name=None, shadow=(0.36, 0.27, 0.40), rim=(1.0, 0.72, 0.5),
                     rim_amt=0.35, degloss=0.35, brush=0.22, face_shadow=(0.50, 0.34, 0.37), face_bands=(0.13, 0.36),
                     strokes=0.07, warmcool=0.06):
    """Tripo base texture through the studio painted cel treatment (cf. look.toon):
    light -> eased 3-band ramp with a brush-broken terminator, coloured (cool violet) shadows, light-colour
    tint, AO in creases, warm rim; baked texture highlights are compressed (de-gloss). Emission output so
    the studio compositor (Kuwahara + bloom) sees the painted value. Optional procedural eyes (F, eyes)."""
    m = bpy.data.materials.new(name or obj.name + "_painted")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    B = _NB(nt)
    out = B.n.new("ShaderNodeOutputMaterial")
    tex = B.n.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    col = tex.outputs["Color"]
    # de-gloss: soft-compress bright baked highlights, a touch of saturation back
    hsv = B.n.new("ShaderNodeHueSaturation")
    B._in(hsv.inputs["Color"], col)
    hsv.inputs["Saturation"].default_value = 1.08
    hsv.inputs["Value"].default_value = 1.0
    bc = B.n.new("ShaderNodeBrightContrast")
    B._in(bc.inputs["Color"], hsv.outputs[0])
    bc.inputs["Contrast"].default_value = -degloss * 0.35
    bc.inputs["Bright"].default_value = -degloss * 0.04
    col = bc.outputs[0]
    looks = None
    if F is not None and eyes is not None:
        col, looks = _eye_layer(B, col, F, eyes)
    # light amount
    diff = B.n.new("ShaderNodeBsdfDiffuse")
    s2r = B.n.new("ShaderNodeShaderToRGB")
    B.l.new(diff.outputs[0], s2r.inputs[0])
    lum = B.n.new("ShaderNodeRGBToBW")
    B.l.new(s2r.outputs["Color"], lum.inputs[0])
    tc = B.n.new("ShaderNodeTexCoord")
    noise = B.n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 45.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 2.5
    rest0 = B.n.new("ShaderNodeAttribute")
    rest0.attribute_type = "GEOMETRY"
    rest0.attribute_name = "rest"
    B.l.new(rest0.outputs["Vector"], noise.inputs["Vector"])
    lit = B.m("SUBTRACT", B.m("MULTIPLY_ADD", noise.outputs["Fac"], brush, lum.outputs[0]), brush / 2)
    ramp = B.n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.07
    cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = 0.2
    cr.elements[1].color = (0.78, 0.74, 0.78, 1)
    e = cr.elements.new(0.32)
    e.color = (1, 1, 1, 1)
    e = cr.elements.new(0.85)
    e.color = (1, 1, 1, 1)
    e = cr.elements.new(0.97)
    e.color = (1.12, 1.08, 1.02, 1)
    B._in(ramp.inputs[0], lit)
    ramp_out = ramp.outputs[0]
    face_m = None
    if F is not None:
        # head: hard painted planes (BES / Arcane) - shadow | half-tone | light with narrow, brush-broken
        # transitions and a warm (not violet) skin shadow
        attr = B.n.new("ShaderNodeAttribute")
        attr.attribute_type = "GEOMETRY"
        attr.attribute_name = "rest"
        hh = F["top"].z - F["chin"].z
        hc = Vector((0, F["eye.L"].y + 0.30 * hh, (F["top"].z + F["chin"].z) / 2 - 0.05 * hh))
        rel = B.n.new("ShaderNodeVectorMath")
        rel.operation = "DIVIDE"
        sub = B.n.new("ShaderNodeVectorMath")
        sub.operation = "SUBTRACT"
        B.l.new(attr.outputs["Vector"], sub.inputs[0])
        sub.inputs[1].default_value = tuple(hc)
        B.l.new(sub.outputs[0], rel.inputs[0])
        rel.inputs[1].default_value = (0.62 * hh, 0.75 * hh, 0.72 * hh)
        ln = B.n.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        B.l.new(rel.outputs[0], ln.inputs[0])
        face_m = B.step(1.0, 0.85, ln.outputs["Value"])
        n2 = B.n.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = 140.0
        n2.inputs["Detail"].default_value = 2.0
        n2.inputs["Distortion"].default_value = 1.2
        B.l.new(attr.outputs["Vector"], n2.inputs["Vector"])
        lit_f = B.m("SUBTRACT", B.m("MULTIPLY_ADD", n2.outputs["Fac"], 0.08, lum.outputs[0]), 0.04)
        fr = B.n.new("ShaderNodeValToRGB")
        c2 = fr.color_ramp
        c2.interpolation = "LINEAR"
        t0, t1 = face_bands
        c2.elements[0].position = t0 - 0.012
        c2.elements[0].color = (*face_shadow, 1)
        c2.elements[1].position = t0 + 0.012
        c2.elements[1].color = (0.80, 0.70, 0.70, 1)
        e = c2.elements.new(t1 - 0.015)
        e.color = (0.82, 0.73, 0.72, 1)
        e = c2.elements.new(t1 + 0.015)
        e.color = (1, 1, 1, 1)
        e = c2.elements.new(0.88)
        e.color = (1, 1, 1, 1)
        e = c2.elements.new(0.94)
        e.color = (1.10, 1.06, 1.0, 1)
        B._in(fr.inputs[0], lit_f)
        ramp_out = B.mix(face_m, ramp_out, fr.outputs[0])
        if getattr(B, "eye_inside", None) is not None:
            # keep the eyes readable inside a shadowed socket
            ramp_out = B.mix(B.m("MULTIPLY", B.eye_inside, 0.55), ramp_out, (0.92, 0.88, 0.88, 1))
    shaded = B.mix(1.0, col, ramp_out, "MULTIPLY")
    # painted surface: fine directional strokes (value) + broad warm/cool temperature drift
    if strokes or warmcool:
        ra = B.n.new("ShaderNodeAttribute")          # rest position: no texture swimming when deformed
        ra.attribute_type = "GEOMETRY"
        ra.attribute_name = "rest"
        sv = B.n.new("ShaderNodeVectorMath")
        sv.operation = "MULTIPLY"
        B.l.new(ra.outputs["Vector"], sv.inputs[0])
        sv.inputs[1].default_value = (1.0, 1.0, 0.25)          # strokes run roughly vertically
        st = B.n.new("ShaderNodeTexNoise")
        st.inputs["Scale"].default_value = 90.0
        st.inputs["Detail"].default_value = 1.0
        st.inputs["Distortion"].default_value = 0.6
        B.l.new(sv.outputs[0], st.inputs["Vector"])
        sval = B.m("ADD", 1.0, B.m("MULTIPLY", B.m("SUBTRACT", st.outputs["Fac"], 0.5), 2 * strokes))
        cmb = B.n.new("ShaderNodeCombineColor")
        for i in range(3):
            B._in(cmb.inputs[i], sval)
        shaded = B.mix(1.0, shaded, cmb.outputs[0], "MULTIPLY")
        wc = B.n.new("ShaderNodeTexNoise")
        wc.inputs["Scale"].default_value = 6.0
        wc.inputs["Detail"].default_value = 2.0
        B.l.new(ra.outputs["Vector"], wc.inputs["Vector"])
        wtc = B.n.new("ShaderNodeValToRGB")
        wtc.color_ramp.elements[0].position = 0.35
        wtc.color_ramp.elements[0].color = (1 - warmcool, 1 - warmcool * 0.3, 1 + warmcool, 1)
        wtc.color_ramp.elements[1].position = 0.65
        wtc.color_ramp.elements[1].color = (1 + warmcool, 1, 1 - warmcool, 1)
        B.l.new(wc.outputs["Fac"], wtc.inputs[0])
        shaded = B.mix(1.0, shaded, wtc.outputs[0], "MULTIPLY")
    # light colour tint (normalised)
    mx = B.m("MAXIMUM", lum.outputs[0], 0.05)
    norm = B.n.new("ShaderNodeMix")
    norm.data_type = "RGBA"
    norm.blend_type = "DIVIDE"
    norm.inputs["Factor"].default_value = 1.0
    B.l.new(s2r.outputs["Color"], norm.inputs["A"])
    B.l.new(mx, norm.inputs["B"])
    tint = B.mix(0.35, shaded, norm.outputs["Result"], "MULTIPLY")
    # AO
    ao = B.n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.08
    aof = B.m("MULTIPLY", B.m("SUBTRACT", 1.0, ao.outputs["AO"]), 0.5)
    ao_col = (*[c * 0.6 for c in shadow], 1)
    if face_m is not None:
        aof = B.m("MULTIPLY", aof, B.m("SUBTRACT", 1.0, B.m("MULTIPLY", face_m, 0.5)))
        ao_col = B.mix(face_m, ao_col, (*[c * 0.7 for c in face_shadow], 1))
    aoc = B.mix(aof, tint, ao_col, "MULTIPLY")
    # rim
    lw = B.n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    rr = B.step(0.55, 0.78, lw.outputs["Facing"])
    rl = B.m("MULTIPLY", B.m("MULTIPLY", rr, lum.outputs[0]), rim_amt * 1.4)
    rimc = B.mix(rl, aoc, (*rim, 1), "SCREEN")
    if face_m is not None:
        # inside of the lips (seen through the opened mouth rip) = inner-mouth colour, tidy and dark
        geo = B.n.new("ShaderNodeNewGeometry")
        rimc = B.mix(B.m("MULTIPLY", geo.outputs["Backfacing"], face_m), rimc, (0.045, 0.014, 0.013, 1))
    em = B.n.new("ShaderNodeEmission")
    B._in(em.inputs["Color"], rimc)
    B.l.new(em.outputs[0], out.inputs[0])
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return m, looks


def store_rest(obj):
    """Per-vertex 'rest' position attribute (procedural eyes/face paint stay glued to the skin)."""
    me = obj.data
    a = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", _co(obj).astype(np.float32).ravel())


# ============================================================================================ test stage
def test_stage(look=True, bg=(0.06, 0.065, 0.075)):
    """Lights/world for low-res verification stills (same key/fill/back as tools/tripo_check.py)."""
    sc = bpy.context.scene
    if look:
        from style import setup_look
        setup_look(sc, test=True)
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 8
    except Exception:
        pass
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    for rot, e, col in (((50, 0, 35), 3.2, (1, 0.86, 0.7)), ((65, 0, -145), 2.4, (0.55, 0.72, 1.0)),
                        ((80, 0, 180), 1.2, (1, 1, 1))):
        ld = bpy.data.lights.new("sun", "SUN")
        ld.energy = e
        ld.color = col
        lo = bpy.data.objects.new("sun", ld)
        sc.collection.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]
    ink_characters(sc)
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def ink_characters(sc, objs=None, min_len=8.0, crease=False):
    """Character ink (Freestyle): dense, deformed Tripo meshes produce crease lines on every triangle fold,
    so characters get their own line set - silhouettes, open borders (hems, lips) and the external contour
    only, short fragments culled - and are excluded from the environment line set(s).
    objs: character objects (default: every object tagged obj['ink_char']).
    Objects tagged obj['ink_face'] (MakeHuman heads: lib/mh_face.py; eyes / teeth / tongue) get their own line
    set with the OUTER contour only - no silhouette lines on nostrils, lips or lids."""
    objs = objs or [o for o in sc.objects if o.get("ink_char")]
    faces = [o for o in sc.objects if o.get("ink_face") is not None]
    if not (objs or faces) or not sc.render.use_freestyle:
        return

    def _coll(name, parent):
        c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
        if c.name not in parent.children:
            parent.children.link(c)
        return c
    coll = _coll("INK_CHARACTERS", sc.collection)          # everything character: excluded from env line sets
    bodies = _coll("INK_BODIES", coll)
    fcoll = _coll("INK_FACES", coll)
    for o in objs:
        if o.get("ink_face") is None and o.name not in bodies.objects:
            bodies.objects.link(o)
    for o in faces:
        if o.name not in fcoll.objects:
            fcoll.objects.link(o)
    vl = sc.view_layers[0]
    fs = vl.freestyle_settings
    for ls in fs.linesets:
        if ls.name not in ("CharInk", "FaceInk"):
            ls.select_by_collection = True
            ls.collection = coll
            ls.collection_negation = "EXCLUSIVE"
    ls = fs.linesets.get("CharInk") or fs.linesets.new("CharInk")
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_by_collection = True
    ls.collection = bodies
    ls.collection_negation = "INCLUSIVE"
    ls.select_silhouette = True
    ls.select_border = False          # Tripo meshes have open eye sockets / hems -> blotches; lips ink via silhouette
    ls.select_external_contour = True
    ls.select_crease = crease
    ls.select_contour = False
    ls.select_suggestive_contour = False
    st = bpy.data.linestyles.get("CharInkStyle") or bpy.data.linestyles.new("CharInkStyle")
    st.color = (0.10, 0.04, 0.03)
    st.thickness = 1.0
    st.alpha = 0.9
    ls.linestyle = st
    st.use_length_min = True
    st.length_min = min_len
    st.use_chaining = True
    st.chaining = "PLAIN"
    if faces:
        fl = fs.linesets.get("FaceInk") or fs.linesets.new("FaceInk")
        fl.select_by_visibility = True
        fl.select_by_edge_types = True
        fl.select_by_collection = True
        fl.collection = fcoll
        fl.collection_negation = "INCLUSIVE"
        for k in ("select_border", "select_crease", "select_contour", "select_suggestive_contour",
                  "select_ridge_valley", "select_material_boundary", "select_edge_mark"):
            setattr(fl, k, False)
        fl.select_external_contour = True
        fl.select_silhouette = True           # jaw / cheek / nose outline; short chains (nostrils, lips) culled
        fst = bpy.data.linestyles.get("FaceInkStyle") or bpy.data.linestyles.new("FaceInkStyle")
        fst.color = st.color
        fst.thickness = 0.9
        fst.alpha = 0.85
        fst.use_chaining = True
        fst.chaining = "PLAIN"
        fst.use_length_min = True
        fst.length_min = max(3 * min_len, 0.06 * sc.render.resolution_y * sc.render.resolution_percentage / 100)
        fl.linestyle = fst


def shoot(sc, cam, path, pos, look_at, lens=85, res=(480, 480)):
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (Vector(look_at) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def face_shots(sc, cam, F, path_prefix, res=(400, 400), views=("front", "34")):
    c = (F["eye.L"] + F["eye.R"]) / 2
    c = Vector((0, c.y, (F["eye.L"].z + F["chin"].z) / 2 + 0.01))
    hh = F["top"].z - F["chin"].z
    out = []
    for v in views:
        if v == "front":
            p = c + Vector((0, -hh * 3.3, 0.1 * hh))
        elif v == "eye":
            c2 = Vector((F["eye.L"].x * 0.5, F["eye.L"].y, F["eye.L"].z - 0.05 * hh))
            out.append(shoot(sc, cam, f"{path_prefix}_{v}.png", c2 + Vector((0.3 * hh, -hh * 1.6, 0.05 * hh)), c2, 85, res))
            continue
        else:
            p = c + Vector((-hh * 1.9, -hh * 2.7, 0.15 * hh))
        out.append(shoot(sc, cam, f"{path_prefix}_{v}.png", p, c, 85, res))
    return out


# ============================================================================================ rig fit
FACE_ROOT = "head"
NO_DEFORM_PREFIX = ("breast", "toe", "jaw", "special", "oris", "tongue", "levator", "eye", "orbicularis",
                    "temporalis", "oculi", "risorius")


def _torso_y(P, z, H, frac=0.62):
    """y of the spine at height z: between front and back of the central slab (spine sits posterior)."""
    s = P[(np.abs(P[:, 2] - z) < 0.01 * H) & (np.abs(P[:, 0]) < 0.06 * H)]
    if len(s) < 5:
        return 0.0
    return float(s[:, 1].min() + frac * (s[:, 1].max() - s[:, 1].min()))


def _similarity(src_o, src_x, src_y, dst_o, dst_x, dst_y):
    """Similarity (R, s) mapping src frame (origin, primary dir, secondary hint) to dst."""
    def frame(x, y):
        x = Vector(x).normalized()
        y = Vector(y) - x * Vector(y).dot(x)
        y.normalize()
        return Matrix((x, y, x.cross(y))).transposed()
    R = frame(dst_x, dst_y) @ frame(src_x, src_y).transposed()
    s = Vector(dst_x).length / max(Vector(src_x).length, 1e-9)
    return lambda p: Vector(dst_o) + (R @ (Vector(p) - Vector(src_o))) * s, R


def hand_frame(P, wrist, tip, H, side):
    """Hand direction, palm normal (pointing to the palm side) and thumb direction from the hand vertices."""
    d = (tip - wrist)
    hl = d.length
    dn = d.normalized()
    rel = P - np.array(wrist)
    along = rel @ np.array(dn)
    perp = np.linalg.norm(rel - np.outer(along, dn), axis=1)
    m = (along > -0.1 * hl) & (along < 1.05 * hl) & (perp < 0.6 * hl)
    Q = rel[m] - (rel[m] @ np.array(dn))[:, None] * np.array(dn)
    C = Q.T @ Q
    w, v = np.linalg.eigh(C)
    normal = Vector(v[:, 0])                     # thinnest axis of the hand = palm normal
    width = Vector(v[:, 2])
    # thumb: the protrusion of the proximal half of the hand; prior = forward (-Y) if unclear
    prox = (along[m] > 0.1 * hl) & (along[m] < 0.6 * hl)
    Qp = Q[prox]
    thumb = width if width.dot(Vector((0, -1, 0))) > 0 else -width
    if len(Qp) > 20:
        ln = np.linalg.norm(Qp, axis=1)
        top = Qp[ln >= np.percentile(ln, 96)]
        td = Vector(top.mean(0))
        td = td - normal * td.dot(normal)
        if td.length > 0.25 * hl * 0.3:
            thumb = width if width.dot(td) > 0 else -width
    # palm faces down/back in T/A pose: make the normal point to the side where the fingers curl
    # (thumb x hand dir sign convention, consistent for both sides)
    pn = dn.cross(thumb) * (1 if side > 0 else -1)
    if pn.dot(normal) < 0:
        normal = -normal
    return dn, normal, thumb, hl


_HANDS = {}          # fit_rig -> replace_hands hand-off (MPFB hand geometry mapped onto the character)
_SKIN = {}           # face skin tone (texture value) from paint_texture, for the replacement hands


def _mpfb_hands(body):
    """Hand (+ forearm stub) geometry of an MPFB body in world space, with its bone weights.
    Returns {S: (P (n,3), faces [(i..)], {group: weights (n,)}, uv (n,2) or None)}."""
    for m in body.modifiers:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    Pw = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    ev.to_mesh_clear()
    for m in body.modifiers:
        m.show_viewport = True
    me = body.data
    names = [g.name for g in body.vertex_groups]
    W = weights_array(body, names)
    gi = {n: i for i, n in enumerate(names)}
    out = {}
    for S in ("L", "R"):
        hand = [gi[n] for n in names if n.endswith("." + S) and n.startswith(("wrist", "finger", "metacarpal"))]
        arm = gi["lowerarm02." + S]
        isbody = W[:, gi["body"]] > 0.5
        wh = W[:, hand].sum(1)
        keep = isbody & ((wh > 0.02) | (W[:, arm] > 0.3))
        # forearm stub: only the part near the wrist
        wr = Pw[keep & (wh > 0.5)].mean(0) if (keep & (wh > 0.5)).any() else None
        idx = np.where(keep)[0]
        remap = -np.ones(len(Pw), dtype=np.int64)
        remap[idx] = np.arange(len(idx))
        faces = []
        for poly in me.polygons:
            vs = list(poly.vertices)
            if all(remap[v] >= 0 for v in vs):
                faces.append([int(remap[v]) for v in vs])
        groups = {n: W[idx, gi[n]] for n in names if n in gi and (n.endswith("." + S) and n.startswith(
            ("wrist", "finger", "metacarpal", "lowerarm")))}
        out[S] = (Pw[idx], faces, groups)
    return out


def fit_rig(obj, L, F, name="rig", hands=None):
    """Create the MPFB default rig (names/hierarchy for lib/mocap.py) and fit it to the landmarks.
    hands: None (fit the rig into the Tripo hands) or an MPFB macro dict (gender/age/muscle/weight):
    the clean MPFB hands are mapped onto the character's hand frame (see replace_hands)."""
    from mpfb_tools import build_human
    macro = {"gender": 1.0, "age": 0.5, "muscle": 0.5, "weight": 0.5}
    if isinstance(hands, dict):
        macro.update({k: v for k, v in hands.items() if k in ("gender", "age", "muscle", "weight", "proportions")})
    body, rig = build_human(name + "_tmp", macro, rig="default")
    _HANDS.clear()
    if hands:
        _HANDS["src"] = _mpfb_hands(body)
    # keep only the armature
    for o in list(bpy.data.objects):
        if o is not rig and o is not obj and o.type == "MESH" and (o.parent is rig or o is body or (o.parent and o.parent is body)):
            bpy.data.objects.remove(o, do_unlink=True)
    rig.name = name
    rig.data.name = name
    bpy.context.view_layer.update()
    mw = rig.matrix_world.copy()
    rig.matrix_world = Matrix.Identity(4)
    old = {b.name: (mw @ b.head_local, mw @ b.tail_local, (mw.to_3x3() @ b.matrix_local.to_3x3()).col[2].normalized())
           for b in rig.data.bones}
    P = _co(obj)
    H = L["H"]
    new = {}
    # ---------------- legs
    for S, sg in (("L", 1), ("R", -1)):
        hip, knee, ank, toe = L["hip." + S], L["knee." + S], L["ankle." + S], L["toe." + S]
        new["upperleg01." + S] = (hip, hip + (knee - hip) * 0.2)
        new["upperleg02." + S] = (hip + (knee - hip) * 0.2, knee)
        new["lowerleg01." + S] = (knee, knee + (ank - knee) * 0.5)
        new["lowerleg02." + S] = (knee + (ank - knee) * 0.5, ank)
        o_ank, o_toe = old["foot." + S][0], old["toe3-1." + S][0]
        o_up = old["lowerleg02." + S][0] - o_ank
        tf, _ = _similarity(o_ank, o_toe - o_ank, o_up, ank, toe - ank, (knee - ank))
        for b in old:
            if b.endswith("." + S) and (b.startswith("foot") or b.startswith("toe")):
                new[b] = (tf(old[b][0]), tf(old[b][1]))
    hipc = (L["hip.L"] + L["hip.R"]) / 2
    hipc.y = _torso_y(P, hipc.z, H, 0.5)
    for S in ("L", "R"):
        new["pelvis." + S] = (hipc, L["hip." + S])
    new["root"] = (hipc + Vector((0, 0.04 * H, -0.006 * H)), hipc)
    # ---------------- spine / neck / head
    sh_z = (L["shoulder.L"].z + L["shoulder.R"].z) / 2
    nb_z = min(L["neck"].z, sh_z + 0.065 * H)
    hh = F["top"].z - F["chin"].z
    head_z = F["nose"].z - 0.03 * hh
    nb = Vector((0, _torso_y(P, nb_z, H, 0.55), nb_z))
    hb = Vector((0, F["jaw"].y - 0.12 * hh, head_z))
    o0, o1 = old["spine05"][0], old["spine01"][1]
    chain = ["spine05", "spine04", "spine03", "spine02", "spine01"]
    zs = [hipc.z]
    for b in chain:
        f = (old[b][1].z - o0.z) / (o1.z - o0.z)
        zs.append(hipc.z + f * (nb.z - hipc.z))
    pts = [hipc] + [Vector((0, _torso_y(P, z, H), z)) for z in zs[1:-1]] + [nb]
    for i, b in enumerate(chain):
        new[b] = (pts[i], pts[i + 1])
    n0, n3 = old["neck01"][0], old["neck03"][1]
    nchain = ["neck01", "neck02", "neck03"]
    npts = [nb]
    for b in nchain[:-1]:
        f = (old[b][1].z - n0.z) / (n3.z - n0.z)
        npts.append(nb.lerp(hb, f))
    npts.append(hb)
    for i, b in enumerate(nchain):
        new[b] = (npts[i], npts[i + 1])
    new["head"] = (hb, Vector((0, hb.y, F["top"].z)))
    # face bones: similarity of the MPFB head (head bone + eye) onto ours
    oh, ot = old["head"][0], old["head"][1]
    oe = (old["eye.L"][0] + Vector((-old["eye.L"][0].x, 0, 0)))
    ne = (F["eye.L"] + F["eye.R"]) / 2 + Vector((0, 0.035 * hh, 0))
    tfh, _ = _similarity(oh, oe - oh, ot - oh, hb, ne - hb, new["head"][1] - hb)
    face = set()
    for b in rig.data.bones:
        if b.parent and _is_under(b, "head") and b.name != "head":
            face.add(b.name)
    for b in face:
        new[b] = (tfh(old[b][0]), tfh(old[b][1]))
    for S, sg in (("L", 1), ("R", -1)):
        e = F["eye." + S] + Vector((0, 0.035 * hh, 0))
        new["eye." + S] = (e, e + Vector((0, -0.03 * hh, 0)))
    # ---------------- arms
    for S, sg in (("L", 1), ("R", -1)):
        sh, el, wr, tip = L["shoulder." + S], L["elbow." + S], L["wrist." + S], L["handtip." + S]
        ch = Vector((sg * 0.12 * abs(sh.x), nb.y - 0.01 * H, sh.z + 0.035 * H))
        ct = Vector((sg * 0.58 * abs(sh.x), nb.y - 0.005 * H, sh.z + 0.03 * H))
        new["clavicle." + S] = (ch, ct)
        new["shoulder01." + S] = (ct, sh)
        new["upperarm01." + S] = (sh, sh + (el - sh) * 0.3)
        new["upperarm02." + S] = (sh + (el - sh) * 0.3, el)
        new["lowerarm01." + S] = (el, el + (wr - el) * 0.5)
        new["lowerarm02." + S] = (el + (wr - el) * 0.5, wr)
        # hand: MPFB hand frame -> ours
        dn, normal, thumb, hl = hand_frame(P, wr, tip, H, sg)
        o_w = old["wrist." + S][0]
        o_tip = old["finger3-3." + S][1]
        o_thumb = old["finger2-1." + S][0] - old["finger5-1." + S][0]
        # map: hand dir -> hand dir; thumb side -> thumb side (secondary)
        o_dir = o_tip - o_w
        hsz = hands.get("size", 1.0) if isinstance(hands, dict) else 1.0
        tf, R = _similarity(o_w, o_dir, o_thumb, wr, dn * hl * hsz, thumb)
        gth = hands.get("girth", 1.12) if isinstance(hands, dict) else 1.0      # stylised: a bit chunkier than MPFB
        if gth != 1.0:
            tf0 = tf

            def tf(p, tf0=tf0, wr=Vector(wr), dn=dn.normalized(), g=gth):
                q = tf0(p) - wr
                al = q.dot(dn)
                return wr + dn * al + (q - dn * al) * g
        for b in old:
            if b.endswith("." + S) and (b.startswith("finger") or b.startswith("metacarpal") or b.startswith("wrist")):
                new[b] = (tf(old[b][0]), tf(old[b][1]))
        new["wrist." + S] = (wr, tf(old["wrist." + S][1]))
        if hands:
            Ph, fh, gh = _HANDS["src"][S]
            _HANDS[S] = (np.array([tuple(tf(Vector(p))) for p in Ph]), fh, gh, dict(wr=wr, dn=dn, hl=hl))
        else:
            _fit_fingers(P, H, S, wr, dn, normal, thumb, hl, old, new)
    # ---------------- breast (non deform) ride the chest
    for S in ("L", "R"):
        b = "breast." + S
        d = old[b][0] - old["spine02"][1]
        new[b] = (new["spine02"][1] + d * (H / 1.75), new["spine02"][1] + (old[b][1] - old["spine02"][1]) * (H / 1.75))
    # ---------------- write edit bones, keeping roll consistent (rotate the old z axis with the bone)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for b in eb:
        b.use_connect = False
    for b in eb:
        if b.name not in new:
            continue
        h, t = new[b.name]
        oh_, ot_, oz = old[b.name]
        od = (ot_ - oh_).normalized()
        nd = (Vector(t) - Vector(h))
        if nd.length < 1e-5:
            nd = od * 0.01
            t = Vector(h) + nd
        q = od.rotation_difference(nd.normalized())
        b.head = Vector(h)
        b.tail = Vector(t)
        b.align_roll(q @ oz)
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in rig.data.bones:
        if b.name.startswith(NO_DEFORM_PREFIX):
            b.use_deform = False
    return rig


def _fit_fingers(P, H, S, wr, dn, normal, thumb, hl, old, new):
    """Re-place the four finger chains inside the actual fingers: knuckle line where the hand
    cross-section splits into separate fingers, one chain per finger blob (index..pinky from the thumb
    side), phalanx proportions from MPFB. Leaves the similarity fit if fingers are fused (mittens)."""
    rel = P - np.array(wr)
    a = rel @ np.array(dn)
    w = rel @ np.array(thumb.normalized())
    nn = rel @ np.array(normal.normalized())
    lat = np.sqrt(w ** 2 + nn ** 2)
    hand = (a > 0) & (a < 1.1 * hl) & (lat < 0.6 * hl)
    gap = 0.0011 * H
    binw = 0.0016 * H

    def fingers_at(t):
        """Finger blobs across the hand at distance t: thickness profile over the width axis, split at
        valleys (between fingers the hand is thin or empty)."""
        m = hand & (np.abs(a - t) < 0.005 * H)
        if m.sum() < 10:
            return []
        ws, ns = w[m], nn[m]
        b0 = np.floor(ws.min() / binw)
        idx = (np.floor(ws / binw) - b0).astype(int)
        nb = idx.max() + 1
        th = np.zeros(nb)
        for i in range(nb):
            sel = ns[idx == i]
            th[i] = (sel.max() - sel.min()) if len(sel) > 1 else 0.0
        th = np.convolve(th, [0.25, 0.5, 0.25], "same")
        thr = 0.55 * np.percentile(th[th > 0], 80) if (th > 0).any() else 0
        on = th > thr
        out, i = [], 0
        while i < nb:
            if on[i]:
                j = i
                while j + 1 < nb and on[j + 1]:
                    j += 1
                if j - i >= 1:
                    out.append(((b0 + i) * binw, (b0 + j + 1) * binw))
                i = j + 1
            else:
                i += 1
        return out
    knuck = None
    for t in np.linspace(0.3, 0.85, 23) * hl:
        if len(fingers_at(t)) >= 4:
            knuck = t
            break
    if knuck is None:
        print("fingers", S, ": fused - keeping the similarity fit")
        return
    t2 = knuck + 0.2 * (hl - knuck)
    iv = fingers_at(t2)
    if len(iv) < 4:
        iv = fingers_at(knuck)
    iv = sorted(iv, key=lambda x: -x[0])          # thumb side (+w) first
    if len(iv) > 4:
        # keep the 4 neighbouring blobs furthest from the thumb side if the thumb is in the slice
        iv = iv[-4:]
    if len(iv) < 4:
        return
    for k, fi in enumerate((2, 3, 4, 5)):
        lo, hi = iv[k]
        wc = (lo + hi) / 2
        band = hand & (np.abs(w - wc) < (hi - lo) / 2 + gap) & (a > knuck - 0.05 * hl)
        if band.sum() < 5:
            continue
        nc = float(np.median(nn[band & (np.abs(a - t2) < 0.01 * H)])) if (band & (np.abs(a - t2) < 0.01 * H)).any() else 0.0
        tip_a = float(np.percentile(a[band], 99))
        base = Vector(wr) + dn * knuck + thumb.normalized() * wc + normal.normalized() * nc
        tipp = Vector(wr) + dn * tip_a + thumb.normalized() * wc + normal.normalized() * nc
        names = [f"finger{fi}-{j}.{S}" for j in (1, 2, 3)]
        ol = [(old[n][1] - old[n][0]).length for n in names]
        tot = sum(ol)
        pts = [base]
        for l in ol:
            pts.append(pts[-1] + (tipp - base) * (l / tot))
        for j, n in enumerate(names):
            new[n] = (pts[j], pts[j + 1])
        mc = f"metacarpal{fi - 1}.{S}"
        if mc in new:
            new[mc] = (new[mc][0], base)
    print("fingers", S, ": knuckles at", round(knuck / hl, 2), "of the hand")


def _is_under(b, name):
    p = b.parent
    while p:
        if p.name == name:
            return True
        p = p.parent
    return False


# ============================================================================================ skinning
def _deform_bones(rig):
    return [b.name for b in rig.data.bones if b.use_deform]


def weights_array(obj, names):
    """(N, len(names)) weight matrix from vertex groups."""
    W = np.zeros((len(obj.data.vertices), len(names)))
    gi = {obj.vertex_groups[n].index: j for j, n in enumerate(names) if n in obj.vertex_groups}
    for v in obj.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] = g.weight
    return W


def set_weights(obj, names, W, limit=4, eps=1e-3):
    for vg in list(obj.vertex_groups):
        obj.vertex_groups.remove(vg)
    groups = [obj.vertex_groups.new(name=n) for n in names]
    if limit:
        idx = np.argsort(-W, axis=1)[:, limit:]
        np.put_along_axis(W, idx, 0, axis=1)
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    for j, g in enumerate(groups):
        col = W[:, j]
        nz = np.where(col > eps)[0]
        # group by weight value is slow; add one by one in chunks of identical weights
        for i in nz:
            g.add([int(i)], float(col[i]), "REPLACE")


def smooth_weights(obj, W, iters=4, amt=0.5, mask=None, E=None):
    E = edges_array(obj) if E is None else E
    n = len(W)
    deg = np.bincount(E.ravel(), minlength=n).astype(np.float64)
    deg[deg == 0] = 1
    m = np.full(n, amt) if mask is None else mask * amt
    for _ in range(iters):
        acc = np.zeros_like(W)
        np.add.at(acc, E[:, 0], W[E[:, 1]])
        np.add.at(acc, E[:, 1], W[E[:, 0]])
        W = W + (acc / deg[:, None] - W) * m[:, None]
    return W


def _bone_segments(rig, names):
    return [(rig.data.bones[n].head_local.copy(), rig.data.bones[n].tail_local.copy()) for n in names]


def hand_region(obj, P, wr, dn, hl, start=-0.25, reach=1.9, E=None):
    """Vertices of the hand itself: mesh-connected component(s) grown from the hand axis, limited to the
    part past `start` hand lengths from the wrist and within `reach` hand lengths of it. Garment pieces that
    merely touch the hand (coat hems, capes) are not connected through edges, so they are excluded."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    E = edges_array(obj) if E is None else E
    wr, dn = np.asarray(wr, float), np.asarray(dn, float)
    rel = P - wr
    al = rel @ dn
    ok = (al > start * hl) & (np.linalg.norm(rel, axis=1) < reach * hl)
    e = E[ok[E[:, 0]] & ok[E[:, 1]]]
    n = len(P)
    g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    seeds = set()
    cand = np.where(ok)[0]
    if len(cand) == 0:
        return np.zeros(n, bool)
    for f in (0.15, 0.35, 0.55, 0.75):
        q = wr + dn * f * hl
        i = cand[np.argmin(np.linalg.norm(P[cand] - q, axis=1))]
        if np.linalg.norm(P[i] - q) < 0.5 * hl:
            seeds.add(lab[i])
    return ok & np.isin(lab, list(seeds))


def skin(obj, rig, L, voxel=0.006, robe=False, hand_r=1.25):
    """Bone-heat weights on a voxel-remeshed (manifold) proxy -> Data Transfer -> smoothing. Hands get
    bone-segment-distance weights (fingers are often fused in the proxy). Optional robe/skirt blend."""
    H = L["H"]
    sc = bpy.context.scene
    proxy = obj.copy()
    proxy.data = obj.data.copy()
    proxy.name = obj.name + "_proxy"
    sc.collection.objects.link(proxy)
    proxy.data.remesh_voxel_size = voxel
    with bpy.context.temp_override(object=proxy, active_object=proxy, selected_objects=[proxy]):
        bpy.ops.object.voxel_remesh()
    print("proxy verts", len(proxy.data.vertices))
    for o in sc.objects:
        o.select_set(False)
    proxy.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    names = _deform_bones(rig)
    Wp = weights_array(proxy, names)
    empty = (Wp.sum(1) < 1e-6).mean()
    print("proxy unweighted fraction", round(float(empty), 3))
    # transfer to the real mesh: nearest proxy surface point, barycentric
    Pp = _co(proxy)
    P = _co(obj)
    me = proxy.data
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    bvh = BVHTree.FromPolygons([tuple(p) for p in Pp], [tuple(t) for t in tri])
    W = np.zeros((len(P), len(names)))
    for i, p in enumerate(P):
        loc, nrm, fi, dist = bvh.find_nearest(Vector(p))
        if fi is None:
            continue
        a, b, c = Pp[tri[fi]]
        bc = _bary(np.array(loc), a, b, c)
        W[i] = bc[0] * Wp[tri[fi][0]] + bc[1] * Wp[tri[fi][1]] + bc[2] * Wp[tri[fi][2]]
    bpy.data.objects.remove(proxy, do_unlink=True)
    E = edges_array(obj)
    # unweighted (no heat solution) -> nearest bone segment
    segs = _bone_segments(rig, names)
    D = np.stack([_seg_dist(P, a, b) for a, b in segs], 1)
    miss = W.sum(1) < 1e-4
    if miss.any():
        W[miss] = _dist_weights(D[miss], power=6)
    # ---- hands: distance weights among the hand bones, blended in from the wrist
    for S in ("L", "R"):
        hb = [j for j, n in enumerate(names) if n.endswith("." + S) and n.startswith(("finger", "metacarpal", "wrist"))]
        wr = rig.data.bones["wrist." + S].head_local
        tip = L["handtip." + S]
        hl = (tip - wr).length
        dw = np.linalg.norm(P - np.array(wr), axis=1)
        fore = np.array(L["elbow." + S] - wr).astype(float)
        fore /= np.linalg.norm(fore)
        along = (P - np.array(wr)) @ fore           # >0 toward the elbow
        hdn = np.array((tip - wr).normalized())
        region = hand_region(obj, P, wr, hdn, hl, E=E) & (dw < hand_r * 1.6 * hl)
        blend = _smoothstep(0.25 * hl, -0.05 * hl, along) * region
        Wh = np.zeros_like(W)
        Wh[:, hb] = _dist_weights(D[:, hb], power=5)
        W = W * (1 - blend[:, None]) + Wh * blend[:, None]
        # anything that is not the hand/forearm (coat hems, capes touching the hand in the voxel proxy)
        # loses hand/forearm weights
        fa = [j for j, n in enumerate(names) if n.endswith("." + S) and n.startswith(("finger", "metacarpal", "wrist", "lowerarm"))]
        el = np.array(L["elbow." + S])
        dfa = _seg_dist(P, el, np.array(wr))
        flen = np.linalg.norm(el - np.array(wr))
        fm = (along > 0.3 * flen) & (along < 0.8 * flen) & (dfa < 0.08 * H)
        rfa = np.percentile(dfa[fm], 20) if fm.sum() > 10 else 0.02 * H
        near_arm = region | (dfa < max(2.2 * rfa, 0.035 * H))
        strip = ~near_arm & (W[:, fa].sum(1) > 1e-4)
        if strip.any():
            Wsave = W[strip].copy()
            W[np.ix_(strip, fa)] = 0
            empty = W[strip].sum(1) < 1e-4
            if empty.any():
                rows = np.where(strip)[0][empty]
                other = [j for j in range(len(names)) if j not in fa]
                W[np.ix_(rows, other)] = _dist_weights(D[np.ix_(rows, other)], power=6)
            print("hand/forearm weights stripped from", int(strip.sum()), "non-arm vertices", S)
        # forearm twist: share between lowerarm01/02 kept from heat
    # ---- robe / long skirt: below the crotch and away from the legs -> smooth L/R leg blend
    if robe:
        cz = L["crotch_z"].z
        legs = [j for j, n in enumerate(names) if n.startswith(("upperleg", "lowerleg", "foot"))]
        dleg = D[:, legs].min(1)
        rl = 0.055 * H
        rm = _smoothstep(rl, 2.2 * rl, dleg) * _smoothstep(cz + 0.05 * H, cz - 0.05 * H, P[:, 2])
        hx = abs(L["hip.L"].x)
        wl = _smoothstep(-1.2 * hx, 1.2 * hx, P[:, 0])
        Wr = np.zeros_like(W)
        j = {n: i for i, n in enumerate(names)}
        down = np.clip((cz - P[:, 2]) / max(cz - L["knee.L"].z, 1e-3), 0, 1.6)   # 0 at crotch, 1 at knee
        for S, ws in (("L", wl), ("R", 1 - wl)):
            Wr[:, j["upperleg01." + S]] += ws * np.clip(0.7 - 0.5 * down, 0.1, 1)
            Wr[:, j["upperleg02." + S]] += ws * np.clip(0.2 + 0.4 * down, 0, 0.6)
            Wr[:, j["lowerleg01." + S]] += ws * np.clip(0.4 * (down - 0.8), 0, 0.3)
        Wr[:, j["spine05"]] += 0.25 * (1 - _smoothstep(0, 1, down))
        Wr /= np.maximum(Wr.sum(1, keepdims=True), 1e-9)
        W = W * (1 - rm[:, None]) + Wr * rm[:, None]
        W = smooth_weights(obj, W, 10, 0.5, rm, E)
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    W = smooth_weights(obj, W, 3, 0.5, None, E)
    set_weights(obj, names, W, limit=4)
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    obj.parent = rig
    return W, names


def replace_hands(obj, rig, L, cfg=None):
    """Swap the Tripo hands for the clean MPFB hands mapped by fit_rig(hands=...): Tripo vertices past the
    cut are deleted, the MPFB hand (with a short forearm stub, radially fitted to the Tripo wrist so bare
    wrists close up) is subdivided once, coloured with the Tripo hand/glove colour (painted material) and
    joined in with its own MPFB finger weights. cfg: dict(cut=0.08 (hand lengths past the wrist),
    color=(r,g,b) override)."""
    if "L" not in _HANDS:
        return
    cfg = cfg if isinstance(cfg, dict) else {}
    img = base_image(obj)
    P = _co(obj)
    rgb = vertex_rgb(obj, img) if img is not None else None
    me = obj.data
    kill = np.zeros(len(P), bool)
    parts = []
    for S in ("L", "R"):
        Ph, faces, groups, fr = _HANDS[S]
        wr, dn, hl = np.array(fr["wr"]), np.array(fr["dn"]), fr["hl"]
        cut = cfg.get("cut", -0.05) * hl
        rel = P - wr
        al = rel @ dn
        rad = np.linalg.norm(rel - np.outer(al, dn), axis=1)
        handv = hand_region(obj, P, wr, dn, hl, start=cut / hl)
        col = cfg.get("color", "skin")
        if col == "sample" and rgb is not None:            # gloves / gauntlets: the Tripo hand colour
            sel = handv & (al > 0.2 * hl)
            col = tuple(np.median(rgb[sel], 0)) if sel.sum() > 5 else (0.3, 0.3, 0.3)
        elif col == "skin":
            col = tuple(_SKIN.get("rgb", (0.75, 0.55, 0.45)))
        kill |= handv
        # radius of the Tripo arm at the cut (just inside it)
        # opening of the sleeve / cuff / wrist at the cut (everything around the axis there)
        ring = (np.abs(al - (cut - 0.03 * hl)) < 0.04 * hl) & (rad < 0.8 * hl)
        r_t = float(np.percentile(rad[ring], 30)) if ring.sum() > 5 else None
        relh = Ph - wr
        alh = relh @ dn
        perp = relh - np.outer(alh, dn)
        radh = np.linalg.norm(perp, axis=1)
        ringh = np.abs(alh - (cut - 0.04 * hl)) < 0.04 * hl
        r_m = float(np.percentile(radh[ringh], 75)) if ringh.sum() > 5 else None
        Q = Ph.copy()
        if r_t and r_m:
            f = float(np.clip(r_t / r_m - 1.0, -0.25, cfg.get("fill", 0.8)))
            w = _smoothstep(cut + 0.40 * hl, cut + 0.05 * hl, alh)
            Q = Ph + perp * (f * w)[:, None]
        keepv = alh > cut - 0.30 * hl                 # forearm stub tucked into the sleeve / wrist
        parts.append((S, Q, faces, groups, keepv, col))
    cm = tuple(np.mean([p[5][:3] for p in parts], 0))
    parts = [p[:5] + (cm,) for p in parts]
    # delete the Tripo hands
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(kill)[0]], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    objs = []
    for S, Q, faces, groups, keepv, col in parts:
        idx = np.where(keepv)[0]
        remap = -np.ones(len(Q), dtype=np.int64)
        remap[idx] = np.arange(len(idx))
        fl = [[int(remap[v]) for v in f] for f in faces if all(remap[v] >= 0 for v in f)]
        hm = bpy.data.meshes.new(f"{obj.name}_hand.{S}")
        hm.from_pydata([tuple(q) for q in Q[idx]], [], fl)
        hm.update()
        ho = bpy.data.objects.new(f"{obj.name}_hand.{S}", hm)
        bpy.context.scene.collection.objects.link(ho)
        for gname, wv in groups.items():
            g = ho.vertex_groups.new(name=gname)
            for j, i in enumerate(idx):
                if wv[i] > 1e-3:
                    g.add([j], float(wv[i]), "REPLACE")
        for p in hm.polygons:
            p.use_smooth = True
        sd = ho.modifiers.new("sub", "SUBSURF")
        sd.levels = 1
        with bpy.context.temp_override(object=ho, active_object=ho):
            bpy.ops.object.modifier_apply(modifier="sub")
        hm.uv_layers.new(name=me.uv_layers.active.name if me.uv_layers.active else "UVMap")
        im = bpy.data.images.new(f"{obj.name}_hand_col", 4, 4)
        im.pixels.foreach_set(np.tile(np.array((*col[:3], 1.0), dtype=np.float32), 16))
        im.pack()
        hmat, _ = painted_material(ho, im, name=f"{obj.name}_hand")
        objs.append(ho)
    # join (vertex groups merge by name; the hands get material slot 1)
    with bpy.context.temp_override(active_object=obj, selected_editable_objects=[obj] + objs):
        bpy.ops.object.join()
    store_rest(obj)
    print("hands replaced (MPFB), colour", [tuple(round(c, 2) for c in p[5][:3]) for p in parts])


def _bary(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
    d20, d21 = v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-18:
        return np.array((1.0, 0, 0))
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    return np.clip(np.array((1 - v - w, v, w)), 0, 1)


def _dist_weights(D, power=4):
    w = 1.0 / np.maximum(D, 1e-4) ** power
    return w / w.sum(1, keepdims=True)


# ============================================================================================ face rig
def mouth_rip(obj, F):
    """Cut the lips apart along the painted lip line: shortest edge path corner->corner that hugs the line,
    snapped onto it, then split (corners stay joined). Returns per-vertex 'lower lip side' flags."""
    import heapq
    P = _co(obj)
    hh = F["top"].z - F["chin"].z
    xs, zs = F["_mouthline"]
    mz = F["mouth"].z
    mw = F["mouth_w"]
    # finer triangles around the lips first, so the cut can follow the line closely
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    zone = lambda v: abs(v.co.x) < mw * 1.5 and abs(v.co.z - mz) < 0.06 * hh and v.co.y < F["mouth"].y + 0.08 * hh
    ed = [e for e in bm.edges if zone(e.verts[0]) and zone(e.verts[1])]
    bmesh.ops.subdivide_edges(bm, edges=ed, cuts=2, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    P = _co(obj)

    def line_z(x):
        z = np.interp(x, xs, zs) if len(xs) > 3 else np.full_like(x, mz)
        return mz + np.clip(z - mz, -0.01 * hh, 0.01 * hh) * 0.5     # mostly straight, keep a hint
    E = edges_array(obj)
    yc = max(F["mouth.L"].y, F["mouth.R"].y, F["mouth"].y)
    # front surface only: in front of the corners (+ margin), within the lip zone
    front = P[:, 1] < yc + 0.03 * hh
    near = front & (np.abs(P[:, 0]) < mw * 1.15) & (np.abs(P[:, 2] - mz) < 0.06 * hh)
    ok = near[E[:, 0]] & near[E[:, 1]]
    adj = {}
    for (a, b) in E[ok]:
        mid = (P[a] + P[b]) / 2
        dev = abs(mid[2] - line_z(np.array([mid[0]]))[0]) / (0.01 * hh)
        c = np.linalg.norm(P[a] - P[b]) * (1 + 6 * dev * dev)
        adj.setdefault(a, []).append((b, c))
        adj.setdefault(b, []).append((a, c))

    def nearest(pt):
        cand = np.where(near)[0]
        return int(cand[np.argmin(np.linalg.norm(P[cand] - np.array(pt), axis=1))])
    cL = Vector((mw, F["mouth.L"].y, line_z(np.array([mw]))[0]))
    cR = Vector((-mw, F["mouth.R"].y, line_z(np.array([-mw]))[0]))
    s, t = nearest(cR), nearest(cL)
    dist = {s: 0.0}
    prev = {}
    pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            break
        if d > dist.get(u, 1e9):
            continue
        for v, c in adj.get(u, []):
            nd = d + c
            if nd < dist.get(v, 1e9):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    path = [t]
    while path[-1] != s:
        path.append(prev[path[-1]])
    path = path[::-1]
    # snap the inner path vertices onto the line (small vertical moves) and smooth along x
    for v in path[1:-1]:
        P[v, 2] = line_z(np.array([P[v, 0]]))[0]
    _set_co(obj, P)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    edges = []
    for a, b in zip(path[:-1], path[1:]):
        e = bm.edges.get((bm.verts[a], bm.verts[b]))
        if e:
            edges.append(e)
    bmesh.ops.split_edges(bm, edges=edges)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    # lower-lip flags: vertices whose faces lie below the line near the mouth
    P = _co(obj)
    me = obj.data
    n = len(P)
    acc = np.zeros(n)
    cnt = np.zeros(n)
    for poly in me.polygons:
        c = np.mean(P[list(poly.vertices)], 0)
        below = 1.0 if c[2] < line_z(np.array([c[0]]))[0] else 0.0
        for v in poly.vertices:
            acc[v] += below
            cnt[v] += 1
    lower = acc / np.maximum(cnt, 1)
    F["_rip"] = path
    F["_line_z"] = line_z
    a = me.attributes.get("lower_lip") or me.attributes.new("lower_lip", "FLOAT", "POINT")
    a.data.foreach_set("value", lower.astype(np.float32))
    print("mouth rip: path", len(path), "verts, x from", round(P[path[0], 0], 4), "to", round(P[path[-1], 0], 4), "mw", round(mw, 4))
    return lower


def vertex_rgb(obj, img):
    """Per-vertex texture colour (mean over the vertex's loops, nearest texel)."""
    me = obj.data
    A = image_array(img)
    h, w = A.shape[:2]
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lv = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    px = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
    py = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)
    c = A[py, px, :3]
    n = len(me.vertices)
    acc = np.zeros((n, 3))
    np.add.at(acc, lv, c)
    cnt = np.bincount(lv, minlength=n)[:, None]
    return acc / np.maximum(cnt, 1)


def beard_mask(obj, F, img, cfg=None):
    """Soft 0..1 mask of facial hair (beard + moustache): hair-coloured vertices (far from the skin tone)
    in the lower face, in front of the neck. cfg: dict(thr=0.16, x=0.55 (head heights), down=0.9)."""
    cfg = cfg if isinstance(cfg, dict) else {}
    P = _co(obj)
    hh = F["top"].z - F["chin"].z
    rgb = vertex_rgb(obj, img)
    e = F["eye.L"]
    # skin reference: cheeks under the eyes
    sk = (np.abs(np.abs(P[:, 0]) - e.x) < 1.2 * F["eye_w"]) & (P[:, 2] < e.z - 2.0 * F["eye_h"]) \
        & (P[:, 2] > e.z - 5.0 * F["eye_h"]) & (P[:, 1] < e.y + 0.05 * hh)
    skin = np.median(rgb[sk], 0) if sk.sum() > 10 else np.array((0.8, 0.6, 0.5))
    d = np.linalg.norm(rgb - skin, axis=1)
    hair = _smoothstep(cfg.get("thr", 0.16) * 0.6, cfg.get("thr", 0.16), d)
    reg = (P[:, 2] < F["nose"].z - 0.02 * hh) & (P[:, 2] > F["chin"].z - cfg.get("down", 0.9) * hh) \
        & (np.abs(P[:, 0]) < cfg.get("x", 0.55) * hh) & (P[:, 1] < F["jaw"].y + 0.02 * hh)
    m = hair * reg
    # clean up: smooth over the mesh (fills specks, softens the border)
    E = edges_array(obj)
    m = smooth_weights(obj, m[:, None], 4, 0.5, None, E)[:, 0]
    return np.clip(m * 1.3, 0, 1)


def _jaw_weight(P, F, lower, beard=None):
    hh = F["top"].z - F["chin"].z
    mz = F["mouth"].z
    mw = F["mouth_w"]
    lz = F["_line_z"](P[:, 0])
    # below the lip line (topological flag near the seam), softening beyond the corners
    corner = _smoothstep(mw * 0.9, mw * 1.9, np.abs(P[:, 0]))
    near_seam = (np.abs(P[:, 2] - lz) < 0.012 * hh) & (np.abs(P[:, 0]) < mw * 1.05)
    geo = _smoothstep(lz + 0.012 * hh * (0.3 + 2 * corner), lz - 0.03 * hh * (0.3 + 2 * corner), P[:, 2])
    side = np.where(near_seam, lower, geo)
    side = side * (1 - 0.5 * corner) + 0.5 * corner * geo
    # lens-shaped opening: the lower lip follows the jaw fully at the centre, less toward the corners
    lens = 0.04 + 0.96 * np.cos(np.clip(np.abs(P[:, 0]) / (mw * 1.0), 0, 1) * math.pi / 2) ** 0.7
    lipzone = _smoothstep(0.06 * hh, 0.0, np.abs(P[:, 2] - lz))
    side = side * (1 - lipzone * (1 - lens))
    c = np.array((0.0, F["mouth"].y + 0.16 * hh, F["chin"].z + 0.02 * hh))
    reg = ellip_w(P, c, np.array((0.52, 0.42, 0.34)) * hh, 0.6)
    behind = _smoothstep(F["jaw"].y + 0.05 * hh, F["jaw"].y - 0.12 * hh, P[:, 1])
    if beard is not None:
        # a beard hangs from the jaw: no vertical limit below the chin, lateral falloff toward the ears
        lat = _smoothstep(0.50 * hh, 0.22 * hh, np.abs(P[:, 0]))
        low = _smoothstep(F["mouth"].z - 0.02 * hh, F["mouth"].z - 0.10 * hh, P[:, 2])
        reg = np.maximum(reg, beard * lat * np.maximum(low, side))
    return np.clip(side * reg * behind * 1.15, 0, 1)


def _eye_frame(F, E, sg):
    e = F["eye.L"]
    ew, eh = F["eye_w"], F["eye_h"]
    a = E.get("w", 0.85) * ew
    bt = E.get("h_top", 0.62) * eh
    bb = E.get("h_bot", 0.42) * eh
    cx = e.x + E.get("dx", 0.0) * ew
    cz = e.z + E.get("dz", 0.0) * eh
    tilt = math.radians(E.get("tilt", 6.0))
    return a, bt, bb, cx, cz, tilt, E.get("skew", 0.18)


def blink_delta(P, F, E, sg, amount=1.0, lower_raise=0.10):
    """Squash the eye opening toward the lower lid (closed surface 'blink'): returns delta array."""
    a, bt, bb, cx, cz, tilt, skew = _eye_frame(F, E, sg)
    hh = F["top"].z - F["chin"].z
    x = P[:, 0] * sg
    u0, v0 = x - cx, P[:, 2] - cz
    ct, st = math.cos(tilt), math.sin(tilt)
    u = u0 * ct + v0 * st
    v = v0 * ct - u0 * st
    t = u / a
    q = np.clip(1 - t * t, 0, 1)
    up = bt * q ** 0.75 * (1 - skew * t)
    lo = -bb * q ** 0.9
    band_u = 1.25 * bt + 0.6 * bt * q
    band_l = 0.9 * bb
    U = up + band_u
    Lb = lo - band_l
    Lp = lo + lower_raise * (up - lo) * amount
    Tp = up + (Lp + 0.012 * (up - lo) - up) * amount
    vn = v.copy()
    m1 = (v >= Lb) & (v < lo)
    vn[m1] = Lb[m1] + (v[m1] - Lb[m1]) * (Lp[m1] - Lb[m1]) / np.maximum(lo[m1] - Lb[m1], 1e-9)
    m2 = (v >= lo) & (v < up)
    vn[m2] = Lp[m2] + (v[m2] - lo[m2]) * (Tp[m2] - Lp[m2]) / np.maximum(up[m2] - lo[m2], 1e-9)
    m3 = (v >= up) & (v < U)
    vn[m3] = Tp[m3] + (v[m3] - up[m3]) * (U[m3] - Tp[m3]) / np.maximum(U[m3] - up[m3], 1e-9)
    fade = _smoothstep(1.45, 1.0, np.abs(t))
    front = (P[:, 1] < F["eye.L"].y + 0.12 * hh) & (np.abs(u) < 1.5 * a)
    dv = (vn - v) * fade * front
    # back to xyz (only along the rotated v axis)
    d = np.zeros_like(P)
    d[:, 0] = -st * dv * sg
    d[:, 2] = ct * dv
    # lid rides over the eyeball: push slightly forward where it moved
    d[:, 1] = -np.abs(dv) * 0.25
    return d


def _move(P, c, r, mv, power=1.0):
    w = ellip_w(P, c, r, power)
    return w[:, None] * np.array(mv)


def face_shapes(obj, F, E, lower, simple=False):
    """Face shape-key deltas (rest space), built in face-feature coordinates so the shapes are clean
    curves (animated-film style) rather than blobs. Returns {name: delta (N,3)}.
    Brows: profile along the brow (inner -> outer) x vertical band (lid line .. forehead).
    Mouth: X = x / mouth half width, dZ = height above the lip line; upper and lower lip get the SAME vertical
    move in smile/frown so the seam stays closed and the lip line becomes a clean U / arch."""
    P = _co(obj)
    hh = F["top"].z - F["chin"].z
    k = hh  # unit
    D = {}
    N = len(P)
    mid = F["_line_z"](P[:, 0])
    up_side = np.where(np.abs(P[:, 2] - mid) < 0.012 * k, 1 - lower, (P[:, 2] > mid).astype(float))
    lo_side = 1 - up_side
    front = _smoothstep(F["mouth"].y + 0.30 * k, F["mouth"].y + 0.10 * k, P[:, 1])
    ffront = _smoothstep(F["eye.L"].y + 0.22 * k, F["eye.L"].y + 0.08 * k, P[:, 1])
    mw = F["mouth_w"]
    X = P[:, 0] / max(mw, 1e-6)
    aX = np.abs(X)
    dZ = P[:, 2] - mid
    e = F["eye.L"]
    ew, eh = F["eye_w"], F["eye_h"]
    a_, bt, bb, cx, cz, tilt, skew = _eye_frame(F, E or {}, 1)
    for S, sg in (("L", 1), ("R", -1)):
        side = _smoothstep(-0.004 * k, 0.004 * k, P[:, 0] * sg)
        D["blink_" + S] = blink_delta(P, F, E, sg) * (P[:, 0:1] * sg > -0.01 * k)
        # ---------------- brows
        b = F["brow." + S]
        bw = max(F.get("brow_w", 0.12 * k), 1.2 * ew)
        u = (P[:, 0] * sg - abs(b.x)) / bw                       # -1 inner end .. +1 outer end
        lid_top = cz + 1.1 * bt                                  # nothing below the upper lid moves
        vb = np.where(P[:, 2] < b.z, _smoothstep(lid_top, b.z - 0.01 * k, P[:, 2]),
                      _smoothstep(b.z + 0.20 * k, b.z + 0.02 * k, P[:, 2]))
        hb = _smoothstep(1.9, 1.15, np.abs(u))
        inner = _smoothstep(0.7, -0.9, u)
        outer = _smoothstep(-0.2, 1.0, u)
        wb = (vb * hb * ffront * side)
        wg = np.zeros(N)          # the brow band already reaches the centre line (side masks blend)
        inner_x = inner * _smoothstep(0.0, max(abs(b.x) - 0.5 * bw, 0.3 * bw), np.abs(P[:, 0]))   # no crossing at x=0
        D["brow_up_" + S] = (wb * (1.0 - 0.15 * outer) + wg * 0.6)[:, None] * np.array((0, -0.004 * k, 0.065 * k))
        dz = -0.075 * k * inner + 0.022 * k * outer
        D["brow_furrow_" + S] = (wb[:, None] * np.stack([-sg * 0.026 * k * inner_x, -0.012 * k * inner, dz], 1)
                                 + wg[:, None] * np.array((-sg * 0.012 * k, -0.008 * k, -0.045 * k)))
        dz = 0.07 * k * inner - 0.028 * k * outer
        D["brow_sad_" + S] = (wb[:, None] * np.stack([-sg * 0.012 * k * inner_x, -0.004 * k * inner, dz], 1)
                              + wg[:, None] * np.array((-sg * 0.004 * k, 0, 0.035 * k)))
        # ---------------- mouth corners (smile / frown) - parabola in X: centre 0, corner 1, beyond: cheek
        Xs = np.clip(X * sg, 0, None)
        prof = np.where(Xs < 1.0, Xs ** 2, 1.0 + 0.6 * (Xs - 1.0))
        prof = prof * _smoothstep(3.2, 1.6, Xs)
        vz = _smoothstep(0.24 * k, 0.0, np.abs(dZ)) ** 0.8
        wm = prof * vz * front
        cheek = Vector((sg * (abs(e.x) + 0.25 * ew), e.y - 0.0 * k, e.z - 0.15 * k))
        wc = ellip_w(P, cheek, np.array((0.12, 0.16, 0.08)) * k) * ffront
        under_lid = _smoothstep(cz - 0.4 * bb, cz - 1.6 * bb, P[:, 2])    # lid opening itself stays
        D["smile_" + S] = (wm[:, None] * np.array((sg * 0.022 * k, 0.020 * k, 0.050 * k))
                           + (wc * under_lid)[:, None] * np.array((sg * 0.004 * k, -0.014 * k, 0.026 * k)))
        # frown: corners down, lower-lip centre pushed up a little (chin raise), outer jowl down
        chin_up = (lo_side * _smoothstep(1.2, 0.0, aX) * _smoothstep(0.16 * k, 0.0, np.abs(dZ)) * front * side)
        D["frown_" + S] = (wm[:, None] * np.array((-sg * 0.006 * k, 0.004 * k, -0.045 * k))
                           + chin_up[:, None] * np.array((0, -0.006 * k, 0.010 * k)))
        # sneer: upper lip lifted off-centre + nostril wing up
        sn = Vector((sg * 0.5 * mw, F["mouth"].y, F["mouth"].z + 0.04 * k))
        D["sneer_" + S] = (_move(P, sn, np.array((0.07, 0.1, 0.07)) * k, (sg * 0.004 * k, -0.004 * k, 0.034 * k)) * up_side[:, None]
                           + _move(P, F["nose"] + Vector((sg * 0.05 * k, 0.03 * k, -0.02 * k)), np.array((0.05, 0.07, 0.05)) * k,
                                   (sg * 0.004 * k, 0, 0.02 * k))) * front[:, None]
        # squint: cheek push under the lower lid (the lid itself is drawn by the eye shader)
        D["squint_" + S] = (wc * under_lid)[:, None] * np.array((0, -0.008 * k, 0.018 * k))
    # ---------------- visemes
    wl = _smoothstep(2.4, 1.0, aX) * _smoothstep(0.22 * k, 0.0, np.abs(dZ)) * front
    inner_l = _smoothstep(1.1, 0.0, aX)
    sgnx = np.sign(X)
    cprof = np.clip(aX, 0, 1.0) ** 1.5
    # wide (E/I): corners out & back, lips stretched thin over the teeth
    D["mouth_wide"] = wl[:, None] * np.stack([sgnx * 0.032 * k * cprof, 0.014 * k * cprof,
                                              (up_side - lo_side) * 0.004 * k * inner_l], 1)
    # narrow / pucker (O/U): corners in, lips forward and rounded (centre of both lips away from the seam)
    D["mouth_narrow"] = wl[:, None] * np.stack([-np.clip(X, -1.4, 1.4) * 0.30 * mw, -0.034 * k * _smoothstep(1.5, 0.0, aX),
                                                (up_side - lo_side) * 0.006 * k * inner_l], 1)
    # open (A): upper lip lifts a little at the centre, corners in a touch
    D["mouth_open"] = wl[:, None] * np.stack([-np.clip(X, -1.3, 1.3) * 0.08 * mw, np.zeros(N),
                                              up_side * 0.012 * k * inner_l], 1)
    # press (M/B/P): lips rolled in and squeezed
    D["lips_press"] = wl[:, None] * np.stack([-np.clip(X, -1.3, 1.3) * 0.05 * mw, np.full(N, 0.012 * k) * inner_l,
                                              (lo_side - up_side) * 0.007 * k * inner_l], 1)
    # F/V: lower lip up and back under the upper teeth
    D["lip_fv"] = (wl * lo_side)[:, None] * np.array((0, 0.03 * k, 0.02 * k))
    return D


VISEMES = {  # control -> (jaw amount, {shape: weight})
    "vis_A": (0.70, {"mouth_open": 1.0, "mouth_wide": 0.15}),
    "vis_E": (0.30, {"mouth_wide": 0.8, "mouth_open": 0.3}),
    "vis_I": (0.12, {"mouth_wide": 1.0, "smile_L": 0.15, "smile_R": 0.15}),
    "vis_O": (0.50, {"mouth_narrow": 0.85, "mouth_open": 0.4}),
    "vis_U": (0.15, {"mouth_narrow": 1.0}),
    "vis_MBP": (0.0, {"lips_press": 1.0}),
    "vis_FV": (0.06, {"lip_fv": 1.0}),
}
EXPRESSIONS = {
    "neutral": {},
    "angry": {"brow_furrow": 1.0, "frown": 0.35, "sneer": 0.3, "squint": 0.35},
    "sad": {"brow_sad": 1.0, "frown": 0.8, "look_z": -0.3},
    "smile": {"smile": 1.0, "brow_up": 0.1, "squint": 0.55, "jaw": 0.04},
    "blink": {"blink_L": 1.0, "blink_R": 1.0},
    "surprise": {"brow_up": 1.0, "jaw": 0.35, "lid_wide": 0.6},
    "contempt": {"sneer_L": 0.7, "smile_L": 0.35, "lid_up_L": 0.35, "lid_up_R": 0.35, "brow_furrow": 0.2},
    "A": {"vis_A": 1.0}, "E": {"vis_E": 1.0}, "I": {"vis_I": 1.0}, "O": {"vis_O": 1.0}, "U": {"vis_U": 1.0},
    "M": {"vis_MBP": 1.0}, "F": {"vis_FV": 1.0},
}
CONTROLS = ["jaw", "blink_L", "blink_R", "squint", "brow_up", "brow_furrow", "brow_sad", "smile", "frown", "sneer",
            "sneer_L", "sneer_R", "smile_L", "smile_R", "lid_up_L", "lid_up_R", "lid_lo_L", "lid_lo_R", "lid_wide"] + list(VISEMES)
# eye-shader lid values: (control expression per side S) - upper lid lowering, lower lid raise, slant
# (slant > 0: inner corner lower = anger; < 0: outer corner lower = sorrow)
LID_EXPR = {
    "lid_up": ("lid_up_{S} + blink_{S} + 0.30*brow_furrow + 0.30*brow_sad + 0.15*squint - 0.35*lid_wide",
               ["lid_up_{S}", "blink_{S}", "brow_furrow", "brow_sad", "squint", "lid_wide"]),
    "lid_lo": ("lid_lo_{S} + 0.32*squint + 0.10*smile + 0.10*smile_{S} + 0.06*brow_furrow",
               ["lid_lo_{S}", "squint", "smile", "smile_{S}", "brow_furrow"]),
    "lid_slant": ("0.55*brow_furrow - 0.55*brow_sad", ["brow_furrow", "brow_sad"]),
}


def _add_driver(target, path, expr, rig, props, index=-1):
    fc = target.driver_add(path, index) if index >= 0 else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for p in props:
        v = d.variables.new()
        v.name = p
        v.type = "SINGLE_PROP"
        v.targets[0].id = rig
        v.targets[0].data_path = f'pose.bones["face"]["{p}"]'
    d.expression = expr
    return fc


def face_rig(obj, rig, F, E, looks=None, jaw_deg=16.0, simple=False, teeth=True, mouth_depth=0.0, beard=None, img=None):
    """Mouth rip + jaw bone weights, mouth bag/teeth, shape keys and drivers from the 'face' control bone."""
    hh = F["top"].z - F["chin"].z
    # ---- control bones (non-deform): face (custom props), eye_target (look)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    head = eb["head"]
    fc = eb.new("face")
    fc.head = Vector((0.26 * hh * 1.0 + 0.1, F["eye.L"].y, F["top"].z))
    fc.tail = fc.head + Vector((0, 0, 0.08))
    fc.parent = head
    fc.use_deform = False
    et = eb.new("eye_target")
    c = (F["eye.L"] + F["eye.R"]) / 2
    et.head = c + Vector((0, -1.2 * hh, 0))
    et.tail = et.head + Vector((0, 0, 0.05))
    et.parent = head
    et.use_deform = False
    jw = eb["jaw"]
    jw.head = F["jaw"]
    jw.tail = Vector((0, F["mouth"].y + 0.05 * hh, F["chin"].z + 0.05 * hh))
    jw.align_roll(Vector((0, -1, 0)).cross(Vector((1, 0, 0))) * -1)
    jw.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    pb = rig.pose.bones["face"]
    for p in CONTROLS:
        pb[p] = 0.0
        ui = pb.id_properties_ui(p)
        ui.update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)
    rig.pose.bones["jaw"].rotation_mode = "XYZ"
    # jaw sign: rotating +X must move the chin down
    b = rig.data.bones["jaw"]
    ax = b.matrix_local.col[0].to_3d()
    tl = b.tail_local - b.head_local
    sgn = 1.0 if (Matrix.Rotation(0.3, 3, ax) @ tl).z < tl.z else -1.0
    jaw_expr = "(jaw + " + " + ".join(f"{v[0]}*{k}" for k, v in VISEMES.items()) + ")"
    _add_driver(rig.pose.bones["jaw"], "rotation_euler", f"{sgn * math.radians(jaw_deg)}*min(1.2, {jaw_expr})",
                rig, ["jaw"] + list(VISEMES), 0)
    if simple:
        return
    # ---- jaw weights (lips were cut apart by mouth_rip before skinning)
    lower = np.empty(len(obj.data.vertices), dtype=np.float32)
    obj.data.attributes["lower_lip"].data.foreach_get("value", lower)
    lower = lower.astype(np.float64)
    P = _co(obj)
    bm = beard_mask(obj, F, img, beard) if (beard and img is not None) else None
    wj = _jaw_weight(P, F, lower, bm)
    lz = ellip_w(P, F["mouth"], np.array((F["mouth_w"] * 2.5, 0.2 * hh, 0.12 * hh)))
    wj = smooth_weights(obj, wj[:, None], 8, 0.5, lz)[:, 0]
    gH = obj.vertex_groups.get("head")
    gJ = obj.vertex_groups.get("jaw") or obj.vertex_groups.new(name="jaw")
    names = [g.name for g in obj.vertex_groups]
    W = weights_array(obj, names)
    j = names.index("jaw")
    if bm is not None:
        # facial hair rides the head (bone heat gave the hanging beard to the neck/chest)
        h = names.index("head")
        Wb = np.zeros_like(W)
        Wb[:, h] = 1.0
        W = W * (1 - bm[:, None]) + Wb * bm[:, None]
        a = me_attr = obj.data.attributes.get("beard") or obj.data.attributes.new("beard", "FLOAT", "POINT")
        a.data.foreach_set("value", bm.astype(np.float32))
    take = [names.index(n) for n in ("head", "neck03") if n in names]
    for t in take:
        moved = W[:, t] * wj
        W[:, t] -= moved
        W[:, j] += moved
    set_weights(obj, names, W, limit=4)
    # ---- mouth bag + teeth
    _mouth_parts(obj, rig, F, teeth, mouth_depth)
    # ---- shape keys
    D = face_shapes(obj, F, E, lower)
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis")
    for nm, d in D.items():
        sk = obj.shape_key_add(name=nm, from_mix=False)
        co = (P + d).astype(np.float32).ravel()
        sk.data.foreach_set("co", co)
        sk.slider_min = 0.0
        sk.slider_max = 1.0
    kb = obj.data.shape_keys.key_blocks
    # drivers: shape = sum of controls
    def drive(shape, expr, props):
        _add_driver(kb[shape], "value", f"min(1.0, {expr})", rig, props)
    for S in ("L", "R"):
        drive("blink_" + S, f"blink_{S} + 0.0", [f"blink_{S}"])
        drive("brow_up_" + S, "brow_up", ["brow_up"])
        drive("brow_furrow_" + S, "brow_furrow", ["brow_furrow"])
        drive("brow_sad_" + S, "brow_sad", ["brow_sad"])
        vis_sm = " + ".join(f"{v[1][f'smile_{S}']}*{k}" for k, v in VISEMES.items() if f"smile_{S}" in v[1]) or "0"
        drive("smile_" + S, f"smile + smile_{S} + {vis_sm}", ["smile", f"smile_{S}"] + [k for k, v in VISEMES.items() if f"smile_{S}" in v[1]])
        drive("frown_" + S, "frown", ["frown"])
        drive("sneer_" + S, f"sneer + sneer_{S}", ["sneer", f"sneer_{S}"])
        drive("squint_" + S, f"squint + 0.5*smile + 0.5*smile_{S}", ["squint", "smile", f"smile_{S}"])
    for shape in ("mouth_wide", "mouth_narrow", "mouth_open", "lips_press", "lip_fv"):
        ks = [k for k, v in VISEMES.items() if shape in v[1]]
        drive(shape, " + ".join(f"{VISEMES[k][1][shape]}*{k}" for k in ks), ks)
    # ---- eyelids drawn by the eye shader (no mesh squash -> no squashed iris / bruised socket)
    mat = obj.data.materials[0] if obj.data.materials else None
    if mat and mat.node_tree and "lid_slant" in mat.node_tree.nodes:
        nds = mat.node_tree.nodes
        for key, (expr, props) in LID_EXPR.items():
            for S in (("L", "R") if key != "lid_slant" else ("",)):
                nd = nds[key + ("_" + S if S else "")]
                pr = sorted({p.format(S=S) for p in props})
                fcv = nd.outputs[0].driver_add("default_value")
                d = fcv.driver
                d.type = "SCRIPTED"
                for pn in pr:
                    v = d.variables.new()
                    v.name = pn
                    v.type = "SINGLE_PROP"
                    v.targets[0].id = rig
                    v.targets[0].data_path = f'pose.bones["face"]["{pn}"]'
                d.expression = f"max(-0.6, min(1.0, {expr.format(S=S)}))"
    # ---- eye look: shader values from the eye_target bone (local x / z offsets)
    if looks:
        mat = obj.data.materials[0]
        for node_name, axis in (("look_x", "LOC_X"), ("look_z", "LOC_Z")):
            nd = mat.node_tree.nodes[node_name]
            fcv = nd.outputs[0].driver_add("default_value")
            d = fcv.driver
            d.type = "SCRIPTED"
            v = d.variables.new()
            v.name = "t"
            v.type = "TRANSFORMS"
            v.targets[0].id = rig
            v.targets[0].bone_target = "eye_target"
            v.targets[0].transform_type = "LOC_X" if axis == "LOC_X" else "LOC_Y"
            v.targets[0].transform_space = "LOCAL_SPACE"
            d.expression = f"max(-1, min(1, t / {0.25 * hh:.4f}))"
    return D


def _mouth_parts(obj, rig, F, teeth_on=True, depth=0.0):
    hh = F["top"].z - F["chin"].z
    mw = F["mouth_w"]
    m = F["mouth"]
    bag_c = Vector((0, m.y + (0.23 + depth) * hh, m.z - 0.015 * hh))
    me = bpy.data.meshes.new(obj.name + "_mouthbag")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * mw * 0.95, v.co.y * 0.20 * hh, v.co.z * 0.10 * hh)) + bag_c
    # teeth: two thin curved strips just behind the lip line
    def strip(z0, z1, yoff, n=14):
        vs = []
        for i in range(n + 1):
            x = (-0.7 + 1.4 * i / n) * mw
            y = m.y + yoff * hh + 1.6 * (x * x) / max(mw, 1e-6) * 0.5
            vs.append((bm.verts.new((x, y, z0)), bm.verts.new((x, y, z1))))
        for i in range(n):
            bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
    nbag = len(bm.verts)
    if teeth_on:
        strip(m.z - 0.003 * hh, m.z + 0.03 * hh, 0.035 + depth)
        strip(m.z - 0.03 * hh, m.z - 0.006 * hh, 0.045 + depth)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(obj.name + "_mouth", me)
    bpy.context.scene.collection.objects.link(o)
    bag = bpy.data.materials.new(obj.name + "_mouth_in")
    bag.use_nodes = True
    bag.node_tree.nodes.clear()
    em = bag.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.035, 0.010, 0.010, 1)
    out = bag.node_tree.nodes.new("ShaderNodeOutputMaterial")
    bag.node_tree.links.new(em.outputs[0], out.inputs[0])
    teeth = bpy.data.materials.new(obj.name + "_teeth")
    teeth.use_nodes = True
    teeth.node_tree.nodes.clear()
    em = teeth.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.62, 0.58, 0.50, 1)
    out = teeth.node_tree.nodes.new("ShaderNodeOutputMaterial")
    teeth.node_tree.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(bag)
    me.materials.append(teeth)
    for p in me.polygons:
        p.material_index = 0 if p.vertices[0] < nbag else 1
    # weights: upper -> head, lower -> jaw
    gh = o.vertex_groups.new(name="head")
    gj = o.vertex_groups.new(name="jaw")
    for v in me.vertices:
        if v.co.z < m.z - 0.004 * hh:
            gj.add([v.index], 1.0, "REPLACE")
        else:
            gh.add([v.index], 1.0, "REPLACE")
    o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    o.visible_shadow = False
    return o


def set_expression(rig, name=None, **vals):
    """Zero all face controls, then apply a preset (EXPRESSIONS) and/or explicit control values.
    'look_x'/'look_z' (-1..1) move the eye_target bone."""
    pb = rig.pose.bones["face"]
    table = EXPRESSIONS
    if rig.get("mh_face"):                 # MakeHuman head (lib/mh_face.py): own presets + extra controls
        import mh_face
        table = mh_face.MH_EXPRESSIONS
        for p in mh_face.MH_EXTRA:
            pb[p] = 0.0
    for p in CONTROLS:
        pb[p] = 0.0
    v = dict(table.get(name, {})) if name else {}
    v.update(vals)
    et = rig.pose.bones["eye_target"]
    hh = rig.get("head_h", 0.25)
    et.location = (0, 0, 0)
    for k, x in v.items():
        if k == "look_x":
            et.location.x = x * 0.25 * hh
        elif k == "look_z":
            et.location.y = x * 0.25 * hh
        else:
            pb[k] = x
    rig.update_tag()


# ============================================================================================ hand poses
HAND_POSES = {
    #          index, middle, ring, pinky curl (rad per joint), thumb curl, spread
    "relaxed": ((0.25, 0.32, 0.38, 0.45), 0.2, 0.0),
    "fist": ((1.35, 1.4, 1.4, 1.4), 0.7, 0.0),
    "point": ((0.0, 1.4, 1.45, 1.45), 0.6, 0.0),
    "open": ((0.0, 0.0, 0.0, 0.0), 0.0, 0.08),
}


def hand_pose(rig, pose="relaxed", sides=("L", "R")):
    """Pose the finger chains (quaternion rotations about each bone's local X, sign chosen so the
    fingers curl toward the palm)."""
    curls, thumb, spread = HAND_POSES[pose]
    off = float(rig.get("hand_rest_curl", 0.0))      # fingers modelled already curled
    curls = tuple(max(0.0, c - off) for c in curls)
    thumb = max(0.0, thumb - off * 0.5)
    for S in sides:
        sg = 1 if S == "L" else -1
        bones = rig.data.bones
        kn = bones["finger2-1." + S].head_local - bones["finger5-1." + S].head_local
        dr = bones["finger3-1." + S].head_local - bones["wrist." + S].head_local
        palm = -sg * kn.cross(dr).normalized()
        for fi, c in zip((2, 3, 4, 5), curls):
            for j in (1, 2, 3):
                nm = f"finger{fi}-{j}.{S}"
                _curl(rig, nm, c * (0.85 if j == 1 else 1.0), palm)
        for j in (1, 2, 3):
            _curl(rig, f"finger1-{j}.{S}", thumb * (0.5 if j == 1 else 1.0), palm)


def _curl(rig, nm, ang, palm):
    from mathutils import Quaternion
    b = rig.data.bones[nm]
    pb = rig.pose.bones[nm]
    pb.rotation_mode = "QUATERNION"
    ax = Vector((1, 0, 0))
    tl = (b.tail_local - b.head_local)
    m = b.matrix_local.to_3x3()
    # test the sign in armature space
    q = Quaternion(m @ ax, 0.4)
    moved = q @ tl - tl
    s = 1.0 if moved.dot(palm) > 0 else -1.0
    pb.rotation_quaternion = Quaternion(ax, s * ang)


# ============================================================================================ rigid armour
_PARTS = [("head", ("head", "neck", "jaw")), ("torso", ("spine", "pelvis", "root", "breast")),
          ("shoulder", ("clavicle", "shoulder01", "upperarm")), ("forearm", ("lowerarm", "wrist")),
          ("thigh", ("upperleg",)), ("shin", ("lowerleg", "foot", "toe"))]


def _part_of(bone):
    for p, pre in _PARTS:
        if bone.startswith(pre):
            side = bone[-2:] if bone.endswith((".L", ".R")) else ""
            return p + side
    return "other"


def rigid_armour(obj, rig, img=None, cfg=None, exclude=None):
    """Metal plates (low-saturation texture, optionally a vertex mask) are re-weighted so each plate follows
    ONE bone: metal vertices are grouped by body part (torso, pauldron.L, vambrace.R, greave.L ...), split
    into mesh-connected pieces, and each piece gets its dominant bone at weight 1 (soft 2-ring blend into
    the surrounding cloth). cfg: dict(sat=0.22, val=(0.18, 0.95)). exclude: per-vertex 0..1 (e.g. the cloth
    mask: a chainmail skirt is simulated, not rigid)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    cfg = cfg if isinstance(cfg, dict) else {}
    img = img or base_image(obj)
    P = _co(obj)
    rgb = vertex_rgb(obj, img)
    mx, sat = _hsv(rgb)
    metal = (sat < cfg.get("sat", 0.22)) & (mx > cfg.get("val", (0.18, 0.95))[0]) & (mx < cfg.get("val", (0.18, 0.95))[1])
    if exclude is not None:
        metal &= exclude < 0.3
    mi = np.empty(len(obj.data.polygons), dtype=np.int64)
    obj.data.polygons.foreach_get("material_index", mi)
    pv = np.empty(len(obj.data.loops), dtype=np.int64)
    obj.data.loops.foreach_get("vertex_index", pv)
    ls = np.empty(len(obj.data.polygons), dtype=np.int64)
    obj.data.polygons.foreach_get("loop_total", ls)
    other = np.zeros(len(P), bool)
    other[pv[np.repeat(mi, ls) > 0]] = True                 # replacement hands etc. (other materials)
    metal &= ~other
    names = [g.name for g in obj.vertex_groups]
    W = weights_array(obj, names)
    parts = np.array([_part_of(n) for n in names])
    upart = sorted(set(parts))
    PW = np.stack([W[:, parts == p].sum(1) for p in upart], 1)
    vpart = np.argmax(PW, 1)
    E = edges_array(obj)
    same = metal[E[:, 0]] & metal[E[:, 1]] & (vpart[E[:, 0]] == vpart[E[:, 1]])
    e = E[same]
    n = len(P)
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
    R = W.copy()
    rigid = np.zeros(n)
    pieces = 0
    for l in np.unique(lab[metal]):
        idx = np.where((lab == l) & metal)[0]
        if len(idx) < 30:
            continue
        b = int(np.argmax(W[idx].sum(0)))
        R[idx] = 0
        R[idx, b] = 1.0
        rigid[idx] = 1.0
        pieces += 1
    # soft border: blend over a couple of edge rings
    rs = smooth_weights(obj, rigid[:, None], 2, 0.5, None, E)[:, 0]
    blend = np.where(rigid > 0, 1.0, np.clip(rs * 2, 0, 1))
    Wn = W * (1 - blend[:, None]) + R * blend[:, None]
    # vertices in the blend ring take the neighbouring rigid weights (propagated) rather than R=W
    set_weights(obj, names, Wn, limit=4)
    obj["rigid_pieces"] = pieces
    print("rigid armour:", pieces, "plates,", int(metal.sum()), "metal verts")
    return rigid


# ============================================================================================ cloth
CLOTH_PRESETS = {
    # stiff wool / leather coat skirts and capes
    "coat": dict(mass=0.45, tension=40.0, compression=40.0, shear=20.0, bending=4.0, air=1.5, quality=6),
    # heavy robes / gowns
    "robe": dict(mass=0.35, tension=25.0, compression=25.0, shear=10.0, bending=1.2, air=1.2, quality=6),
    # chainmail skirt: heavy, little stretch, almost no bending stiffness
    "mail": dict(mass=1.2, tension=60.0, compression=60.0, shear=30.0, bending=0.3, air=0.5, quality=7),
}


def _leg_segments(rig):
    out = []
    for S in ("L", "R"):
        for b in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02"):
            bb = rig.data.bones[f"{b}.{S}"]
            out.append((f"{b}.{S}", np.array(bb.head_local), np.array(bb.tail_local)))
    return out


def cloth_mask(obj, rig, cfg=None):
    """0..1 'free garment' mask: below the hips and clearly away from the legs (coat skirts, robe skirts,
    the lower part of capes). Returns (mask, leg radius per segment)."""
    cfg = cfg if isinstance(cfg, dict) else {}
    P = _co(obj)
    H = P[:, 2].max()
    segs = _leg_segments(rig)
    D = np.stack([_seg_dist(P, a, b) for _, a, b in segs], 1)
    dleg = D.min(1)
    hip_z = rig.data.bones["upperleg01.L"].head_local.z
    # leg radius: distance of the closest surface layer around the knees/shins (trousers, boots)
    rr = []
    for j, (n, a, b) in enumerate(segs):
        m = (D[:, j] < 0.08 * H) & (np.argmin(D, 1) == j)
        rr.append(float(np.percentile(D[m, j], 8)) if m.sum() > 30 else 0.035 * H)
    rleg = float(np.median(rr))
    r_in = cfg.get("r_in", 1.35) * rleg
    r_out = cfg.get("r_out", 2.3) * rleg
    top = hip_z + cfg.get("top", 0.0) * H
    # feet / boots are never cloth
    for S in ("L", "R"):
        fb = rig.data.bones["foot." + S]
        dleg = np.minimum(dleg, _seg_dist(P, np.array(fb.head_local), np.array(fb.tail_local) + (np.array(fb.tail_local) - np.array(fb.head_local)) * 0.6))
    m = _smoothstep(r_in, r_out, dleg) * _smoothstep(top, top - 0.10 * H, P[:, 2]) * _smoothstep(0.03 * H, 0.07 * H, P[:, 2])
    m = smooth_weights(obj, m[:, None], 6, 0.5)[:, 0]
    return np.clip(m, 0, 1), rr, top


def setup_cloth(obj, rig, cfg=None):
    """Cloth for coat skirts / robes / cape tails, production style:
      - a low-res sim CAGE (decimated copy of the free garment), skinned like the body, pinned along the
        waist band and wherever the garment sits on the legs ('cloth_pin' group), Cloth modifier after the
        Armature modifier;
      - collision CAPSULES on the leg bones (hidden in renders);
      - the character mesh follows the cage through a Surface Deform modifier masked by 'cloth' (soft
        blend into the skinned result).
    Cache per shot with cloth_reset(obj, f0, f1) / bake_cloth(obj, f0, f1, dir). cfg: dict(preset='coat',
    faces=1800, r_in, r_out, top (head heights above the hip pivot, fraction of H)).
    Returns the cage object."""
    cfg = dict(cfg) if isinstance(cfg, dict) else {}
    sc = bpy.context.scene
    H = max(v.co.z for v in obj.data.vertices)
    m, rr, top = cloth_mask(obj, rig, cfg)
    if (m > 0.5).sum() < 50:
        print("setup_cloth: no free garment found")
        return None
    vg = obj.vertex_groups.get("cloth") or obj.vertex_groups.new(name="cloth")
    P = _co(obj)
    z = P[:, 2]
    # pin: waist band and the parts that sit on the legs stay with the skinning
    free = m * _smoothstep(top - 0.03 * H, top - 0.12 * H, z)
    pin = np.clip(1.0 - free, 0, 1)
    vp = obj.vertex_groups.get("cloth_pin") or obj.vertex_groups.new(name="cloth_pin")
    for i in np.where(m > 1e-3)[0]:
        vg.add([int(i)], float(m[i]), "REPLACE")
        vp.add([int(i)], float(pin[i]), "REPLACE")
    # ---- cage
    cage_me = obj.data.copy()
    cage = bpy.data.objects.new(obj.name + "_clothcage", cage_me)
    sc.collection.objects.link(cage)
    for g in obj.vertex_groups:
        cage.vertex_groups.new(name=g.name)
    if cage_me.shape_keys:
        cage.shape_key_clear()
    bm = bmesh.new()
    bm.from_mesh(cage_me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(m < 0.04)[0]], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(cage_me)
    bm.free()
    cage_me.materials.clear()
    nf = len(cage_me.polygons)
    target = cfg.get("faces", 1800)
    if nf > target:
        dm = cage.modifiers.new("dec", "DECIMATE")
        dm.ratio = target / nf
        dm.use_collapse_triangulate = True
        with bpy.context.temp_override(object=cage, active_object=cage):
            bpy.ops.object.modifier_apply(modifier="dec")
    # weld tiny pieces / remove loose bits
    bm = bmesh.new()
    bm.from_mesh(cage_me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002 * H)
    # Surface Deform needs a manifold-ish target: no edge with more than two faces, no degenerate faces
    for _ in range(3):
        bad = set()
        for e in bm.edges:
            lf = list(e.link_faces)
            if len(lf) > 2:
                bad.update(sorted(lf, key=lambda f: f.calc_area())[:len(lf) - 2])
        bad.update(f for f in bm.faces if f.calc_area() < 1e-9)
        if not bad:
            break
        bmesh.ops.delete(bm, geom=list(bad), context="FACES_ONLY")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(cage_me)
    bm.free()
    # pieces of the cage without any pinned vertex would just fall: pin them fully (skinned only)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ce = edges_array(cage)
    nv = len(cage_me.vertices)
    _, lab = connected_components(coo_matrix((np.ones(len(ce)), (ce[:, 0], ce[:, 1])), shape=(nv, nv)), directed=False)
    gpin = cage.vertex_groups["cloth_pin"]
    pw = np.zeros(nv)
    for v in cage_me.vertices:
        for g in v.groups:
            if g.group == gpin.index:
                pw[v.index] = g.weight
    nfix = 0
    for l in np.unique(lab):
        idx = np.where(lab == l)[0]
        if pw[idx].max() < 0.8 or len(idx) < 12:
            gpin.add([int(i) for i in idx], 1.0, "REPLACE")
            nfix += 1
    print("cloth cage pieces", len(np.unique(lab)), "fully pinned (no anchor)", nfix)
    # follow-mask: only character vertices that lie ON the cage surface follow it (others would be bound to
    # a far polygon and stretch into spikes)
    Pc = _co(cage)
    cage_me.calc_loop_triangles()
    tri = np.empty(len(cage_me.loop_triangles) * 3, dtype=np.int64)
    cage_me.loop_triangles.foreach_get("vertices", tri)
    bvh = BVHTree.FromPolygons([tuple(p) for p in Pc], [tuple(t) for t in tri.reshape(-1, 3)])
    sel = np.where(m > 1e-3)[0]
    dist = np.array([bvh.find_nearest(Vector(P[i]))[3] or 9.0 for i in sel])
    mm = m.copy()
    mm[sel] *= _smoothstep(0.03 * H, 0.012 * H, dist)
    mm = smooth_weights(obj, mm[:, None], 3, 0.5)[:, 0]
    for i in np.where(m > 1e-3)[0]:
        vg.add([int(i)], float(mm[i]), "REPLACE")
    print("cloth follow: verts off the cage", int((dist > 0.03 * H).sum()), "of", len(sel))
    cage.parent = rig
    am = cage.modifiers.new("Armature", "ARMATURE")
    am.object = rig
    cl = cage.modifiers.new("Cloth", "CLOTH")
    st = cl.settings
    pr = CLOTH_PRESETS[cfg.get("preset", "coat")]
    st.quality = pr["quality"]
    st.mass = pr["mass"]
    st.tension_stiffness = pr["tension"]
    st.compression_stiffness = pr["compression"]
    st.shear_stiffness = pr["shear"]
    st.bending_stiffness = pr["bending"]
    st.air_damping = pr["air"]
    st.vertex_group_mass = "cloth_pin"
    st.pin_stiffness = 2.0
    cs = cl.collision_settings
    cs.use_collision = True
    cs.distance_min = 0.004 * H
    cs.use_self_collision = False
    cl.point_cache.frame_start = 1
    cl.point_cache.frame_end = 250
    cage.hide_render = True
    cage.display_type = "WIRE"
    cage.visible_camera = cage.visible_shadow = False
    # ---- collision capsules on the legs
    caps = []
    for (n, a, b), r in zip(_leg_segments(rig), rr):
        r = max(min(r, 0.06 * H), 0.025 * H) * 1.05
        mesh = bpy.data.meshes.new("cap_" + n)
        bmc = bmesh.new()
        ln = float(np.linalg.norm(b - a))
        ax = (b - a) / ln
        q = Vector((0, 0, 1)).rotation_difference(Vector(ax))
        bmesh.ops.create_uvsphere(bmc, u_segments=10, v_segments=8, radius=1.0)
        for v in bmc.verts:
            t = v.co.z                                    # sphere poles -> capsule ends along the bone
            loc = Vector((v.co.x * r, v.co.y * r, (ln + t * r) if t > 0 else t * r))
            v.co = Vector(a) + q @ loc
        bmc.to_mesh(mesh)
        bmc.free()
        co = bpy.data.objects.new(f"{obj.name}_collide_{n}", mesh)
        sc.collection.objects.link(co)
        co.parent = rig
        g = co.vertex_groups.new(name=n)
        g.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
        amc = co.modifiers.new("Armature", "ARMATURE")
        amc.object = rig
        cm = co.modifiers.new("Collision", "COLLISION")
        co.collision.thickness_outer = 0.006 * H
        co.collision.cloth_friction = 5.0
        co.hide_render = True
        co.display_type = "WIRE"
        co.visible_camera = co.visible_shadow = False
        caps.append(co)
    # ---- character follows the cage: one-triangle binding (barycentric + offset in the triangle frame),
    # evaluated by a small Geometry Nodes modifier - robust where Surface Deform spikes on decimated slivers
    cloth_bind(obj, cage, "cloth")
    print("cloth follow bound (GN)")
    obj["cloth_cage"] = cage.name
    print("cloth: cage", len(cage_me.vertices), "verts,", len(caps), "collision capsules, leg r",
          round(float(np.median(rr)), 3))
    return cage


def _tri_frame(P0, P1, P2):
    e1 = P1 - P0
    n = np.cross(e1, P2 - P0)
    e1 = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return e1, n, np.cross(n, e1)


def cloth_bind(obj, cage, group="cloth"):
    """Bind the masked vertices of obj to the (rest) cage: nearest cage triangle (slivers skipped), barycentric
    weights and the offset in the triangle's frame -> point attributes cb_i0..2 / cb_w / cb_o; a Geometry
    Nodes modifier 'ClothFollow' (after the Armature) rebuilds them from the evaluated cage and mixes by
    the vertex-group weight."""
    me = cage.data
    me.calc_loop_triangles()
    T3 = np.empty(len(me.loop_triangles) * 3, dtype=np.int64)
    me.loop_triangles.foreach_get("vertices", T3)
    T3 = T3.reshape(-1, 3)
    Pc = _co(cage)
    a, b, c = Pc[T3[:, 0]], Pc[T3[:, 1]], Pc[T3[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    el = np.max(np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], 1), 1)
    good = area / np.maximum(el ** 2, 1e-12) > 0.08                       # no slivers
    ids = np.where(good)[0]
    bvh = BVHTree.FromPolygons([tuple(p) for p in Pc], [tuple(t) for t in T3[ids]])
    P = _co(obj)
    gi = obj.vertex_groups[group].index
    n = len(P)
    w = np.zeros(n)
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group == gi:
                w[v.index] = g.weight
    I = np.zeros((n, 3), dtype=np.int64)
    Bw = np.zeros((n, 3))
    O = np.zeros((n, 3))
    sel = np.where(w > 1e-4)[0]
    for i in sel:
        loc, nrm, fi, dist = bvh.find_nearest(Vector(P[i]))
        if fi is None:
            w[i] = 0
            continue
        t = T3[ids[fi]]
        I[i] = t
        Bw[i] = _bary(np.array(loc), Pc[t[0]], Pc[t[1]], Pc[t[2]])
    Bw[sel] /= np.maximum(Bw[sel].sum(1, keepdims=True), 1e-9)
    P0, P1, P2 = Pc[I[sel, 0]], Pc[I[sel, 1]], Pc[I[sel, 2]]
    e1, nn, e2 = _tri_frame(P0, P1, P2)
    q = P[sel] - (Bw[sel, 0:1] * P0 + Bw[sel, 1:2] * P1 + Bw[sel, 2:3] * P2)
    O[sel] = np.stack([(q * e1).sum(1), (q * nn).sum(1), (q * e2).sum(1)], 1)
    mesh = obj.data
    for k in range(3):
        at = mesh.attributes.get(f"cb_i{k}") or mesh.attributes.new(f"cb_i{k}", "INT", "POINT")
        at.data.foreach_set("value", I[:, k].astype(np.int32))
    for nm, arr in (("cb_w", Bw), ("cb_o", O)):
        at = mesh.attributes.get(nm) or mesh.attributes.new(nm, "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", arr.astype(np.float32).ravel())
    at = mesh.attributes.get("cb_mix") or mesh.attributes.new("cb_mix", "FLOAT", "POINT")
    at.data.foreach_set("value", w.astype(np.float32))
    # ---- node group
    ng = bpy.data.node_groups.new(obj.name + "_cloth_follow", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links
    gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    oi = N.new("GeometryNodeObjectInfo")
    oi.transform_space = "RELATIVE"
    oi.inputs["Object"].default_value = cage
    pos = N.new("GeometryNodeInputPosition")

    def attr(name, dt):
        nd = N.new("GeometryNodeInputNamedAttribute")
        nd.data_type = dt
        nd.inputs["Name"].default_value = name
        return nd.outputs["Attribute"]

    def vm(op, x, y=None, sc_=None):
        nd = N.new("ShaderNodeVectorMath")
        nd.operation = op
        Lk.new(x, nd.inputs[0])
        if y is not None:
            Lk.new(y, nd.inputs[1])
        if sc_ is not None:
            Lk.new(sc_, nd.inputs["Scale"])
        return nd.outputs["Vector"] if op != "DOT_PRODUCT" else nd.outputs["Value"]

    Pk = []
    for k in range(3):
        si = N.new("GeometryNodeSampleIndex")
        si.data_type = "FLOAT_VECTOR"
        si.domain = "POINT"
        Lk.new(oi.outputs["Geometry"], si.inputs["Geometry"])
        Lk.new(pos.outputs["Position"], si.inputs["Value"])
        Lk.new(attr(f"cb_i{k}", "INT"), si.inputs["Index"])
        Pk.append(si.outputs["Value"])
    wv = N.new("ShaderNodeSeparateXYZ")
    Lk.new(attr("cb_w", "FLOAT_VECTOR"), wv.inputs[0])
    ov = N.new("ShaderNodeSeparateXYZ")
    Lk.new(attr("cb_o", "FLOAT_VECTOR"), ov.inputs[0])
    base = vm("ADD", vm("ADD", vm("SCALE", Pk[0], sc_=wv.outputs[0]), vm("SCALE", Pk[1], sc_=wv.outputs[1])),
              vm("SCALE", Pk[2], sc_=wv.outputs[2]))
    d1 = vm("SUBTRACT", Pk[1], Pk[0])
    e1 = vm("NORMALIZE", d1)
    nn = vm("NORMALIZE", vm("CROSS_PRODUCT", d1, vm("SUBTRACT", Pk[2], Pk[0])))
    e2 = vm("CROSS_PRODUCT", nn, e1)
    off = vm("ADD", vm("ADD", vm("SCALE", e1, sc_=ov.outputs[0]), vm("SCALE", nn, sc_=ov.outputs[1])),
             vm("SCALE", e2, sc_=ov.outputs[2]))
    target = vm("ADD", base, off)
    mix = N.new("ShaderNodeMix")
    mix.data_type = "VECTOR"
    ident = lambda socks, idn: next(x for x in socks if x.identifier == idn)
    Lk.new(attr("cb_mix", "FLOAT"), ident(mix.inputs, "Factor_Float"))
    Lk.new(pos.outputs["Position"], ident(mix.inputs, "A_Vector"))
    Lk.new(target, ident(mix.inputs, "B_Vector"))
    sp = N.new("GeometryNodeSetPosition")
    Lk.new(gin.outputs[0], sp.inputs["Geometry"])
    Lk.new(ident(mix.outputs, "Result_Vector"), sp.inputs["Position"])
    Lk.new(sp.outputs["Geometry"], gout.inputs[0])
    md = obj.modifiers.new("ClothFollow", "NODES")
    md.node_group = ng
    return md


def cloth_cage(obj):
    n = obj.get("cloth_cage") if obj else None
    return bpy.data.objects.get(n) if n else None


def cloth_reset(obj, f0, f1):
    """Set the cloth cache range for a shot and clear the old cache (the sim restarts at f0)."""
    cage = cloth_cage(obj)
    if not cage:
        return
    pc = cage.modifiers["Cloth"].point_cache
    pc.frame_start = f0
    pc.frame_end = f1
    cage.modifiers["Cloth"].settings.mass = cage.modifiers["Cloth"].settings.mass   # tag the cache outdated
    bpy.context.scene.frame_set(f0)


def bake_cloth(obj, f0, f1, disk=True):
    """Bake the character's cloth for frames f0..f1. disk=True: the cache is written next to the saved
    SHOT file (blendcache_<shot>/<char>_cloth_*.bphys), so every shot keeps its own cache - save the shot
    .blend first."""
    cage = cloth_cage(obj)
    if not cage:
        return
    pc = cage.modifiers["Cloth"].point_cache
    cloth_reset(obj, f0, f1)
    if disk and bpy.data.filepath:
        pc.use_disk_cache = True
        pc.name = obj.name + "_cloth"
    with bpy.context.temp_override(point_cache=pc, scene=bpy.context.scene):
        bpy.ops.ptcache.bake(bake=True)
