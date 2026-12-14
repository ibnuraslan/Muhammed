"""Original characters for THE LAST CROSSING, modelled procedurally.

Heads are sculpted from subdivided spheres (jaw, chin, cheekbones, brow ridge,
eye sockets), bodies use the Skin modifier for organic limbs, eyes have real
lids for blinking, hair is built from tapered curve strands.
"""
import math

import bmesh
import bpy
from mathutils import Vector


def _link(o, parent=None):
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def _smooth(o, level=2):
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new("subd", "SUBSURF")
    m.levels = level
    m.render_levels = level
    return o


def sculpt_head(name, mat, parent, loc, size=(0.21, 0.22, 0.27), jaw=0.22, chin=0.06, brow=0.05,
                cheek=0.06, socket=0.05, crown=0.0):
    """A head facing -Y. Unit-sphere coords are deformed, then scaled."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        front = max(0.0, -y)                 # 0 at sides/back, 1 at the face
        if z < 0:                            # jaw taper + chin
            x *= 1 - jaw * (-z) ** 1.2
            y *= 1 - 0.15 * (-z)
            if z < -0.55:
                y -= chin * front * 2
        if 0.15 < z < 0.45:                  # brow ridge
            y -= brow * front ** 3 * math.sin((z - 0.15) / 0.3 * math.pi)
        # eye sockets
        for sx in (-0.36, 0.36):
            d = math.hypot(x - sx, z - 0.12)
            if d < 0.28:
                y += socket * front * (1 - d / 0.28) ** 1.5
        # cheekbones
        if -0.25 < z < 0.1 and abs(x) > 0.45:
            x *= 1 + cheek * front
        if z > 0.6:
            z *= 1 + crown
        v.co = Vector((x * size[0], y * size[1], z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me), parent)
    o.location = loc
    o.data.materials.append(mat)
    return _smooth(o, 1)


def nose(name, mat, parent, loc, length=0.07, width=0.035, bulb=1.0, hook=0.0):
    """Lofted nose: bridge -> tip -> nostrils."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    prof = [(0.0, 0.25, 0.0), (0.35, 0.45, 0.01 + hook * 0.4), (0.7, 0.7, 0.02 + hook),
            (0.88, 1.0 * bulb, 0.018 + hook), (1.0, 0.75 * bulb, 0.0)]
    for t, w, fwd in prof:
        ring = []
        for a in range(10):
            ang = math.pi * a / 9
            ring.append(bm.verts.new((math.cos(ang) * width * w, -fwd - math.sin(ang) * width * w * 0.9,
                                      -t * length)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for a in range(9):
            bm.faces.new((rings[i][a], rings[i + 1][a], rings[i + 1][a + 1], rings[i][a + 1]))
    bm.faces.new(list(reversed(rings[-1])))
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me), parent)
    o.location = loc
    o.data.materials.append(mat)
    return _smooth(o, 2)


def eye_with_lid(name, parent, loc, size, iris_col, skin, white_mat, flat):
    """Eyeball (with iris, pupil, catchlight) + an upper lid that can rotate down."""
    piv = bpy.data.objects.new(name, None)
    _link(piv, parent)
    piv.location = loc
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=size)
    ball = bpy.context.active_object
    ball.name = name + "_ball"
    ball.parent = piv
    ball.data.materials.append(white_mat)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=size * 0.55)
    iris = bpy.context.active_object
    iris.name = name + "_iris"
    iris.parent = piv
    iris.location = (0, -size * 0.80, 0)
    iris.scale = (1, 0.45, 1)
    iris.data.materials.append(flat(name + "IM", iris_col))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=size * 0.28)
    pup = bpy.context.active_object
    pup.parent = piv
    pup.location = (0, -size * 0.99, 0)
    pup.scale = (1, 0.35, 1)
    pup.data.materials.append(flat(name + "PM", (0.01, 0.01, 0.01)))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=size * 0.12)
    cl = bpy.context.active_object
    cl.parent = piv
    cl.location = (size * 0.2, -size * 1.04, size * 0.22)
    cl.data.materials.append(flat(name + "CL", (1, 0.92, 0.82), 2.5))
    # upper lid: hemisphere shell slightly bigger than the ball
    me = bpy.data.meshes.new(name + "_lidm")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=size * 1.12)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -size * 0.05], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    lid = _link(bpy.data.objects.new(name + "_lid", me), piv)
    lid.data.materials.append(skin)
    for p in me.polygons:
        p.use_smooth = True
    sol = lid.modifiers.new("t", "SOLIDIFY")
    sol.thickness = size * 0.15
    lid.rotation_euler = (math.radians(-28), 0, 0)   # resting: lid covers top of eye
    # lash line
    bpy.ops.mesh.primitive_torus_add(major_radius=size * 1.05, minor_radius=size * 0.09)
    lash = bpy.context.active_object
    lash.parent = lid
    lash.scale = (1, 1, 0.4)
    lash.rotation_euler = (math.radians(90), 0, 0)
    lash.location = (0, 0, 0)
    lash.data.materials.append(flat(name + "LL", (0.04, 0.02, 0.02)))
    # keep only front half of the lash ring visible-ish: squash into the lid edge
    lash.scale = (1.0, 1.0, 0.25)
    return piv, lid


