"""VEYR set-building library (Blender 5.x, EEVEE, CPU friendly).
Textured materials use object-space box projection so no UVs are needed."""
import os, math, random
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
PROPS = os.path.join(HERE, "props")


def reset(res=(960, 540), samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    e = sc.eevee
    for k, v in (("taa_render_samples", samples), ("use_shadows", True), ("use_gtao", True),
                 ("volumetric_tile_size", "4"), ("volumetric_samples", 48), ("volumetric_end", 200.0),
                 ("use_volumetric_shadows", True), ("use_bloom", True), ("use_raytracing", False)):
        try: setattr(e, k, v)
        except Exception: pass
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.render.image_settings.file_format = "PNG"
    random.seed(7)
    return sc


# ---------------------------------------------------------------- materials
def _nodes(m):
    m.use_nodes = True
    nt = m.node_tree
    return nt, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


def mat(name, color, rough=0.7, metal=0.0, emit=0.0, emit_color=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    nt, n, l, b = _nodes(m)
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_color or color)[:3], 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    return m


def texmat(name, tex, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, wet=0.0, bump=0.25):
    """Poly Haven texture, box projected in object space. wet>0 darkens + lowers roughness (rain)."""
    m = bpy.data.materials.new(name)
    nt, n, l, b = _nodes(m)
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    l.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(suffix, noncolor):
        p = os.path.join(TEX, f"{tex}_{suffix}_1k.jpg")
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        if noncolor: t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    d = img("diff", False); r = img("rough", True); nm = img("nor_gl", True)
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    l.new(d.outputs["Color"], mix.inputs["A"]); mix.inputs["B"].default_value = (*tint, 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    mr = n.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = rough_mul * (1 - 0.7 * wet)
    l.new(r.outputs["Color"], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    nmap = n.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = bump
    l.new(nm.outputs["Color"], nmap.inputs["Color"]); l.new(nmap.outputs["Normal"], b.inputs["Normal"])
    if wet:
        mix.inputs["B"].default_value = tuple(c * (1 - 0.45 * wet) for c in tint) + (1,)
        b.inputs["Specular IOR Level"].default_value = 0.5 + 0.5 * wet
    return m


def window_mat(name, wall, glow, density=0.55, scale=(1.4, 1.0), emit=6.0, seed=0):
    """Facade with a procedural grid of lit/unlit windows (brick texture used as a window grid)."""
    m = bpy.data.materials.new(name)
    nt, n, l, b = _nodes(m)
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs[0])
    # use (x+y) for horizontal so all faces get windows, z for vertical
    add = n.new("ShaderNodeMath"); add.operation = "ADD"; l.new(sep.outputs[0], add.inputs[0]); l.new(sep.outputs[1], add.inputs[1])
    comb = n.new("ShaderNodeCombineXYZ"); l.new(add.outputs[0], comb.inputs[0]); l.new(sep.outputs[2], comb.inputs[1])
    br = n.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = scale[0]; br.inputs["Row Height"].default_value = scale[1]
    br.inputs["Mortar Size"].default_value = 0.35 * scale[1]; br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0, 0, 0, 1)
    l.new(comb.outputs[0], br.inputs["Vector"])
    # random on/off per window: white noise of the cell
    flo = n.new("ShaderNodeVectorMath"); flo.operation = "SNAP"
    flo.inputs[1].default_value = (scale[0], scale[1], 1)
    l.new(comb.outputs[0], flo.inputs[0])
    wn = n.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; l.new(flo.outputs[0], wn.inputs["Vector"])
    gt = n.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = density
    l.new(wn.outputs["Value"], gt.inputs[0])
    mortar_inv = n.new("ShaderNodeMath"); mortar_inv.operation = "SUBTRACT"; mortar_inv.inputs[0].default_value = 1
    l.new(br.outputs["Fac"], mortar_inv.inputs[1])
    win = n.new("ShaderNodeMath"); win.operation = "MULTIPLY"; l.new(mortar_inv.outputs[0], win.inputs[0]); l.new(gt.outputs[0], win.inputs[1])
    # vary window colour slightly
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*glow, 1); ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.3 + 0.1) for c in glow) + (1,)
    l.new(wn.outputs["Value"], ramp.inputs[0])
    b.inputs["Base Color"].default_value = (*wall, 1); b.inputs["Roughness"].default_value = 0.6
    l.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    es = n.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = emit
    l.new(win.outputs[0], es.inputs[0]); l.new(es.outputs[0], b.inputs["Emission Strength"])
    return m


