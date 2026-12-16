"""C24 SurpriseExecution v101: static scene (sets, cast, materials, look).
Imported by build.py. Coordinates: courtroom around x=0, cell around x=14 (12.1..15.4), void between."""
import bpy, math, os, bmesh
from mathutils import Vector, Matrix

R = math.radians
SCR = "/tmp/claude-0/s/716150344727/scratchpad"
ASSET = SCR + "/assets"
PH = ASSET + "/ph"


def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], a)


def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o


def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def tex_mat(name, folder, tint=None, scale=1.0, rough_mul=1.0, spec=0.5, tint_mix=0.0, hue_sat=None):
    """PBR material from a Poly Haven texture folder, optional tint (multiply/mix toward a colour)."""
    m, N, L = new_mat(name)
    bsdf = N["Principled BSDF"]
    folder = os.path.join(folder, "textures"); files = os.listdir(os.path.join(PH, folder))
    def f(key):
        for x in files:
            if key in x.lower(): return os.path.join(PH, folder, x)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"] if False else tc.outputs["UV"], mp.inputs[0])
    d = N.new("ShaderNodeTexImage"); d.image = bpy.data.images.load(f("diff") or f("col")); L.new(mp.outputs[0], d.inputs[0])
    col = d.outputs[0]
    if hue_sat:
        hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = hue_sat
        L.new(col, hs.inputs["Color"]); col = hs.outputs[0]
    if tint:
        mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY' if tint_mix == 0 else 'MIX'
        mix.inputs[0].default_value = 1.0 if tint_mix == 0 else tint_mix
        L.new(col, mix.inputs[6]); mix.inputs[7].default_value = hexc(tint); col = mix.outputs[2]
    L.new(col, bsdf.inputs["Base Color"])
    rp = f("rough")
    if rp:
        r = N.new("ShaderNodeTexImage"); r.image = bpy.data.images.load(rp); r.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], r.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        L.new(r.outputs[0], mm.inputs[0]); L.new(mm.outputs[0], bsdf.inputs["Roughness"])
    npth = f("nor_gl")
    if npth:
        n = N.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(npth); n.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], n.inputs[0]); nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = 0.6
        L.new(n.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def plain_mat(name, color, rough=0.4, metal=0.0, emit=None, estr=0.0, spec=0.5):
    m, N, L = new_mat(name); b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = hexc(emit); b.inputs["Emission Strength"].default_value = estr
    return m


def box(name, lo, hi, mat, bevel=0.0, uv_scale=1.0, coll=None):
    """Panel/slab helper (walls, floors, mouldings). Box-projected UVs in metres."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    uv = bm.loops.layers.uv.new("UVMap")
    for fc in bm.faces:
        nrm = fc.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
        a, b = [i for i in range(3) if i != ax]
        for lp in fc.loops:
            lp[uv].uv = (lp.vert.co[a] * uv_scale, lp.vert.co[b] * uv_scale)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me), coll); me.materials.append(mat)
    if bevel:
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = True
    return o


def import_glb(path, name, target_dims=None, axis_len=None, loc=(0, 0, 0), rotz=0.0, coll=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    # bake transforms, join into one object
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    for x in new:
        if x != o and x.name in bpy.data.objects and x.type != 'MESH':
            bpy.data.objects.remove(x)
    me = o.data
    vs = [v.co for v in me.vertices]
    lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
    s = 1.0
    if axis_len:
        ax, length = axis_len; s = length / (hi[ax] - lo[ax])
    ctr = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    me.transform(Matrix.Translation(-ctr)); me.transform(Matrix.Scale(s, 4))
    me.transform(Matrix.Rotation(rotz, 4, 'Z'))
    o.location = loc
    if coll:
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
    return o


# ---------------------------------------------------------------- look

def setup_render(sc):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps = 60
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except TypeError:
        sc.view_settings.look = 'Punchy'
    sc.view_settings.exposure = 0.35
    sc.render.image_settings.file_format = 'PNG'


def world_gradient(sc):
    """Camera rays: the client's sky-blue radial gradient (#5CCFF5 centre -> #0E8FCF edge), no clouds.
    Light rays: a soft bright cool ambient so interiors stay bright."""
    w = bpy.data.worlds.new("C24_World"); sc.world = w; w.use_nodes = True
    N = w.node_tree.nodes; L = w.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputWorld")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Window"], sep.inputs[0])
    # distance from (0.5, 0.42) with aspect 9:16 correction
    dx = N.new("ShaderNodeMath"); dx.operation = 'SUBTRACT'; L.new(sep.outputs[0], dx.inputs[0]); dx.inputs[1].default_value = 0.5
    dxs = N.new("ShaderNodeMath"); dxs.operation = 'MULTIPLY'; L.new(dx.outputs[0], dxs.inputs[0]); dxs.inputs[1].default_value = 0.5625
    dy = N.new("ShaderNodeMath"); dy.operation = 'SUBTRACT'; L.new(sep.outputs[1], dy.inputs[0]); dy.inputs[1].default_value = 0.42
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(dxs.outputs[0], cmb.inputs[0]); L.new(dy.outputs[0], cmb.inputs[1])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); L.new(ln.outputs["Value"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = hexc("#5CCFF5")
    ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = hexc("#0E8FCF")
    bg_cam = N.new("ShaderNodeBackground"); L.new(ramp.outputs[0], bg_cam.inputs[0]); bg_cam.inputs[1].default_value = 1.0
    bg_amb = N.new("ShaderNodeBackground"); bg_amb.inputs[0].default_value = hexc("#9FD8F0"); bg_amb.inputs[1].default_value = 0.55
    lp = N.new("ShaderNodeLightPath")
    mix = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L.new(bg_amb.outputs[0], mix.inputs[1]); L.new(bg_cam.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    return w


def compositor_grade(sc):
    """Post grade per STYLE_BIBLE: saturation x1.35, gentle S-curve. Skin protected by keeping it moderate."""
    sc.use_nodes = True
    try:
        sc.render.compositor_device = 'CPU'
    except Exception as e:
        print("compdev", e)
    try:
        nt = sc.node_tree
    except AttributeError:
        nt = None
    if nt is None:
        # Blender 5.x: compositing node group
        nt = bpy.data.node_groups.new("C24_Grade", 'CompositorNodeTree'); sc.compositing_node_group = nt
        N = nt.nodes; Lk = nt.links
        rl = N.new("CompositorNodeRLayers")
        out = N.new("NodeGroupOutput"); nt.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    else:
        N = nt.nodes; Lk = nt.links; N.clear()
        rl = N.new("CompositorNodeRLayers"); out = N.new("CompositorNodeComposite")
    hs = N.new("CompositorNodeHueSat")
    try:
        hs.inputs["Saturation"].default_value = 1.15
        Lk.new(rl.outputs["Image"], hs.inputs["Image"])
    except KeyError:
        hs.color_saturation = 1.32; Lk.new(rl.outputs["Image"], hs.inputs[1])
    cv = N.new("CompositorNodeCurveRGB")
    c = cv.mapping.curves[3]
    c.points[0].location = (0, 0); c.points[1].location = (1, 1)
    c.points.new(0.25, 0.19); c.points.new(0.75, 0.83)
    cv.mapping.update()
    Lk.new(hs.outputs[0], cv.inputs["Image"])
    gl = N.new("CompositorNodeGlare")
    for k, v in (("Type", 'Bloom'), ("Quality", 'Medium'), ("Threshold", 1.0), ("Strength", 0.22), ("Size", 0.5)):
        if k in gl.inputs:
            try: gl.inputs[k].default_value = v
            except Exception as e: print("glare", k, e)
    Lk.new(cv.outputs[0], gl.inputs["Image"])
    Lk.new(gl.outputs[0], out.inputs[0])


# ---------------------------------------------------------------- cast

def append_char(blend, rigname, bodyname, coll):
    with bpy.data.libraries.load(blend) as (src, dst):
        dst.objects = [n for n in src.objects if n in (rigname, bodyname)]
    for o in dst.objects:
        coll.objects.link(o)
    rig = bpy.data.objects[rigname]; body = bpy.data.objects[bodyname]
    body.data.materials[0].name = bodyname + "_mat"
    for im in bpy.data.images:
        if im.packed_file is None and im.filepath == "": pass
    return rig, body


def recolor_clothes(body, target_hex, mode, strength=1.0, hue=(0.53, 0.72)):
    """Recolour the garment in the texture (free wardrobe change).
    mode 'leo': navy tee (blue hue) + chinos (vertex band) -> prison orange.
    mode 'harold': light-blue shirt (blue hue) -> black judge's robe tone."""
    me = body.data
    # vertex mask attribute for trousers region (rest pose, char faces -Y)
    attr = me.color_attributes.new("cloth", 'FLOAT_COLOR', 'POINT') if "cloth" not in me.color_attributes else me.color_attributes["cloth"]
    for i, v in enumerate(me.vertices):
        x, y, z = v.co
        val = 0.0; zone = 0.0
        if mode == 'leo':
            if 0.105 < z < 1.0 and abs(x) < 0.205: val = 1.0
            if 0.9 < z < 1.575 and not (abs(x) > 0.2 and z < 1.2): zone = 1.0
        elif mode == 'frank':
            if 0.66 < z < 1.62: zone = 1.0
        else:
            if 0.75 < z < 1.37: zone = 1.0
        attr.data[i].color = (val, zone, 0.0, 1)
    m = me.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links
    bsdf = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    lk = bsdf.inputs["Base Color"].links[0]; src = lk.from_socket
    sep = N.new("ShaderNodeSeparateColor"); sep.mode = 'HSV'; L.new(src, sep.inputs[0])
    # blue hue mask: hue in [0.52, 0.72] and saturation > 0.18
    def rng(inp, lo, hi, soft=0.03):
        a = N.new("ShaderNodeMapRange"); a.inputs[1].default_value = lo - soft; a.inputs[2].default_value = lo; a.inputs[3].default_value = 0; a.inputs[4].default_value = 1
        b = N.new("ShaderNodeMapRange"); b.inputs[1].default_value = hi; b.inputs[2].default_value = hi + soft; b.inputs[3].default_value = 1; b.inputs[4].default_value = 0
        L.new(inp, a.inputs[0]); L.new(inp, b.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; L.new(a.outputs[0], mm.inputs[0]); L.new(b.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    hue_m = rng(sep.outputs[0], hue[0], hue[1])
    sat_m = N.new("ShaderNodeMapRange"); sat_m.inputs[1].default_value = 0.10; sat_m.inputs[2].default_value = 0.22
    L.new(sep.outputs[1], sat_m.inputs[0])
    blue0 = N.new("ShaderNodeMath"); blue0.operation = 'MULTIPLY'; L.new(hue_m, blue0.inputs[0]); L.new(sat_m.outputs[0], blue0.inputs[1])
    ca = N.new("ShaderNodeAttribute"); ca.attribute_name = "cloth"
    sepz = N.new("ShaderNodeSeparateColor"); L.new(ca.outputs["Color"], sepz.inputs[0])
    # dark fabric (navy tee back/shadow side) counts as garment too; skin is much brighter
    darkm = N.new("ShaderNodeMapRange"); L.new(sep.outputs[2], darkm.inputs[0])
    darkm.inputs[1].default_value = 0.36; darkm.inputs[2].default_value = 0.46; darkm.inputs[3].default_value = 1.0; darkm.inputs[4].default_value = 0.0
    bd = N.new("ShaderNodeMath"); bd.operation = 'MAXIMUM'; L.new(blue0.outputs[0], bd.inputs[0])
    if mode == 'leo': L.new(darkm.outputs[0], bd.inputs[1])
    else: bd.inputs[1].default_value = 0.0
    blue = N.new("ShaderNodeMath"); blue.operation = 'MULTIPLY'; L.new(bd.outputs[0], blue.inputs[0]); L.new(sepz.outputs[1], blue.inputs[1])
    mask = blue.outputs[0]
    if mode == 'leo':
        mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; L.new(blue.outputs[0], mx.inputs[0]); L.new(sepz.outputs[0], mx.inputs[1])
        mask = mx.outputs[0]
    # new colour keeps the fabric's light/shade: target * (value / ref)
    vmul = N.new("ShaderNodeMath"); vmul.operation = 'MULTIPLY'; L.new(sep.outputs[2], vmul.inputs[0])
    vmul.inputs[1].default_value = 2.2 if mode == 'leo' else (2.0 if mode == 'frank' else 1.0)
    if mode == 'leo':
        cl = N.new("ShaderNodeMath"); cl.operation = 'MINIMUM'; L.new(vmul.outputs[0], cl.inputs[0]); cl.inputs[1].default_value = 1.15
        # pants are lighter (beige) -> separate gain via attribute
        g = N.new("ShaderNodeMapRange"); L.new(sepz.outputs[0], g.inputs[0]); g.inputs[3].default_value = 1.0; g.inputs[4].default_value = 0.62
        cm = N.new("ShaderNodeMath"); cm.operation = 'MULTIPLY'; L.new(cl.outputs[0], cm.inputs[0]); L.new(g.outputs[0], cm.inputs[1])
        vout = cm.outputs[0]
    else:
        vout = vmul.outputs[0]
    tgt = N.new("ShaderNodeMix"); tgt.data_type = 'RGBA'; tgt.blend_type = 'MULTIPLY'; tgt.inputs[0].default_value = 1.0
    tgt.inputs[6].default_value = hexc(target_hex)
    cmbv = N.new("ShaderNodeCombineColor"); L.new(vout, cmbv.inputs[0]); L.new(vout, cmbv.inputs[1]); L.new(vout, cmbv.inputs[2])
    L.new(cmbv.outputs[0], tgt.inputs[7])
    fin = N.new("ShaderNodeMix"); fin.data_type = 'RGBA'; L.new(mask, fin.inputs[0])
    L.new(src, fin.inputs[6]); L.new(tgt.outputs[2], fin.inputs[7])
    L.new(fin.outputs[2], bsdf.inputs["Base Color"])


def skin_spec(body):
    m = body.data.materials[0]; b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs["Specular IOR Level"].default_value = 0.55


# ---------------------------------------------------------------- sets

def build_courtroom(coll):
    wall = tex_mat("court_wall", "blue_plaster_wall", tint="#59D0D8", scale=0.5, spec=0.3)
    panel = tex_mat("court_panel", "dark_paneled_wood", tint="#FFB070", scale=0.8, rough_mul=0.6, spec=0.6, hue_sat=(0.5, 1.2, 1.6))
    wood = tex_mat("court_wood", "wood_table_001", scale=0.9, rough_mul=0.55, spec=0.6, hue_sat=(0.5, 1.25, 1.1))
    floor = tex_mat("court_floor", "wood_table_001", scale=0.35, rough_mul=0.7, hue_sat=(0.5, 1.1, 0.85))
    brass = plain_mat("brass", "#E0A33A", rough=0.25, metal=1.0)
    box("court_floor", (-3.2, -2.9, -0.05), (3.4, 4.2, 0.0), floor, coll=coll)
    box("court_backwall", (-3.2, 3.9, 0.0), (3.2, 4.1, 4.2), wall, coll=coll)
    box("court_wainscot", (-3.2, 3.84, 0.0), (3.2, 3.9, 1.25), panel, bevel=0.01, coll=coll)
    box("court_wainscot_cap", (-3.2, 3.80, 1.25), (3.2, 3.92, 1.31), wood, bevel=0.012, coll=coll)
    # wall behind the dock (seen behind Leo) and the east wall (hides the far cell set during the whips)
    box("court_frontwall", (-3.2, -2.9, 0.0), (3.2, -2.7, 4.2), wall, coll=coll)
    box("court_frontwainscot", (-3.2, -2.7, 0.0), (3.2, -2.64, 1.25), panel, bevel=0.01, coll=coll)
    box("court_frontwainscot_cap", (-3.2, -2.74, 1.25), (3.2, -2.62, 1.31), wood, bevel=0.012, coll=coll)
    box("court_eastwall", (3.2, -0.9, 0.0), (3.4, 4.1, 4.2), wall, coll=coll)
    box("court_westwall", (-3.4, -2.9, 0.0), (-3.2, 4.1, 4.2), wall, coll=coll)
    box("court_westwainscot", (-3.2, -2.64, 0.0), (-3.14, 3.84, 1.25), panel, bevel=0.01, coll=coll)
    box("court_eastwainscot", (3.14, -0.9, 0.0), (3.2, 3.84, 1.25), panel, bevel=0.01, coll=coll)
    # judge's bench: panelled front, raised mouldings, top with overhang, side wings
    box("bench_body", (-1.45, 2.42, 0.0), (1.45, 3.10, 1.12), panel, bevel=0.01, coll=coll)
    box("bench_top", (-1.55, 2.32, 1.12), (1.55, 3.12, 1.18), wood, bevel=0.015, coll=coll)
    box("bench_plinth", (-1.5, 2.36, 0.0), (1.5, 3.10, 0.12), wood, bevel=0.01, coll=coll)
    for i in range(4):
        x0 = -1.32 + i * 0.68
        box(f"bench_panel_{i}", (x0, 2.39, 0.24), (x0 + 0.56, 2.43, 0.98), wood, bevel=0.012, coll=coll)
    box("bench_plate", (-0.42, 2.375, 0.62), (0.42, 2.39, 0.78), brass, bevel=0.004, coll=coll)
    # platform behind the bench (judge stands raised)
    box("bench_platform", (-1.4, 3.1, 0.0), (1.4, 3.84, 0.24), wood, bevel=0.01, coll=coll)
    # dock rail in front of Leo
    for x in (-0.8, 0.8):
        box(f"rail_post_{x}", (x - 0.04, -0.29, 0.0), (x + 0.04, -0.21, 0.92), wood, bevel=0.01, coll=coll)
    box("rail_top", (-0.9, -0.31, 0.92), (0.9, -0.19, 0.97), wood, bevel=0.015, coll=coll)
    box("rail_mid", (-0.8, -0.27, 0.45), (0.8, -0.23, 0.5), wood, bevel=0.008, coll=coll)
    # logo text on the brass plate
    t = text_obj("logo_plate", "DA KRAS FILMS", 0.085, plain_mat("engrave", "#3B2410", rough=0.5), coll)
    t.location = (0, 2.372, 0.665); t.rotation_euler = (R(90), 0, 0)
    # seal disc on the wall above the bench (brass ring + teal centre)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.42, depth=0.04, location=(0, 3.86, 3.15), rotation=(R(90), 0, 0))
    s = bpy.context.object; s.name = "court_seal"; s.data.materials.append(brass)
    bv = s.modifiers.new("b", 'BEVEL'); bv.width = 0.012; bv.segments = 3
    for c in s.users_collection: c.objects.unlink(s)
    coll.objects.link(s)
    t2 = text_obj("seal_text", "JUSTICE", 0.11, plain_mat("seal_txt", "#1C6F7A", rough=0.4), coll)
    t2.location = (0, 3.835, 3.10); t2.rotation_euler = (R(90), 0, 0)
    # practical lamps: two brass wall sconces with warm glow
    glow = plain_mat("sconce_glow", "#FFE2B0", emit="#FFD9A0", estr=8.0)
    for x in (-2.2, 2.2):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(x, 3.78, 2.35)); g = bpy.context.object; g.data.materials.append(glow)
        for c in g.users_collection: c.objects.unlink(g)
        coll.objects.link(g)
        box(f"sconce_arm_{x}", (x - 0.025, 3.78, 2.15), (x + 0.025, 3.9, 2.25), brass, bevel=0.005, coll=coll)
    return import_gavel(coll)


def import_gavel(coll):
    """Gavel (Sketchfab, CC-BY rutesh sakpal): hammer and sound block as separate objects.
    Hammer local frame: grip point at origin, handle toward the head along +Y, head axis along +Z."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ASSET + "/gavel.glb")
    new = [o for o in bpy.data.objects if o not in before]
    ms = {o.name: o for o in new if o.type == 'MESH' and o.name != 'Cube'}
    for o in new:
        if o.type == 'MESH':
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH' or o.name == 'Cube':
            bpy.data.objects.remove(o)
    def bake(o):
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    for o in ms.values(): bake(o)
    def ctr(o):
        vs = [v.co for v in o.data.vertices]; return sum(vs, Vector()) / len(vs)
    hn = [n for n in ms if "stick" in n][0]; sn = [n for n in ms if "stand" in n][0]
    s1 = ctr([o for n, o in ms.items() if "side1" in n][0]); s2 = ctr([o for n, o in ms.items() if "side2" in n][0])
    headc = ctr([o for n, o in ms.items() if "body" in n][0])
    stick = ms[hn]
    sv = [v.co for v in stick.data.vertices]
    end = min(sv, key=lambda v: (v - headc).dot((v - headc)) * -1)  # farthest from the head
    hy = (headc - end).normalized(); hz = (s2 - s1); hz = (hz - hy * hz.dot(hy)).normalized(); hx = hy.cross(hz)
    L = (headc - end).length; scale = 0.27 / L
    grip = end.lerp(headc, 0.22)
    M = Matrix((hx, hy, hz)).transposed().to_4x4(); M.translation = grip
    Minv = M.inverted()
    hammer_parts = [o for n, o in ms.items() if "stand" not in n]
    for o in hammer_parts:
        o.data.transform(Matrix.Scale(scale, 4) @ Minv)
    bpy.ops.object.select_all(action='DESELECT')
    for o in hammer_parts: o.select_set(True)
    bpy.context.view_layer.objects.active = hammer_parts[0]; bpy.ops.object.join()
    ham = bpy.context.view_layer.objects.active; ham.name = "gavel"
    stand = ms[sn]; stand.name = "gavel_block"
    vs = [v.co for v in stand.data.vertices]
    lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    stand.data.transform(Matrix.Scale(scale, 4) @ Matrix.Translation(-c))
    # the model's block is shallow and wide; keep proportions
    stand.location = (-0.30, 2.80, 1.18)
    for o in (ham, stand):
        for cl in o.users_collection: cl.objects.unlink(o)
        coll.objects.link(o)
    return ham


def text_obj(name, body, size, mat, coll, align='CENTER', extrude=0.004):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    for fn in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(fn):
            cu.font = bpy.data.fonts.load(fn); break
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); o.data.materials.append(mat)
    return o


def build_cell(coll):
    X0, X1, Y0, Y1, H = 12.1, 15.4, -1.95, 1.95, 3.0
    wall = tex_mat("cell_wall", "concrete_block_wall", tint="#6FE0F0", scale=0.9, spec=0.35, hue_sat=(0.5, 0.3, 2.3))
    wall2 = tex_mat("corr_wall", "concrete_block_wall", tint="#58C8EA", scale=0.9, spec=0.35, hue_sat=(0.5, 0.3, 2.1))
    floor = tex_mat("cell_floor", "concrete_floor_01", tint="#C9DCE2", scale=0.6, rough_mul=0.6, spec=0.5, hue_sat=(0.5, 0.6, 1.5))
    trim = plain_mat("cell_trim", "#1B7F94", rough=0.35, spec=0.6)
    box("cell_floor", (9.6, -3.4, -0.05), (X1 + 0.2, Y1 + 0.2, 0.0), floor, coll=coll)
    box("cell_backwall", (X0, Y1, 0.0), (X1 + 0.2, Y1 + 0.2, H), wall, coll=coll)
    box("cell_rightwall", (X1, Y0 - 0.5, 0.0), (X1 + 0.2, Y1, H), wall, coll=coll)
    box("corr_wall", (9.6, Y0 - 1.4, 0.0), (9.8, Y1 + 0.2, H), wall2, coll=coll)
    box("corr_backwall", (9.6, Y1, 0.0), (X0, Y1 + 0.2, H), wall2, coll=coll)
    box("cell_skirt_b", (X0, Y1 - 0.02, 0.0), (X1, Y1, 0.12), trim, bevel=0.004, coll=coll)
    box("cell_skirt_r", (X1 - 0.02, Y0, 0.0), (X1, Y1, 0.12), trim, bevel=0.004, coll=coll)
    # front wall (only shown once the camera is inside the cell looking away from it)
    fw = box("cell_frontwall", (9.6, Y0 - 0.2, 0.0), (X1 + 0.2, Y0, H), wall, coll=coll)
    box("cell_skirt_f", (X0, Y0, 0.0), (X1, Y0 + 0.02, 0.12), trim, bevel=0.004, coll=coll)
    # window in the back wall: frame, bright sky pane, bars
    wx0, wx1, wz0, wz1 = 14.62, 15.18, 1.85, 2.5
    sky = plain_mat("window_sky", "#5CCFF5", emit="#7FDcff", estr=3.0)
    box("window_pane", (wx0, Y1 + 0.05, wz0), (wx1, Y1 + 0.07, wz1), sky, coll=coll)
    steel = plain_mat("bar_steel", "#2E6E80", rough=0.28, metal=0.9)
    box("window_sill", (wx0 - 0.06, Y1 - 0.06, wz0 - 0.05), (wx1 + 0.06, Y1, wz0), trim, bevel=0.006, coll=coll)
    for i in range(5):
        x = wx0 + 0.07 + i * (wx1 - wx0 - 0.14) / 4
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.014, depth=wz1 - wz0, location=(x, Y1 - 0.02, (wz0 + wz1) / 2))
        b = bpy.context.object; b.name = f"window_bar_{i}"; b.data.materials.append(steel)
        for c in b.users_collection: c.objects.unlink(b)
        coll.objects.link(b)
    # cut the window opening visually: the pane sits in a recess; dark-free because the pane is emissive
    # barred cell front with the door (Sketchfab model), rotated into the x=12.1 plane
    bars = import_glb(ASSET + "/door.glb", "cell_bars", axis_len=(0, 3.9), loc=(X0, 0.0, 0.0), rotz=R(90), coll=coll)
    bars.scale = (1, 1, H / 3.0)
    door = split_door(bars)
    # bed: Sketchfab metal frame + mattress, pillow, blanket
    bed = import_glb(ASSET + "/bed.glb", "bed_frame", axis_len=(1, 2.0), loc=(14.95, -0.90, 0.0), coll=coll)
    bedm = plain_mat("bed_metal", "#2C5F73", rough=0.3, metal=0.85)
    bed.data.materials.clear(); bed.data.materials.append(bedm)
    mat_m = tex_mat("mattress", "fabric_pattern_05", tint="#F2EEE6", scale=1.5, spec=0.3, tint_mix=0.55)
    mt = box("mattress", (14.55, -1.87, 0.32), (15.35, 0.07, 0.48), mat_m, bevel=0.05, coll=coll)
    blk = tex_mat("blanket", "fabric_pattern_05", tint="#E0B23C", scale=2.0, spec=0.3, tint_mix=0.6)
    box("blanket", (14.52, -0.55, 0.47), (15.38, 0.10, 0.505), blk, bevel=0.012, coll=coll)
    pil = import_glb(ASSET + "/pillow.glb", "pillow", axis_len=(0, 0.62), loc=(14.95, -1.62, 0.47), rotz=R(90), coll=coll)
    pil.scale = (1, 1, 0.75)
    pm = plain_mat("pillow_mat", "#FFFFFF", rough=0.6); pil.data.materials.clear(); pil.data.materials.append(pm)
    # steel toilet/sink unit as a wall shelf? (kept out: no side props needed). Ceiling lamp practical:
    glow = plain_mat("cell_lamp", "#FFF3DA", emit="#FFF1D2", estr=10.0)
    pass
    return dict(door=door, front=fw, bed=bed, mattress=mt, pillow=pil)


def split_door(bars):
    """Separate the door leaf (|y|<0.6 in world, below the transom) from the barred front, hinge at y=-0.61."""
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = bars; bars.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    me = bars.data; bm = bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        c = f.calc_center_median()
        f.select = (-0.60 < c.y < 0.60 and c.z < 2.10)
    sel = [f for f in bm.faces if f.select]
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        pass
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in me.vertices: v.select = False
    for e in me.edges: e.select = False
    for p in me.polygons:
        c = p.center
        p.select = (-0.60 < c.y < 0.60 and c.z < 2.10)
        if p.select:
            for vi in p.vertices: me.vertices[vi].select = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    print("DOOR split:", [(o.name, len(o.data.vertices)) for o in bpy.context.selected_objects])
    door = [o for o in bpy.context.selected_objects if o != bars][0]; door.name = "cell_door"
    # pivot at the hinge
    hinge = Vector((bars.location.x, -0.60, 0.0))
    door.data.transform(Matrix.Translation(Vector((0, 0.60, 0))))
    door.location = hinge
    steel = plain_mat("cell_bars_paint", "#3E8FA3", rough=0.32, metal=0.75)
    for o in (bars, door):
        o.data.materials.clear(); o.data.materials.append(steel)
    return door


# ---------------------------------------------------------------- calendar cards

def card_material(name, label):
    """Warm white card with amber edge glow; 'burn' (0..1) eats it from the edges with an ember rim;
    'glow' adds an amber pulse; 'dim' greys it (a survived night)."""
    m, N, L = new_mat(name)
    m.blend_method = 'HASHED' if hasattr(m, "blend_method") else None
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    # value nodes keyed in animation
    vb = N.new("ShaderNodeValue"); vb.name = "burn"; vb.outputs[0].default_value = 0.0
    vg = N.new("ShaderNodeValue"); vg.name = "glow"; vg.outputs[0].default_value = 0.0
    vd = N.new("ShaderNodeValue"); vd.name = "dim"; vd.outputs[0].default_value = 0.0
    # burn field: distance-from-centre + noise, compared with burn amount
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    sx = N.new("ShaderNodeMath"); sx.operation = 'SUBTRACT'; L.new(sep.outputs[0], sx.inputs[0]); sx.inputs[1].default_value = 0.5
    sy = N.new("ShaderNodeMath"); sy.operation = 'SUBTRACT'; L.new(sep.outputs[1], sy.inputs[0]); sy.inputs[1].default_value = 0.5
    cm = N.new("ShaderNodeCombineXYZ"); L.new(sx.outputs[0], cm.inputs[0]); L.new(sy.outputs[0], cm.inputs[1])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(cm.outputs[0], ln.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    nzm = N.new("ShaderNodeMath"); nzm.operation = 'MULTIPLY_ADD'; L.new(nz.outputs["Fac"], nzm.inputs[0]); nzm.inputs[1].default_value = 0.5; nzm.inputs[2].default_value = -0.25
    fld = N.new("ShaderNodeMath"); fld.operation = 'SUBTRACT'; fld.inputs[0].default_value = 0.0
    # field high at centre: f = 0.75 - len + noise ; burn threshold rises 0 -> 1
    f1 = N.new("ShaderNodeMath"); f1.operation = 'SUBTRACT'; f1.inputs[0].default_value = 0.78; L.new(ln.outputs["Value"], f1.inputs[1])
    f2 = N.new("ShaderNodeMath"); f2.operation = 'ADD'; L.new(f1.outputs[0], f2.inputs[0]); L.new(nzm.outputs[0], f2.inputs[1])
    thr = N.new("ShaderNodeMath"); thr.operation = 'MULTIPLY'; L.new(vb.outputs[0], thr.inputs[0]); thr.inputs[1].default_value = 1.1
    d = N.new("ShaderNodeMath"); d.operation = 'SUBTRACT'; L.new(f2.outputs[0], d.inputs[0]); L.new(thr.outputs[0], d.inputs[1])
    alive = N.new("ShaderNodeMath"); alive.operation = 'GREATER_THAN'; L.new(d.outputs[0], alive.inputs[0]); alive.inputs[1].default_value = 0.0
    rim = N.new("ShaderNodeMapRange"); L.new(d.outputs[0], rim.inputs[0]); rim.inputs[1].default_value = 0.0; rim.inputs[2].default_value = 0.06; rim.inputs[3].default_value = 1.0; rim.inputs[4].default_value = 0.0
    rimon = N.new("ShaderNodeMath"); rimon.operation = 'GREATER_THAN'; L.new(vb.outputs[0], rimon.inputs[0]); rimon.inputs[1].default_value = 0.001
    rim2 = N.new("ShaderNodeMath"); rim2.operation = 'MULTIPLY'; L.new(rim.outputs[0], rim2.inputs[0]); L.new(rimon.outputs[0], rim2.inputs[1])
    # base card: warm white with an amber border (Generated coords)
    bx = N.new("ShaderNodeMath"); bx.operation = 'ABSOLUTE'; L.new(sx.outputs[0], bx.inputs[0])
    by = N.new("ShaderNodeMath"); by.operation = 'ABSOLUTE'; L.new(sy.outputs[0], by.inputs[0])
    bm_ = N.new("ShaderNodeMath"); bm_.operation = 'MAXIMUM'; L.new(bx.outputs[0], bm_.inputs[0]); L.new(by.outputs[0], bm_.inputs[1])
    border = N.new("ShaderNodeMath"); border.operation = 'GREATER_THAN'; L.new(bm_.outputs[0], border.inputs[0]); border.inputs[1].default_value = 0.44
    base = N.new("ShaderNodeMix"); base.data_type = 'RGBA'; L.new(border.outputs[0], base.inputs[0])
    base.inputs[6].default_value = hexc("#FFF6E4"); base.inputs[7].default_value = hexc("#FF9A1F")
    dimc = N.new("ShaderNodeMix"); dimc.data_type = 'RGBA'; L.new(vd.outputs[0], dimc.inputs[0]); L.new(base.outputs[2], dimc.inputs[6]); dimc.inputs[7].default_value = hexc("#8C9AA3")
    bsdf = N.new("ShaderNodeBsdfPrincipled"); L.new(dimc.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.25; bsdf.inputs["Specular IOR Level"].default_value = 0.6
    # emission: card self-glow (1.2) + amber glow pulse + ember rim
    em = N.new("ShaderNodeMix"); em.data_type = 'RGBA'; L.new(rim2.outputs[0], em.inputs[0])
    L.new(dimc.outputs[2], em.inputs[6]); em.inputs[7].default_value = hexc("#FF5A0A")
    es = N.new("ShaderNodeMath"); es.operation = 'MULTIPLY_ADD'; L.new(vg.outputs[0], es.inputs[0]); es.inputs[1].default_value = 3.0; es.inputs[2].default_value = 0.6
    es2 = N.new("ShaderNodeMath"); es2.operation = 'MULTIPLY_ADD'; L.new(rim2.outputs[0], es2.inputs[0]); es2.inputs[1].default_value = 14.0; L.new(es.outputs[0], es2.inputs[2])
    gcol = N.new("ShaderNodeMix"); gcol.data_type = 'RGBA'; gcol.inputs[0].default_value = 0.0; L.new(vg.outputs[0], gcol.inputs[0])
    L.new(em.outputs[2], gcol.inputs[6]); gcol.inputs[7].default_value = hexc("#FFB347")
    L.new(gcol.outputs[2], bsdf.inputs["Emission Color"]); L.new(es2.outputs[0], bsdf.inputs["Emission Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader"); L.new(alive.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(bsdf.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    return m


def build_cards(coll):
    labels = ["MON", "TUE", "WED", "THU", "FRI"]
    cards = []
    txtmat = plain_mat("card_text", "#0B3A66", rough=0.6)
    for i, lab in enumerate(labels):
        me = bpy.data.meshes.new("card_" + lab); bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        for v in bm.verts:
            v.co.x *= 0.36; v.co.y *= 0.50
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("card_" + lab, me); coll.objects.link(o)
        mat = card_material("cardmat_" + lab, lab); me.materials.append(mat)
        sol = o.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.012
        o.rotation_euler = (R(90), 0, 0)
        # text: separate object parented to the card; burns with the card (keyed alpha via same material driver)
        t = text_obj("cardtxt_" + lab, lab, 0.14, txtmat, coll, extrude=0.004)
        tm, TN, TL = new_mat("cardtxtmat_" + lab); TN.clear()
        to = TN.new("ShaderNodeOutputMaterial"); tb = TN.new("ShaderNodeBsdfPrincipled"); tb.inputs["Base Color"].default_value = hexc("#0B3A66")
        tb.inputs["Roughness"].default_value = 0.7; tb.inputs["Specular IOR Level"].default_value = 0.2; tt = TN.new("ShaderNodeBsdfTransparent"); va = TN.new("ShaderNodeValue"); va.name = "alpha"; va.outputs[0].default_value = 1.0
        tmix = TN.new("ShaderNodeMixShader"); TL.new(va.outputs[0], tmix.inputs[0]); TL.new(tt.outputs[0], tmix.inputs[1]); TL.new(tb.outputs[0], tmix.inputs[2]); TL.new(tmix.outputs[0], to.inputs[0])
        t.data.materials.clear(); t.data.materials.append(tm)
        t.parent = o; t.location = (0, 0.03, 0.013); t.rotation_euler = (0, 0, 0)
        # day number line under it
        cards.append((o, t, mat))
    return cards
