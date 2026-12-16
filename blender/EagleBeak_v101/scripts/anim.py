# EagleBeak_v101 step 2: rig, stage and animate every shot on the base scene.
#   blender -b base.blend --python anim.py -- <assets_dir> <out.blend> [shots=all]
import bpy, sys, math, os
from mathutils import Vector, Matrix, Quaternion, Euler

A = sys.argv[sys.argv.index("--") + 1:]
ASSETS, OUT = A[0], A[1]
SHOTS = A[2].split(",") if len(A) > 2 else ["all"]
HERE = os.path.dirname(__file__)
exec(open(os.path.join(HERE, "rig_eagle.py")).read())
sc = bpy.context.scene
R_ = math.radians
UP = Vector((0, 0, 1))

def ob(n): return bpy.data.objects[n]

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)

def mat(name, col, rough=0.4, metal=0.0, emit=None, es=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col if len(col) == 4 else tuple(col) + (1,)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    return m

def import_glb(path, name, size=None, axis=None):
    """import a GLB, join its meshes into one object `name`, apply transforms; optional largest dimension = size"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    new_names = [o.name for o in new]
    ms = [o for o in new if o.type == 'MESH']
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for nm in new_names:
        x = bpy.data.objects.get(nm)
        if x is not None and x != o: bpy.data.objects.remove(x)
    o.name = name
    if size:
        s = size / max(o.dimensions); o.scale = (s, s, s)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # origin to bbox centre
    c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
    o.data.transform(Matrix.Translation(-c)); o.location = (0, 0, 0)
    return o

def key_vis(o, f_on, f_off=None):
    """visible from f_on (inclusive) to f_off (exclusive); hide_render + hide_viewport keyed together"""
    for f, h in ((1, True), (f_on, False)) + (((f_off, True),) if f_off else ()):
        if f < 1: continue
        o.hide_render = h; o.hide_viewport = h
        o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    o.hide_render = False; o.hide_viewport = False
    if f_on <= 1:
        o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_viewport", frame=1)

def key_loc(o, f, loc=None, rot=None, interp=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)

def set_interp(o, kind='CONSTANT', frames=None):
    ad = o.animation_data
    if not ad or not ad.action: return
    for fc in _fcurves(ad.action):
        for k in fc.keyframe_points:
            if frames is None or int(round(k.co.x)) in frames:
                k.interpolation = kind

def _fcurves(act):
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out

# ------------------------------------------------------------------ camera: one camera, keyed on cuts
CAM = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(CAM); sc.camera = CAM
TGT = bpy.data.objects.new("Cam_target", None); sc.collection.objects.link(TGT)
tr = CAM.constraints.new('TRACK_TO'); tr.target = TGT; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
CAM.data.sensor_width = 36; CAM.data.clip_start = 0.01; CAM.data.clip_end = 500
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT
CUTS = []
# the clinic's east wall (missing in the appended set)
bpy.ops.mesh.primitive_plane_add(size=1.0); _we = bpy.context.active_object; _we.name = "Wall_E"
_we.rotation_euler = (math.pi / 2, 0, math.pi / 2); _we.scale = (6.2, 2.9, 1); _we.location = (10.05, 0.0, 1.42)
_we.data.materials.append(bpy.data.materials["Wall_teal"])
# warm key sun for every exterior (and through the clinic window)
SUN = bpy.data.objects.new("Key_sun", bpy.data.lights.new("Key_sun", 'SUN')); sc.collection.objects.link(SUN)
SUN.data.energy = 9.0; SUN.data.color = (1.0, 0.93, 0.82); SUN.data.angle = R_(2.0)
SUN.rotation_euler = (R_(40), R_(0), R_(-40))
def cam_key(f, loc, tgt, lens=35, fstop=8.0):
    CAM.location = loc; CAM.keyframe_insert("location", frame=f)
    TGT.location = tgt; TGT.keyframe_insert("location", frame=f)
    CAM.data.lens = lens; CAM.data.keyframe_insert("lens", frame=f)
    CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
def cam_cut(f):
    """hard cut AT frame f: the last key before f holds (constant) until f"""
    CUTS.append(f)
def finish_cam():
    for idb in (CAM, TGT, CAM.data):
        for fc in _fcurves(idb.animation_data.action):
            ks = fc.keyframe_points
            for i, k in enumerate(ks):
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            for c in CUTS:
                prev = [k for k in ks if k.co.x < c]
                if prev: prev[-1].interpolation = 'CONSTANT'
            fc.update()

# ------------------------------------------------------------------ eagle in the clinic
E = ob("Eagle_body"); TIP = ob("Beak_tip")
E.rotation_mode = 'XYZ'
ES = 0.82
CLINIC_EAGLE = Vector((7.0, 0.10, 0.905))
E.location = CLINIC_EAGLE; E.scale = (ES, ES, ES); E.rotation_euler = (0, 0, R_(-20))
bpy.context.view_layer.update()
TIP.parent = None; TIP.matrix_world = E.matrix_world.copy()
bpy.context.view_layer.update()
RIG = rig_eagle(E)
bpy.context.view_layer.update()
parent_to_bone(TIP, RIG, "head")
HBONE = RIG.data.bones["head"]

def eagle_world(p_local):
    return E.matrix_world @ Vector(p_local)
BEAK_TIP_W = eagle_world((0.0425, -0.3527, 0.7068))
CERE_W = eagle_world((0.0509, -0.3646, 0.7622))
FWD = (CERE_W - RIG.matrix_world @ RIG.data.bones["body"].head_local); FWD.z = 0; FWD.normalize()
SIDE = FWD.cross(UP).normalized()     # eagle's right-hand side

def bone_q(name, Rw):
    B = RIG.data.bones[name].matrix_local.to_3x3().normalized()
    W = RIG.matrix_world.to_3x3().normalized()
    Rl = W.inverted() @ Rw @ W
    return (B.inverted() @ Rl @ B).to_quaternion()

def pose(f, body=0.0, neck=0.0, head=0.0, yaw=0.0, roll=0.0, root=0.0):
    """degrees: body/neck/head pitch forward(+)/back(-); yaw = head turn left(+); roll = head tilt"""
    k = UP.cross(FWD).normalized()
    spec = {"root": Matrix.Rotation(R_(root), 3, UP),
            "body": Matrix.Rotation(R_(body), 3, k),
            "neck": Matrix.Rotation(R_(neck), 3, k) @ Matrix.Rotation(R_(yaw * 0.4), 3, UP),
            "head": Matrix.Rotation(R_(head), 3, k) @ Matrix.Rotation(R_(yaw * 0.6), 3, UP) @ Matrix.Rotation(R_(roll), 3, FWD)}
    for n, Rw in spec.items():
        pb = RIG.pose.bones[n]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = bone_q(n, Rw); pb.keyframe_insert("rotation_quaternion", frame=f)

def head_matrix(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    return RIG.matrix_world @ RIG.pose.bones["head"].matrix

def beak_point_at(f, p_world_rest):
    """where a rest-pose world point on the head is at frame f"""
    M = head_matrix(f); Mr = RIG.matrix_world @ HBONE.matrix_local
    return M @ (Mr.inverted() @ p_world_rest)

pose(1)
print("EAGLE fwd", tuple(round(x, 2) for x in FWD), "tip", tuple(round(x, 3) for x in BEAK_TIP_W))

# ================================================================== SHOT 1: bullet-time in the sky (f1-259)
import bmesh, random
random.seed(7)
SKY = Vector((0.0, -60.0, 40.0))
def import_parts(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    ms = []
    for o in new:
        if o.type == 'MESH':
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; ms.append(o)
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    for o in ms:
        o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in ms: o.select_set(False)
    return ms

def bisect_split(o, co, no, name):
    """split mesh o by plane; returns new object with the + side (filled), o keeps the - side (filled)"""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no)
    pos = [f for f in bm.faces if sum(((v.co - co).dot(no)) for v in f.verts) / len(f.verts) > 0]
    b2 = bmesh.new(); vm = {}
    for f in pos:
        vs = []
        for v in f.verts:
            if v not in vm: vm[v] = b2.verts.new(v.co)
            vs.append(vm[v])
        try:
            nf = b2.faces.new(vs); nf.material_index = f.material_index
        except ValueError: pass
    bmesh.ops.delete(bm, geom=pos, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for b in (bm, b2):
        be = [e for e in b.edges if e.is_boundary]
        if be: bmesh.ops.holes_fill(b, edges=be, sides=0)
    bm.to_mesh(me); bm.free()
    m2 = bpy.data.meshes.new(name); b2.to_mesh(m2); b2.free()
    for mt in me.materials: m2.materials.append(mt)
    o2 = bpy.data.objects.new(name, m2); sc.collection.objects.link(o2); o2.matrix_world = o.matrix_world.copy()
    return o2

def split_shards(src, n_cuts, name):
    o = bpy.data.objects.new(name + "0", src.data.copy()); sc.collection.objects.link(o)
    o.matrix_world = src.matrix_world.copy()
    shards = [o]
    for i in range(n_cuts):
        big = max(shards, key=lambda x: len(x.data.vertices))
        cc = sum((v.co for v in big.data.vertices), Vector()) / len(big.data.vertices)
        nrm = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        shards.append(bisect_split(big, cc, nrm, name + str(i + 1)))
    for sh in shards:
        cc = sum((v.co for v in sh.data.vertices), Vector()) / len(sh.data.vertices)
        mw = sh.matrix_world.copy()
        sh.data.transform(Matrix.Translation(-cc)); sh.matrix_world = mw @ Matrix.Translation(cc)
    return shards

KERATIN = None
def shot1():
    global KERATIN
    # the clinic eagle is perched high against the sky for the hook (same bird, same rig); cut to the clinic at f259
    RIG.location = SKY; RIG.keyframe_insert("location", frame=1)
    RIG.location = CLINIC_EAGLE; RIG.keyframe_insert("location", frame=259)
    set_interp(RIG, 'CONSTANT')
    bpy.context.view_layer.update()
    pose(1, body=-4, neck=-14, head=-8, yaw=8)      # head up, scanning
    pose(50, body=-4, neck=-14, head=-6, yaw=10)
    pose(61, body=-4, neck=-14, head=-6, yaw=10)
    pose(72, body=-6, neck=-24, head=-18, yaw=22, roll=-10)   # recoil from the hit
    pose(100, body=-2, neck=-10, head=4, yaw=-8, roll=8)      # shakes the head
    pose(125, body=-2, neck=-10, head=-2, yaw=16, roll=-6)
    pose(160, body=2, neck=0, head=6, yaw=6, roll=0)          # looks down at the damage
    pose(220, body=4, neck=6, head=10, yaw=-6)
    pose(258, body=4, neck=6, head=10, yaw=-6)
    sc.frame_set(61); bpy.context.view_layer.update()
    TIPW = TIP.matrix_world.translation.copy()
    cen = sum((TIP.matrix_world @ v.co for v in TIP.data.vertices), Vector()) / len(TIP.data.vertices)
    # beak tip object: visible until the hit; shards (copies split from the same mesh) replace it at f61
    key_vis(TIP, 1, 61)
    sc.frame_set(61); bpy.context.view_layer.update()
    shards = split_shards(TIP, 5, "Tip_shard")
    KERATIN = mat("Keratin_yellow", srgb("F2B21B"), 0.3, spec=0.6)
    for sh in shards:
        sh.parent = None; sh.data.materials.clear(); sh.data.materials.append(KERATIN)
    # ---- bullet (lathe profile, copper jacket) from lower front to the tip, on up and back
    prof = [(0.0, 0.0), (0.0035, 0.0), (0.0045, 0.006), (0.0045, 0.016), (0.0040, 0.022), (0.0025, 0.028), (0.0008, 0.0315), (0.0, 0.032)]
    bm = bmesh.new(); seg = 24; rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            try: bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bme = bpy.data.meshes.new("Bullet"); bm.to_mesh(bme); bm.free()
    for p_ in bme.polygons: p_.use_smooth = True
    bullet = bpy.data.objects.new("Bullet", bme); sc.collection.objects.link(bullet)
    bme.materials.append(mat("Copper", srgb("E0874A"), 0.28, 0.55))
    bullet.scale = (1.6, 1.6, 1.6)
    sc.frame_set(61); bpy.context.view_layer.update()
    _pb = RIG.pose.bones["head"]; bd61 = RIG.matrix_world.to_3x3() @ (_pb.tail - _pb.head); bd61.z = 0; bd61.normalize()
    lat = UP.cross(bd61).normalized()
    dirn = (bd61 * 0.25 + lat * 0.70 + UP * 0.67).normalized()     # rises across the front of the beak tip, away from the face
    bullet.rotation_mode = 'QUATERNION'; bullet.rotation_quaternion = dirn.to_track_quat('Z', 'Y')
    for fr, d in ((1, -0.15), (61, 0.0), (101, 0.30), (112, 3.0)):
        bullet.location = cen + dirn * d; bullet.keyframe_insert("location", frame=fr)
    set_interp(bullet, 'LINEAR')
    key_vis(bullet, 1, 112)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0014, depth=1.0)
    trail = bpy.context.active_object; trail.name = "Bullet_trail"
    trail.data.transform(Matrix.Translation((0, 0, -0.5)))
    tm = bpy.data.materials.new("Trail"); tm.use_nodes = True; N = tm.node_tree.nodes; Lk = tm.node_tree.links
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.95, 0.85, 1); em.inputs[1].default_value = 1.2
    tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    gc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(gc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); Lk.new(sp.outputs[2], mr.inputs[0]); mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = 0.6
    Lk.new(mr.outputs[0], mx.inputs[0]); Lk.new(tp.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], N["Material Output"].inputs[0]); N.remove(N["Principled BSDF"])
    trail.data.materials.append(tm)
    trail.parent = bullet; trail.matrix_parent_inverse = Matrix.Identity(4); trail.scale = (1, 1, 0.12 / 1.6)
    key_vis(trail, 1, 112)
    # ---- shards fly in bullet-time (slow until ~f121, then faster and falling)
    for i, sh in enumerate(shards):
        p0 = sh.matrix_world.translation.copy(); r0 = sh.matrix_world.to_euler()
        v = (dirn * 0.5 + FWD * random.uniform(0.2, 0.7) + SIDE * random.uniform(-0.5, 0.5) + UP * random.uniform(-0.1, 0.3)).normalized()
        sh.rotation_mode = 'XYZ'
        spin = (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))
        for fr, t in ((61, 0.0), (121, 0.06), (180, 0.35), (259, 0.9)):
            g = 2.5 * max(0.0, t - 0.06) ** 2
            sh.location = p0 + v * t - Vector((0, 0, g))
            sh.rotation_euler = (r0.x + spin[0] * 12 * t, r0.y + spin[1] * 12 * t, r0.z + spin[2] * 12 * t)
            sh.keyframe_insert("location", frame=fr); sh.keyframe_insert("rotation_euler", frame=fr)
        key_vis(sh, 61, 259)
    # ---- 3 small white feathers knocked loose from the face
    fm = mat("Feather_white", (0.85, 0.84, 0.8, 1), 0.6)
    for i in range(3):
        bm = bmesh.new()
        pts = [(k / 8 * 0.05, 0.010 * math.sin(math.pi * min(1, k / 8 * 1.1)) + 0.0008) for k in range(9)]
        left = [bm.verts.new((x, y, 0.002 * math.sin(math.pi * x / 0.05))) for x, y in pts]
        right = [bm.verts.new((x, -y, 0.002 * math.sin(math.pi * x / 0.05))) for x, y in pts]
        mid = [bm.verts.new((x, 0, 0.003 * math.sin(math.pi * x / 0.05))) for x, y in pts]
        for k in range(8):
            bm.faces.new((left[k], left[k + 1], mid[k + 1], mid[k])); bm.faces.new((mid[k], mid[k + 1], right[k + 1], right[k]))
        fme = bpy.data.meshes.new("Feather%d" % i); bm.to_mesh(fme); bm.free(); fme.materials.append(fm)
        fo = bpy.data.objects.new("Feather%d" % i, fme); sc.collection.objects.link(fo)
        fo.modifiers.new("s", 'SOLIDIFY').thickness = 0.0006
        p0 = cen - FWD * (0.03 + 0.01 * i) + UP * (0.03 + 0.01 * i) + SIDE * (0.02 * (i - 1))
        fo.rotation_mode = 'XYZ'
        for fr, t in ((63, 0.0), (121, 0.08), (190, 0.4), (259, 0.9)):
            fo.location = p0 + FWD * (0.3 * t) + SIDE * ((i - 1) * 0.3 * t) + UP * (0.15 * t - 0.8 * t * t)
            fo.rotation_euler = (R_(40 * i + 220 * t), R_(30 + 160 * t), R_(90 * i + 280 * t))
            fo.keyframe_insert("location", frame=fr); fo.keyframe_insert("rotation_euler", frame=fr)
        key_vis(fo, 63, 259)
    # ---- camera: head-and-chest against the sky, slow orbit through bullet-time, then ease back
    H0 = cen - FWD * 0.06 + UP * 0.02
    def orb(fr, deg, dist, h, lens, fst=8, tg=None):
        a = R_(deg)
        dvec = (FWD * math.cos(a) + SIDE * math.sin(a))
        t_ = tg or H0
        cam_key(fr, t_ + dvec * dist + UP * h, t_, lens, fst)
    orb(1, 70, 0.75, 0.02, 50); orb(61, 55, 0.62, 0.0, 50); orb(121, 35, 0.66, 0.04, 50)
    orb(200, 25, 0.80, 0.08, 45, tg=H0 - UP * 0.05); orb(258, 20, 0.85, 0.10, 45, tg=H0 - UP * 0.06)
    return dict(tip=TIPW)


# ================================================================== helpers for clinic props
def lathe(name, prof, seg=40, material=None, smooth=True, cap=False):
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            try: bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

STEEL = mat("Steel_bright", (0.8, 0.82, 0.85, 1), 0.18, 1.0)
STUMP_L = Vector((0.0425, -0.3527, 0.7068)) - (Vector((0.0425, -0.3527, 0.7068)) - Vector((0.0509, -0.3646, 0.7622))).normalized() * 0.027
TIP_C = sum((v.co for v in TIP.data.vertices), Vector()) / len(TIP.data.vertices)    # TIP mesh is in head-bone space
def stump_w(f):
    """world centre of the missing beak tip at frame f (the stump front sits ~1 cm behind it)"""
    sc.frame_set(f); bpy.context.view_layer.update()
    pb = RIG.pose.bones["head"]      # computed from the bone (TIP itself may be hidden = not evaluated)
    return RIG.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0)) @ TIP_C

def head_tail_matrix(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    pb = RIG.pose.bones["head"]
    return RIG.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))

# ================================================================== SHOT 2: food slips out (f259-625)
def shot2():
    # bowl stand in front of the eagle (stainless bowl on a chromed pedestal), meat chunk in the bowl
    DIP = dict(body=14, neck=18, head=16)
    pose(259, body=2, neck=0, head=4, yaw=-6)
    pose(300, body=2, neck=0, head=4, yaw=-4)
    pose(335, **DIP); 
    bpy.context.view_layer.update()
    lip = stump_w(335)                      # where the beak front reaches at full dip
    bowl_c = Vector((lip.x, lip.y, 0.0)) + FWD * 0.015
    bowl_top = lip.z - 0.035                # meat top sits just under the beak front
    stand_h = bowl_top - 0.885 - 0.045
    stand = lathe("Bowl_stand", [(0.0, 0.0), (0.075, 0.0), (0.078, 0.006), (0.07, 0.012), (0.014, 0.018), (0.011, 0.03),
                                 (0.011, stand_h - 0.01), (0.03, stand_h - 0.004), (0.035, stand_h), (0.0, stand_h)], 40, STEEL)
    stand.location = (bowl_c.x, bowl_c.y, 0.885)
    bowl = lathe("Bowl", [(0.0, 0.0), (0.045, 0.0), (0.07, 0.012), (0.085, 0.04), (0.092, 0.047), (0.088, 0.047), (0.081, 0.041),
                          (0.066, 0.016), (0.043, 0.004), (0.0, 0.004)], 48, STEEL)
    bowl.location = (bowl_c.x, bowl_c.y, 0.885 + stand_h)
    meat = import_glb(os.path.join(ASSETS, "meat.glb"), "Meat", size=0.075)
    meat.rotation_mode = 'XYZ'
    rest = Vector((bowl_c.x, bowl_c.y, 0.885 + stand_h + 0.004 + meat.dimensions.z * 0.5))
    rest_rot = Euler((0, 0, R_(30)))
    meat.location = rest; meat.rotation_euler = rest_rot
    meat.keyframe_insert("location", frame=259); meat.keyframe_insert("rotation_euler", frame=259)
    # ---- two failed bites: dip, grab (meat follows the beak), lift, meat slips and drops back into the bowl
    def bite(f_dip, f_grab, f_lift, f_slip, f_land, slide):
        pose(f_dip, **DIP)
        pose(f_grab, body=DIP["body"] - 2, neck=DIP["neck"] - 2, head=DIP["head"] + 4)
        pose(f_lift, body=4, neck=-6, head=0, yaw=4)
        # meat rides with the beak from grab to slip (baked every 2 frames)
        sc.frame_set(f_grab); bpy.context.view_layer.update()
        M0 = head_matrix(f_grab); off = M0.inverted() @ Matrix.LocRotScale(meat.location.copy() + UP * 0.012, meat.rotation_euler.to_quaternion(), None)
        for f in range(f_grab, f_slip + 1, 2):
            W = head_matrix(f) @ off
            meat.location = W.to_translation(); meat.rotation_euler = W.to_euler('XYZ')
            meat.keyframe_insert("location", frame=f); meat.keyframe_insert("rotation_euler", frame=f)
        sc.frame_set(f_slip); bpy.context.view_layer.update()
        p0 = meat.location.copy(); r0 = meat.rotation_euler.copy()
        land = rest + slide
        for i, f in enumerate(range(f_slip, f_land + 1, 2)):
            t = (f - f_slip) / (f_land - f_slip)
            meat.location = p0.lerp(land, t) + UP * (0.02 * math.sin(math.pi * t) * (1 - t)) - UP * 0.0 * t
            meat.location.z = p0.z + (land.z - p0.z) * (t * t)
            meat.rotation_euler = (r0.x * (1 - t), r0.y * (1 - t) + R_(25) * t, r0.z + R_(40) * t)
            meat.keyframe_insert("location", frame=f); meat.keyframe_insert("rotation_euler", frame=f)
        return land
    land1 = bite(318, 335, 372, 360, 378, FWD * 0.01)
    meat.location = land1; meat.keyframe_insert("location", frame=430)
    pose(400, body=4, neck=-4, head=2, yaw=-10)
    pose(430, body=4, neck=-2, head=4, yaw=-4)
    land2 = bite(452, 470, 508, 497, 515, FWD * 0.02 + SIDE * 0.01)
    meat.location = land2; meat.keyframe_insert("location", frame=625)
    # frustration: head shake, then a look away
    pose(535, body=4, neck=-6, head=0, yaw=22, roll=10)
    pose(545, body=4, neck=-6, head=0, yaw=-22, roll=-10)
    pose(555, body=4, neck=-6, head=0, yaw=18, roll=8)
    pose(566, body=4, neck=-6, head=0, yaw=-8)
    pose(600, body=2, neck=-10, head=-4, yaw=-30)
    pose(625, body=2, neck=-10, head=-4, yaw=-32)
    # camera: profile push-in on the bites, then an arc to 3/4 front for the second try
    sc.frame_set(300); bpy.context.view_layer.update()
    hc = eagle_world((0.12, -0.28, 0.70)); bw = Vector((bowl_c.x, bowl_c.y, 0.885 + stand_h + 0.04))
    mid = hc.lerp(bw, 0.5)
    cam_cut(259)
    cam_key(259, mid + SIDE * 1.05 + FWD * 0.30 + UP * 0.05, mid, 40, 9)
    cam_key(400, mid + SIDE * 0.80 + FWD * 0.25 + UP * 0.03, mid, 40, 9)
    cam_key(450, mid + SIDE * 0.55 + FWD * 0.62 + UP * 0.02, mid + UP * 0.02, 40, 9)
    cam_key(530, mid + SIDE * 0.45 + FWD * 0.55 + UP * 0.02, mid + UP * 0.03, 40, 9)
    cam_key(600, mid + SIDE * 0.50 + FWD * 0.60 + UP * 0.06, hc, 40, 9)
    return dict(meat=meat, bowl=bowl, stand=stand, mid=mid)

if "all" in SHOTS or "1" in SHOTS:
    S1 = shot1()
if "all" in SHOTS or "2" in SHOTS:
    S2 = shot2()

# ================================================================== SHOT 3: rescuers reveal (f625-781)
CAST = os.environ.get("CAST_BLEND", "/tmp/claude-0/s/532320985015/scratchpad/cast.blend")
exec(open(os.path.join(HERE, "rig_cast.py")).read())
def shot3():
    with bpy.data.libraries.load(CAST, link=False) as (src, dst):
        dst.objects = ["Adam", "Mia"]
    adam, mia = dst.objects
    for o in (adam, mia):
        sc.collection.objects.link(o); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    ra = rig_cast(adam, 0.205, 0.235, 0.255, 0.157, 0.205)
    rm = rig_cast(mia, 0.16, 0.19, 0.205, 0.13, 0.195)
    # behind the table (north side), facing the eagle / camera (-Y); Tripo fronts face +X -> yaw about -90
    for r, loc, yaw in ((ra, (6.55, 0.66, 0.0), -84), (rm, (7.47, 0.64, 0.0), -97)):
        r.location = loc; r.rotation_euler = (0, 0, R_(yaw))
    # natural acting: settle, lean in over the table, reach the forearms forward, heads to the eagle
    cast_pose(ra, 625, lean=2, head_pitch=4, head_yaw=10, uarm_L=3, uarm_R=3, farm_L=8, farm_R=6)
    cast_pose(ra, 660, lean=5, head_pitch=8, head_yaw=16, uarm_L=6, uarm_R=5, farm_L=16, farm_R=12)
    cast_pose(ra, 705, lean=10, head_pitch=14, head_yaw=20, head_roll=-4, uarm_L=10, uarm_R=8, farm_L=20, farm_R=16)
    cast_pose(ra, 781, lean=12, head_pitch=16, head_yaw=18, head_roll=-3, uarm_L=12, uarm_R=9, farm_L=22, farm_R=18)
    cast_pose(rm, 625, lean=1, head_pitch=3, head_yaw=-8, uarm_L=2, uarm_R=3, farm_L=6, farm_R=8)
    cast_pose(rm, 672, lean=6, head_pitch=9, head_yaw=-16, head_roll=5, uarm_L=6, uarm_R=7, farm_L=14, farm_R=18)
    cast_pose(rm, 718, lean=11, head_pitch=15, head_yaw=-22, head_roll=6, uarm_L=9, uarm_R=11, farm_L=18, farm_R=22)
    cast_pose(rm, 781, lean=12, head_pitch=16, head_yaw=-20, head_roll=4, uarm_L=10, uarm_R=12, farm_L=19, farm_R=23)
    for o in (adam, mia):
        key_vis(o, 625, 781)
    hc = eagle_world((0.12, -0.28, 0.70))
    mid = Vector((7.0, 0.35, 1.30))
    cam_key(625, hc + SIDE * 0.50 + FWD * 0.55 + UP * 0.06, hc, 40, 9)
    cam_key(700, mid + FWD * 2.25 + UP * 0.25, mid, 32, 11)
    cam_key(745, mid + FWD * 2.05 + UP * 0.22, mid - UP * 0.05, 32, 11)
    cam_key(781, hc + FWD * 0.95 + SIDE * 0.25 + UP * 0.10, hc, 40, 9)
    return dict(adam=adam, mia=mia, ra=ra, rm=rm)

if "all" in SHOTS or "3" in SHOTS:
    S3 = shot3()

# ================================================================== gloved forearms (MPFB vets, masked to forearm + hand)
exec(open(os.path.join(HERE, "..", "..", "pipeline", "hand_poses.py")).read())
def setup_forearm(vet, side, loc, yaw_deg, skin_tint=None):
    rig = ob(vet); rig.location = loc; rig.rotation_euler = (0, 0, R_(yaw_deg))
    body = ob(vet + ".body")
    for ch in [o for o in sc.objects if o.parent == rig and o != body]:
        ch.hide_render = True; ch.hide_viewport = True
    keep = ("lowerarm", "wrist", "finger", "metacarpal", "palm")
    vg = body.vertex_groups.new(name="forearm_vis")
    names = {g.index: g.name for g in body.vertex_groups}
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if names[g.group].endswith("." + side) and names[g.group].startswith(keep))
        if w > 0.5: vg.add([v.index], 1.0, 'REPLACE')
    m = body.modifiers.new("forearm_only", 'MASK'); m.vertex_group = "forearm_vis"
    while body.modifiers.find("forearm_only") > 1:
        bpy.ops.object.modifier_move_up({"object": body}, modifier="forearm_only") if False else None
        break
    if skin_tint and body.active_material:
        for mt in body.data.materials:
            if mt and "glove" not in mt.name.lower() and mt.use_nodes:
                for n in mt.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].is_linked:
                        src = n.inputs["Base Color"].links[0].from_socket
                        mx = mt.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                        mx.inputs["Factor"].default_value = 1.0; mx.inputs[7].default_value = skin_tint
                        mt.node_tree.links.new(src, mx.inputs[6]); mt.node_tree.links.new(mx.outputs[2], n.inputs["Base Color"])
    return rig, body

def pinch_at(rig, s, frame, C, fdir, pnorm=Vector((0, 0, -1))):
    """palm-down approach along fdir; thumb+index tips meet at C"""
    fW = (fdir - pnorm * fdir.dot(pnorm)).normalized()
    place_hand(rig, s, frame, C - fW * 0.075 - pnorm * 0.02, pnorm, fW)
    rot0 = _pose_rots(rig, s, "pinch"); Mw = rig.matrix_world
    _key(rig, s, rot0, frame, 1.0)
    for _ in range(3):
        sc.frame_set(int(frame)); H = _Hand(rig, s); F = H.fk(rot0)
        pp = Mw @ ((F[_b(1, 3, s)][1] + F[_b(2, 3, s)][1]) / 2)
        pb = rig.pose.bones["IK_hand." + s]; delta = Mw.inverted().to_3x3() @ (C - pp)
        pb.location = pb.location + rig.data.bones["IK_hand." + s].matrix_local.to_3x3().inverted() @ delta
        pb.keyframe_insert("location", frame=frame, group=pb.name)

def pinch_point(rig, s, f):
    sc.frame_set(f); bpy.context.view_layer.update()
    pb1 = rig.pose.bones[_b(1, 3, s)]; pb2 = rig.pose.bones[_b(2, 3, s)]
    return rig.matrix_world @ ((pb1.tail + pb2.tail) / 2)

def wing_contact(side_vec, height_frac=0.62, f=800):
    """ray from outside the eagle's flank toward its centre -> (point, normal) on the folded wing"""
    sc.frame_set(f); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    c = RIG.matrix_world @ RIG.data.bones["body"].head_local
    c = c + UP * (0.18) - FWD * 0.04
    o = c + side_vec * 0.6
    hit, loc, nrm, idx, obj, mw = sc.ray_cast(dg, o, (c - o).normalized())
    return loc, nrm, obj

# ================================================================== SHOT 4: the mould (f781-1057)
PUTTY = mat("Putty_grey", (0.20, 0.21, 0.23, 1), 0.5, spec=0.4)
def beak_dir(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    pb = RIG.pose.bones["head"]; d = (RIG.matrix_world.to_3x3() @ (pb.tail - pb.head)); d.z = 0
    return d.normalized()

def place_vet(rig, side, shoulder_w, face_dir, frame=None):
    th = math.atan2(face_dir.x, -face_dir.y)
    rig.rotation_mode = 'XYZ'; rig.rotation_euler = (0, 0, th)
    sh = rig.data.bones["upperarm01." + side].head_local
    rig.location = shoulder_w - Matrix.Rotation(th, 3, 'Z') @ sh
    if frame is not None:       # the rig object holds this placement from `frame` on (constant keys)
        rig.keyframe_insert("location", frame=frame); rig.keyframe_insert("rotation_euler", frame=frame)
        for fc in _fcurves(rig.animation_data.action):
            if fc.data_path in ("location", "rotation_euler"):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    bpy.context.view_layer.update()

def macro_cam(f, BKc, BD, dist=0.40, side_off=0.14, up=0.05):
    left = UP.cross(BD).normalized()                 # from the beak's point of view: its left
    cam = BKc + BD * dist + left * side_off + UP * up
    v = (BKc - cam).normalized(); right = v.cross(UP).normalized()
    return cam, v, right

def shot4():
    pose(781, body=2, neck=-6, head=2, yaw=-6); pose(1057, body=2, neck=-6, head=2, yaw=-4)
    BK = stump_w(820); BD = beak_dir(820)
    cam, v, right = macro_cam(820, BK, BD)
    print("S4 BK", tuple(round(x, 3) for x in BK), "BD", tuple(round(x, 2) for x in BD))
    # Adam's gloved left hand (VetB) rests flat on the eagle's shoulder/wing on the frame-left side
    rigB, bodyB = setup_forearm("VetB", "L", Vector((0, 0, 0)), 0, skin_tint=(0.78, 0.62, 0.5, 1))
    sc.frame_set(820); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hc = RIG.matrix_world @ RIG.pose.bones["neck"].head
    tgt = hc - UP * 0.02 + v * 0.03
    o = tgt - right * 0.5 - v * 0.10
    hit, p, n, idx, hobj, mw = sc.ray_cast(dg, o, (tgt - o).normalized())
    print("WING", hobj.name if hobj else None, tuple(round(x, 3) for x in p))
    shB = p - right * 0.40 + v * 0.30 + UP * 0.12
    place_vet(rigB, "L", shB, (p - shB).normalized(), frame=781)
    fdir = (-UP * 0.5 + right * 0.5 - v * 0.2).normalized()
    place_hand(rigB, "L", 781, p + n * 0.05 + UP * 0.03, -n, fdir)
    place_hand(rigB, "L", 800, p + n * 0.012, -n, fdir)
    place_hand(rigB, "L", 812, p, -n, fdir, skin=0.010)
    place_hand(rigB, "L", 1057, p, -n, fdir, skin=0.010)
    apply_pose(rigB, "L", "relaxed", 781); apply_pose(rigB, "L", "flat_palm", 812); apply_pose(rigB, "L", "flat_palm", 1057)
    # Mia's gloved right hand (VetA) brings a grey putty ball onto the stump from frame right, presses, pulls it away
    rigA, bodyA = setup_forearm("VetA", "R", Vector((0, 0, 0)), 0)
    app = (-right * 0.85 - v * 0.15 + UP * 0.0).normalized()       # hand moves right -> left onto the beak front
    place_vet(rigA, "R", BK - app * 0.36 + UP * 0.16 + v * 0.12, app, frame=781)
    r = 0.016
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=r)
    ball = bpy.context.active_object; ball.name = "Putty"; ball.data.materials.append(PUTTY)
    for p_ in ball.data.polygons: p_.use_smooth = True
    press = BK + BD * 0.004
    path = ((781, press - app * 0.20 + UP * 0.05), (840, press - app * 0.05 + UP * 0.01), (877, press), (930, press),
            (975, press - app * 0.05 + UP * 0.01 - v * 0.02), (1010, press - app * 0.10 + UP * 0.03 - v * 0.05), (1057, press - app * 0.11 + UP * 0.035 - v * 0.06))
    for f, C in path:
        pinch_at(rigA, "R", f, C - app * r * 0.9 - UP * r * 0.6, app, pnorm=UP)    # palm up under the beak: the hand never covers the face
    # imprint: putty vertices that would be inside the eagle at the press are pushed onto the beak surface
    sc.frame_set(877); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); Ee = E.evaluated_get(dg)
    ball.location = press; bpy.context.view_layer.update()
    mesh_e = Ee.to_mesh()
    import mathutils.bvhtree as bvt
    tree = bvt.BVHTree.FromPolygons([Ee.matrix_world @ vv.co for vv in mesh_e.vertices], [tuple(p_.vertices) for p_ in mesh_e.polygons])
    moved = 0
    for vv in ball.data.vertices:
        w = ball.matrix_world @ vv.co
        loc, nrm, idx, d = tree.find_nearest(w)
        if loc is not None and d < 0.03 and (w - loc).dot(nrm) < 0:
            vv.co = ball.matrix_world.inverted() @ (loc - nrm * 0.0005); moved += 1
    Ee.to_mesh_clear()
    print("IMPRINT verts", moved)
    for f, C in path:
        print("PINCH err", f, round((pinch_point(rigA, "R", f) - (C - app * r * 0.9 - UP * r * 0.6)).length, 4))
    for f in range(781, 1058, 2):
        pp = pinch_point(rigA, "R", f)
        ball.location = pp + app * r * 0.9 + UP * r * 0.6; ball.keyframe_insert("location", frame=f)
    key_vis(ball, 781, 1058)
    for b in (bodyA, bodyB):
        key_vis(b, 781, 1058)
    for nm in ("Bowl", "Bowl_stand", "Meat"):
        if nm in bpy.data.objects: key_vis(ob(nm), 1, 781)
    cam_cut(781)
    c0, _, _ = macro_cam(781, BK, BD, 0.56, 0.18, 0.07)
    c1, _, _ = macro_cam(930, BK, BD, 0.48, 0.14, 0.06)
    c2, _, _ = macro_cam(1057, BK, BD, 0.46, 0.10, 0.08)
    cam_key(781, c0, BK - UP * 0.04, 45, 11); cam_key(930, c1, BK - UP * 0.03, 45, 11); cam_key(1057, c2, BK - app * 0.06 - UP * 0.01, 45, 11)
    return dict(ball=ball, rigA=rigA, rigB=rigB, bodyA=bodyA, bodyB=bodyB, BK=BK, BD=BD)

