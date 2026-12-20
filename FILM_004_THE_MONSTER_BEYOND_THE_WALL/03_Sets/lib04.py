"""FILM_004 beyond-the-wall sets - shared library (bpy).
Look: TRUE 3D stylised feature (Arcane / Blue Eye Samurai): sculpted big shapes, textured PBR surfaces with a
painted colour hierarchy (value grouping, controlled saturation), designed light, aerial perspective from the mist
pass, bloom + grade in the compositor. No painterly filter (no Kuwahara), no greybox.
Conventions: metres, Z up, world origin = centre of each set. Cameras come from 01_Preproduction/shotlist.py
(lens, id, framing notes); positions are authored per set in each build script.
"""
import os, sys, math, random, importlib.util
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
TEX = os.path.join(HERE, "tex")
PROPS = os.path.join(HERE, "props_tracked")
FINAL = os.path.join(FILM, "02_Characters", "final")
REVIEW = os.path.join(FILM, "review", "sets")
os.makedirs(REVIEW, exist_ok=True)


# ------------------------------------------------------------------ shotlist
def shots():
    p = os.path.join(FILM, "01_Preproduction", "shotlist.py")
    spec = importlib.util.spec_from_file_location("f004_shotlist", p)
    m = importlib.util.module_from_spec(spec)
    old = sys.stdout; sys.stdout = open(os.devnull, "w")
    try:
        spec.loader.exec_module(m)
    finally:
        sys.stdout.close(); sys.stdout = old
    return {s["id"]: s for s in m.SHOTS}


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def render_settings(samples=48, pct=100, engine="CYCLES"):
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, int(os.environ.get("PCT", pct))
    r.engine = engine
    if engine == "CYCLES":
        c = sc.cycles
        c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
        c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
        c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 2
        c.volume_bounces = 0; c.transparent_max_bounces = 6
        c.caustics_reflective = c.caustics_refractive = False
        c.blur_glossy = 1.0
        c.volume_step_rate = 4.0; c.volume_max_steps = 64
        c.texture_limit_render = "2048"
    else:
        sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.35
    r.film_transparent = False
    r.image_settings.file_format = "JPEG"; r.image_settings.quality = 92
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    vl.use_pass_z = True
    return sc


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


_ACTIVE = [None]
def use(col):
    _ACTIVE[0] = col


def link(o):
    (_ACTIVE[0] or bpy.context.scene.collection).objects.link(o)
    return o


