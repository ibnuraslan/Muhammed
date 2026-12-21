"""FILM_004 Hollow Beast v4: locked Tripo beast_v3img (model 01a290f2-a06f-7856-b13a-fc6e18399d18) + story kitbash + rig.

    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/build_beast.py
Out: 02_Characters/final/beast.blend (+ final/textures/beast_albedo_scarred.png)

Shape and pose of the Tripo model are kept exactly (no sculpt changes). Added:
  * glowing eyes (the model's dome head has no eyes): emissive orbs in dark sockets; strength driven by the rig
    property  beast_rig.pose.bones["head"]["eye_glow"]  (1 = menacing, ~0.25 = gentle)
  * eyelids: shell meshes on bones lid.L / lid.R (rotate X to close)
  * heavy broken iron shackles on both wrists with chain stubs, embossed with the ORIGINAL crest (closed two-leaf gate
    under a half sun with seven rays) - rigid, parented to the hand bones
  * an old cloth bandage round one finger of the left hand (parented to hand.L)
  * moss clumps + small leaf plants on up-facing shoulder/back surfaces (joined into the skinned body, so they deform)
  * old scars painted into the albedo (UV-space strokes on arms, chest and back)
Scale: crouched bbox 23 m = ~30 m when standing (leg + spine + head chain measured on the mesh, x1.3).
Rig: root, hips, spine, chest, neck, head, jaw, lid.L/R, shoulder/upper_arm/forearm/hand.L|R, thigh/shin/foot/toe.L|R.
Joints measured on the mesh (unit-height slices, see REPORT_v4); weights = FILM_003 voxel-proxy diffusion.
Facing +X, left = +Y?  NOTE: this model's anatomical left arm is on -Y (it faces +X), so .L = -Y here... see JOINTS.
"""
import os, sys, math
os.environ.setdefault("PAINT_VERSION", "1")
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(FILM)
F3 = os.path.join(REPO, "FILM_003_THE_SHADOW_MARKET", "tools")
sys.path.insert(0, F3); sys.path.insert(0, os.path.join(F3, "final"))
import build_character as B  # noqa: E402

RAW = os.path.join(FILM, "02_Characters", "raw")
FINAL = os.path.join(FILM, "02_Characters", "final")
TEX = os.path.join(FINAL, "textures")
GLB = os.path.join(RAW, "beast_v3img_4k.glb")
H = 23.0          # crouched bbox height (m)
RNG = np.random.default_rng(4)

# Joints in UNIT space (bbox height 1, bbox-centred x/y, feet z=0), measured on slices of the mesh.
# The creature faces +X. Its RIGHT side is -Y (viewer's left in the front view), so .R = -Y, .L = +Y
# (same convention as FILM_003: facing +X, left = +Y).
J = {
    "root": (-0.05, 0.0, 0.0), "hips": (-0.14, 0.0, 0.45), "spine": (-0.08, 0.0, 0.66), "chest": (0.00, 0.0, 0.74),
    "neck": (0.12, -0.03, 0.66), "head": (0.30, -0.06, 0.58), "snout": (0.46, -0.08, 0.54),
    "jaw": (0.31, -0.06, 0.52), "jaw_tip": (0.44, -0.07, 0.42),
    # right arm (-Y): wrist thinnest slice at z 0.16-0.20
    "clav.R": (0.02, -0.08, 0.70), "shoulder.R": (0.07, -0.29, 0.64), "elbow.R": (0.10, -0.45, 0.42),
    "wrist.R": (0.137, -0.394, 0.17), "tip.R": (0.25, -0.38, 0.03),
    # left arm (+Y)
    "clav.L": (0.02, 0.08, 0.70), "shoulder.L": (0.07, 0.28, 0.65), "elbow.L": (0.07, 0.40, 0.45),
    "wrist.L": (0.035, 0.38, 0.22), "tip.L": (0.06, 0.47, 0.03),
    # legs (crouched, under the drape)
    "hip.R": (-0.12, -0.14, 0.42), "knee.R": (0.14, -0.26, 0.36), "ankle.R": (0.02, -0.26, 0.08), "toe.R": (0.12, -0.26, 0.0),
    "hip.L": (-0.12, 0.14, 0.42), "knee.L": (0.10, 0.13, 0.34), "ankle.L": (0.0, 0.26, 0.08), "toe.L": (0.10, 0.26, 0.0),
}
WRIST_R = {"R": 0.026, "L": 0.036}      # wrist radius (unit) from slices
EYES = {"R": (0.445, -0.105, 0.575), "L": (0.445, -0.035, 0.575)}
EYE_R = 0.012