if "all" in SHOTS or "4" in SHOTS:
    S4 = shot4()

# ================================================================== tip geometry helpers (bone space -> print space)
def tip_cap():
    """largest polygon of the tip piece = the fracture cap; returns (centre, outward normal) in TIP (bone) space"""
    me = TIP.data
    p = max(me.polygons, key=lambda q: q.area)
    return p.center.copy(), p.normal.copy()
CAPC, CAPN = tip_cap()
PRINT_ROT = CAPN.rotation_difference(Vector((0, 0, -1))).to_matrix()   # cap face down, hook up
def print_mesh(name):
    me = TIP.data.copy(); me.name = name
    me.transform(Matrix.Translation(-CAPC)); me.transform(PRINT_ROT.to_4x4())
    zs = [v.co.z for v in me.vertices]; me.transform(Matrix.Translation((0, 0, -min(zs))))
    me.materials.clear()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    sub = o.modifiers.new("smooth", 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    return o, max(zs) - min(zs)

def print_material(name, clip=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = srgb("F3E2B0"); b.inputs["Roughness"].default_value = 0.42
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    # layer lines (0.25 mm) as bump
    mz = N.new("ShaderNodeMath"); mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = 2 * math.pi / 0.00025; L.new(sp.outputs[2], mz.inputs[0])
    sn = N.new("ShaderNodeMath"); sn.operation = 'SINE'; L.new(mz.outputs[0], sn.inputs[0])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.00008
    L.new(sn.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    if clip:
        hv = N.new("ShaderNodeValue"); hv.name = "H"; hv.outputs[0].default_value = 1.0
        lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; L.new(sp.outputs[2], lt.inputs[0]); L.new(hv.outputs[0], lt.inputs[1])
        tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
        L.new(lt.outputs[0], mx.inputs[0]); L.new(tp.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
        # glowing top layer just under the nozzle
        d = N.new("ShaderNodeMath"); d.operation = 'SUBTRACT'; L.new(hv.outputs[0], d.inputs[0]); L.new(sp.outputs[2], d.inputs[1])
        gl = N.new("ShaderNodeMath"); gl.operation = 'LESS_THAN'; gl.inputs[1].default_value = 0.0007; L.new(d.outputs[0], gl.inputs[0])
        em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.45, 0.08, 1); em.inputs[1].default_value = 6.0
        mx2 = N.new("ShaderNodeMixShader"); L.new(gl.outputs[0], mx2.inputs[0]); L.new(mx.outputs[0], mx2.inputs[1])
        ad = N.new("ShaderNodeAddShader"); L.new(mx.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
        L.new(ad.outputs[0], mx2.inputs[2])
        L.new(mx2.outputs[0], N["Material Output"].inputs[0])
    return m

# ================================================================== SHOT 5: CAD on the monitor (f1057-1207)
def shot5():
    scr_c = Vector((9.748, 1.244, 1.043)); n_out = Vector((-1, 0, 0))
    # dark CAD viewport with a grid
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    bgp = bpy.context.active_object; bgp.name = "CAD_bg"
    bgp.rotation_euler = (math.pi / 2, 0, -math.pi / 2); bgp.scale = (0.586, 0.302, 1); bgp.location = scr_c + n_out * 0.0015
    m = bpy.data.materials.new("CAD_bg"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    em = N.new("ShaderNodeEmission"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0])
    def grid(axis_out, k):
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = k; L.new(axis_out, mm.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = 'FRACT'; L.new(mm.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.06; L.new(fr.outputs[0], lt.inputs[0]); return lt
    gx = grid(sp.outputs[0], 24); gy = grid(sp.outputs[1], 12)
    mxv = N.new("ShaderNodeMath"); mxv.operation = 'MAXIMUM'; L.new(gx.outputs[0], mxv.inputs[0]); L.new(gy.outputs[0], mxv.inputs[1])
    mc = N.new("ShaderNodeMix"); mc.data_type = 'RGBA'; L.new(mxv.outputs[0], mc.inputs["Factor"])
    mc.inputs[6].default_value = (0.010, 0.035, 0.09, 1); mc.inputs[7].default_value = (0.03, 0.16, 0.30, 1)
    L.new(mc.outputs[2], em.inputs[0]); em.inputs[1].default_value = 1.6
    L.new(em.outputs[0], N["Material Output"].inputs[0]); N.remove(N["Principled BSDF"])
    bgp.data.materials.append(m)
    # model: wireframe scan of the stump (cyan) + the missing section (orange), projected flat on the screen
    flat = bpy.data.objects.new("CAD_flat", None); sc.collection.objects.link(flat)
    flat.location = scr_c + n_out * 0.003; flat.scale = (0.02, 1, 1)
    spin = bpy.data.objects.new("CAD_spin", None); sc.collection.objects.link(spin); spin.parent = flat
    spin.rotation_mode = 'XYZ'
    # stump region from the eagle mesh (rest, eagle space) around the beak
    me = E.data; cs = STUMP_L
    keep = {v.index for v in me.vertices if (v.co - cs).length < 0.05}
    bm = bmesh.new(); vm = {}
    for p in me.polygons:
        if all(i in keep for i in p.vertices):
            vs = []
            for i in p.vertices:
                if i not in vm: vm[i] = bm.verts.new(me.vertices[i].co - cs)
                vs.append(vm[i])
            try: bm.faces.new(vs)
            except ValueError: pass
    sm = bpy.data.meshes.new("CAD_stump"); bm.to_mesh(sm); bm.free()
    stump = bpy.data.objects.new("CAD_stump", sm); sc.collection.objects.link(stump)
    dc = stump.modifiers.new("dec", 'DECIMATE'); dc.ratio = 0.12
    w = stump.modifiers.new("wire", 'WIREFRAME'); w.thickness = 0.0005
    stump.data.materials.append(mat("CAD_cyan", (0.1, 0.8, 1.0, 1), 0.5, emit=(0.15, 0.85, 1.0, 1), es=4.0))
    # missing tip in eagle space: TIP mesh is in head-bone space -> back to eagle rest space
    Mt = RIG.data.bones["head"].matrix_local @ Matrix.Translation((0, RIG.data.bones["head"].length, 0))   # bone tail, armature space
    tm = TIP.data.copy(); tm.name = "CAD_tip"; tm.transform(Mt); tm.transform(Matrix.Translation(-cs))
    # armature space == eagle object space (rig matrix == eagle matrix at build)
    tip = bpy.data.objects.new("CAD_tip", tm); sc.collection.objects.link(tip)
    tm.materials.clear(); tm.materials.append(mat("CAD_orange", (1.0, 0.3, 0.0, 1), 0.4, emit=(1.0, 0.25, 0.0, 1), es=2.0))
    for o in (stump, tip):
        o.parent = spin; o.scale = (3.2, 3.2, 3.2)
    spin.rotation_euler = (0, 0, R_(-40)); spin.keyframe_insert("rotation_euler", frame=1057)
    spin.rotation_euler = (0, 0, R_(70)); spin.keyframe_insert("rotation_euler", frame=1207)
    set_interp(spin, 'LINEAR')
    # the orange section is drawn in at f1100 and snaps on at f1180 (slides in along its own axis)
    tip.location = Vector((0, 0, 0)) + (TIP_C - Vector()) * 0
    off = (Mt @ TIP_C - cs) * 3.2
    tip.location = off * 0.9; tip.keyframe_insert("location", frame=1100)
    tip.location = (0, 0, 0); tip.keyframe_insert("location", frame=1180)
    for o in (bgp, stump):
        key_vis(o, 1057, 1208)
    key_vis(tip, 1100, 1208)
    cam_cut(1057)
    cam_key(1057, scr_c + n_out * 0.95 + Vector((0, -0.15, 0.10)), scr_c, 40, 8)
    cam_key(1207, scr_c + n_out * 0.55 + Vector((0, -0.06, 0.03)), scr_c, 40, 8)

# ================================================================== SHOT 6: 3D print layer by layer (f1207-1315)
PRINT_MAT = None
def shot6():
    global PRINT_MAT
    bed = Vector((9.660, -1.575, 1.0535))   # top of the gold build plate
    pr, hgt = print_mesh("Print")
    pr.location = bed
    PRINT_MAT = print_material("PLA_print", clip=False); pr.data.materials.append(PRINT_MAT)
    # layer-by-layer growth: boolean INTERSECT with a box whose top rises from the bed to the full height
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    clip = bpy.context.active_object; clip.name = "Print_clip"
    clip.data.transform(Matrix.Translation((0, 0, 0.5)))
    clip.display_type = 'WIRE'; clip.hide_render = True
    clip.location = bed - Vector((0, 0, 0.001)); clip.scale = (0.08, 0.08, 0.0005)
    clip.keyframe_insert("scale", frame=1210)
    clip.scale = (0.08, 0.08, hgt + 0.002); clip.keyframe_insert("scale", frame=1300)
    set_interp(clip, 'LINEAR')
    bo = pr.modifiers.new("grow", 'BOOLEAN'); bo.operation = 'INTERSECT'; bo.object = clip; bo.solver = 'EXACT'
    # stack the boolean before the subdivision
    pr.modifiers.move(pr.modifiers.find("grow"), 0)
    key_vis(pr, 1207, 1316)
    # nozzle rides the top layer: XY traced around that slice of the mesh, tip 0.2 mm above it
    # print head: the old film's steel heater block + a new brass nozzle pointing down (tip = tip0)
    ob("Nozzle").hide_render = True; ob("Nozzle").hide_viewport = True
    blk = ob("Nozzle_block"); mw = blk.matrix_world.copy(); blk.parent = None; blk.matrix_world = mw
    tip0 = Vector((9.682, -1.569, 1.0605))
    blk.matrix_world = Matrix.Translation(tip0 + Vector((0, 0, 0.0085))) @ Matrix.Scale(0.42, 4) @ Matrix.Translation(-Vector((9.682, -1.569, 1.031)))  @ mw
    noz = lathe("Hotend_nozzle", [(0.0, 0.0), (0.0006, 0.0), (0.0016, 0.0022), (0.0034, 0.0042), (0.0034, 0.0062), (0.0, 0.0062)], 24, mat("Brass_noz", srgb("C9A040"), 0.25, 1.0))
    noz.location = tip0
    bpy.context.view_layer.update()
    rest_n = noz.location.copy(); rest_b = blk.location.copy()
    V = [v.co.copy() for v in pr.data.vertices]
    for f in range(1207, 1316, 1):
        t = min(1.0, max(0.0, (f - 1210) / 90))
        h = -0.001 + (hgt + 0.0013) * t
        sl = [v for v in V if abs(v.z - h) < 0.0012] or [max(V, key=lambda v: v.z)]
        ang = f * R_(47)
        c = sum(sl, Vector()) / len(sl)
        pick = max(sl, key=lambda v: math.cos(math.atan2(v.y - c.y, v.x - c.x) - ang))
        tgt = bed + Vector((pick.x, pick.y, max(h, 0) + 0.0002))
        if f >= 1301:       # print done: head lifts 2 cm and parks to the side
            tgt = bed + Vector((0.03, 0.0, hgt + 0.02))
        d = tgt - tip0
        noz.location = rest_n + d; blk.location = rest_b + d
        noz.keyframe_insert("location", frame=f); blk.keyframe_insert("location", frame=f)
    for o in (noz, blk): set_interp(o, 'LINEAR')
    key_vis(noz, 1207, 1316); key_vis(blk, 1207, 1316)
    # the head rides on two chrome X rails (the gantry), which rise with it layer by layer
    for k, dy in enumerate((-0.006, 0.006)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0022, depth=0.9)
        rl = bpy.context.active_object; rl.name = "Gantry_rail%d" % k
        rl.rotation_euler = (0, math.pi / 2, 0); rl.data.materials.append(STEEL)
        for f in range(1207, 1316, 2):
            sc.frame_set(f); bpy.context.view_layer.update()
            bc = sum((blk.matrix_world @ Vector(b) for b in blk.bound_box), Vector()) / 8
            rl.location = Vector((9.62, bc.y + dy, bc.z + 0.002)); rl.keyframe_insert("location", frame=f)
        set_interp(rl, 'LINEAR'); key_vis(rl, 1207, 1316)
    # glowing hot tip of the nozzle
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0012, segments=16, ring_count=8)
    hot = bpy.context.active_object; hot.name = "Nozzle_hot"
    hot.data.materials.append(mat("Hot_tip", (1.0, 0.4, 0.05, 1), 0.3, emit=(1.0, 0.35, 0.03, 1), es=25.0))
    hot.location = tip0; bpy.context.view_layer.update()
    hot.parent = noz; hot.matrix_parent_inverse = noz.matrix_world.inverted()
    key_vis(hot, 1207, 1301)
    cam_cut(1207)
    c = bed + Vector((0, 0, 0.012))
    cam_key(1207, c + Vector((-0.11, -0.09, 0.07)), c, 50, 14)
    cam_key(1315, c + Vector((-0.13, -0.03, 0.065)), c, 50, 14)
    return dict(print=pr, hgt=hgt)

if "all" in SHOTS or "5" in SHOTS:
    S5 = shot5()
if "all" in SHOTS or "6" in SHOTS:
    S6 = shot6()

def key_windows(o, wins):
    """visible only inside the given [start, end) frame windows (hide_render + hide_viewport keyed together)"""
    fr = {1: True}
    for a, b in wins:
        fr[a] = False; fr[b] = True
    if any(a <= 1 for a, b in wins): fr[1] = False
    for f in sorted(fr):
        o.hide_render = fr[f]; o.hide_viewport = fr[f]
        o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)

def place_on(obj, M):
    obj.matrix_world = M
    obj.keyframe_insert("location"); obj.keyframe_insert("rotation_euler")

# ================================================================== SHOTS 7+8: pin, slide on, glue (f1315-1915)
def shot78():
    for f in (1315, 1450, 1600, 1750, 1915):
        pose(f, body=2, neck=-6, head=2, yaw=-4)
    pose(1860, body=2, neck=-6, head=2, yaw=-4)
    pose(1885, body=2, neck=-8, head=0, yaw=14, roll=8)      # small head shake when the glue is set
    pose(1900, body=2, neck=-8, head=0, yaw=-12, roll=-8)
    pose(1912, body=2, neck=-6, head=2, yaw=-2)
    BK = stump_w(1400); BD = beak_dir(1400)
    Mt = head_tail_matrix(1400)
    sc.frame_set(1400); bpy.context.view_layer.update()
    hb = RIG.matrix_world @ RIG.pose.bones["head"].head
    axis = (BK - hb); axis.z *= 0.5; axis.normalize()             # forward along the head, toward where the tip was
    SF = Mt @ CAPC                                               # stump front = fracture face centre
    left = UP.cross(Vector((axis.x, axis.y, 0)).normalized()).normalized()
    rigA = ob("VetA"); rigB = ob("VetB"); bodyA = ob("VetA.body"); bodyB = ob("VetB.body")
    # ---- pin: 12 mm steel, pushed half into the stump along the axis
    pin = lathe("Pin_steel", [(0.0, 0.0), (0.0011, 0.0), (0.0013, 0.0005), (0.0013, 0.0115), (0.0010, 0.012), (0.0, 0.012)], 20, STEEL)
    q = Vector((0, 0, 1)).rotation_difference(axis)
    def pin_at(f, inside):                    # inside = how much of the pin is in the stump (m)
        base = SF - axis * inside             # pin's inner end
        pin.matrix_world = Matrix.Translation(base) @ q.to_matrix().to_4x4()
        pin.keyframe_insert("location", frame=f); pin.keyframe_insert("rotation_euler", frame=f)
    pin.rotation_mode = 'XYZ'
    # Mia's hand (VetA, right) comes in along the beak axis from frame right, pinching the pin's outer end
    shA = SF + axis * 0.42 + UP * 0.14 - left * 0.12      # shoulder on the far side: the hand never hides the beak
    place_vet(rigA, "R", shA, -axis, frame=1315)
    path = [(1315, -0.10), (1357, -0.012), (1453, 0.006)]
    for f, ins in path:
        pin_at(f, ins)
        sc.frame_set(f); bpy.context.view_layer.update()
        outer = SF - axis * ins + axis * 0.012
        pinch_at(rigA, "R", f, outer + axis * 0.0015, -axis)
    pin_at(1915, 0.006)
    for f in range(1315, 1454, 2):          # pin rides the pinch until released
        sc.frame_set(f)
    # release + withdraw (hand only)
    pinch_at(rigA, "R", 1465, SF + axis * 0.0215, -axis)
    apply_pose(rigA, "R", "relaxed", 1475)
    place_hand(rigA, "R", 1501, SF + axis * 0.16 + UP * 0.05, Vector((0, 0, -1)), -axis)
    place_hand(rigA, "R", 1560, SF + axis * 0.28 + UP * 0.10, Vector((0, 0, -1)), -axis)
    key_windows(pin, [(1315, 1916)])
    # ---- prosthetic: a copy of the printed piece; slides home along the pin, then a bone-parented copy takes over
    pro, hgt = print_mesh("Prosthetic_hand"); pro.data.materials.append(PRINT_MAT or print_material("PLA_print2", clip=False))
    seat = Mt @ Matrix.Translation(CAPC) @ PRINT_ROT.inverted().to_4x4()     # print space -> world, seated on the stump
    zs = [v.co.z for v in TIP.data.vertices]
    # print_mesh shifted z so the cap sits at z=0 relative to CAPC after rotation; recompute that shift
    rz = min((PRINT_ROT @ (v.co - CAPC)).z for v in TIP.data.vertices)
    seat = seat @ Matrix.Translation((0, 0, rz))
    pro.rotation_mode = 'XYZ'
    for f, d in ((1573, 0.09), (1645, 0.010), (1669, 0.010), (1717, 0.0)):
        pro.matrix_world = Matrix.Translation(axis * d) @ seat
        pro.keyframe_insert("location", frame=f); pro.keyframe_insert("rotation_euler", frame=f)
        sc.frame_set(f); bpy.context.view_layer.update()
        tipp = pro.matrix_world @ Vector((0, 0, hgt * 0.62))
        pinch_at(rigA, "R", f, tipp, -axis)
    pinch_at(rigA, "R", 1729, (Matrix.Translation(axis * 0.004) @ seat) @ Vector((0, 0, hgt * 0.62)), -axis)
    apply_pose(rigA, "R", "relaxed", 1735)
    place_hand(rigA, "R", 1765, SF + axis * 0.30 + UP * 0.10, Vector((0, 0, -1)), -axis)
    on = bpy.data.objects.new("Prosthetic_on", pro.data); sc.collection.objects.link(on)
    on.matrix_world = seat; parent_to_bone(on, RIG, "head")
    key_windows(pro, [(1573, 1717)])
    key_windows(on, [(1717, 99999)])
    key_windows(bodyA, [(781, 1058), (1315, 1766)])
    # ---- glue: Adam's hand (VetB, left) with the dental glue syringe from below-front, a bead grows on the seam
    syr = ob("Glue_syringe"); syr.rotation_mode = 'QUATERNION'
    seam = SF + UP * 0.0045 + axis * 0.001                       # top of the seam (culmen)
    sd = (-axis * 0.45 - UP * 0.80 - left * 0.25).normalized()          # syringe points down onto the seam from above-front
    hand_side = seam - sd * 0.075
    rq = Vector((0, -1, 0)).rotation_difference(sd)
    # syringe needle tip in its own space (world now, on the table): needle min-y end
    syr_tip_now = Vector((7.36, 0.12, 0.8935)); M0 = syr.matrix_world.copy()
    shB = seam - sd * 0.42 - left * 0.08
    place_vet(rigB, "L", shB, sd, frame=1765)
    def syr_at(f, back):
        T = Matrix.Translation(seam - sd * back) @ rq.to_matrix().to_4x4() @ Matrix.Translation(-syr_tip_now) @ Matrix.Translation(M0.translation) @ M0.to_quaternion().to_matrix().to_4x4()
        # keep M0's rotation relative: world = T_tip * R * (M0 relative to its tip)
        Wm = Matrix.Translation(seam - sd * back) @ rq.to_matrix().to_4x4() @ Matrix.Translation(-syr_tip_now) @ M0
        syr.matrix_world = Wm
        syr.keyframe_insert("location", frame=f); syr.keyframe_insert("rotation_quaternion", frame=f)
        sc.frame_set(f); bpy.context.view_layer.update()
        pinch_at(rigB, "L", f, seam - sd * (back + 0.075), sd)
    for f, back in ((1765, 0.12), (1777, 0.0005), (1850, 0.0005), (1880, 0.09)):
        syr_at(f, back)
    key_windows(syr, [(1765, 1881)])
    key_windows(bodyB, [(781, 1058), (1765, 1881)])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12)
    bead = bpy.context.active_object; bead.name = "Glue_bead_seam"
    bead.data.materials.append(mat("Dental_glue", (0.92, 0.95, 1.0, 1), 0.05, spec=0.8))
    bead.location = seam
    for f, r in ((1777, 0.0003), (1850, 0.0028)):
        bead.scale = (r * 1.6, r * 1.6, r); bead.keyframe_insert("scale", frame=f)
    bead.rotation_mode = 'QUATERNION'; bead.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(UP)
    sc.frame_set(1777); bpy.context.view_layer.update()
    parent_to_bone(bead, RIG, "head")
    key_windows(bead, [(1777, 99999)])
    # ---- camera: profile macro from the eagle's left; beak points to frame right
    cam_cut(1315)
    def pc(f, dist, fw, up, lens=45, tg=None):
        cam_key(f, SF + left * dist + axis * fw + UP * up, tg or (SF - axis * 0.025 - UP * 0.005), lens, 14)
    pc(1315, 0.33, 0.06, 0.05); pc(1453, 0.29, 0.05, 0.04); pc(1530, 0.26, 0.04, 0.04)
    pc(1573, 0.30, 0.05, 0.05); pc(1717, 0.27, 0.04, 0.04); pc(1765, 0.29, 0.02, 0.05)
    pc(1850, 0.26, 0.01, 0.05); pc(1914, 0.30, 0.0, 0.06)
    return dict(SF=SF, axis=axis)

if "all" in SHOTS or "7" in SHOTS:
    S78 = shot78()

# ================================================================== SHOT 9: outdoors, she eats again (f1915-2521)
def shot9():
    OUT = Vector((-0.15, -3.75, 1.245))
    RIG.location = OUT; RIG.keyframe_insert("location", frame=1915)
    set_interp(RIG, 'CONSTANT')
    sc.frame_set(1950); bpy.context.view_layer.update()
    DIP = dict(body=14, neck=18, head=16)
    pose(1915, body=0, neck=-8, head=0, yaw=-10)
    pose(2000, body=0, neck=-6, head=2, yaw=10)
    pose(2090, body=2, neck=-2, head=6, yaw=-6)
    pose(2179, body=4, neck=0, head=8, yaw=0)
    pose(2200, body=0, neck=-10, head=-4, yaw=0)            # anticipation: head rises
    pose(2240, **DIP)
    lip = stump_w(2240)
    BD_OUT = beak_dir(1950)
    # feeding post (an upright log) in front of the perch, fish on top within reach of the beak
    post_top = lip.z - 0.03
    src = ob("Perch_enclosure")
    post = bpy.data.objects.new("Feeding_post", src.data); sc.collection.objects.link(post)
    post.rotation_euler = (0, math.pi / 2, R_(20))
    post.location = Vector((lip.x, lip.y, post_top - 0.6))
    bpy.context.view_layer.update()
    bb = [post.matrix_world @ Vector(b) for b in post.bound_box]
    top_now = max(p.z for p in bb)
    cx = sum((p.x for p in bb)) / 8; cy = sum((p.y for p in bb)) / 8
    post.location += Vector((lip.x - cx, lip.y - cy, post_top - top_now))
    bpy.context.view_layer.update()
    bb = [post.matrix_world @ Vector(b) for b in post.bound_box]
    post_top = max(p.z for p in bb)
    print("S9 lip", tuple(round(x, 3) for x in lip), "post top", round(post_top, 3))
    key_windows(post, [(1915, 99999)])
    fish = import_glb(os.path.join(ASSETS, "trout.glb"), "Trout", size=0.30)
    fish.rotation_mode = 'XYZ'
    # longest axis of the trout along the beak direction
    ax = max(range(3), key=lambda i: fish.dimensions[i])
    fish.rotation_euler = (0, 0, math.atan2(BD_OUT.y, BD_OUT.x) - (0 if ax == 0 else math.pi / 2))
    bpy.context.view_layer.update()
    lowz = min((fish.matrix_world @ Vector(b)).z for b in fish.bound_box) - fish.location.z
    fish.location = Vector((lip.x, lip.y, post_top - lowz)) - BD_OUT * 0.06
    bpy.context.view_layer.update()
    # the chunk she tears off: the head-end 30% of the fish (split in fish space along its long axis)
    me = fish.data; co = [v.co[ax] for v in me.vertices]; lo, hi = min(co), max(co)
    nrm = Vector([1.0 if i == ax else 0.0 for i in range(3)])
    # which end faces the beak?
    endp = fish.matrix_world @ (nrm * hi); endm = fish.matrix_world @ (nrm * lo)
    if (endm - lip).length < (endp - lip).length:
        nrm = -nrm; cut = nrm * (-(lo + 0.3 * (hi - lo)))
        cutc = nrm * (-lo) * 0 + Vector([lo + 0.3 * (hi - lo) if i == ax else 0.0 for i in range(3)])
    else:
        cutc = Vector([hi - 0.3 * (hi - lo) if i == ax else 0.0 for i in range(3)])
    chunk = bisect_split(fish, cutc, nrm, "Trout_chunk")
    chunk.rotation_mode = 'XYZ'
    cc = sum((v.co for v in chunk.data.vertices), Vector()) / len(chunk.data.vertices)
    mw = fish.matrix_world.copy()
    chunk.data.transform(Matrix.Translation(-cc)); chunk.matrix_world = mw @ Matrix.Translation(cc)
    chunk.keyframe_insert("location", frame=1915); chunk.keyframe_insert("rotation_euler", frame=1915); chunk.keyframe_insert("scale", frame=1915)
    # bite: tear the chunk off, lift, tilt the head back and swallow
    pose(2258, body=DIP["body"] - 2, neck=DIP["neck"], head=DIP["head"] + 6)
    pose(2300, body=4, neck=-10, head=-6, yaw=6)
    pose(2330, body=2, neck=-16, head=-14, yaw=0)
    pose(2360, body=2, neck=-8, head=0, yaw=-4)
    f_g = 2252
    sc.frame_set(f_g); bpy.context.view_layer.update()
    M0 = head_matrix(f_g); off = M0.inverted() @ chunk.matrix_world
    for f in range(f_g, 2341, 2):
        W = head_matrix(f) @ off
        if f > 2300:
            t = (f - 2300) / 40
            W = W @ Matrix.Scale(max(0.02, 1 - t), 4)
        chunk.matrix_world = W
        chunk.keyframe_insert("location", frame=f); chunk.keyframe_insert("rotation_euler", frame=f); chunk.keyframe_insert("scale", frame=f)
    key_windows(chunk, [(1915, 2340)])
    key_windows(fish, [(1915, 99999)])
    pose(2385, **DIP)
    pose(2405, body=DIP["body"] - 2, neck=DIP["neck"], head=DIP["head"] + 6)
    pose(2440, body=2, neck=-8, head=0, yaw=-8)
    pose(2480, body=0, neck=-12, head=-6, yaw=4)
    pose(2521, body=0, neck=-12, head=-6, yaw=6)
    hc = lip + UP * 0.08
    side = UP.cross(BD_OUT).normalized()
    cam_cut(1915)
    cam_key(1915, hc + side * 0.80 + BD_OUT * 0.30 + UP * 0.02, hc - UP * 0.04, 38, 9)
    cam_key(2100, hc + side * 0.70 + BD_OUT * 0.50 - UP * 0.04, hc - UP * 0.06, 38, 9)
    cam_key(2240, hc + side * 0.65 + BD_OUT * 0.55 - UP * 0.10, hc - UP * 0.08, 38, 9)
    cam_key(2360, hc + side * 0.70 + BD_OUT * 0.50 - UP * 0.12, hc - UP * 0.02, 38, 9)
    cam_key(2521, hc + side * 1.00 + BD_OUT * 0.80 - UP * 0.35, hc + UP * 0.08, 30, 9)
    return dict(fish=fish, chunk=chunk, post=post)

if "all" in SHOTS or "9" in SHOTS:
    S9 = shot9()

# ------------------------------------------------------------------ finish
def key_sun():
    for f in (1, 259, 781, 1057, 1207, 1315, 1915):
        sc.frame_set(f + 1); bpy.context.view_layer.update()
        v = (TGT.matrix_world.translation - CAM.matrix_world.translation); v.z = 0; v.normalize()
        # light travels along v rotated 40 deg, coming from above-behind the camera
        d = Matrix.Rotation(R_(40), 3, 'Z') @ v
        d = (d * math.cos(R_(48)) - UP * math.sin(R_(48))).normalized()
        SUN.rotation_mode = 'QUATERNION'; SUN.rotation_quaternion = d.to_track_quat('-Z', 'Y')
        SUN.keyframe_insert("rotation_quaternion", frame=f)
    # the sun only lights the exteriors (S1 sky, S9 enclosure); the clinic uses its own lights
    for f, e in ((1, 9.0), (259, 0.0), (1915, 9.0)):
        SUN.data.energy = e; SUN.data.keyframe_insert("energy", frame=f)
    for idb in (SUN, SUN.data):
        for fc in _fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# ------------------------------------------------------------------ retime to the client VO (source of truth)
VO_ANCHORS = [(1, 0.0), (61, 0.46), (259, 2.82), (625, 7.06), (781, 8.57), (877, 9.75), (1057, 12.72), (1207, 14.40),
              (1315, 16.06), (1573, 19.32), (1765, 21.02), (1915, 23.14), (2521, 28.90)]
def retime_vo():
    AN = [(o, 1 + t * 60) for o, t in VO_ANCHORS]
    def warp(x):
        if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
        for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
            if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
        return AN[-1][1] + (x - AN[-1][0])
    n = 0
    for act in bpy.data.actions:
        for fc in _fcurves(act):
            for kp in fc.keyframe_points:
                kp.co.x = warp(kp.co.x); kp.handle_left.x = warp(kp.handle_left.x); kp.handle_right.x = warp(kp.handle_right.x); n += 1
            fc.update()
    sc.frame_start, sc.frame_end = 1, 1 + round(28.90 * 60)
    print("RETIMED keys", n, "end", sc.frame_end)

if "all" in SHOTS:
    finish_cam()
    key_sun()
    retime_vo()
    vo = os.environ.get("VO_MP3")
    if vo:
        se = sc.sequence_editor or sc.sequence_editor_create()
        strips = se.strips if hasattr(se, "strips") else se.sequences
        strips.new_sound("VO", vo, channel=1, frame_start=1)
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("ANIM_SAVED", OUT)