# ------------------------------------------------------------------ materials
def _img(path, colorspace="sRGB"):
    im = bpy.data.images.get(os.path.basename(path))
    if im is None:
        im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def tex_mat(name, tex, scale=1.0, tint=(1, 1, 1), sat=0.85, val=1.0, rough=None, bump=0.4, coords="box",
            hue_var=0.0, moss=0.0, moss_color=(0.10, 0.16, 0.06), wet=0.0, disp=False):
    """Poly Haven texture set -> stylised PBR. coords: 'box' (object coords box projection, scale m) or 'uv'.
    moss: 0..1 amount of moss on up-facing surfaces (painted hierarchy: moss caps read as one shape)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3
    L.new(tc.outputs["Object" if coords == "box" else "UV"], mp.inputs[0])

    def T(kind, cs):
        p = os.path.join(TEX, f"{tex}_{kind}.jpg")
        if not os.path.exists(p): return None
        n = N.new("ShaderNodeTexImage"); n.image = _img(p, cs)
        if coords == "box": n.projection = "BOX"; n.projection_blend = 0.3
        L.new(mp.outputs[0], n.inputs[0]); return n
    d = T("diff", "sRGB"); r = T("rough", "Non-Color"); nm = T("nor", "Non-Color")
    col = d.outputs[0]
    hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    L.new(col, hsv.inputs["Color"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0; mix.inputs[7].default_value = (*tint, 1)
    L.new(hsv.outputs[0], mix.inputs[6]); col = mix.outputs[2]
    if hue_var > 0:  # large-scale value variation = painted break-up
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; nz.inputs["Detail"].default_value = 2
        L.new(tc.outputs["Object"], nz.inputs[0])
        rmp = N.new("ShaderNodeMapRange"); rmp.inputs[3].default_value = 1 - hue_var; rmp.inputs[4].default_value = 1 + hue_var * 0.6
        L.new(nz.outputs[0], rmp.inputs[0])
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1
        cr = N.new("ShaderNodeCombineColor")
        for i in range(3): L.new(rmp.outputs[0], cr.inputs[i])
        L.new(col, m2.inputs[6]); L.new(cr.outputs[0], m2.inputs[7]); col = m2.outputs[2]
    if moss > 0:
        geo = N.new("ShaderNodeNewGeometry")
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], nz.inputs[0])
        add = N.new("ShaderNodeMath"); add.operation = "ADD"
        L.new(sep.outputs[2], add.inputs[0]); L.new(nz.outputs[0], add.inputs[1])
        ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 1.55 - moss * 0.9; ramp.color_ramp.elements[1].position = 1.0
        rng = N.new("ShaderNodeMapRange"); rng.inputs[1].default_value = 0; rng.inputs[2].default_value = 2
        L.new(add.outputs[0], rng.inputs[0]); L.new(rng.outputs[0], ramp.inputs[0])
        ramp.color_ramp.elements[0].position = max(0.02, 1.0 - moss * 0.6); ramp.color_ramp.elements[1].position = ramp.color_ramp.elements[0].position + 0.04
        ramp.color_ramp.interpolation = "LINEAR"
        mc = N.new("ShaderNodeMix"); mc.data_type = "RGBA"
        mcol = N.new("ShaderNodeMix"); mcol.data_type = "RGBA"; mcol.blend_type = "MULTIPLY"; mcol.inputs[0].default_value = 0.6
        mcol.inputs[6].default_value = (*moss_color, 1); L.new(d.outputs[0], mcol.inputs[7])
        L.new(ramp.outputs[0], mc.inputs[0]); L.new(col, mc.inputs[6]); L.new(mcol.outputs[2], mc.inputs[7])
        col = mc.outputs[2]
    L.new(col, bsdf.inputs["Base Color"])
    if r is not None and rough is None:
        rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.55; rr.inputs[4].default_value = 1.0
        L.new(r.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = rough if rough is not None else 0.8
    if wet:
        bsdf.inputs["Roughness"].default_value = 0.25
    if nm is not None:
        nmap = N.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = bump
        L.new(nm.outputs[0], nmap.inputs["Color"]); L.new(nmap.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    if disp:
        dt = T("disp", "Non-Color")
        if dt:
            dn = N.new("ShaderNodeDisplacement"); dn.inputs["Scale"].default_value = scale * 0.08
            L.new(dt.outputs[0], dn.inputs["Height"]); L.new(dn.outputs[0], N["Material Output"].inputs["Displacement"])
            m.displacement_method = "BOTH"
    return m


def flat_mat(name, color, rough=0.7, metal=0.0, emit=0.0, emit_color=None, alpha=1.0, sss=0.0, noise_var=0.0, noise_scale=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_color or color), 1); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if noise_var:
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale; nz.inputs["Detail"].default_value = 4
        L.new(tc.outputs["Object"], nz.inputs[0])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * (1 - noise_var) for c in color], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + noise_var)) for c in color], 1)
        ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.65
        L.new(nz.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs["Base Color"])
    return m


def foliage_mat(name, c_dark, c_light, translucency=0.25, scale=0.35):
    """Sculpted leaf clump material: value split by noise (big painted shapes), back-lit translucency."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3
    nz2 = N.new("ShaderNodeTexVoronoi"); nz2.inputs["Scale"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs[0]); L.new(tc.outputs["Object"], nz2.inputs[0])
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.35
    L.new(sep.outputs[2], mx.inputs[0]); L.new(nz.outputs[0], mx.inputs[2])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c_dark, 1); ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].color = (*c_light, 1); ramp.color_ramp.elements[1].position = 0.75
    L.new(mx.outputs[0], ramp.inputs[0])
    vm = N.new("ShaderNodeMix"); vm.data_type = "RGBA"; vm.blend_type = "MULTIPLY"
    vr = N.new("ShaderNodeMapRange"); vr.inputs[3].default_value = 0.75; vr.inputs[4].default_value = 1.1
    L.new(nz2.outputs["Distance"], vr.inputs[0])
    cc = N.new("ShaderNodeCombineColor")
    for i in range(3): L.new(vr.outputs[0], cc.inputs[i])
    vm.inputs[0].default_value = 1; L.new(ramp.outputs[0], vm.inputs[6]); L.new(cc.outputs[0], vm.inputs[7])
    L.new(vm.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.65
    b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["Subsurface Weight"].default_value = translucency
    b.inputs["Subsurface Radius"].default_value = (0.3, 0.5, 0.2)
    b.inputs["Specular IOR Level"].default_value = 0.25
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    L.new(nz2.outputs["Distance"], bump.inputs["Height"]); L.new(bump.outputs[0], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ mesh helpers
def mesh_obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o)
    if mat:
        for mm in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(mm)
    return o


def box(name, loc, size, mat=None, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = mesh_obj(name, bm, mat, smooth=False); o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    return o


def cyl(name, loc, r, h, mat=None, rot=(0, 0, 0), verts=16, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = mesh_obj(name, bm, mat, smooth=True); o.location = loc; o.rotation_euler = rot
    return o


def blob(name, loc, radius, mat=None, subdiv=3, amp=0.25, freq=1.2, seed=0, squash=(1, 1, 1), flat_bottom=None):
    """Displaced icosphere: rocks, leaf clumps, bushes. Noise in object space -> sculpted, non-uniform forms."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    for v in bm.verts:
        n = noise.noise(v.co * freq + off) * amp + noise.noise(v.co * freq * 2.7 + off) * amp * 0.35
        v.co = v.co * (1 + n)
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2]))
        if flat_bottom is not None and v.co.z < flat_bottom: v.co.z = flat_bottom + (v.co.z - flat_bottom) * 0.15
    for v in bm.verts: v.co *= radius
    o = mesh_obj(name, bm, mat, smooth=True); o.location = loc
    return o


def tube(name, pts, radii, mat=None, segs=10, noise_amp=0.0, seed=0):
    """Tapered tube along a polyline (roots, branches, buttresses). Returns object."""
    bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
        a = t.cross(up).normalized(); b = t.cross(a).normalized()
        ring = []
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            rr = radii[i] * (1 + noise_amp * noise.noise(Vector((i * 0.7, k * 0.9, seed))))
            ring.append(bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * rr))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return mesh_obj(name, bm, mat, smooth=True)


def join(objs, name):
    objs = [o for o in objs if o]
    if not objs: return None
    ctx = bpy.context
    for o in ctx.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    ctx.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def apply_mods(o):
    ctx = bpy.context
    for s in ctx.selected_objects: s.select_set(False)
    o.select_set(True); ctx.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)


# ------------------------------------------------------------------ terrain
def terrain(name, size, res, height_fn, mat, loc=(0, 0, 0)):
    """Grid (size x size m, res x res quads) with z = height_fn(x, y) in world coords (loc added)."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2)
    for v in bm.verts:
        v.co.z = height_fn(v.co.x + loc[0], v.co.y + loc[1])
    o = mesh_obj(name, bm, mat, smooth=True); o.location = loc
    return o


def fbm(x, y, scale=0.01, oct=4, seed=0):
    s = 0.0; a = 1.0; f = scale; tot = 0
    for i in range(oct):
        s += a * noise.noise(Vector((x * f + seed * 17.3, y * f - seed * 9.1, seed * 0.37 + i * 3.1)))
        tot += a; a *= 0.5; f *= 2.03
    return s / tot


# ------------------------------------------------------------------ trees (procedural, stylised)
def make_tree_proto(name, height=50.0, trunk_r=2.2, bark=None, leaves=None, seed=0, crown=True, buttress=6,
                    crown_start=0.62, clumps=34, lean=0.0):
    """Old-growth giant: flared buttress roots, tapered slightly bent trunk, a few big limbs and a crown of
    sculpted leaf clumps (stylised masses, readable silhouette). Returns object (joined) at origin, feet z=0."""
    rnd = random.Random(seed)
    parts = []
    # trunk
    n = 14; pts = []; radii = []
    for i in range(n + 1):
        t = i / n; z = t * height * (crown_start + 0.12 if crown else 1.0)
        bend = math.sin(t * 2.2 + seed) * height * 0.012 + lean * t * t * height * 0.08
        pts.append((bend, math.cos(t * 1.7 + seed) * height * 0.008, z))
        radii.append(trunk_r * (1.0 - 0.55 * t) * (1 + 0.9 * max(0, 0.08 - t) / 0.08))
    parts.append(tube(name + "_trunk", pts, radii, bark, segs=14, noise_amp=0.12, seed=seed))
    # buttress roots
    for k in range(buttress):
        a = 2 * math.pi * k / buttress + rnd.uniform(-0.3, 0.3)
        L = trunk_r * rnd.uniform(2.6, 4.2)
        rp = [(math.cos(a) * trunk_r * 0.4, math.sin(a) * trunk_r * 0.4, trunk_r * 2.4)]
        for j in range(1, 6):
            t = j / 5
            rp.append((math.cos(a) * (trunk_r * 0.6 + L * t), math.sin(a) * (trunk_r * 0.6 + L * t),
                       max(-0.4, trunk_r * 2.2 * (1 - t) ** 1.6 - 0.2)))
        rr = [trunk_r * 0.55 * (1 - 0.75 * j / 5) for j in range(6)]
        o = tube(name + f"_root{k}", rp, rr, bark, segs=8, noise_amp=0.2, seed=seed + k)
        o.scale = (1, 1, 1); parts.append(o)
    top = Vector(pts[-1])
    if crown:
        # limbs
        for k in range(5):
            a = rnd.uniform(0, 2 * math.pi); z0 = height * rnd.uniform(crown_start - 0.05, crown_start + 0.12)
            L = height * rnd.uniform(0.12, 0.2)
            lp = [(top.x * z0 / top.z, top.y * z0 / top.z, z0)]
            for j in range(1, 4):
                t = j / 3
                lp.append((lp[0][0] + math.cos(a) * L * t, lp[0][1] + math.sin(a) * L * t, z0 + L * 0.7 * t + L * 0.2 * t * t))
            parts.append(tube(name + f"_limb{k}", lp, [trunk_r * 0.45 * (1 - 0.7 * j / 3) for j in range(4)], bark, segs=8, seed=seed + 40 + k))
        # crown clumps: distribute on an ellipsoid shell
        cz = height * (crown_start + 0.2); rad_h = height * 0.17; rad_v = height * 0.2
        for k in range(clumps):
            u = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(-0.6, 1.0)
            r = math.sqrt(max(0, 1 - v * v))
            p = Vector((math.cos(u) * r * rad_h, math.sin(u) * r * rad_h, v * rad_v + cz))
            p.x += top.x; p.y += top.y
            s = height * rnd.uniform(0.045, 0.085)
            parts.append(blob(name + f"_leaf{k}", p, s, leaves, subdiv=3, amp=0.42, freq=1.8, seed=seed * 31 + k,
                              squash=(1, 1, rnd.uniform(0.5, 0.75))))
    o = join(parts, name)
    return o


def instance(proto, loc, rot_z=0.0, scale=1.0, name=None, tilt=(0, 0)):
    o = bpy.data.objects.new(name or proto.name + "_i", proto.data)
    o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot_z); o.scale = (scale,) * 3
    link(o); return o


def hide_proto(o):
    o.hide_render = True; o.hide_viewport = True
    o.location = (0, 0, -10000)


# ------------------------------------------------------------------ props (Tripo GLBs in props_tracked/)
_PROTO = {}
def prop_proto(fname, height=None, length=None, grade=None):
    """Import a tracked GLB once, join its meshes, normalise (feet z=0, centred), return a hidden prototype
    object; instance() it into the set. grade = (sat, val, tint) applied to its base colour."""
    key = (fname, height, length)
    if key in _PROTO: return _PROTO[key]
    path = os.path.join(PROPS, fname)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
    o = join(meshes, os.path.splitext(fname)[0])
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bb = [Vector(c) for c in o.bound_box]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    k = 1.0
    if height: k = height / (hi.z - lo.z)
    elif length: k = length / max(hi.x - lo.x, hi.y - lo.y)
    me = o.data
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for v in me.vertices: v.co = (v.co - c) * k
    for p in me.polygons: p.use_smooth = True
    if grade:
        for m in me.materials: grade_mat(m, *grade)
    for col in o.users_collection: col.objects.unlink(o)
    bpy.context.scene.collection.objects.link(o)
    hide_proto(o)
    _PROTO[key] = o
    return o


def grade_mat(m, sat=0.85, val=1.0, tint=(1, 1, 1), rough_min=0.55):
    if not m or not m.use_nodes: return
    N = m.node_tree.nodes; L = m.node_tree.links
    b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if not b: return
    inp = b.inputs["Base Color"]
    if inp.is_linked:
        src = inp.links[0].from_socket
        h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
        mx.inputs[7].default_value = (*tint, 1)
        L.new(src, h.inputs["Color"]); L.new(h.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], inp)
    r = b.inputs["Roughness"]
    if r.is_linked:
        src = r.links[0].from_socket
        mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = rough_min; mr.inputs[4].default_value = 1.0
        L.new(src, mr.inputs[0]); L.new(mr.outputs[0], r)
    else:
        r.default_value = max(r.default_value, rough_min)
    b.inputs["Specular IOR Level"].default_value = 0.3
    if b.inputs["Metallic"].is_linked:
        L.remove(b.inputs["Metallic"].links[0]); b.inputs["Metallic"].default_value = 0.0


# ------------------------------------------------------------------ characters (scale + story)
def append_char(blend, loc, rot_z=0.0, scale=1.0, name=None):
    """Append a rigged character collection from 02_Characters/final (facing +X, feet z=0)."""
    path = os.path.join(FINAL, blend)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c != "glTF_not_exported"]
    cols = [c for c in dst.collections if c is not None and len(c.all_objects)]
    if not cols:   # files that keep their objects in the scene root (horses)
        with bpy.data.libraries.load(path, link=False) as (src, dst2):
            dst2.objects = list(src.objects)
        c = bpy.data.collections.new(os.path.splitext(blend)[0].upper())
        for o in dst2.objects:
            if o is not None: c.objects.link(o)
        cols = [c]
    root = None
    for c in cols:
        bpy.context.scene.collection.children.link(c)
        for o in c.objects:
            if o.parent is None:
                root = o if root is None else root
                o.location = Vector(loc); o.rotation_euler.z += rot_z; o.scale = tuple(v * scale for v in o.scale)
        if name: c.name = name
        for o in c.objects:
            if o.type == "ARMATURE" and "upper_arm.L" in o.pose.bones and not o.name.startswith("beast"):
                relax_arms(o)
    return root, cols


