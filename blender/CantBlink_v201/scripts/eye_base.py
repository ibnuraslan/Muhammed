"""(from CantBlink_v101 scripts/eye.py; v201: brow raised to anatomical height, softer socket blend, deeper lid crease) C25 CantBlink: the anatomical EYE-REGION model (our own mesh, so shape keys are allowed).
Scale is 10x real (eyeball radius 0.12 m). The face looks toward -Y. Everything is parented to the root empty EyeRoot.
Controls (keyframe these):
  EyeRoot             location/rotation/scale of the whole model
  EyeLidUpper         rotation_euler.x: open=-0.56, droop=-0.07, closed=+0.37 (radians around the eye centre X axis)
  BrowCtl             location.z: 0 = rest, 0.05 = brow raised (drives the skin and muscle shape keys)
  material value nodes: 'XRAY' (0..1 skin see-through), 'SLOT' (0..1 empty slot glow), 'MUSCLE' (frontalis glow)
  SlingCurve          data.bevel_factor_end 0..1 (thread grows)
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

R = 0.12
A, B_UP, B_LO = 0.125, 0.074, 0.056     # almond opening half width, upper and lower heights
RS = 1.14 * R   # v201: skin sphere clears the lid shell (lid shows only through the opening)                            # skin wraps the socket at this radius
RL = 1.035 * R                           # lid shell radius


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def face_y(x, z):
    """Depth of the face surface (negative = toward camera) away from the eye. Viewer's left (x<0) is the nose side."""
    y = -0.117
    y += 0.30 * max(0.0, x) ** 2 * 1.6                               # temple side turns away
    y += 0.10 * max(0.0, z - 0.25) ** 2 * 3                          # forehead slopes back
    y -= 0.050 * math.exp(-((z - 0.235) / 0.075) ** 2) * math.exp(-((x + 0.02) / 0.28) ** 2)   # brow ridge
    y -= 0.035 * math.exp(-((z + 0.24) / 0.10) ** 2) * math.exp(-((x - 0.02) / 0.22) ** 2)   # cheekbone
    # nose bridge: a ridge on the viewer's left rising toward the camera
    nb = math.exp(-((x + 0.30) / 0.075) ** 2) * (1.0 / (1.0 + math.exp((z - 0.12) / 0.05)))
    y -= 0.11 * nb
    y += 0.03 * math.exp(-((x + 0.19) / 0.05) ** 2) * math.exp(-((z - 0.0) / 0.12) ** 2)     # inner corner hollow
    return y


def rho(x, z):
    """Normalised distance to the almond opening: <1 inside the hole."""
    b = B_UP if z >= 0 else B_LO
    return math.sqrt((x / A) ** 2 + (z / b) ** 2 * (1 + 0.25 * (x / A)))


def mat_principled(name, col, rough=0.4, spec=0.5, coat=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.04, 0.015, 0.008)
    return m


def value_node(m, label, v=0.0):
    n = m.node_tree.nodes.new("ShaderNodeValue")
    n.name = n.label = label
    n.outputs[0].default_value = v
    return n