def backdrop_mat(name, top, bottom, emit=1.0, horizon=0.35, clouds=0.25):
    """Painted matte sky: vertical gradient + soft noise brushwork, emissive."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree if m.use_nodes else None
    m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.remove(n["Principled BSDF"])
    out = n["Material Output"]
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
    noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0; noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.65
    l.new(tc.outputs["Generated"], noise.inputs["Vector"])
    mixf = n.new("ShaderNodeMath"); mixf.operation = "MULTIPLY_ADD"
    l.new(noise.outputs["Fac"], mixf.inputs[0]); mixf.inputs[1].default_value = clouds; mixf.inputs[2].default_value = -clouds * 0.5
    addz = n.new("ShaderNodeMath"); addz.operation = "ADD"; l.new(sep.outputs[1], addz.inputs[0]); l.new(mixf.outputs[0], addz.inputs[1])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = horizon * 0.5; cr.elements[0].color = (*bottom, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (*top, 1)
    l.new(addz.outputs[0], ramp.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = emit
    l.new(ramp.outputs["Color"], em.inputs["Color"]); l.new(em.outputs[0], out.inputs["Surface"])
    return m


def link(obj, m):
    obj.data.materials.clear(); obj.data.materials.append(m); return obj


# ---------------------------------------------------------------- primitives
def _obj(name, me, loc, rot, m):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    return o


def _mesh(name, fn, smooth=False):
    bm = bmesh.new(); fn(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return me


def box(name, loc, size, m=None, rot=(0, 0, 0), bevel=0.0):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = _obj(name, _mesh(name, f), loc, rot, m)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2
    return o


def cyl(name, loc, r, h, m=None, rot=(0, 0, 0), verts=24):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    return _obj(name, _mesh(name, f), loc, rot, m)


def sphere(name, loc, r, m=None, scale=(1, 1, 1)):
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r)
    o = _obj(name, _mesh(name, f, True), loc, (0, 0, 0), m); o.scale = scale
    return o


def torus(name, loc, R, r, m=None, rot=(0, 0, 0)):
    def f(bm):
        segs, ms = 64, 10
        rings = []
        for i in range(segs):
            a = 2 * math.pi * i / segs; ring = []
            for j in range(ms):
                b_ = 2 * math.pi * j / ms
                ring.append(bm.verts.new(((R + r * math.cos(b_)) * math.cos(a), (R + r * math.cos(b_)) * math.sin(a), r * math.sin(b_))))
            rings.append(ring)
        for i in range(segs):
            for j in range(ms):
                bm.faces.new((rings[i][j], rings[(i + 1) % segs][j], rings[(i + 1) % segs][(j + 1) % ms], rings[i][(j + 1) % ms]))
    return _obj(name, _mesh(name, f, True), loc, rot, m)


def plane(name, loc, size, m=None, rot=(0, 0, 0)):
    def f(bm):
        vs = [bm.verts.new((x * size[0] / 2, y * size[1] / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(vs)
    return _obj(name, _mesh(name, f), loc, rot, m)


def text(name, body, loc, size, m, rot=(math.radians(90), 0, 0), extrude=0.02):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.body = body; o.data.size = size
    o.data.extrude = extrude; o.data.align_x = "CENTER"
    link(o, m); return o


# ---------------------------------------------------------------- lights / camera / world
def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), spot=45, target=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    elif kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    elif kind == "SUN": d.angle = math.radians(size)
    if kind == "SPOT": d.spot_size = math.radians(spot); d.spot_blend = 0.6
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    if target: aim(o, target)
    return o


def aim(o, target):
    dvec = Vector(target) - o.location
    o.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35, fstop=0.0, focus=None):
    d = bpy.data.cameras.new("Cam"); d.lens = lens; d.clip_end = 2000
    o = bpy.data.objects.new("Cam", d); o.location = loc
    bpy.context.scene.collection.objects.link(o); aim(o, target)
    bpy.context.scene.camera = o
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop
        d.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    return o


def world(color=(0.01, 0.01, 0.015), strength=1.0, hdri=None, hdri_strength=0.3, fog=0.0, fog_color=(0.5, 0.5, 0.6), aniso=0.3):
    w = bpy.data.worlds.new("World"); bpy.context.scene.world = w
    w.use_nodes = True; nt = w.node_tree; n = nt.nodes; l = nt.links
    bg = n["Background"]; bg.inputs["Color"].default_value = (*color, 1); bg.inputs["Strength"].default_value = strength
    if hdri:
        env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(TEX, hdri))
        mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
        l.new(env.outputs["Color"], mix.inputs["A"]); mix.inputs["B"].default_value = (*color, 1)
        l.new(mix.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = hdri_strength
    if fog:
        v = n.new("ShaderNodeVolumePrincipled")
        v.inputs["Density"].default_value = fog; v.inputs["Color"].default_value = (*fog_color, 1)
        v.inputs["Anisotropy"].default_value = aniso
        l.new(v.outputs[0], n["World Output"].inputs["Volume"])
    return w


def fog_box(name, loc, size, density, color=(0.6, 0.6, 0.7), noise=True, aniso=0.4):
    """Local volumetric cube with noise-broken density (ground mist, god-ray shafts)."""
    o = box(name, loc, size)
    m = bpy.data.materials.new(name + "_vol"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Anisotropy"].default_value = aniso
    if noise:
        tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6
        nz.inputs["Detail"].default_value = 3
        l.new(tc.outputs["Object"], nz.inputs["Vector"])
        sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
        fall = n.new("ShaderNodeMath"); fall.operation = "SUBTRACT"; fall.inputs[0].default_value = 1.0
        l.new(sep.outputs[2], fall.inputs[1])  # denser near the bottom
        m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; l.new(nz.outputs["Fac"], m1.inputs[0]); l.new(fall.outputs[0], m1.inputs[1])
        m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = density * 2
        l.new(m1.outputs[0], m2.inputs[0]); l.new(m2.outputs[0], v.inputs["Density"])
    else:
        v.inputs["Density"].default_value = density
    l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    link(o, m); o.display_type = "WIRE"
    return o


# ---------------------------------------------------------------- geometry nodes scattering
def scatter(name, target, instance, count=200, seed=0, scale=(0.8, 1.2), rand_rot=True, align_up=True):
    """Geometry Nodes: distribute points on target's faces and instance a collection/object."""
    o = target
    md = o.modifiers.new(name, "NODES")
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes; l = ng.links
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    dist = n.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    area = sum(p.area for p in o.data.polygons) or 1
    dist.inputs["Density"].default_value = count / area; dist.inputs["Seed"].default_value = seed
    oi = n.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = instance; oi.inputs["As Instance"].default_value = True
    inst = n.new("GeometryNodeInstanceOnPoints")
    rv, rvo = _rv(n, "FLOAT", scale[0], scale[1])
    rr, rro = _rv(n, "FLOAT_VECTOR", (0, 0, 0), (0, 0, 6.283 if rand_rot else 0))
    join = n.new("GeometryNodeJoinGeometry")
    l.new(gi.outputs[0], dist.inputs["Mesh"])
    l.new(dist.outputs["Points"], inst.inputs["Points"])
    l.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    l.new(rvo, inst.inputs["Scale"])
    l.new(rro, inst.inputs["Rotation"])
    l.new(gi.outputs[0], join.inputs[0]); l.new(inst.outputs[0], join.inputs[0])
    l.new(join.outputs[0], go.inputs[0])
    md.node_group = ng
    instance.hide_render = True; instance.hide_viewport = True
    return md