def relax_arms(rig, out=0.22, fwd=0.06):
    """Bring A/T-pose arms down beside the body (set review readability). Characters face +X, left = +Y."""
    for side in ("L", "R"):
        pb = rig.pose.bones.get(f"upper_arm.{side}")
        if pb is None: continue
        Mq = pb.bone.matrix_local.to_quaternion()
        d = (pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))).normalized()
        t = Vector((fwd, out * (1 if d.y > 0 else -1), -1)).normalized()
        q = d.rotation_difference(t)
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Mq.inverted() @ q @ Mq
        fa = rig.pose.bones.get(f"forearm.{side}")
        if fa is not None:   # slight natural elbow bend
            fa.rotation_mode = "XYZ"; fa.rotation_euler = (math.radians(-12), 0, 0)


def beast(loc, rot_z=0.0, eye_glow=0.25, pose=None):
    """Locked Hollow Beast (crouched 23 m, ~30 m standing). pose: dict bone -> (rx, ry, rz) degrees, local."""
    root, cols = append_char("beast.blend", loc, rot_z)
    rig = bpy.data.objects.get("beast_rig")
    if rig:
        pb = rig.pose.bones.get("head")
        if pb is not None and "eye_glow" in pb.keys():
            pb["eye_glow"] = eye_glow
        for bn, r in (pose or {}).items():
            b = rig.pose.bones.get(bn)
            if b:
                b.rotation_mode = "XYZ"; b.rotation_euler = [math.radians(a) for a in r]
    return rig