def skin_material():
    """Warm skin that can fade to a glassy teal 'x-ray' layer (value node XRAY), with soft fading edges."""
    m = mat_principled("EyeSkin", (0.80, 0.52, 0.40), rough=0.5, spec=0.32, sss=0.15)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; out = N["Material Output"]
    xr = value_node(m, "XRAY", 0.0)
    # edge fade from the 'edge' vertex attribute (1 in the middle, 0 at the border)
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "edge"
    glass = N.new("ShaderNodeBsdfPrincipled")
    glass.inputs["Base Color"].default_value = (0.02, 0.45, 0.70, 1)
    glass.inputs["Roughness"].default_value = 0.2
    glass.inputs["Emission Color"].default_value = (0.05, 0.6, 1.0, 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 1.2
    L.new(lw.outputs["Facing"], em.inputs[0]); L.new(em.outputs[0], glass.inputs["Emission Strength"])
    alpha = N.new("ShaderNodeMath"); alpha.operation = "MULTIPLY"
    L.new(lw.outputs["Facing"], alpha.inputs[0]); alpha.inputs[1].default_value = 0.35
    L.new(alpha.outputs[0], glass.inputs["Alpha"])
    mix = N.new("ShaderNodeMixShader")
    L.new(xr.outputs[0], mix.inputs[0]); L.new(p.outputs[0], mix.inputs[1]); L.new(glass.outputs[0], mix.inputs[2])
    # edge fade into a cyan glow then transparent
    tr0 = N.new("ShaderNodeBsdfTransparent")
    rim = N.new("ShaderNodeEmission"); rim.inputs[0].default_value = (0.15, 0.8, 1.0, 1); rim.inputs[1].default_value = 2.5
    rimband = N.new("ShaderNodeMapRange"); rimband.inputs[1].default_value = 0.0; rimband.inputs[2].default_value = 0.35
    rimband.inputs[3].default_value = 0.0; rimband.inputs[4].default_value = 1.0
    L.new(at.outputs["Fac"], rimband.inputs[0])
    pp_ = N.new("ShaderNodeMath"); pp_.operation = "PINGPONG"; pp_.inputs[1].default_value = 0.5
    L.new(rimband.outputs[0], pp_.inputs[0])
    tr = N.new("ShaderNodeMixShader")
    pw = N.new("ShaderNodeMath"); pw.operation = "MULTIPLY"; pw.inputs[1].default_value = 1.4
    L.new(pp_.outputs[0], pw.inputs[0])
    L.new(pw.outputs[0], tr.inputs[0]); L.new(tr0.outputs[0], tr.inputs[1]); L.new(rim.outputs[0], tr.inputs[2])
    mix2 = N.new("ShaderNodeMixShader")
    L.new(at.outputs["Fac"], mix2.inputs[0]); L.new(tr.outputs[0], mix2.inputs[1]); L.new(mix.outputs[0], mix2.inputs[2])
    L.new(mix2.outputs[0], out.inputs["Surface"])
    # subtle skin variation
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.66, 0.33, 0.21, 1); ramp.color_ramp.elements[1].color = (0.76, 0.42, 0.28, 1)
    L.new(nz.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], p.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 400
    L.new(nz2.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs[0], p.inputs["Normal"])
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m


def rim(al):
    """Point on the almond opening at angle al (radians, 0 = +x)."""
    c, sn = math.cos(al), math.sin(al)
    b = B_UP if sn >= 0 else B_LO
    # almond: pointier corners via a power on the vertical
    x = A * c
    z = b * (abs(sn) ** 0.85) * (1 if sn >= 0 else -1) * (1 - 0.12 * c)
    return x, z


def build_skin(root, mat, extent=0.36, offset=0.0, name="EyeSkin", nang=192, nring=64, inner=0.0, zmin=-1, zmax=1, xmax=1):
    bm = bmesh.new()
    edge_layer = bm.verts.layers.float.new("edge")
    rows = []
    for j in range(nring + 1):
        t = j / nring
        d = inner + (extent - inner) * (t ** 1.6)
        row = []
        for i in range(nang):
            al = 2 * math.pi * i / nang
            rx, rz = rim(al)
            dirv = Vector((rx / A, rz / B_UP)).normalized()
            x = rx + dirv.x * d
            z = rz + dirv.y * d * (1.15 if dirv.y > 0 else 1.0)
            r = 1.0 + d / 0.09
            yf = face_y(x, z)
            w = 1.0 - smooth(0.0, 0.24, d)
            d2 = x * x + z * z
            ys = -math.sqrt(max(RS * RS - d2, 0.0005))
            fold = 0.007 * math.exp(-((d - 0.045) / 0.016) ** 2) * (1 if z > 0 else 0.0)
            # v201: smooth union of the eye bulge and the face (no ring where they meet)
            k_ = 0.010
            yu = -k_ * math.log(math.exp(-ys / k_) + math.exp(-yf / k_))
            wr = 1.0 - smooth(0.0, 0.07, d)          # the opening rim always follows the eye sphere
            y = wr * ys + (1 - wr) * yu + fold + offset
            v = bm.verts.new((x, y, z))
            v[edge_layer] = 1.0 - smooth(0.50, 0.97, t)
            row.append(v)
        rows.append(row)
    for j in range(nring):
        for i in range(nang):
            bm.faces.new((rows[j][i], rows[j][(i + 1) % nang], rows[j + 1][(i + 1) % nang], rows[j + 1][i]))
    # optional crop (used for the muscle sheet)
    kill = [v for v in bm.verts if not (zmin <= v.co.z <= zmax and abs(v.co.x) <= xmax)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = root
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return ob


def brow_weight(x, z):
    return smooth(0.13, 0.235, z) * math.exp(-(x / 0.34) ** 4)


def add_brow_key(ob, amount=0.05):
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="BrowUp")
    for i, v in enumerate(ob.data.vertices):
        x, y, z = v.co
        w = brow_weight(x, z)
        k.data[i].co = (x, y - 0.006 * w, z + amount * w)
    return k