def hair_strand(name, parent, pts, radius, mat, taper=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    if taper:
        n = len(pts)
        for i, bp in enumerate(sp.bezier_points):
            bp.radius = max(0.05, 1 - i / (n - 1))
    o = _link(bpy.data.objects.new(name, cu), parent)
    cu.materials.append(mat)
    return o


def skin_body(name, mat, parent, verts, edges, radii, level=2):
    """Organic limbs/torso: a vertex skeleton wrapped by the Skin modifier."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    o = _link(bpy.data.objects.new(name, me), parent)
    o.modifiers.new("skin", "SKIN")
    sv = me.skin_vertices[0].data
    for i, r in enumerate(radii):
        sv[i].radius = r
    sv[0].use_root = True
    m = o.modifiers.new("subd", "SUBSURF")
    m.levels = m.render_levels = level
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def robe(name, mat, parent, loc, top_r, bot_r, height, folds=9, fold_depth=0.03, flare=0.0, gap=0.0):
    """Hanging cloth: a tube that widens downward with vertical folds."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    seg, rows = 48, 10
    for j in range(rows + 1):
        t = j / rows
        r = top_r + (bot_r - top_r) * t ** 0.8
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            fold = 1 + fold_depth * t * math.sin(a * folds + j * 0.3) / max(r, 0.05)
            ring.append(bm.verts.new((math.cos(a) * r * fold, math.sin(a) * r * fold * (0.85 + flare),
                                      -t * height)))
        rings.append(ring)
    for j in range(rows):
        t = j / rows
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5) / seg
            # front opening (faces toward -Y) that widens toward the hem
            if gap and math.sin(a) < 0 and abs(math.cos(a)) < gap * (0.35 + 0.65 * t):
                continue
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me), parent)
    o.location = loc
    o.data.materials.append(mat)
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.02
    return _smooth(o, 1)


# ---------------------------------------------------------------- detail parts (v2)
def lower_lid(name, piv, size, skin):
    """Lower lid shell under the eyeball (gives the eye a real almond shape)."""
    me = bpy.data.meshes.new(name + "m")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=size * 1.1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > size * 0.02], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me), piv)
    o.data.materials.append(skin)
    for p in me.polygons:
        p.use_smooth = True
    o.modifiers.new("t", "SOLIDIFY").thickness = size * 0.12
    o.rotation_euler = (math.radians(32), 0, 0)
    return o