# ------------------------------------------------------------------ lights / world / camera
def sun(name, rot_deg, energy, color=(1, 1, 1), angle=2.0):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = energy; ld.color = color; ld.angle = math.radians(angle)
    o = bpy.data.objects.new(name, ld); link(o); o.rotation_euler = [math.radians(a) for a in rot_deg]
    return o


def point(name, loc, energy, color=(1, 0.6, 0.3), radius=0.1, kind="POINT", size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind in ("POINT", "SPOT"): ld.shadow_soft_size = radius
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new(name, ld); link(o); o.location = loc; o.rotation_euler = rot
    return o


def world_sky(hdri=None, strength=1.0, color=(0.5, 0.55, 0.6), rot_z=0.0, sat=1.0, tint=(1, 1, 1)):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True
    N = w.node_tree.nodes; L = w.node_tree.links
    bg = N["Background"]; bg.inputs[1].default_value = strength
    if hdri:
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(rot_z)
        e = N.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(TEX, hdri))
        h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
        mx.inputs[7].default_value = (*tint, 1)
        L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0])
        L.new(e.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], bg.inputs[0])
    else:
        bg.inputs[0].default_value = (*color, 1)
    return w


def mist(start, depth, falloff="QUADRATIC"):
    w = bpy.context.scene.world
    w.mist_settings.start = start; w.mist_settings.depth = depth; w.mist_settings.falloff = falloff


def volume_box(name, loc, size, density=0.004, color=(0.8, 0.85, 0.9), aniso=0.5, noise_scale=0.0, soft=False):
    o = box(name, loc, size)
    m = bpy.data.materials.new(name + "_vol"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = aniso
    if soft:
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = tuple(2.0 / max(0.01, v) for v in size)
        gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
        L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; L.new(tc.outputs["Object"], nz.inputs[0])
        m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(gr.outputs[1], m1.inputs[0]); L.new(nz.outputs[0], m1.inputs[1])
        m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = density * 2.2
        L.new(m1.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], v.inputs["Density"])
    if noise_scale:
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise_scale
        L.new(tc.outputs["Object"], nz.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.2 * density; mr.inputs[4].default_value = 2.0 * density
        L.new(nz.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], v.inputs["Density"])
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