def rain(center, size, count=4000, length=0.35, m=None, seed=1):
    """Rain streaks: Geometry Nodes distributes points in a volume and instances thin stretched cylinders."""
    vol = box("RainVolume", center, size); vol.display_type = "BOUNDS"
    streak = cyl("RainStreak", (0, 0, -50), 0.004, length, m or mat("rain", (0.7, 0.75, 0.85), emit=0.6, alpha=0.35), rot=(0.12, 0, 0), verts=4)
    md = vol.modifiers.new("Rain", "NODES")
    ng = bpy.data.node_groups.new("Rain", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes; l = ng.links
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    mv = n.new("GeometryNodeMeshToVolume"); mv.inputs["Density"].default_value = 1
    try: mv.inputs["Voxel Amount"].default_value = 16
    except Exception: pass
    dv = n.new("GeometryNodeDistributePointsInVolume")
    dv.inputs["Density"].default_value = count / (size[0] * size[1] * size[2]); dv.inputs["Seed"].default_value = seed
    oi = n.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = streak; oi.inputs["As Instance"].default_value = True
    inst = n.new("GeometryNodeInstanceOnPoints")
    l.new(gi.outputs[0], mv.inputs[0]); l.new(mv.outputs[0], dv.inputs[0])
    l.new(dv.outputs[0], inst.inputs["Points"]); l.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    l.new(inst.outputs[0], go.inputs[0])
    md.node_group = ng
    streak.hide_render = True; streak.hide_viewport = True
    return vol


def particles_scatter(center, size, count, m, r=0.015, seed=3):
    """Floating dust / embers / shadow motes (instanced spheres in a volume)."""
    vol = box("Motes", center, size); vol.display_type = "BOUNDS"
    s = sphere("Mote", (0, 0, -60), r, m)
    md = vol.modifiers.new("Motes", "NODES")
    ng = bpy.data.node_groups.new("Motes", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes; l = ng.links
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    mv = n.new("GeometryNodeMeshToVolume")
    try: mv.inputs["Voxel Amount"].default_value = 16
    except Exception: pass
    dv = n.new("GeometryNodeDistributePointsInVolume")
    dv.inputs["Density"].default_value = count / (size[0] * size[1] * size[2]); dv.inputs["Seed"].default_value = seed
    oi = n.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = s; oi.inputs["As Instance"].default_value = True
    rv, rvo = _rv(n, "FLOAT", 0.3, 1.4)
    inst = n.new("GeometryNodeInstanceOnPoints")
    l.new(gi.outputs[0], mv.inputs[0]); l.new(mv.outputs[0], dv.inputs[0])
    l.new(dv.outputs[0], inst.inputs["Points"]); l.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    l.new(rvo, inst.inputs["Scale"])
    l.new(inst.outputs[0], go.inputs[0]); md.node_group = ng
    s.hide_render = True; s.hide_viewport = True
    return vol


def _rv(n, dtype, lo, hi):
    rv = n.new("FunctionNodeRandomValue"); rv.data_type = dtype
    want = {"FLOAT": "VALUE", "FLOAT_VECTOR": "VECTOR"}[dtype]
    socks = [s for s in rv.inputs if s.type == want and s.name in ("Min", "Max")]
    socks[0].default_value = lo; socks[1].default_value = hi
    out = [s for s in rv.outputs if s.type == want][0]
    return rv, out


def import_prop(fname, loc, height, rot_z=0.0, name=None):
    """Import a Tripo GLB, scale it to a height, place it. Returns the root empty, or None if missing."""
    p = os.path.join(PROPS, fname)
    if not os.path.exists(p):
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box]
    h = (max(zs) - min(zs)) or 1
    zmin = min(zs)
    for o in new:
        if o.parent is None: o.location.z -= zmin
    root = bpy.data.objects.new(name or fname, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.scale = (height / h,) * 3; root.location = loc; root.rotation_euler = (0, 0, rot_z)
    return root


def silhouette_skyline(name, x0, x1, y, zbase, hmin, hmax, m, count=30, depth=4, seed=0, spires=True):
    """Row of tower boxes (background skyline layer); spires on some."""
    rnd = random.Random(seed); objs = []
    xs = sorted(rnd.uniform(x0, x1) for _ in range(count))
    for i, x in enumerate(xs):
        w = rnd.uniform(2, 6); h = rnd.uniform(hmin, hmax)
        o = box(f"{name}_{i}", (x, y + rnd.uniform(-depth, depth), zbase + h / 2), (w, w * rnd.uniform(0.6, 1.2), h), m)
        objs.append(o)
        if spires and rnd.random() < 0.4:
            c = cyl(f"{name}_sp{i}", (x, o.location.y, zbase + h + h * 0.15), w * 0.12, h * 0.3, m, verts=8)
            objs.append(c)
    return objs


def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def dup_prop(root, loc, height=None, rot_z=0.0, scale=None):
    """Linked duplicate of an imported prop hierarchy (shares mesh data -> cheap)."""
    if root is None:
        return None
    new_root = root.copy(); bpy.context.scene.collection.objects.link(new_root)
    def rec(src, dst_parent):
        for ch in src.children:
            c = ch.copy(); bpy.context.scene.collection.objects.link(c); c.parent = dst_parent
            c.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
            rec(ch, c)
    rec(root, new_root)
    new_root.location = loc; new_root.rotation_euler = (0, 0, rot_z)
    if scale: new_root.scale = (scale,) * 3
    return new_root


def tint_prop(root, mult=(1, 1, 1), emit_boost=0.0, emit_color=None):
    """Grade a prop's materials: multiply base colour; optional emission from base colour (glowing windows)."""
    seen = set()
    stack = [root]
    while stack:
        o = stack.pop(); stack.extend(o.children)
        if o.type != "MESH": continue
        for s in o.material_slots:
            m = s.material
            if not m or m.name in seen: continue
            seen.add(m.name)
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
            if src:
                mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
                mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (*mult, 1)
                m.node_tree.links.new(src, mx.inputs["A"]); m.node_tree.links.new(mx.outputs["Result"], b.inputs["Base Color"])
            else:
                c = b.inputs["Base Color"].default_value; b.inputs["Base Color"].default_value = (c[0]*mult[0], c[1]*mult[1], c[2]*mult[2], 1)