def ellipsoid(name, parent, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
    o = bpy.context.active_object
    o.name = name
    o.parent = parent
    o.location = loc
    o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def mouth_rig(name, head, loc, width, lip_mat, inner_mat, full=1.0):
    """Upper lip, lower lip on a jaw pivot, dark mouth interior.

    Returns (jaw, interior): lipsync rotates jaw down and scales interior.
    """
    root = bpy.data.objects.new(name, None)
    _link(root, head)
    root.location = loc
    ellipsoid(name + "_upper", root, (0, 0, 0.004), (width, width * 0.28, width * 0.16 * full), lip_mat)
    inner = ellipsoid(name + "_inner", root, (0, 0.004, -0.002), (width * 0.85, width * 0.2, width * 0.06), inner_mat)
    jaw = bpy.data.objects.new(name + "_jaw", None)
    _link(jaw, root)
    jaw.location = (0, 0.03, 0.0)
    ellipsoid(name + "_lower", jaw, (0, -0.03, -0.006), (width * 0.85, width * 0.3, width * 0.2 * full), lip_mat)
    return jaw, inner


def ink_line(name, parent, pts, mat, radius=0.0016):
    """A hand-drawn looking line (wrinkles, creases)."""
    return hair_strand(name, parent, pts, radius, mat, taper=True)


def hand(name, parent, loc, rot, skin, size=1.0, curl=0.6, spread=0.12):
    """Palm + 4 curled fingers + thumb, built from tapered curve tubes."""
    h = bpy.data.objects.new(name, None)
    _link(h, parent)
    h.location = loc
    h.rotation_euler = [math.radians(a) for a in rot]
    s = size
    ellipsoid(name + "_palm", h, (0, 0, 0), (0.042 * s, 0.018 * s, 0.05 * s), skin)
    for i in range(4):
        x = (i - 1.5) * 0.019 * s
        L = (0.045 + (0.008 if i in (1, 2) else 0)) * s
        a = curl
        pts = [(x, 0, -0.04 * s), (x + (i - 1.5) * spread * 0.02, -L * 0.45 * a, -0.04 * s - L * (1 - 0.5 * a)),
               (x + (i - 1.5) * spread * 0.03, -L * 0.95 * a, -0.04 * s - L * (1 - 0.9 * a) * 1.1)]
        f_ = hair_strand(f"{name}_f{i}", h, pts, 0.0085 * s, skin, taper=False)
        f_.data.splines[0].bezier_points[-1].radius = 0.75
    hair_strand(f"{name}_thumb", h, [(0.035 * s, -0.01, -0.0), (0.05 * s, -0.03 * s, -0.025 * s), (0.04 * s, -0.045 * s, -0.045 * s)],
                0.01 * s, skin, taper=False)
    return h


def arm(name, parent, shoulder, upper, lower, r1, r2, sleeve_mat, skin, hand_rot=(0, 0, 0), hand_size=1.0, curl=0.6):
    """Shoulder pivot -> upper arm -> elbow pivot -> forearm -> hand. Returns (shoulder, elbow)."""
    sh = bpy.data.objects.new(name + "_sh", None)
    _link(sh, parent)
    sh.location = shoulder
    skin_body(name + "_up", sleeve_mat, sh, [(0, 0, 0), upper], [(0, 1)], [(r1, r1), (r1 * 0.9, r1 * 0.9)], level=1)
    el = bpy.data.objects.new(name + "_el", None)
    _link(el, sh)
    el.location = upper
    skin_body(name + "_lo", sleeve_mat, el, [(0, 0, 0), lower], [(0, 1)], [(r1 * 0.9, r1 * 0.9), (r2, r2)], level=1)
    ellipsoid(name + "_shj", sh, (0, 0, 0), (r1 * 1.15, r1 * 1.15, r1 * 1.1), sleeve_mat)   # shoulder joint
    ellipsoid(name + "_elj", el, (0, 0, 0), (r1 * 0.98, r1 * 0.98, r1 * 0.98), sleeve_mat)  # elbow joint
    hand(name + "_hand", el, (lower[0], lower[1], lower[2] - 0.03), hand_rot, skin, hand_size, curl)
    return sh, el


def hair_cap(name, parent, loc, size, mat, front_cut=0.25):
    """Shell of hair over the skull (everything above the hairline)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    kill = [v for v in bm.verts if v.co.z < -0.1 or (v.co.y < -0.55 and v.co.z < front_cut)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = _link(bpy.data.objects.new(name, me), parent)
    o.location = loc
    o.data.materials.append(mat)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    return _smooth(o, 1)


def lock(name, parent, root, mid, tip, width, mat, twist=0.0):
    """A flattened, tapered clump of hair (painted-lock look)."""
    o = hair_strand(name, parent, [root, mid, tip], width, mat, taper=True)
    o.data.bevel_resolution = 1
    o.data.extrude = 0.0
    o.scale = (1, 1, 1)
    for bp in o.data.splines[0].bezier_points:
        bp.tilt = twist
    # flatten the tube into a ribbon-ish lock
    o.data.bevel_mode = "ROUND"
    return o


def leg(name, parent, hip, thigh, shin, r1, r2, mat, boot_mat):
    """Hip pivot -> thigh -> knee pivot -> shin -> boot. Returns (hip, knee)."""
    hp = bpy.data.objects.new(name + "_hip", None)
    _link(hp, parent)
    hp.location = hip
    skin_body(name + "_th", mat, hp, [(0, 0, 0), (0, 0, -thigh)], [(0, 1)], [(r1, r1), (r1 * 0.85, r1 * 0.85)], level=1)
    kn = bpy.data.objects.new(name + "_knee", None)
    _link(kn, hp)
    kn.location = (0, 0, -thigh)
    ellipsoid(name + "_kj", kn, (0, 0, 0), (r1 * 0.85, r1 * 0.85, r1 * 0.85), mat)
    skin_body(name + "_sh", mat, kn, [(0, 0, 0), (0, 0, -shin)], [(0, 1)], [(r1 * 0.85, r1 * 0.85), (r2, r2)], level=1)
    ellipsoid(name + "_boot", kn, (0, -0.05, -shin - 0.02), (r2 * 1.15, r2 * 2.2, r2 * 0.85), boot_mat)
    return hp, kn