def camera(shot_id, loc, target, lens=None, fstop=0.0, focus=None, roll=0.0, shift=(0, 0), clip_end=20000):
    S = shots()[shot_id]
    cd = bpy.data.cameras.new(f"CAM_{shot_id}"); cd.lens = lens or S["lens_mm"]; cd.sensor_width = 36
    cd.clip_start = 0.05; cd.clip_end = clip_end
    cd.shift_x, cd.shift_y = shift
    o = bpy.data.objects.new(f"CAM_{shot_id}", cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    o.rotation_euler.rotate_axis("Z", math.radians(roll)) if roll else None
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else d.length
    o["shot"] = shot_id; o["desc"] = f"{S['size']} | {S['subject']} | {S['lens_mm']}mm"
    return o


# ------------------------------------------------------------------ compositor grade
def comp(fog_color=(0.55, 0.6, 0.65), fog=0.6, bloom=0.5, vignette=0.25, lift=(1, 1, 1), gain=(1, 1, 1), sat=1.0):
    """Aerial perspective (mist pass -> fog colour), soft bloom, lift/gain grade, vignette. No painterly filter."""
    sc = bpy.context.scene
    sc.use_nodes = True
    tree = bpy.data.node_groups.new("comp_" + sc.name, "CompositorNodeTree")
    sc.compositing_node_group = tree
    N = tree.nodes; L = tree.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    # fog
    fogc = N.new("CompositorNodeRGB"); fogc.outputs[0].default_value = (*fog_color, 1)
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = fog
    mb = N.new("CompositorNodeBlur"); mb.inputs["Size"].default_value = (4, 4)   # mist pass is not denoised
    L.new(rl.outputs["Mist"], mb.inputs["Image"]); L.new(mb.outputs[0], mul.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(mul.outputs[0], mix.inputs[0]); L.new(rl.outputs["Image"], mix.inputs[6]); L.new(fogc.outputs[0], mix.inputs[7])
    img = mix.outputs[2]
    # bloom
    if bloom > 0:
        gl = N.new("CompositorNodeGlare")
        gl.inputs["Type"].default_value = "Bloom"
        for k, v in (("Threshold", 0.9), ("Strength", bloom), ("Size", 0.6)):
            if k in gl.inputs: gl.inputs[k].default_value = v
        L.new(img, gl.inputs["Image"]); img = gl.outputs["Image"]
    # grade
    cb = N.new("CompositorNodeColorBalance")
    for nm, val in (("Lift", lift), ("Gain", gain)):
        sock = next(i for i in cb.inputs if i.name == nm and i.type == "RGBA"); sock.default_value = (*val, 1)
    L.new(img, cb.inputs["Image"]); img = cb.outputs["Image"]
    if sat != 1.0:
        hs = N.new("CompositorNodeHueSat")
        try:
            hs.inputs["Saturation"].default_value = sat
        except Exception:
            pass
        L.new(img, hs.inputs["Image"]); img = hs.outputs["Image"]
    # vignette: ellipse mask blurred, multiply
    if vignette > 0:
        em = N.new("CompositorNodeEllipseMask")
        em.inputs["Size"].default_value = (0.95, 0.9)
        bl = N.new("CompositorNodeBlur")
        bl.inputs["Size"].default_value = (260, 260)
        L.new(em.outputs[0], bl.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1 - vignette; mr.inputs[4].default_value = 1.0
        L.new(bl.outputs[0], mr.inputs[0])
        vm = N.new("ShaderNodeMix"); vm.data_type = "RGBA"; vm.blend_type = "MULTIPLY"; vm.inputs[0].default_value = 1
        cc = N.new("CompositorNodeCombineColor") if hasattr(bpy.types, "CompositorNodeCombineColor") else None
        L.new(img, vm.inputs[6])
        L.new(mr.outputs[0], vm.inputs[7])
        img = vm.outputs[2]
    L.new(img, out.inputs[0])
    return tree


def clear_lens(cam, pad=0.35, max_size=15.0):
    """Hide small props whose bounds contain the lens (a camera inside a drum or a bush renders black)."""
    bpy.context.view_layer.update()
    p = cam.matrix_world.translation; hidden = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render or o.parent == cam: continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        if max(hi - lo) > max_size: continue
        if all(lo[i] - pad <= p[i] <= hi[i] + pad for i in range(3)):
            o.hide_render = True; hidden.append(o)
    if hidden: print("CLEAR_LENS", cam.name, [o.name for o in hidden][:8])
    return hidden


def render_cam(cam, out_name=None, samples=None):
    sc = bpy.context.scene
    sc.camera = cam
    hidden = clear_lens(cam)
    if samples: sc.cycles.samples = samples
    path = os.path.join(REVIEW, (out_name or cam.name.replace("CAM_", "shot_")) + ".jpg")
    sc.render.filepath = path
    import time; t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path, f"{time.time() - t0:.0f}s")
    for o in hidden: o.hide_render = False
    return path


def save(name):
    p = os.path.join(HERE, name)
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
    return p


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


# ================================================================== FOREST KIT (shared by road / monument / valley)
PAL = dict(  # painted palette (linear RGB) - cold forest greens, slate, warm only in selective light
    leaf_dark=(0.018, 0.035, 0.022), leaf_light=(0.08, 0.13, 0.055),
    leaf_far_dark=(0.03, 0.05, 0.045), leaf_far_light=(0.07, 0.10, 0.08),
    moss=(0.05, 0.085, 0.025), fern_dark=(0.02, 0.045, 0.018), fern_light=(0.07, 0.12, 0.04),
)


def kit_materials():
    M = {}
    M["bark"] = tex_mat("bark", "japanese_cedar_bark", scale=3.0, tint=(0.95, 0.78, 0.66), sat=0.75, val=1.25,
                        bump=1.0, moss=0.18, moss_color=PAL["moss"], hue_var=0.25)
    M["bark_far"] = flat_mat("bark_far", (0.16, 0.12, 0.09), rough=0.9, noise_var=0.3, noise_scale=0.2)
    M["leaf"] = foliage_mat("leaf", PAL["leaf_dark"], PAL["leaf_light"])
    M["leaf_far"] = foliage_mat("leaf_far", PAL["leaf_far_dark"], PAL["leaf_far_light"], translucency=0.1)
    M["fern"] = foliage_mat("fern", PAL["fern_dark"], PAL["fern_light"], translucency=0.3, scale=2.0)
    M["ground"] = tex_mat("ground", "forest_leaves_02", scale=2.5, tint=(0.85, 0.8, 0.72), sat=0.7, val=0.85,
                          bump=0.8, moss=0.06, moss_color=PAL["moss"], hue_var=0.35)
    M["mud"] = tex_mat("mud", "mud_forest", scale=2.5, tint=(0.75, 0.72, 0.68), sat=0.6, val=0.7, bump=0.6)
    M["cobble"] = tex_mat("cobble", "mossy_cobblestone", scale=2.4, tint=(0.85, 0.86, 0.88), sat=0.55, val=0.85,
                          bump=0.9, hue_var=0.3)
    M["rock"] = tex_mat("rock", "rock_pitted_mossy", scale=4.0, tint=(0.85, 0.87, 0.9), sat=0.5, val=0.9,
                        bump=0.8, moss=0.4, moss_color=PAL["moss"], hue_var=0.3)
    M["ruin"] = tex_mat("ruin", "castle_wall_varriation", scale=4.0, tint=(0.9, 0.9, 0.88), sat=0.45, val=0.95,
                        bump=0.8, moss=0.45, moss_color=PAL["moss"], hue_var=0.3)
    M["water"] = flat_mat("puddle", (0.02, 0.025, 0.03), rough=0.04)
    M["road"] = mix_mat("road", "mossy_cobblestone", "mud_forest", tintA=(0.85, 0.86, 0.88), tintB=(0.75, 0.72, 0.68),
                        scale=0.22, lo=0.38, hi=0.46)
    return M


def giant_tree_proto(name, M, height=58.0, seed=0, crown=True):
    """Hero giant: Tripo buttress-root base (props_tracked/giant_tree.glb) + procedural trunk continuing up to
    `height` + crown of sculpted leaf clumps. Base ~16 m tall, trunk ~6 m diameter."""
    base = prop_proto("giant_tree.glb", height=16.0, grade=(0.7, 0.85, (0.92, 0.88, 0.85)))
    me = base.data
    zs = [v.co.z for v in me.vertices]; hz = max(zs)
    top = [v.co for v in me.vertices if v.co.z > hz * 0.93]
    cx = sum(v.x for v in top) / len(top); cy = sum(v.y for v in top) / len(top)
    r = sorted(((v.x - cx) ** 2 + (v.y - cy) ** 2) ** 0.5 for v in top)[int(len(top) * 0.9)]
    b = bpy.data.objects.new(name + "_base", me); link(b)
    rnd = random.Random(seed)
    n = 12; pts = []; radii = []
    z0 = hz * 0.8
    for i in range(n + 1):
        t = i / n; z = z0 + t * (height * (0.78 if crown else 1.0) - z0)
        pts.append((cx + math.sin(t * 2 + seed) * 1.2, cy + math.cos(t * 1.5 + seed) * 0.8, z))
        radii.append(r * 1.02 * (1 - 0.45 * t))
    parts = [b, tube(name + "_trunk", pts, radii, M["bark"], segs=18, noise_amp=0.08, seed=seed)]
    if crown:
        tp = Vector(pts[-1])
        for k in range(6):
            a = rnd.uniform(0, 2 * math.pi); z1 = height * rnd.uniform(0.55, 0.75); L = height * rnd.uniform(0.15, 0.24)
            lp = [(cx, cy, z1)] + [(cx + math.cos(a) * L * t, cy + math.sin(a) * L * t, z1 + L * 0.5 * t) for t in (0.35, 0.7, 1.0)]
            parts.append(tube(name + f"_limb{k}", lp, [r * 0.38, r * 0.3, r * 0.2, r * 0.1], M["bark"], segs=8, seed=seed + k))
        for k in range(40):
            u = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(-0.5, 1.0); rr = math.sqrt(1 - v * v)
            p = Vector((cx + math.cos(u) * rr * height * 0.22, cy + math.sin(u) * rr * height * 0.22, height * 0.8 + v * height * 0.13))
            parts.append(blob(name + f"_leaf{k}", p, height * rnd.uniform(0.05, 0.085), M["leaf"], subdiv=3, amp=0.42,
                              freq=1.8, seed=seed * 17 + k, squash=(1, 1, rnd.uniform(0.5, 0.7))))
    o = join(parts, name)
    hide_proto(o)
    return o


def fern_proto(name, M, size=1.2, fronds=10, seed=0):
    """Flat pinnate fronds (ribbon with alternating leaflet widths) arching out of a crown: reads as fern at any size."""
    rnd = random.Random(seed); bm = bmesh.new()
    for k in range(fronds):
        a = 2 * math.pi * k / fronds + rnd.uniform(-0.25, 0.25); L = size * rnd.uniform(0.75, 1.1)
        lift = rnd.uniform(0.5, 0.9); n = 16
        d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-math.sin(a), math.cos(a), 0))
        left = []; right = []; spine = []
        for j in range(n + 1):
            t = j / n
            p = d * L * t + Vector((0, 0, L * lift * math.sin(t * 2.4) * 0.55))
            w = L * 0.16 * math.sin(math.pi * min(1, t * 1.15)) * (1.0 if j % 2 else 0.35)
            spine.append(bm.verts.new(p)); left.append(bm.verts.new(p + side * w - Vector((0, 0, w * 0.3))))
            right.append(bm.verts.new(p - side * w - Vector((0, 0, w * 0.3))))
        for j in range(n):
            bm.faces.new((spine[j], spine[j + 1], left[j + 1], left[j]))
            bm.faces.new((spine[j], right[j], right[j + 1], spine[j + 1]))
    o = mesh_obj(name, bm, M["fern"], smooth=True)
    hide_proto(o)
    return o