def P(*a):
    print("[beast]", *a, flush=True)


def U(p):
    return Vector(p) * H


# ----------------------------------------------------------------------------- materials
def mat(name, col, rough=0.7, metal=0.0, emit=None, noise=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise:   # colour variation (rust, moss)
        tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = noise[0]
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*noise[1], 1); ramp.color_ramp.elements[1].color = (*noise[2], 1)
        nt.links.new(tx.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 8.0
    return m


# ----------------------------------------------------------------------------- import / normalise
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o)
    ob = meshes[0]
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = ob.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0); k = H / (hi[2] - lo[2]); c = (lo + hi) / 2
    co = (co - [c[0], c[1], lo[2]]) * k
    me.vertices.foreach_set("co", co.ravel()); me.update()
    ob.name = "beast"; me.name = "beast_mesh"
    P("loaded", len(me.vertices), "verts; extent", np.round(co.max(0) - co.min(0), 2))
    return ob


def decimate(ob, target=400000):
    n = len(ob.data.polygons)
    if n > target:
        md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = target / n
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=md.name)
    P("faces", len(ob.data.polygons))


# ----------------------------------------------------------------------------- scars (albedo edit)
def scars(ob):
    from PIL import Image, ImageDraw
    m0 = ob.data.materials[0]
    tn = next(n for n in m0.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage")
    img = tn.image; w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    pil = Image.fromarray((np.clip(a[::-1, :, :3], 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    me = ob.data
    uv = me.uv_layers.active.data
    uvs = np.empty(len(uv) * 2, np.float32); uv.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    pc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", pc); pc = pc.reshape(-1, 3)
    pn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", pn); pn = pn.reshape(-1, 3)
    # candidate faces: forearms/upper arms (near the arm bones), chest front, upper back
    cand = []
    for s in "RL":
        A, Bv = np.array(U(J["shoulder." + s])), np.array(U(J["wrist." + s]))
        dv = Bv - A; t = np.clip(((pc - A) @ dv) / (dv @ dv), 0, 1)
        dist = np.linalg.norm(pc - (A + t[:, None] * dv), axis=1)
        cand.append(np.nonzero(dist < 1.6)[0])
    chest = np.nonzero((pc[:, 0] > 1.0) & (pc[:, 2] > 12) & (pc[:, 2] < 16.5) & (np.abs(pc[:, 1]) < 4) & (pn[:, 0] > 0.3))[0]
    back = np.nonzero((pc[:, 2] > 17) & (pn[:, 2] > 0.4))[0]
    pool = np.concatenate(cand + [chest, back])
    n = 0
    for fi in RNG.choice(pool, size=min(40, len(pool)), replace=False):
        p = me.polygons[int(fi)]
        u0 = uvs[p.loop_indices[0]]
        x, y = u0[0] * w, (1 - u0[1]) * h
        L = RNG.uniform(0.012, 0.035) * w
        ang = RNG.uniform(0, math.pi)
        pts = []
        for i in range(9):
            t = i / 8.0
            jit = RNG.normal(0, 0.06 * L)
            pts.append((x + math.cos(ang) * L * (t - 0.5) - math.sin(ang) * jit,
                        y + math.sin(ang) * L * (t - 0.5) + math.cos(ang) * jit))
        wid = max(2, int(0.0016 * w))
        d.line(pts, fill=(150, 140, 135), width=wid * 3)        # pale healed rim
        d.line(pts, fill=(70, 38, 40), width=wid)               # dark scar core
        n += 1
    out = np.asarray(pil).astype(np.float32) / 255
    a[::-1, :, :3] = out
    os.makedirs(TEX, exist_ok=True)
    im2 = bpy.data.images.new("beast_albedo_scarred", w, h, alpha=False)
    im2.pixels.foreach_set(a.ravel()); im2.filepath_raw = os.path.join(TEX, "beast_albedo_scarred.png")
    im2.file_format = "PNG"; im2.save()
    tn.image = im2
    P("scars painted:", n)


# ----------------------------------------------------------------------------- moss + plants (joined into body)
def moss(ob):
    me = ob.data
    pc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", pc); pc = pc.reshape(-1, 3)
    pn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", pn); pn = pn.reshape(-1, 3)
    ar = np.empty(len(me.polygons)); me.polygons.foreach_get("area", ar)
    ok = (pn[:, 2] > 0.55) & (pc[:, 2] > 0.55 * H) & (pc[:, 0] < 0.3 * H)        # up-facing shoulders / back, not the head
    idx = np.nonzero(ok)[0]
    w_ = ar[idx] / ar[idx].sum()
    bm = bmesh.new()
    mo = mat("moss", (0.07, 0.11, 0.04), 0.95, noise=(5.0, (0.04, 0.06, 0.03), (0.13, 0.17, 0.06)))
    lf = mat("leaf", (0.08, 0.14, 0.05), 0.85)
    ob.data.materials.append(mo); ob.data.materials.append(lf)
    mi_moss = len(ob.data.materials) - 2; mi_leaf = mi_moss + 1
    picks = RNG.choice(idx, size=900, p=w_)
    for k, fi in enumerate(picks):
        c = Vector(pc[fi]); nrm = Vector(pn[fi])
        r = RNG.uniform(0.08, 0.26)
        q = nrm.to_track_quat("Z", "Y")
        if k % 12 == 11:   # small leaf plant: 3 crossed blades
            for b_ in range(3):
                rot = q @ Matrix.Rotation(b_ * 2.1 + RNG.uniform(-0.3, 0.3), 4, "Z").to_quaternion()
                hgt = RNG.uniform(0.3, 0.7)
                vs = [bm.verts.new(c + rot @ Vector(v)) for v in
                      ((-0.06, 0, 0), (0.06, 0, 0), (0.09, 0.02, hgt * 0.6), (0.0, 0.05, hgt), (-0.09, 0.02, hgt * 0.6))]
                f = bm.faces.new(vs); f.material_index = mi_leaf
        else:            # moss clump: squashed icosphere
            res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
            M = Matrix.Translation(c + nrm * r * 0.15) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1.0, RNG.uniform(0.7, 1.3), 0.18, 1))
            bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
            for f in {f for v in res["verts"] for f in v.link_faces}:
                f.material_index = mi_moss
    mm = bpy.data.meshes.new("moss_tmp"); bm.to_mesh(mm); bm.free()
    mob = bpy.data.objects.new("moss_tmp", mm); bpy.context.scene.collection.objects.link(mob)
    for m in ob.data.materials:
        mm.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    mob.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    P("moss: %d clumps/plants on %d candidate faces" % (len(picks), len(idx)))


# ----------------------------------------------------------------------------- crest + shackles + chains + bandage
def crest_mesh(bm, M, r, mi):
    """the film's ORIGINAL crest in relief: disc, closed two-leaf gate (two leaves + arch), half sun with 7 rays."""
    def box(cx, cy, sx, sy, sz):
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=M @ Matrix.Translation((cx * r, cy * r, sz * r / 2)) @ Matrix.Diagonal((sx * r, sy * r, sz * r, 1)),
                            verts=res["verts"])
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r * 0.95, depth=r * 0.12)
    bmesh.ops.transform(bm, matrix=M @ Matrix.Translation((0, 0, r * 0.06)), verts=res["verts"])
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi
    for sx in (-1, 1):                                  # two closed gate leaves with a centre seam
        box(sx * 0.17, -0.22, 0.32, 0.55, 0.26)
    box(0, 0.08, 0.72, 0.08, 0.26)                     # lintel / arch line
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r * 0.22, radius2=r * 0.22, depth=r * 0.22)  # sun disc
    bmesh.ops.transform(bm, matrix=M @ Matrix.Translation((0, r * 0.22, r * 0.2)), verts=res["verts"])
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi
    for i in range(7):                                  # seven straight rays over the upper half
        a = math.radians(10 + i * 160 / 6)
        cx, cy = math.cos(a) * 0.5, 0.22 + math.sin(a) * 0.5 * 0.9
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=M @ Matrix.Translation((cx * r, cy * r, r * 0.13)) @ Matrix.Rotation(a, 4, "Z")
                            @ Matrix.Diagonal((0.26 * r, 0.06 * r, 0.24 * r, 1)), verts=res["verts"])
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi


