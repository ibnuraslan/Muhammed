# Penguin: Matt LeMoine "Penguin" (CC-BY, Sketchfab via Objaverse). The glTF rig has broken foot binds, so the mesh is
# baked in its imported pose, stray far-off vertices are dropped, and a clean rig is built with automatic weights.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

def import_penguin(path, name="Peng", height=0.66):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    body = [o for o in new if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith("Penguin")][0]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    me.transform(body.matrix_world)
    ob = bpy.data.objects.new(name + ".body", me); bpy.context.collection.objects.link(ob)
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    # drop vertices far from the main cluster (feet of the broken binds land 1000+ units away)
    bm = bmesh.new(); bm.from_mesh(me)
    zs = sorted(v.co.z for v in bm.verts); xs = sorted(v.co.x for v in bm.verts)
    med = Vector((xs[len(xs)//2], sorted(v.co.y for v in bm.verts)[len(xs)//2], zs[len(zs)//2]))
    span = zs[int(len(zs)*0.98)] - zs[int(len(zs)*0.02)]
    far = [v for v in bm.verts if (v.co - med).length > 3 * span]
    print("PENG far verts", len(far), "of", len(bm.verts), "span", span)
    bmesh.ops.delete(bm, geom=far, context='VERTS'); bm.to_mesh(me); bm.free()
    pts = [v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    print("PENG bbox", mn, mx)
    # Y-up or Z-up?  the tallest axis is "up"
    d = mx - mn
    up = max(range(3), key=lambda i: d[i] if i != 0 else -1)
    if up == 1:
        me.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    pts = [v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = height / (mx.z - mn.z)
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    # face -Y: the beak tip is the vertex farthest from the vertical axis at the top quarter
    top = [v.co for v in me.vertices if v.co.z > height * 0.8]
    tip = max(top, key=lambda c: c.to_2d().length)
    yaw = math.atan2(tip.x, -tip.y)
    me.transform(Matrix.Rotation(yaw, 4, 'Z'))
    pts = [v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    print("PENG final bbox", mn, mx, "yaw", math.degrees(yaw))
    for p in me.polygons: p.use_smooth = True
    ob.vertex_groups.clear()
    return ob, mn, mx

def build_rig(ob, mn, mx, name="Peng"):
    """bones (Z up, facing -Y): root at feet, body, chest, neck, head, flipper1/2 L/R, thigh/foot L/R, tail"""
    H = mx.z
    def W(x, y, z): return Vector((x, y, z))
    # find landmarks from the mesh
    co = [v.co for v in ob.data.vertices]
    def width_at(z, band=0.02):
        s = [abs(c.x) for c in co if abs(c.z - z) < band and abs(c.y) < 0.2]
        return max(s) if s else 0
    # flipper root: the widest |x| point in 0.45..0.8 H band
    fl = [c for c in co if 0.35 * H < c.z < 0.85 * H]
    fL = max(fl, key=lambda c: c.x); fR = min(fl, key=lambda c: c.x)
    torso_w = width_at(0.55 * H)
    beak = min([c for c in co if c.z > 0.75 * H], key=lambda c: c.y)
    feet = [c for c in co if c.z < 0.06 * H]
    footfront = min(feet, key=lambda c: c.y) if feet else W(0, -0.08, 0)
    print("PENG landmarks flipL", fL, "flipR", fR, "torso_w", torso_w, "beak", beak, "footfront", footfront)
    ad = bpy.data.armatures.new(name); rig = bpy.data.objects.new(name, ad); bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); eb = ad.edit_bones
    def B(n, h, t, par=None, deform=True):
        b = eb.new(n); b.head = h; b.tail = t; b.use_deform = deform
        if par: b.parent = eb[par]; b.use_connect = False
        return b
    cy = (mn.y + mx.y) / 2 * 0.0
    B("root", W(0, 0, 0), W(0, 0.12, 0), deform=False)
    B("body", W(0, 0.01, 0.16 * H), W(0, 0.01, 0.45 * H), "root")
    B("chest", W(0, 0.01, 0.45 * H), W(0, 0.0, 0.68 * H), "body")
    B("neck", W(0, 0.0, 0.68 * H), W(0, -0.005, 0.80 * H), "chest")
    B("head", W(0, -0.005, 0.80 * H), W(0, -0.01, 0.98 * H), "neck")
    B("beak", W(0, -0.03, 0.86 * H), W(beak.x, beak.y, beak.z), "head")
    sh_z = 0.68 * H
    for s, sx in (("L", 1), ("R", -1)):
        tipc = fL if s == "L" else fR
        root = W(sx * torso_w * 0.75, 0.0, sh_z)
        mid = root.lerp(tipc, 0.5)
        B("flip1." + s, root, mid, "chest"); B("flip2." + s, mid, tipc, "flip1." + s)
        B("thigh." + s, W(sx * 0.06 * H / 0.66, 0.0, 0.2 * H), W(sx * 0.06 * H / 0.66, -0.005, 0.05 * H), "body")
        B("foot." + s, W(sx * 0.06 * H / 0.66, -0.005, 0.03 * H), W(sx * 0.065 * H / 0.66, footfront.y, 0.01), "root")
    B("tail", W(0, 0.06, 0.18 * H), W(0, 0.12, 0.04 * H), "body")
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_NAME')
    weight(ob, rig, H, fL, fR)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    rest_flippers_down(rig, ob)
    return rig

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def weight(ob, rig, H, fL, fR, root_x=None):
    root_x = root_x or 0.25 * H
    VG = {n: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)) for n in [b.name for b in rig.data.bones if b.use_deform]}
    for v in ob.data.vertices:
        x, y, z = v.co; w = {}
        ax = abs(x); s = "L" if x > 0 else "R"; tip = (fL if s == "L" else fR).x
        if ax > root_x - 0.02 and 0.25 * H < z < 0.85 * H:
            t = (ax - root_x) / (abs(tip) - root_x)
            f = _ss((ax - (root_x - 0.02)) / 0.04)          # blend from the chest into the flipper
            w["chest"] = 1 - f
            w["flip1." + s] = f * (1 - _ss((t - 0.35) / 0.3)); w["flip2." + s] = f * _ss((t - 0.35) / 0.3)
        elif z < 0.075 * H:
            w["foot." + s] = 1.0
        elif z < 0.2 * H and ax > 0.02:
            u = _ss((z - 0.075 * H) / (0.12 * H)); w["foot." + s] = (1 - u) * 0.6; w["thigh." + s] = (1 - u) * 0.4 + u * 0.5; w["body"] = u * 0.5
        else:
            if y > 0.06 and z < 0.3 * H:   # tail
                u = _ss((y - 0.06) / 0.05); w["tail"] = u; w["body"] = 1 - u
            else:
                segs = [("body", 0.0, 0.45), ("chest", 0.45, 0.68), ("neck", 0.68, 0.80), ("head", 0.80, 1.01)]
                zz = z / H; blend = 0.06
                for i, (n, a, b) in enumerate(segs):
                    lo = _ss((zz - (a - blend)) / (2 * blend)) if i > 0 else 1.0
                    hi = 1 - _ss((zz - (b - blend)) / (2 * blend)) if i < len(segs) - 1 else 1.0
                    if lo * hi > 1e-3: w[n] = lo * hi
        tot = sum(w.values()) or 1.0
        for n, val in w.items():
            if val / tot > 1e-3: VG[n].add([v.index], val / tot, 'REPLACE')

def rest_flippers_down(rig, ob, deg=72):
    """make flippers-down the rest pose: pose, bake into the mesh, apply as rest"""
    P = rig.pose.bones
    for s, sg in (("L", 1), ("R", -1)):
        Rw = Matrix.Rotation(math.radians(sg * 12), 3, 'Z') @ Matrix.Rotation(math.radians(sg * deg), 3, 'Y')
        P["flip1." + s].rotation_quaternion = wq(rig, "flip1." + s, Rw)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    mod = [m for m in ob.modifiers if m.type == 'ARMATURE'][0]
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    m = ob.modifiers.new("Armature", 'ARMATURE'); m.object = rig


def wq(rig, n, Rw):
    """bone-local quaternion for a world-space (armature-space) rotation Rw about the bone's rest head"""
    R = rig.data.bones[n].matrix_local.to_3x3().normalized()
    return (R.inverted() @ Rw @ R).to_quaternion()