def bush_proto(name, M, size=1.5, seed=0, mat="fern"):
    parts = [blob(name + f"_{k}", (random.Random(seed + k).uniform(-0.5, 0.5) * size, random.Random(seed * 3 + k).uniform(-0.5, 0.5) * size, size * 0.35),
                  size * 0.5, M[mat], subdiv=2, amp=0.4, freq=2.0, seed=seed + k, squash=(1, 1, 0.6)) for k in range(4)]
    o = join(parts, name); hide_proto(o); return o


def mid_tree_proto(name, M, height=32.0, seed=0, far=False):
    """Younger forest tree: thicker trunk, crown starting low (~35 %), irregular stacked masses on several limbs ->
    reads as a tree, not a lollipop."""
    rnd = random.Random(seed); parts = []
    bark = M["bark_far" if far else "bark"]; leaf = M["leaf_far" if far else "leaf"]
    tr = height * 0.034
    n = 10; pts = []; radii = []
    for i in range(n + 1):
        t = i / n
        pts.append((math.sin(t * 2.5 + seed) * height * 0.02, math.cos(t * 1.9 + seed) * height * 0.015, t * height * 0.82))
        radii.append(tr * (1 - 0.7 * t) * (1 + 0.6 * max(0, 0.1 - t) / 0.1))
    parts.append(tube(name + "_trunk", pts, radii, bark, segs=10, noise_amp=0.12, seed=seed))
    nl = 7 if not far else 5
    tips = []
    for k in range(nl):
        a = 2 * math.pi * k / nl + rnd.uniform(-0.4, 0.4); z0 = height * rnd.uniform(0.32, 0.7)
        L = height * rnd.uniform(0.16, 0.28) * (1.1 - (z0 / height - 0.3))
        b0 = Vector(pts[int(z0 / (height * 0.82) * n)])
        lp = [b0] + [b0 + Vector((math.cos(a) * L * t, math.sin(a) * L * t, L * 0.75 * t)) for t in (0.4, 0.75, 1.0)]
        parts.append(tube(name + f"_limb{k}", lp, [tr * 0.45, tr * 0.32, tr * 0.2, tr * 0.08], bark, segs=6, seed=seed + k))
        tips.append(lp[-1])
    tips.append(Vector(pts[-1]) + Vector((0, 0, height * 0.06)))
    for k, tp in enumerate(tips):
        for j in range(5 if not far else 3):
            off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.6))) * height * 0.07
            parts.append(blob(name + f"_leaf{k}_{j}", tp + off, height * rnd.uniform(0.06, 0.1), leaf, subdiv=3 if not far else 2,
                              amp=0.42, freq=1.8, seed=seed * 37 + k * 7 + j, squash=(1, 1, rnd.uniform(0.55, 0.8))))
    if not far:
        for k in range(4):
            a = 2 * math.pi * k / 4 + rnd.uniform(-0.3, 0.3); Lr = tr * 3.2
            rp = [(math.cos(a) * tr * 0.3, math.sin(a) * tr * 0.3, tr * 1.6)] + [(math.cos(a) * (tr * 0.6 + Lr * t), math.sin(a) * (tr * 0.6 + Lr * t), max(-0.2, tr * 1.5 * (1 - t) ** 1.7 - 0.1)) for t in (0.33, 0.66, 1.0)]
            parts.append(tube(name + f"_root{k}", rp, [tr * 0.5, tr * 0.35, tr * 0.2, tr * 0.08], bark, segs=6, seed=seed + 90 + k))
    o = join(parts, name); hide_proto(o); return o