def drive_key(key, ctl, amount=0.05):
    fc = key.driver_add("value")
    d = fc.driver; d.type = "SCRIPTED"
    var = d.variables.new(); var.name = "z"; var.type = "TRANSFORMS"
    var.targets[0].id = ctl; var.targets[0].transform_type = "LOC_Z"; var.targets[0].transform_space = "LOCAL_SPACE"
    d.expression = "z/%f" % amount


def eyeball(root):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=R, location=(0, 0, 0))
    ob = bpy.context.active_object; ob.name = "EyeBall"; ob.parent = root
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("EyeBall"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Coat Roughness"].default_value = 0.03
    tc = N.new("ShaderNodeTexCoord")
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    L.new(tc.outputs["Object"], nrm.inputs[0])
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = (0, -1, 0)
    L.new(nrm.outputs[0], dot.inputs[0])
    # iris fibres: noise stretched radially
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 22; nz.inputs["Detail"].default_value = 6
    L.new(nrm.outputs[0], nz.inputs["Vector"])
    irisramp = N.new("ShaderNodeValToRGB")
    e = irisramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = (0.10, 0.04, 0.015, 1)
    e[1].position = 0.7; e[1].color = (0.42, 0.20, 0.06, 1)
    L.new(nz.outputs["Fac"], irisramp.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "LINEAR"
    E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.93, 0.90, 0.88, 1)      # sclera
    E[1].position = 1.0; E[1].color = (0.0, 0.0, 0.0, 1)
    def el(pos, col):
        x = E.new(pos); x.color = col
    el(0.60, (0.95, 0.93, 0.91, 1))
    el(0.885, (0.90, 0.86, 0.84, 1))
    el(0.890, (0.05, 0.03, 0.02, 1))   # limbal ring
    el(0.896, (0.20, 0.09, 0.03, 1))
    el(0.980, (0.36, 0.17, 0.05, 1))
    el(0.983, (0.005, 0.005, 0.005, 1))  # pupil
    L.new(dot.outputs["Value"], ramp.inputs[0])
    # multiply the iris band by the fibre colour
    irism = N.new("ShaderNodeMath"); irism.operation = "MULTIPLY"
    band = N.new("ShaderNodeMapRange"); band.inputs[1].default_value = 0.89; band.inputs[2].default_value = 0.98
    band.inputs[3].default_value = 0; band.inputs[4].default_value = 1
    band2 = N.new("ShaderNodeMath"); band2.operation = "PINGPONG"
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    isi = N.new("ShaderNodeMath"); isi.operation = "COMPARE"; isi.inputs[1].default_value = 0.935; isi.inputs[2].default_value = 0.045
    L.new(dot.outputs["Value"], isi.inputs[0])
    L.new(isi.outputs[0], mixc.inputs["Factor"])
    L.new(ramp.outputs[0], mixc.inputs["A"]); L.new(irisramp.outputs[0], mixc.inputs["B"])
    L.new(mixc.outputs["Result"], p.inputs["Base Color"])
    ob.data.materials.append(m)
    return ob


def lid(root, name, top, bottom, mat, rot=0.0):
    """Spherical shell band from elevation `bottom` (edge) to `top` (degrees), radius RL. Edge is thickened."""
    bm = bmesh.new()
    nphi, nth = 72, 28
    rows = []
    for j in range(nth + 1):
        th = math.radians(bottom + (top - bottom) * j / nth)
        row = []
        for i in range(nphi + 1):
            ph = math.radians(-88 + 176 * i / nphi)
            r = RL
            x = r * math.cos(th) * math.sin(ph)
            y = -r * math.cos(th) * math.cos(ph)
            z = r * math.sin(th)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for j in range(nth):
        for i in range(nphi):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    at = me.attributes.new("edge", "FLOAT", "POINT")
    for d_ in at.data:
        d_.value = 1.0
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.parent = root
    for p in me.polygons:
        p.use_smooth = True
    sol = ob.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.008; sol.offset = 1.0
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    me.materials.append(mat)
    ob.rotation_euler.x = rot
    return ob


def lashes(lid_ob, edge_deg, upper=True, n=90, name="Lashes"):
    hc = bpy.data.hair_curves.new(name)
    pts = 5
    hc.add_curves([pts] * n)
    import random
    rnd = random.Random(3)
    pos = []
    rad = []
    for c in range(n):
        ph = math.radians(-52 + 104 * (c + rnd.random() * 0.6) / n)
        th = math.radians(edge_deg + (0.6 if upper else -0.6))
        r = RL + 0.010
        base = Vector((r * math.cos(th) * math.sin(ph), -r * math.cos(th) * math.cos(ph), r * math.sin(th)))
        outward = base.normalized()
        down = Vector((0, 0, -1 if upper else 1))
        length = (0.035 if upper else 0.018) * (0.6 + 0.4 * math.cos(ph * 1.6)) * (0.85 + 0.3 * rnd.random())
        for k in range(pts):
            t = k / (pts - 1)
            # out from the lid, then curling up (upper) or down (lower)
            p = base + outward * length * t * 0.9 + down * length * 0.25 * t - down * length * 0.9 * t * t
            pos.append(p)
            rad.append(0.0016 * (1 - 0.8 * t))
    for i, p in enumerate(pos):
        hc.points[i].position = p
        hc.points[i].radius = rad[i]
    ob = bpy.data.objects.new(name, hc); bpy.context.collection.objects.link(ob)
    ob.parent = lid_ob
    m = bpy.data.materials.new(name + "_m"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.02, 0.012, 0.008, 1); p.inputs["Roughness"].default_value = 0.45
    hc.materials.append(m)
    return ob


def brow_hair(root, ctl, n=2600):
    import random
    rnd = random.Random(7)
    hc = bpy.data.hair_curves.new("Brow")
    pts = 5
    hc.add_curves([pts] * n)
    i = 0
    for c in range(n):
        u = rnd.random()
        x = -0.21 + 0.43 * u
        # arch: rises to a peak at u~0.62 then falls to the tail
        zc = 0.212 + 0.040 * math.sin(min(u / 0.62, 1.0) * math.pi / 2) - (0.05 * ((u - 0.62) / 0.38) ** 2 if u > 0.62 else 0)
        thick = 0.030 * (1.0 - 0.55 * max(0.0, (u - 0.35) / 0.65)) * (0.7 + 0.3 * min(1.0, u / 0.15))
        v = (rnd.random() - 0.5) * 2
        z = zc + v * thick * 0.5
        # head hairs point up-out, body hairs point along the arch, slightly converging
        ang = (math.radians(70) if u < 0.12 else math.radians(18 - 30 * max(0.0, u - 0.62))) - v * 0.18
        d = Vector((math.cos(ang), 0, math.sin(ang)))
        L = 0.020 + 0.012 * rnd.random()
        for k in range(pts):
            t = k / (pts - 1)
            pp = Vector((x, 0, z)) + d * L * t + Vector((0, 0, -0.004 * t * t))
            pp.y = face_y(pp.x, pp.z) - 0.0008 - 0.0016 * math.sin(t * math.pi * 0.8)
            hc.points[i].position = pp
            hc.points[i].radius = 0.00085 * (1 - 0.75 * t)
            i += 1
    ob = bpy.data.objects.new("Brow", hc); bpy.context.collection.objects.link(ob)
    ob.parent = ctl
    m = bpy.data.materials.new("Brow_m"); m.use_nodes = True
    nt = m.node_tree
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value = 0.93
    h.inputs["Melanin Redness"].default_value = 0.35
    try:
        h.inputs["Roughness"].default_value = 0.3
    except Exception:
        pass
    nt.links.new(h.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    hc.materials.append(m)
    return ob


def socket(root):
    """Pink tissue behind the eyeball, seen only through gaps at the corners (front faces transparent)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.05 * R, location=(0, 0, 0))
    ob = bpy.context.active_object; ob.name = "EyeSocket"; ob.parent = root
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.35 * R], context="VERTS")
    bm.to_mesh(ob.data); bm.free()
    m = bpy.data.materials.new("Socket"); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links
    p = N["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.55, 0.12, 0.10, 1); p.inputs["Roughness"].default_value = 0.25
    ob.data.materials.append(m)
    return ob


def emissive(name, col, strength, label):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Emission Color"].default_value = (*col, 1)
    v = value_node(m, label, 0.0)
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    L.new(v.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], p.inputs["Emission Strength"])
    # fully invisible when the value is 0
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    cl = N.new("ShaderNodeMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = 1.0
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 3.0
    L.new(v.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], cl.inputs[0])
    L.new(cl.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(p.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def muscle_material():
    m = bpy.data.materials.new("Frontalis"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 18; wave.inputs["Distortion"].default_value = 2
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.45, 0.03, 0.03, 1); ramp.color_ramp.elements[1].color = (0.95, 0.22, 0.18, 1)
    L.new(wave.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.3; p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Emission Color"].default_value = (1.0, 0.25, 0.15, 1)
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    fz = N.new("ShaderNodeMapRange"); fz.inputs[1].default_value = 0.11; fz.inputs[2].default_value = 0.14
    L.new(sep.outputs["Z"], fz.inputs[0])
    fx = N.new("ShaderNodeMath"); fx.operation = "ABSOLUTE"; L.new(sep.outputs["X"], fx.inputs[0])
    fx2 = N.new("ShaderNodeMapRange"); fx2.inputs[1].default_value = 0.29; fx2.inputs[2].default_value = 0.24
    L.new(fx.outputs[0], fx2.inputs[0])
    fz2 = N.new("ShaderNodeMapRange"); fz2.inputs[1].default_value = 0.41; fz2.inputs[2].default_value = 0.37
    L.new(sep.outputs["Z"], fz2.inputs[0])
    a1 = N.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; L.new(fz.outputs[0], a1.inputs[0]); L.new(fx2.outputs[0], a1.inputs[1])
    a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; L.new(a1.outputs[0], a2.inputs[0]); L.new(fz2.outputs[0], a2.inputs[1])
    v = value_node(m, "MUSCLE", 0.0)
    vis = N.new("ShaderNodeMath"); vis.operation = "MULTIPLY"; vis.inputs[1].default_value = 3.0; vis.use_clamp = True
    L.new(v.outputs[0], vis.inputs[0])
    a3 = N.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; L.new(a2.outputs[0], a3.inputs[0]); L.new(vis.outputs[0], a3.inputs[1])
    L.new(a3.outputs[0], p.inputs["Alpha"])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2.0
    L.new(v.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], p.inputs["Emission Strength"])
    return m


def slot_outline(root, mat):
    """Dashed glowing outline of the missing lid-lifting muscle: a band from the top of the lid
    back and up into the orbit (visible through the see-through skin)."""
    col = []
    # band outline: two side rails + front and back ends
    def P(u, s):  # u along the muscle (0 lid .. 1 orbit), s across (-1..1)
        th = math.radians(28 + 40 * u)
        r = R * (1.10 + 0.25 * u)
        ph = math.radians(32 * s * (1 - 0.45 * u))
        return Vector((r * math.cos(th) * math.sin(ph), -r * math.cos(th) * math.cos(ph) + 0.10 * u, r * math.sin(th)))
    path = [P(u / 20, -1) for u in range(21)] + [P(1, s / 10 - 1) for s in range(21)] + \
           [P(1 - u / 20, 1) for u in range(21)] + [P(0, 1 - s / 10) for s in range(21)]
    obs = []
    # dashes: every other segment as a small capsule
    seg = 0
    bm = bmesh.new()
    for k in range(0, len(path) - 1):
        a, b = path[k], path[k + 1]
        if k % 2:
            continue
        d = b - a
        if d.length < 1e-5:
            continue
        mat_ = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0035, radius2=0.0035, depth=d.length * 0.9, matrix=mat_)
    me = bpy.data.meshes.new("Slot"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("MissingMuscleSlot", me); bpy.context.collection.objects.link(ob); ob.parent = root
    me.materials.append(mat)
    # a faint dark 'empty' fill inside the outline
    return ob


def sling(root, lid_ob, ctl, mat):
    """The frontalis sling: a thread from two points on the lid edge up under the skin to the brow muscle.
    Lower points hooked to the lid, upper points to the brow control."""
    cu = bpy.data.curves.new("Sling", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 0.0032; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    # path: brow-left -> lid-left -> lid-right -> brow-right -> brow-centre (pentagon-ish)
    def lidpt(ph_deg, th_deg=-2):
        th = math.radians(th_deg); ph = math.radians(ph_deg); r = RL + 0.013
        return Vector((r * math.cos(th) * math.sin(ph), -r * math.cos(th) * math.cos(ph), r * math.sin(th)))
    def browpt(x, z):
        return Vector((x, face_y(x, z) + 0.014, z))
    pts = [browpt(-0.07, 0.215), lidpt(-22), lidpt(22), browpt(0.07, 0.215), browpt(0.0, 0.255), browpt(-0.07, 0.215)]
    kinds = ["brow", "lid", "lid", "brow", "brow", "brow"]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "VECTOR"
    ob = bpy.data.objects.new("SlingCurve", cu); bpy.context.collection.objects.link(ob); ob.parent = root
    cu.materials.append(mat)
    cu.bevel_factor_mapping_end = "SPLINE"
    cu.bevel_factor_end = 0.0
    # hooks
    for tgt, kind in ((lid_ob, "lid"), (ctl, "brow")):
        h = ob.modifiers.new("hook_" + kind, "HOOK"); h.object = tgt
        idx = []
        for i, k in enumerate(kinds):
            if k == kind:
                idx += [i * 3, i * 3 + 1, i * 3 + 2]
        h.vertex_indices_set(idx)
        # hook centre: identity so the points follow the target's transform delta from rest
        bpy.context.view_layer.update()
        h.matrix_inverse = tgt.matrix_world.inverted() @ ob.matrix_world
    return ob


def build(location=(0, 0, 1.5)):
    root = bpy.data.objects.new("EyeRoot", None); bpy.context.collection.objects.link(root)
    root.location = location
    ctl = bpy.data.objects.new("BrowCtl", None); bpy.context.collection.objects.link(ctl); ctl.parent = root
    skinm = skin_material()
    skin = build_skin(root, skinm)
    k = add_brow_key(skin); drive_key(k, ctl)
    # muscle sheet (deeper than the skin), deformed with the same key
    mm = muscle_material()
    mus = build_skin(root, mm, extent=0.36, offset=0.016, name="Frontalis", nang=128, nring=40, zmin=0.105, zmax=0.42, xmax=0.30)
    mk = add_brow_key(mus); drive_key(mk, ctl)
    ball = eyeball(root)
    socket(root)
    lidm = bpy.data.materials["EyeSkin"]
    up = lid(root, "EyeLidUpper", 80, -4, lidm)          # edge at -4 deg in rest; rotation x opens/closes
    lo = lid(root, "EyeLidLower", -24, -75, lidm)
    lo.modifiers["thick"].offset = 1.0
    # upper lid edge sits at elevation e0=-4 deg in its own frame. rotation +x turns it UP?
    lashes(up, -4, True, 110, "LashesUpper")
    lashes(lo, -24, False, 60, "LashesLower")
    brow_hair(root, ctl)
    slotm = emissive("SlotGlow", (0.15, 0.85, 1.0), 12.0, "SLOT")
    slot = slot_outline(root, slotm)
    slingm = emissive("SlingGlow", (1.0, 0.62, 0.12), 10.0, "SLING")
    sl = sling(root, up, ctl, slingm)
    return dict(root=root, ctl=ctl, skin=skin, muscle=mus, ball=ball, lid=up, lidlo=lo, slot=slot, sling=sl,
                skinm=skinm, musclem=mm, slotm=slotm, slingm=slingm)


if __name__ == "__main__":
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = build((0, 0, 0))
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.55, 0.85, 1)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    key = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "AREA")); sc.collection.objects.link(key)
    key.data.energy = 60; key.data.size = 0.6; key.location = (-0.5, -1.0, 0.6)
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    out = sys.argv[sys.argv.index("--") + 1]
    tests = [("droop", -0.07, 0.0, 0, (0, -0.75, 0.04)), ("open", -0.56, 0.04, 0, (0, -0.75, 0.04)),
             ("closed", 0.37, 0.0, 0, (0, -0.75, 0.04)), ("xray", -0.07, 0.0, 1, (-0.35, -0.6, 0.18))]
    for nm, lr, bz, xr, cl in tests:
        d["lid"].rotation_euler.x = lr; d["ctl"].location.z = bz
        d["skinm"].node_tree.nodes["XRAY"].outputs[0].default_value = 0.8 * xr
        d["slotm"].node_tree.nodes["SLOT"].outputs[0].default_value = xr
        d["musclem"].node_tree.nodes["MUSCLE"].outputs[0].default_value = xr
        d["slingm"].node_tree.nodes["SLING"].outputs[0].default_value = xr
        d["sling"].data.bevel_factor_end = xr
        cam.location = cl
        cam.rotation_euler = (Vector((0, 0, 0.03)) - Vector(cl)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = out + "/eye_" + nm + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=out + "/eye_test.blend")