def shackle(side, rig):
    """heavy broken iron cuff round the wrist + crest plate + 3 dangling chain links (last one broken)."""
    wr = Vector(J["wrist." + side]) * H; el = Vector(J["elbow." + side]) * H
    axis = (wr - el).normalized()
    r = WRIST_R[side] * H * 1.3
    bm = bmesh.new()
    iron = bpy.data.materials.get("iron") or mat("iron", (0.07, 0.06, 0.05), 0.7, 0.7, noise=(7.0, (0.05, 0.045, 0.04), (0.24, 0.11, 0.05)))
    q = axis.to_track_quat("Z", "Y")
    base = Matrix.Translation(wr + axis * (-0.15 * r)) @ q.to_matrix().to_4x4()
    # cuff: thick open band (gap = broken), as a lathed ring
    res = bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=r * 1.12, radius2=r * 1.12, depth=r * 1.3)
    inner = bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=r * 0.98, radius2=r * 0.98, depth=r * 1.3)
    bmesh.ops.transform(bm, matrix=base, verts=res["verts"] + inner["verts"])
    for e in [e for e in bm.edges if e.is_boundary]:
        pass
    # rims (torus-like) so the cuff reads heavy
    for zz in (-0.65, 0.65):
        tor = bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r * 1.16, radius2=r * 1.16, depth=r * 0.12)
        bmesh.ops.transform(bm, matrix=base @ Matrix.Translation((0, 0, zz * r)), verts=tor["verts"])
    # crest plate on the outer side (facing away from the body centre, y sign) tilted to face outward/forward
    out = Vector((0.55, -1.0 if side == "R" else 1.0, 0.2)).normalized()
    side_dir = (out - axis * out.dot(axis)).normalized()
    pc = wr + axis * (-0.15 * r) + side_dir * r * 1.14
    Mq = side_dir.to_track_quat("Z", "Y").to_matrix().to_4x4()
    crest_mesh(bm, Matrix.Translation(pc) @ Mq, r * 0.85, 0)
    # chain stubs hanging down from the cuff bottom
    hang = wr + axis * (-0.15 * r) - Vector((0, 0, 1)) * r * 0.9 + Vector((0.3, 0, 0)) * r
    link_r = r * 0.36
    for i in range(3):
        tor = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=link_r, radius2=link_r, depth=link_r * 0.35)
        rot = Matrix.Rotation(math.radians(90 if i % 2 else 0), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        bmesh.ops.transform(bm, matrix=Matrix.Translation(hang - Vector((0, 0, 1)) * i * link_r * 1.5) @ rot
                            @ Matrix.Diagonal((1.0, 1.6 if i < 2 else 1.2, 1.0, 1)), verts=tor["verts"])
    me = bpy.data.meshes.new("shackle." + side); bm.to_mesh(me); bm.free()
    me.materials.append(iron)
    ob = bpy.data.objects.new("beast_shackle." + side, me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    bone_parent(ob, rig, "forearm." + side)
    P("shackle", side, "r=%.2f m" % r)
    return ob


def bandage(ob_body, rig):
    """old grey-beige cloth wrapped round one claw-finger of the right hand (-Y)."""
    V = B.world_co(ob_body)
    # right hand finger tips: verts near ground, in front of the wrist
    wr = Vector(J["wrist.R"]) * H
    sel = (V[:, 2] < 0.05 * H) & (V[:, 0] > wr.x + 0.06 * H) & (np.abs(V[:, 1] - wr.y) < 0.06 * H)
    tipv = V[sel]
    if len(tipv) < 10:
        P("bandage: no finger verts found"); return None
    tip = tipv[np.argmax(tipv[:, 0])]
    seg = V[(np.linalg.norm(V - tip, axis=1) < 0.06 * H)]
    c = seg.mean(0)
    u, s_, vt = np.linalg.svd(seg - c, full_matrices=False)
    ax = Vector(vt[0]); ax = ax if ax.dot(Vector(tip - c)) > 0 else -ax
    centre = Vector(c) - ax * 0.015 * H
    rr = float(np.percentile(np.linalg.norm(np.cross(seg - np.array(centre), np.array(ax)), axis=1), 45)) * 1.05 + 0.02
    bm = bmesh.new()
    cloth = mat("bandage_cloth", (0.42, 0.39, 0.33), 0.95, noise=(40.0, (0.30, 0.28, 0.23), (0.50, 0.47, 0.40)))
    q = ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for i in range(5):   # overlapping wraps, slightly tilted
        res = bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=rr * (1.05 + 0.03 * (i % 2)),
                                    radius2=rr * (1.02 + 0.03 * (i % 2)), depth=rr * 0.7)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(centre + ax * (i - 2) * rr * 0.5) @ q
                            @ Matrix.Rotation(math.radians(12 * (1 if i % 2 else -1)), 4, "X"), verts=res["verts"])
    # loose hanging end
    vs = [bm.verts.new(centre + Vector(v)) for v in ((0, rr, 0), (0.25, rr * 1.1, -0.1), (0.3, rr * 1.0, -0.9), (0.05, rr * 0.9, -0.8))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("bandage"); bm.to_mesh(me); bm.free(); me.materials.append(cloth)
    ob = bpy.data.objects.new("beast_bandage", me); bpy.context.scene.collection.objects.link(ob)
    bone_parent(ob, rig, "hand.R")
    P("bandage on right-hand finger at", np.round(np.array(centre), 2), "r=%.2f" % rr)
    return ob


def eye_material(rig):
    """v7 'next level' eye: emissive radial gradient (white-hot core -> amber -> orange -> deep red rim), fibrous iris
    streaks, a dark vertical slit pupil; strength driven by head.eye_glow. Works in object space of the eye sphere
    (local +Z = look direction)."""
    m = bpy.data.materials.get("beast_eye_v7")
    if m:
        return m
    m = bpy.data.materials.new("beast_eye_v7"); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nrm.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(nrm.outputs["Vector"], sep.inputs[0])
    def math_(op, a, b=None, v=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        L.new(a, n.inputs[0]) if not isinstance(a, float) else n.inputs[0].__setattr__("default_value", a)
        if b is not None:
            L.new(b, n.inputs[1]) if not isinstance(b, float) else n.inputs[1].__setattr__("default_value", b)
        return n.outputs[0]
    x, y = sep.outputs["X"], sep.outputs["Y"]
    rad = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", y, y)))
    # iris fibres: noise in (angle, radius) space
    ang = math_("ARCTAN2", y, x)
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(math_("MULTIPLY", ang, 9.0), cmb.inputs["X"]); L.new(math_("MULTIPLY", rad, 2.5), cmb.inputs["Y"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6.0
    L.new(cmb.outputs["Vector"], nz.inputs["Vector"])
    fib = math_("ADD", math_("MULTIPLY", nz.outputs["Fac"], 0.9), 0.55)
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    stops = [(0.0, (1.0, 0.97, 0.80)), (0.22, (1.0, 0.78, 0.25)), (0.45, (1.0, 0.42, 0.06)), (0.70, (0.62, 0.08, 0.02)), (0.92, (0.06, 0.01, 0.01))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos); e.color = (*col, 1)
    L.new(rad, ramp.inputs["Fac"])
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"; col.blend_type = "MULTIPLY"; col.inputs["Factor"].default_value = 1.0
    L.new(ramp.outputs["Color"], col.inputs["A"]); fv = N.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        L.new(fib, fv.inputs[k])
    L.new(fv.outputs["Color"], col.inputs["B"])
    # vertical slit pupil (dark), soft edge
    pr = math_("SQRT", math_("ADD", math_("POWER", math_("DIVIDE", x, 0.11), 2.0), math_("POWER", math_("DIVIDE", y, 0.55), 2.0)))
    mr = N.new("ShaderNodeMapRange"); L.new(pr, mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.8; mr.inputs["From Max"].default_value = 1.1
    pupil = N.new("ShaderNodeMix"); pupil.data_type = "RGBA"; L.new(mr.outputs["Result"], pupil.inputs["Factor"])
    pupil.inputs["A"].default_value = (0.01, 0.0, 0.0, 1); L.new(col.outputs["Result"], pupil.inputs["B"])
    L.new(pupil.outputs["Result"], bsdf.inputs["Emission Color"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.blend_type = "MULTIPLY"; base.inputs["Factor"].default_value = 1.0
    L.new(pupil.outputs["Result"], base.inputs["A"]); base.inputs["B"].default_value = (0.3, 0.3, 0.3, 1)
    L.new(base.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.35
    fc = bsdf.inputs["Emission Strength"].driver_add("default_value"); d = fc.driver; d.type = "SCRIPTED"; d.expression = "2.6 * g"
    v = d.variables.new(); v.name = "g"; v.type = "SINGLE_PROP"
    v.targets[0].id = rig; v.targets[0].data_path = 'pose.bones["head"]["eye_glow"]'
    return m


def cornea_material():
    m = bpy.data.materials.get("beast_cornea")
    if m:
        return m
    m = bpy.data.materials.new("beast_cornea"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1); b.inputs["Roughness"].default_value = 0.03
    b.inputs["Alpha"].default_value = 0.12
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 1.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 1.0
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    return m


# v9: BOTH eye positions marked by the user on the v6 face close-up, mapped onto the skull by ray-casting the v6 face
# camera through each mark (hit point m, surface normal). The old +Y eye peeking at the dome edge is gone.
EYE_MARKS = {   # LOCKED - approved by the user 2026-12-21
             "R": ((9.781, -2.723, 13.008), (0.231, -0.839, 0.493)),
             "L": ((10.805, -1.711, 12.533), (0.999, 0.03, 0.031))}
EYE_R_MARK = None
EYE_R2 = 0.010   # v5: slightly smaller than v4 (0.012)


def eye_frames(ob):
    """v5 (director note): eyes symmetric about the SKULL's own centre line, same height, facing forward-outward.
    The head is turned relative to world +X, so the frame is measured: forward = skull back -> snout tip (xy),
    centre = median lateral offset of the dome; each eye = surface hit of a ray coming in from forward-outward (40 deg)."""
    V = B.world_co(ob)
    hv = V[(V[:, 0] > 0.30 * H) & (V[:, 2] > 0.44 * H) & (V[:, 2] < 0.66 * H) & (np.abs(V[:, 1] + 0.065 * H) < 0.10 * H)]
    px = hv[:, 0]
    tip = hv[px > np.percentile(px, 98)].mean(0); back = hv[px < np.percentile(px, 10)].mean(0)
    f = Vector((tip[0] - back[0], tip[1] - back[1], 0)).normalized()
    lat = Vector((-f.y, f.x, 0))                       # points to the creature's left (+Y side)
    rel = hv - np.array(back)
    lo_ = rel @ np.array(lat)
    cl = float(np.median(lo_))                         # centre line offset
    ze = float(os.environ.get("EYE_Z", "0.565")) * H      # v6: on the SIDES of the skull (user note)
    ang = math.radians(float(os.environ.get("EYE_ANGLE", "75")))
    band = hv[np.abs(hv[:, 2] - ze) < 0.02 * H]
    ce = Vector(band.mean(0)); ce.z = ze
    ce = ce + lat * (cl - (np.array(ce) - np.array(back)) @ np.array(lat))   # onto the centre line
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    out = {}
    for s, sg in (("R", -1), ("L", 1)):
        d = (f * math.cos(ang) + lat * sg * math.sin(ang)).normalized()
        start = ce + d * 15.0
        ok, loc, nrm, idx, hit_ob, _ = sc.ray_cast(dg, start, -d)
        tries = 0
        while ok and hit_ob is not ob and tries < 5:     # skip non-body hits
            ok, loc, nrm, idx, hit_ob, _ = sc.ray_cast(dg, loc - d * 0.01, -d); tries += 1
        if ok and (Vector(loc) - ce).dot(f) < -0.06 * H:   # hit a tendril/neck behind the skull: start inside
            ok, loc, nrm, idx, hit_ob, _ = sc.ray_cast(dg, ce + d * 0.09 * H, -d)
        if not ok:
            loc = ce + d * 2.0
        out[s] = (Vector(loc), d)
    # v7 (user note): the L (+Y) eye is right; the R ray hit the forehead ridge because the dome is not symmetric about
    # the median centre line. Find the dome's real mid-plane from its left/right edges at eye height (near the L eye's
    # depth) and MIRROR the L eye across it, then snap onto the surface.
    Lh, dL = out["L"]
    ring = hv[(np.abs(hv[:, 2] - ze) < 0.012 * H) & (np.abs(hv[:, 0] - Lh.x) < 0.03 * H)]
    lat_np = np.array(lat); b_np = np.array(back)
    lv = (ring - b_np) @ lat_np
    mid = 0.5 * (np.percentile(lv, 3) + np.percentile(lv, 97))
    tL = float((np.array(Lh) - b_np) @ lat_np - mid)
    Pm = Lh - lat * (2 * tL)
    dm = (dL - lat * (2 * dL.dot(lat))).normalized()
    ok, loc, nrm, idx, hit_ob, _ = sc.ray_cast(dg, Pm + dm * 0.06 * H, -dm)
    if ok and (Vector(loc) - Pm).length < 0.03 * H:
        Pm = Vector(loc)
    out["R"] = (Pm, dm)
    # v8: the user marked the exact spot for this eye on the face close-up; mapped onto the skull by ray-casting the
    # v6 face camera through the marked pixel (scratch tool circle.py) -> hit point + surface normal
    if EYE_R_MARK:
        out["R"] = (Vector(EYE_R_MARK[0]), Vector(EYE_R_MARK[1]).normalized())
    for s_, (p_, n_) in EYE_MARKS.items():
        out[s_] = (Vector(p_), Vector(n_).normalized())
    P("eyes v7: forward %s, dome mid-plane offset %.2f m, half-width at eye %.2f m, R %s, L %s" % (
        np.round(f, 2), mid, abs(tL), np.round(out["R"][0], 2), np.round(out["L"][0], 2)))
    return out, f, lat


def eyes(rig, ob, frames):
    """emissive eyes recessed in dark sockets under a brow ridge, lids on bones; glow driven by head bone props."""
    obs = []
    eye_m = bpy.data.materials.get("beast_eye") or mat("beast_eye", (1.0, 0.55, 0.18), 0.3, emit=(1.0, 0.55, 0.18))
    sock_m = bpy.data.materials.get("beast_socket") or mat("beast_socket", (0.02, 0.015, 0.015), 0.9)
    lid_m = bpy.data.materials.get("beast_lid") or mat("beast_lid", (0.42, 0.44, 0.47), 0.6)
    brow_m = bpy.data.materials.get("beast_brow") or mat("beast_brow", (0.27, 0.29, 0.33), 0.65)
    nt = eye_m.node_tree; b = nt.nodes["Principled BSDF"]
    if not (nt.animation_data and nt.animation_data.drivers):
        fc = b.inputs["Emission Strength"].driver_add("default_value"); d_ = fc.driver; d_.type = "SCRIPTED"
        d_.expression = "1.4 * g"
        v = d_.variables.new(); v.name = "g"; v.type = "SINGLE_PROP"
        v.targets[0].id = rig; v.targets[0].data_path = 'pose.bones["head"]["eye_glow"]'
    r = EYE_R2 * H
    up = Vector((0, 0, 1))
    for s, (hit, d) in frames.items():
        c = hit - d * (r * 0.55)                          # eye recessed into the skull
        side = d.cross(up).normalized()
        q = d.to_track_quat("Z", "Y")                     # local Z = look direction
        # socket: dark flattened bowl behind/around the eye
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 1.5, location=c - d * (r * 0.35), segments=24, ring_count=12)
        so = bpy.context.object; so.name = "beast_socket." + s; so.data.materials.append(sock_m)
        so.rotation_mode = "QUATERNION"; so.rotation_quaternion = q; so.scale = (1.0, 0.85, 0.55)
        # eye
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=48, ring_count=24)
        eo = bpy.context.object; eo.name = "beast_eye." + s; eo.data.materials.append(eye_material(rig))
        eo.rotation_mode = "QUATERNION"; eo.rotation_quaternion = q
        bpy.ops.object.shade_smooth()
        # glossy cornea over the front of the eye
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r * 1.07)
        bmesh.ops.delete(bm, geom=[v_ for v_ in bm.verts if v_.co.z < r * 0.15], context="VERTS")
        cme = bpy.data.meshes.new("cornea." + s); bm.to_mesh(cme); bm.free(); cme.materials.append(cornea_material())
        co_ = bpy.data.objects.new("beast_cornea." + s, cme); bpy.context.scene.collection.objects.link(co_)
        co_.location = c; co_.rotation_mode = "QUATERNION"; co_.rotation_quaternion = q
        for p_ in cme.polygons:
            p_.use_smooth = True
        # warm light spilling onto the socket / brow, dimmed with the glow
        ld = bpy.data.lights.new("eyeglow." + s, "POINT"); ld.color = (1.0, 0.5, 0.12); ld.shadow_soft_size = r * 0.6
        ld.energy = 400.0
        fcl = ld.driver_add("energy"); dl = fcl.driver; dl.type = "SCRIPTED"; dl.expression = "400 * g"
        vl = dl.variables.new(); vl.name = "g"; vl.type = "SINGLE_PROP"
        vl.targets[0].id = rig; vl.targets[0].data_path = 'pose.bones["head"]["eye_glow"]'
        lo_l = bpy.data.objects.new("beast_eyeglow." + s, ld); bpy.context.scene.collection.objects.link(lo_l)
        lo_l.location = c + d * (r * 1.8)
        bone_parent(co_, rig, "head"); bone_parent(lo_l, rig, "head")
        obs += [co_, lo_l]
        # brow ridge: elongated bony ridge over the socket, following the skull sideways
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=hit + up * (r * 1.1) - d * (r * 0.25), segments=24, ring_count=12)
        bo = bpy.context.object; bo.name = "beast_brow." + s; bo.data.materials.append(brow_m)
        bo.rotation_mode = "QUATERNION"
        bo.rotation_quaternion = side.to_track_quat("X", "Z") @ Vector((1, 0, 0)).rotation_difference(Vector((1, 0, 0)))
        bo.scale = (1.45, 0.6, 0.5); bpy.ops.object.shade_smooth()
        # lid: hemisphere shell; open = folded up/back under the brow; lid bone rotates it down over the eye
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r * 1.12)
        bmesh.ops.delete(bm, geom=[v_ for v_ in bm.verts if v_.co.z < -0.02 * r], context="VERTS")
        me = bpy.data.meshes.new("lid." + s); bm.to_mesh(me); bm.free(); me.materials.append(lid_m)
        lo = bpy.data.objects.new("beast_lid." + s, me); bpy.context.scene.collection.objects.link(lo)
        lo.location = c
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (-d * 0.9 + up * 0.45).normalized().to_track_quat("Z", "Y")
        for p_ in me.polygons:
            p_.use_smooth = True
        for o_ in (so, eo, bo):
            bone_parent(o_, rig, "head")
        bone_parent(lo, rig, "lid." + s)
        obs += [so, eo, bo, lo]
    return obs


def add_lid_bones(rig, frames):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for s, (hit, d) in frames.items():
        e = eb.get("lid." + s) or eb.new("lid." + s)
        c = hit - d * (EYE_R2 * H * 0.55)
        e.head = c; e.tail = c + d * 0.6; e.parent = eb["head"]; e.use_deform = False
        e.align_roll(Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode="OBJECT")


def bone_parent(ob, rig, bone):
    mw = ob.matrix_world.copy()
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    ob.matrix_world = mw


# ----------------------------------------------------------------------------- rig
BONES = [  # name, head joint, tail joint, parent
    ("root", "root", None, None), ("hips", "hips", "spine", "root"), ("spine", "spine", "chest", "hips"),
    ("chest", "chest", "neck", "spine"), ("neck", "neck", "head", "chest"), ("head", "head", "snout", "neck"),
    ("jaw", "jaw", "jaw_tip", "head"),
]
for s in "RL":
    BONES += [(f"shoulder.{s}", f"clav.{s}", f"shoulder.{s}", "chest"), (f"upper_arm.{s}", f"shoulder.{s}", f"elbow.{s}", f"shoulder.{s}"),
              (f"forearm.{s}", f"elbow.{s}", f"wrist.{s}", f"upper_arm.{s}"), (f"hand.{s}", f"wrist.{s}", f"tip.{s}", f"forearm.{s}"),
              (f"thigh.{s}", f"hip.{s}", f"knee.{s}", "hips"), (f"shin.{s}", f"knee.{s}", f"ankle.{s}", f"thigh.{s}"),
              (f"foot.{s}", f"ankle.{s}", f"toe.{s}", f"shin.{s}")]


def build_rig():
    arm = bpy.data.armatures.new("beast_rig"); rig = bpy.data.objects.new("beast_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    for nm, a, b, par in BONES:
        e = eb.new(nm); e.head = U(J[a])
        e.tail = U(J[b]) if b else e.head + Vector((0, 0, 2.5))
        if par:
            e.parent = eb[par]; e.use_connect = (e.head - eb[par].tail).length < 1e-3
        e.align_roll(Vector((0, 0, 1)) if nm.startswith(("upper_arm", "forearm", "hand", "shoulder")) else Vector((1, 0, 0)))
        e.use_deform = nm != "root"
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    pb = rig.pose.bones["head"]
    pb["eye_glow"] = 1.0; pb.id_properties_ui("eye_glow").update(min=0.0, max=2.0, soft_min=0.0, soft_max=1.5,
                                                               description="1 menacing, ~0.25 gentle, 0 off")
    return rig


def main():
    ob = load()
    decimate(ob, 400000)
    scars(ob)
    moss(ob)
    bpy.ops.object.shade_smooth()
    rig = build_rig()
    # finer voxel proxy (H/260 instead of H/170) + light smoothing: in this crouch the hands touch the knees, and the
    # coarse proxy fused arm and leg so the weights bled between them
    os.environ["WEIGHT_SMOOTH"] = "6"
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(B.skin)).replace("voxel_size = H / 170", "voxel_size = H / 260")
    src = src.replace("40000 / max(len(prx.data.polygons), 1)", "70000 / max(len(prx.data.polygons), 1)")
    ns = dict(B.__dict__); exec(compile(src, "skin_beast", "exec"), ns)
    ns["skin"](ob, rig, H)
    # jaw: keep its influence to the lower jaw region (below the mouth line, in front of the jaw pivot)
    shackles = [shackle(s, rig) for s in "RL"]
    band = bandage(ob, rig)
    frames, _, _ = eye_frames(ob)
    add_lid_bones(rig, frames)
    eye_obs = eyes(rig, ob, frames)
    for m in ob.data.materials[:1]:
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = 0.65
    sc = bpy.context.scene
    col = bpy.data.collections.new("HOLLOW_BEAST"); sc.collection.children.link(col)
    for o in [rig, ob] + shackles + [band] + eye_obs:
        if o is None:
            continue
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    ob["height_crouched_m"] = H; ob["height_standing_est_m"] = 30.0; ob["facing"] = "+X"
    for im in bpy.data.images:
        if im.filepath_raw and im.filepath_raw.startswith(TEX):
            im.filepath = bpy.path.relpath(im.filepath_raw, start=FINAL)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
    sc.view_settings.view_transform = "Standard"
    path = os.path.join(FINAL, "beast.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    P("SAVED", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