def scatter_points(n, area_fn, seed=0, min_d=0.0, tries=30):
    """Poisson-ish 2D scatter. area_fn(rnd) -> (x, y) or None (rejected)."""
    rnd = random.Random(seed); pts = []
    for i in range(n * tries):
        if len(pts) >= n: break
        p = area_fn(rnd)
        if p is None: continue
        if min_d and any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < min_d * min_d for q in pts[-400:]): continue
        pts.append(p)
    return pts


def road_curve(t):
    """Forest road centreline used by the road set: y = t, gentle S-curve in x."""
    return Vector((math.sin(t * 0.012) * 14 + math.sin(t * 0.031) * 4, t, 0))


def canopy_protos(M, n=4, size=9.0, seed=50):
    return [L_blob_cluster(f"CAN{k}", M, size, seed + k) for k in range(n)]


def L_blob_cluster(name, M, size, seed):
    rnd = random.Random(seed)
    parts = [blob(f"{name}_{j}", (rnd.uniform(-1, 1) * size, rnd.uniform(-1, 1) * size, rnd.uniform(-0.3, 0.3) * size),
                  size * rnd.uniform(0.4, 0.65), M["leaf"], subdiv=3, amp=0.42, freq=1.8, seed=seed * 7 + j,
                  squash=(1, 1, rnd.uniform(0.45, 0.65))) for j in range(8)]
    o = join(parts, name); hide_proto(o); return o


def canopy(M, xr, yr, z=(42, 58), count=500, seed=51, gap_fn=None):
    """High canopy ceiling of leaf masses with gaps -> dappled light and sun shafts through the mist volume."""
    protos = canopy_protos(M, seed=seed)
    rnd = random.Random(seed)
    for i in range(count):
        x = rnd.uniform(*xr); y = rnd.uniform(*yr)
        if gap_fn and gap_fn(x, y, rnd): continue
        instance(protos[i % len(protos)], (x, y, rnd.uniform(*z)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.4))


def canvas_sheet(cam, opening=(0.55, 0.36), center=(0.0, 0.0), dist=0.32, seed=3, color=(0.30, 0.24, 0.16)):
    """Wrinkled wagon canvas filling the frame edges with an irregular, soft-edged opening (shader alpha),
    built in camera space and parented to the camera (Rowan peeks through it)."""
    m = bpy.data.materials.new("canvas_in"); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    def ax(i, c, o):
        a1 = N.new("ShaderNodeMath"); a1.operation = "SUBTRACT"; a1.inputs[1].default_value = c; Lk.new(sep.outputs[i], a1.inputs[0])
        a2 = N.new("ShaderNodeMath"); a2.operation = "DIVIDE"; a2.inputs[1].default_value = o; Lk.new(a1.outputs[0], a2.inputs[0])
        a3 = N.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; Lk.new(a2.outputs[0], a3.inputs[0]); Lk.new(a2.outputs[0], a3.inputs[1])
        return a3
    dx = ax(0, center[0], opening[0]); dy = ax(1, center[1], opening[1])
    r2 = N.new("ShaderNodeMath"); r2.operation = "ADD"; Lk.new(dx.outputs[0], r2.inputs[0]); Lk.new(dy.outputs[0], r2.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6; nz.inputs["Detail"].default_value = 5
    Lk.new(tc.outputs["Object"], nz.inputs[0])
    r3 = N.new("ShaderNodeMath"); r3.operation = "MULTIPLY_ADD"; r3.inputs[1].default_value = 0.35
    Lk.new(nz.outputs[0], r3.inputs[0]); Lk.new(r2.outputs[0], r3.inputs[2])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.40; mr.inputs[2].default_value = 0.44
    Lk.new(r3.outputs[0], mr.inputs[0]); Lk.new(mr.outputs[0], b.inputs["Alpha"])
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 14; Lk.new(tc.outputs["Object"], nz2.inputs[0])
    rmp = N.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (*[c * 0.6 for c in color], 1); rmp.color_ramp.elements[1].color = (*color, 1)
    Lk.new(nz2.outputs[0], rmp.inputs[0]); Lk.new(rmp.outputs[0], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.2
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=80, y_segments=50, size=0.7)
    off = Vector((seed * 3.1, seed * 1.7, 0))
    for v in bm.verts:
        v.co.y *= 0.65
        v.co.z = noise.noise(Vector((v.co.x * 3, v.co.y * 14, 0)) + off) * 0.03 + noise.noise(v.co * 7 + off) * 0.012
    o = mesh_obj("canvas_sheet", bm, m, smooth=True)
    o.parent = cam; o.location = (0, 0, -dist)
    return o


def shaft_spot(name, target, sun_dir, dist=32, energy=60000, spread=14, color=(1.0, 0.85, 0.62)):
    """Sun shaft key: a narrow spot under the canopy aimed along the sun direction at `target`."""
    t = Vector(target); p = t - sun_dir.normalized() * dist
    ld = bpy.data.lights.new(name, "SPOT"); ld.energy = energy; ld.color = color
    ld.spot_size = math.radians(spread); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.5
    o = bpy.data.objects.new(name, ld); link(o); o.location = p
    o.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    return o


def mix_mat(name, texA, texB, scaleA=2.4, scaleB=2.5, tintA=(1, 1, 1), tintB=(1, 1, 1), sat=0.55, val=0.85,
            scale=0.18, lo=0.42, hi=0.5, bump=0.9):
    """Two Poly Haven sets blended by a noise mask (box-projected): broken paving with mud through it."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    def tex(t, kind, sc_, cs):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / sc_,) * 3
        Lk.new(tc.outputs["Object"], mp.inputs[0])
        n = N.new("ShaderNodeTexImage"); n.image = _img(os.path.join(TEX, f"{t}_{kind}.jpg"), cs)
        n.projection = "BOX"; n.projection_blend = 0.3; Lk.new(mp.outputs[0], n.inputs[0]); return n
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.65; Lk.new(tc.outputs["Object"], nz.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
    Lk.new(nz.outputs[0], mr.inputs[0])
    def mix(a_, b_, t="RGBA"):
        x = N.new("ShaderNodeMix"); x.data_type = t
        Lk.new(mr.outputs[0], x.inputs[0])
        if t == "RGBA": Lk.new(a_, x.inputs[6]); Lk.new(b_, x.inputs[7]); return x.outputs[2]
        Lk.new(a_, x.inputs[2]); Lk.new(b_, x.inputs[3]); return x.outputs[0]
    def tint(sock, tn):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
        Lk.new(sock, x.inputs[6]); x.inputs[7].default_value = (*tn, 1); return x.outputs[2]
    col = mix(tint(tex(texA, "diff", scaleA, "sRGB").outputs[0], tintA), tint(tex(texB, "diff", scaleB, "sRGB").outputs[0], tintB))
    h = N.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val
    Lk.new(col, h.inputs["Color"]); Lk.new(h.outputs[0], b.inputs["Base Color"])
    rr = mix(tex(texA, "rough", scaleA, "Non-Color").outputs[0], tex(texB, "rough", scaleB, "Non-Color").outputs[0])
    rm = N.new("ShaderNodeMapRange"); rm.inputs[3].default_value = 0.5; Lk.new(rr, rm.inputs[0]); Lk.new(rm.outputs[0], b.inputs["Roughness"])
    nn = mix(tex(texA, "nor", scaleA, "Non-Color").outputs[0], tex(texB, "nor", scaleB, "Non-Color").outputs[0])
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump; Lk.new(nn, nm.inputs["Color"])
    Lk.new(nm.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = 0.3
    return m
