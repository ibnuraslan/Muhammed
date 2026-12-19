"""FILM_003 painted look (Arcane / Blue Eye Samurai direction) for Tripo characters -- LOW-RES test stills.

Run from the repo root (never from a dir containing an inspect.py):
    python3 FILM_003_THE_SHADOW_MARKET/tools/paint_look_test.py            # all stills + sheet
    python3 FILM_003_THE_SHADOW_MARKET/tools/paint_look_test.py mara       # one character only

Reusable pieces for shots:
    load_character(name)        -> mesh object scaled to its true height, feet at z=0, facing +X
    bake_curvature(obj)         -> vertex colour "curv" (0.5 flat, >0.5 convex edge, <0.5 crease); EEVEE has no
                                   Pointiness, so we compute a mesh-curvature bake once in Python (numpy)
    paint_material(obj, head)   -> painted shader that keeps the Tripo albedo identity
    setup_world / setup_lights / setup_render(sc) -> moody bg gradient, warm key / cool fill / rim, ink + comp
Faces: the material writes AOV "face_mask" (soft sphere round the head) and the compositor skips Kuwahara there.
"""
import os, sys, math
import numpy as np
import bpy
from mathutils import Vector

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(FILM, "02_Characters", "raw")
OUT = os.path.join(FILM, "review", "look_test")
CHARS = {  # glb, true height (m), eye height as fraction of height from top, head radius as fraction of height
    "elias": ("elias_v2.glb", 1.20, 0.15, 0.11),
    "mara": ("mara.glb", 1.65, 0.105, 0.07),
    "merchant": ("merchant_v2.glb", 2.00, 0.10, 0.07),
    "officer": ("officer.glb", 1.80, 0.10, 0.07),
}
FACE_AOV = "face_mask"
VERSION = int(os.environ.get("PAINT_VERSION", "2"))   # PAINT_VERSION=1 reproduces look_test_v1
if VERSION >= 2:
    OUT = os.path.join(FILM, "review", "look_test", "v2")
    # director: Elias reads as a child (1.10 m); Merchant tall-thin 1.95 m, ONLY with legs (fixed model)
    CHARS["elias"] = ("elias_v2.glb", 1.10, 0.15, 0.11)
    if not os.path.exists(os.path.join(RAW, "merchant_v2_fixed.glb")):
        raise SystemExit("merchant_v2_fixed.glb missing - never render the legless Merchant")
    CHARS["merchant"] = ("merchant_v2_fixed.glb", 1.95, 0.10, 0.07)
RES = (640, 360)

# palette: coloured shadows / light (multipliers on the albedo)
SHADOW_TINT = (0.26, 0.25, 0.50)   # cool violet-blue
MID_TINT = (0.72, 0.66, 0.78)
LIGHT_TINT = (1.04, 0.97, 0.88)    # warm
EDGE_HI = (1.0, 0.85, 0.62)
RIM_COL = (0.55, 0.85, 1.0)


# ----------------------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def load_character(name, x=0.0, y=0.0):
    glb, height, _, _ = CHARS[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, glb))
    objs = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in objs if o.type == "MESH"][0]
    for o in objs:
        if o is not ob:
            o.select_set(False)
    ob.parent = None
    bpy.context.view_layer.update()
    pts = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box])
    lo, hi = pts.min(0), pts.max(0)
    k = height / (hi[2] - lo[2])
    ob.matrix_world = ob.matrix_world.copy()
    ob.scale = ob.scale * k
    ob.location = Vector(((ob.location.x - (lo[0] + hi[0]) / 2) * k + x,
                          (ob.location.y - (lo[1] + hi[1]) / 2) * k + y, (ob.location.z - lo[2]) * k))
    bpy.context.view_layer.update()
    ob.name = name
    return ob


def bbox(ob):
    pts = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box])
    return pts.min(0), pts.max(0)


def head_point(ob, name):
    """Eye-level point (world) found from the mesh itself: the most forward (+X) verts in the eye band.
    Using the mesh rather than the bbox stops a hair fringe or hat brim fooling the framing."""
    _, height, eye_f, _ = CHARS[name]
    lo, hi = bbox(ob)
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world)
    w = co @ M[:3, :3].T + M[:3, 3]
    z_eye = hi[2] - height * eye_f
    band = w[np.abs(w[:, 2] - z_eye) < height * 0.02]
    cy = np.median(band[:, 1]) if len(band) else (lo[1] + hi[1]) / 2
    core = band[np.abs(band[:, 1] - cy) < height * 0.06] if len(band) else band
    fx = np.percentile(core[:, 0], 98) if len(core) else hi[0]
    return Vector((fx, cy, z_eye))


# ----------------------------------------------------------------------------- curvature bake
def bake_curvature(ob, iters=4):
    me = ob.data
    nv = len(me.vertices)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    nrm = np.empty(nv * 3, np.float32); me.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    a, b = ed[:, 0], ed[:, 1]
    d = co[b] - co[a]
    ln = np.linalg.norm(d, axis=1) + 1e-9
    # convexity per edge end: neighbour lies behind the tangent plane -> convex
    ca = -(nrm[a] * d).sum(1) / ln
    cb = (nrm[b] * d).sum(1) / ln
    acc = np.zeros(nv); cnt = np.zeros(nv)
    np.add.at(acc, a, ca); np.add.at(acc, b, cb); np.add.at(cnt, a, 1); np.add.at(cnt, b, 1)
    c = acc / np.maximum(cnt, 1)
    for _ in range(iters):  # smooth so it reads as painted edge, not per-triangle noise
        s = np.zeros(nv); np.add.at(s, a, c[b]); np.add.at(s, b, c[a])
        c = 0.5 * c + 0.5 * s / np.maximum(cnt, 1)
    lo_, hi_ = np.percentile(c, 3), np.percentile(c, 97)
    sc = max(abs(lo_), abs(hi_), 1e-6)
    v = np.clip(0.5 + 0.5 * c / sc, 0, 1)
    attr = me.color_attributes.get("curv") or me.color_attributes.new("curv", "FLOAT_COLOR", "POINT")
    col = np.repeat(v[:, None], 4, 1).astype(np.float32); col[:, 3] = 1
    attr.data.foreach_set("color", col.ravel())
    return attr


# ----------------------------------------------------------------------------- material
def paint_material(ob, head_world, head_r, paint=1.0):
    """Painted shader. Light -> 3 soft bands (shadow / mid / light) with brush-broken terminator;
    band colours = Tripo albedo x coloured tints (violet shadow, warm light); curvature edge highlight +
    crease darkening; object-space brush strokes; cool rim; writes face AOV."""
    src = ob.data.materials[0]
    img = next((n.image for n in src.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage"), None)
    m = bpy.data.materials.new(ob.name + "_paint")
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    N.clear()

    def node(t, **kw):
        x = N.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def math_(op, a, b=None, c=None):
        x = node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                L.new(v, x.inputs[i])
        return x.outputs[0]

    def mix(mode, f, A, B, clamp=False):
        x = node("ShaderNodeMix", data_type="RGBA", blend_type=mode, clamp_result=clamp)
        for sock, v in (("Factor", f), ("A", A), ("B", B)):
            if isinstance(v, (int, float)):
                x.inputs[sock].default_value = v
            elif isinstance(v, tuple):
                x.inputs[sock].default_value = (*v, 1) if len(v) == 3 else v
            else:
                L.new(v, x.inputs[sock])
        return x.outputs["Result"]

    out = node("ShaderNodeOutputMaterial")
    tc = node("ShaderNodeTexCoord")
    if img:
        tex = node("ShaderNodeTexImage", image=img)
        L.new(tc.outputs["UV"], tex.inputs[0])
        alb = tex.outputs["Color"]
    else:
        rgb = node("ShaderNodeRGB"); rgb.outputs[0].default_value = (0.6, 0.5, 0.45, 1); alb = rgb.outputs[0]
    # flatten tiny albedo noise a touch + richer saturation (painted, not photo)
    hsv = node("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.0
    L.new(alb, hsv.inputs["Color"]); alb = hsv.outputs[0]

    # light amount from the real lights
    diff = node("ShaderNodeBsdfDiffuse")
    s2r = node("ShaderNodeShaderToRGB"); L.new(diff.outputs[0], s2r.inputs[0])
    lum = node("ShaderNodeRGBToBW"); L.new(s2r.outputs["Color"], lum.inputs[0])

    # brush-stroke field in object space: stretched noise -> elongated dabs
    mp = node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14, 14, 4)
    mp.inputs["Rotation"].default_value = (0.3, 0.6, 0.2)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    bn = node("ShaderNodeTexNoise")
    bn.inputs["Scale"].default_value = 3.0; bn.inputs["Detail"].default_value = 4.0
    bn.inputs["Distortion"].default_value = 1.2
    L.new(mp.outputs[0], bn.inputs["Vector"])
    vor = node("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 9.0
    L.new(bn.outputs["Color"], vor.inputs["Vector"])  # voronoi on distorted coords -> flat paint patches
    strokes = math_("MULTIPLY_ADD", bn.outputs["Fac"], 0.5, math_("MULTIPLY", vor.outputs["Distance"], 0.5))

    # face mask: soft sphere around the head (object coordinates)
    mw_inv = ob.matrix_world.inverted()
    hl = mw_inv @ head_world
    r_local = head_r / ob.matrix_world.to_scale().x
    dist = node("ShaderNodeVectorMath", operation="DISTANCE")
    dist.inputs[1].default_value = (hl.x - r_local * 0.5, hl.y, hl.z - r_local * 0.15)
    L.new(tc.outputs["Object"], dist.inputs[0])
    fm = node("ShaderNodeMapRange")
    fm.inputs["From Min"].default_value = r_local * 1.1
    fm.inputs["From Max"].default_value = r_local * 1.5
    fm.inputs["To Min"].default_value = 1.0; fm.inputs["To Max"].default_value = 0.0
    L.new(dist.outputs["Value"], fm.inputs["Value"])
    face = fm.outputs["Result"]
    aov = node("ShaderNodeOutputAOV", aov_name=FACE_AOV); L.new(face, aov.inputs["Value"])

    # terminator breakup is weaker on the face (keeps it clean)
    bamt = math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", face, 0.7)), 0.22 * paint)
    lshift = math_("MULTIPLY_ADD", math_("SUBTRACT", strokes, 0.5), bamt, lum.outputs[0])

    # curvature
    curv = node("ShaderNodeAttribute", attribute_name="curv")
    convex = node("ShaderNodeMapRange"); convex.inputs["From Min"].default_value = 0.58
    convex.inputs["From Max"].default_value = 0.85; L.new(curv.outputs["Fac"], convex.inputs["Value"])
    concave = node("ShaderNodeMapRange"); concave.inputs["From Min"].default_value = 0.42
    concave.inputs["From Max"].default_value = 0.15; L.new(curv.outputs["Fac"], concave.inputs["Value"])

    # three painted bands
    def band(lo_, hi_):
        r = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        r.inputs["From Min"].default_value = lo_; r.inputs["From Max"].default_value = hi_
        L.new(lshift, r.inputs["Value"])
        return r.outputs["Result"]
    b1 = band(0.10, 0.20)  # shadow -> mid  (soft terminator)
    b2 = band(0.50, 0.58)  # mid -> light

    sh = mix("MULTIPLY", 1.0, alb, SHADOW_TINT)
    md = mix("MULTIPLY", 1.0, alb, MID_TINT)
    lt = mix("MULTIPLY", 1.0, alb, LIGHT_TINT)
    col = mix("MIX", b1, sh, md)
    col = mix("MIX", b2, col, lt)

    # light colour tint (warm key vs cool fill), normalised so it changes hue not value
    norm = mix("DIVIDE", 1.0, s2r.outputs["Color"], math_("MAXIMUM", lum.outputs[0], 0.05))
    normc = mix("MIX", 0.0, norm, norm, clamp=True)
    col = mix("MULTIPLY", 0.35, col, normc)

    # crease darkening (AO * concave) toward the violet shadow colour
    ao = node("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.12
    crease = math_("MAXIMUM", math_("MULTIPLY", math_("SUBTRACT", 1.0, ao.outputs["AO"]), 0.7),
                   math_("MULTIPLY", concave.outputs["Result"], 0.55))
    col = mix("MIX", crease, col, mix("MULTIPLY", 1.0, sh, (0.8, 0.8, 0.9)))
    # edge highlight on convex forms where lit (painted edge pick-out)
    ehi = math_("MULTIPLY", math_("MULTIPLY", convex.outputs["Result"], b1), 0.45 * paint)
    col = mix("SCREEN", ehi, col, mix("MULTIPLY", 1.0, alb, EDGE_HI))

    # paint texture: soft-light modulation by stroke field (less on face)
    pamt = math_("MULTIPLY", math_("SUBTRACT", 1.0, math_("MULTIPLY", face, 0.6)), 0.55 * paint)
    strk_col = node("ShaderNodeCombineColor")
    L.new(strokes, strk_col.inputs[0]); L.new(strokes, strk_col.inputs[1])
    L.new(math_("MULTIPLY_ADD", strokes, 0.8, 0.15), strk_col.inputs[2])
    col = mix("SOFT_LIGHT", pamt, col, strk_col.outputs[0])

    # rim: grazing + lit from behind (the S2R picks up the rim lamp) + small fresnel accent
    lw = node("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    rr = node("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.62
    rr.inputs["From Max"].default_value = 0.80; L.new(lw.outputs["Facing"], rr.inputs["Value"])
    rim = math_("MULTIPLY", rr.outputs["Result"], math_("MULTIPLY_ADD", lum.outputs[0], 0.6, 0.15))
    col = mix("SCREEN", math_("MINIMUM", rim, 0.7), col, RIM_COL)

    em = node("ShaderNodeEmission"); L.new(col, em.inputs["Color"])
    L.new(em.outputs[0], out.inputs[0])
    ob.data.materials.clear(); ob.data.materials.append(m)
    return m


def raw_material(ob):
    """Leave the imported Tripo material (for raw vs painted comparisons)."""
    return ob.data.materials[0]


# ----------------------------------------------------------------------------- world / lights / render
def setup_world(sc):
    w = bpy.data.worlds.new("moody"); sc.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputWorld")
    bg = N.new("ShaderNodeBackground")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.35; cr.elements[0].color = (0.018, 0.022, 0.026, 1)   # charcoal (never pure black)
    cr.elements[1].position = 0.75; cr.elements[1].color = (0.030, 0.085, 0.095, 1)   # teal
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.4; mr.inputs["From Max"].default_value = 0.6
    L.new(sep.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs[0], ramp.inputs[0])
    L.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    L.new(bg.outputs[0], out.inputs[0])
    # floor catcher would fight the gradient; stills use none


def setup_lights(center, size, key_side=1):
    """Warm key from one side/front, cool fill opposite, strong cool-white rim from behind (characters face +X)."""
    rigs = [("key", (0.35, -1.5 * key_side, 0.8), 4.5, (1.0, 0.80, 0.58)),
            ("fill", (0.8, 1.2 * key_side, 0.2), 0.8, (0.45, 0.55, 1.0)),
            ("rim", (-1.4, 0.5 * key_side, 0.9), 6.0, (0.70, 0.90, 1.0))]
    for nm, d, e, c in rigs:
        Ld = bpy.data.lights.new(nm, "SUN"); Ld.energy = e; Ld.color = c; Ld.angle = math.radians(8)
        o = bpy.data.objects.new(nm, Ld); bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (-Vector(d).normalized()).to_track_quat("-Z", "Y").to_euler()


def setup_render(sc, kuwahara=3, ink=True, line=1.2):
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    sc.world.mist_settings.start = 1.0; sc.world.mist_settings.depth = 12.0
    if FACE_AOV not in vl.aovs:
        a = vl.aovs.add(); a.name = FACE_AOV; a.type = "VALUE"
    if ink:
        sc.render.use_freestyle = True
        sc.render.line_thickness_mode = "ABSOLUTE"; sc.render.line_thickness = line
        vl.use_freestyle = True
        fs = vl.freestyle_settings
        fs.as_render_pass = True  # lines composited AFTER Kuwahara so the paint filter never smears the ink
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
        ls.select_silhouette = True; ls.select_border = False; ls.select_crease = False
        ls.linestyle = ls.linestyle or bpy.data.linestyles.new("Ink")
        st = ls.linestyle
        st.color = (0.03, 0.012, 0.02); st.alpha = 1.0; st.thickness = 1.4
        st.chaining = "PLAIN"
        cal = st.thickness_modifiers.new("cal", "CALLIGRAPHY")
        cal.thickness_min = 0.7; cal.thickness_max = 2.2; cal.orientation = math.radians(60)
        nz = st.thickness_modifiers.new("wobble", "NOISE")  # hand-drawn weight variation
        nz.amplitude = 0.8; nz.period = 40; nz.blend = "ADD"
    # compositor: light Kuwahara (not on face) -> haze from mist -> gentle glare on brights only
    tree = bpy.data.node_groups.new("PaintComp", "CompositorNodeTree")
    sc.compositing_node_group = tree
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = tree.nodes, tree.links
    out = N.new("NodeGroupOutput")
    rl = N.new("CompositorNodeRLayers")
    img = rl.outputs["Image"]
    if kuwahara:
        kw = N.new("CompositorNodeKuwahara")
        kw.inputs["Size"].default_value = kuwahara
        kw.inputs["Type"].default_value = "Anisotropic"
        kw.inputs["Uniformity"].default_value = 3
        kw.inputs["Sharpness"].default_value = 0.8
        kw.inputs["Eccentricity"].default_value = 1.2
        L.new(img, kw.inputs["Image"])
        fmx = N.new("ShaderNodeMix"); fmx.data_type = "RGBA"
        L.new(rl.outputs[FACE_AOV], fmx.inputs["Factor"])
        L.new(kw.outputs[0], fmx.inputs["A"]); L.new(img, fmx.inputs["B"])
        img = fmx.outputs["Result"]
    if ink:
        ao_ = N.new("CompositorNodeAlphaOver")
        L.new(img, ao_.inputs["Background"]); L.new(rl.outputs["Freestyle"], ao_.inputs["Foreground"])
        img = ao_.outputs[0]
    hz = N.new("ShaderNodeMix"); hz.data_type = "RGBA"
    hf = N.new("ShaderNodeMath"); hf.operation = "MULTIPLY"; hf.inputs[1].default_value = 0.22
    L.new(rl.outputs["Mist"], hf.inputs[0]); L.new(hf.outputs[0], hz.inputs["Factor"])
    L.new(img, hz.inputs["A"]); hz.inputs["B"].default_value = (0.06, 0.13, 0.14, 1)
    img = hz.outputs["Result"]
    gl = N.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = 0.9
    gl.inputs["Strength"].default_value = 0.25
    L.new(img, gl.inputs["Image"])
    L.new(gl.outputs[0], out.inputs[0])


def camera(sc, target, dist, az_deg, el_deg, lens):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 100
    o = bpy.data.objects.new("cam", c); sc.collection.objects.link(o)
    a, e = math.radians(az_deg), math.radians(el_deg)
    o.location = target + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    return o


def shoot(sc, path, line=None):
    if line is not None:  # ink weight in px depends on how big the figure is in frame
        sc.render.line_thickness = line
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("WROTE", path)


# ----------------------------------------------------------------------------- stills
def character_stills(name, painted=True, suffix=""):
    sc = reset()
    ob = load_character(name)
    h = CHARS[name][1]
    eye = head_point(ob, name)
    if painted:
        bake_curvature(ob)
        paint_material(ob, eye, h * CHARS[name][3])
    setup_world(sc)
    setup_lights(Vector((0, 0, h / 2)), h)
    setup_render(sc, kuwahara=3 if painted else 0, ink=painted)
    if not painted:
        sc.compositing_node_group = None
    # full body 3/4 (az 35 deg from the +X front), 50mm
    camera(sc, Vector((0, 0, h * 0.52)), h * 2.3, 35, 4, 50)
    shoot(sc, os.path.join(OUT, f"{name}_body{suffix}.png"), line=0.55)
    # face close-up on the eyes
    hr = h * CHARS[name][3]
    camera(sc, eye + Vector((-hr * 0.3, 0, -hr * 0.35)), hr * 11.0, 25, 2, 85)
    shoot(sc, os.path.join(OUT, f"{name}_face{suffix}.png"), line=1.2)


def group_still():
    sc = reset()
    order = ["officer", "mara", "elias", "merchant"]
    ys = [-1.35, -0.45, 0.35, 1.25]
    for n, y in zip(order, ys):
        ob = load_character(n, y=y)
        h = CHARS[n][1]
        bake_curvature(ob)
        paint_material(ob, head_point(ob, n), h * CHARS[n][3])
    setup_world(sc)
    setup_lights(Vector((0, 0, 1)), 2)
    setup_render(sc, kuwahara=3)
    camera(sc, Vector((0, 0, 1.0)), 6.2, 20, 3, 40)
    shoot(sc, os.path.join(OUT, "group.png"), line=0.5)


def assemble():
    from PIL import Image, ImageDraw, ImageFont
    names = list(CHARS)
    tw, th = 480, 270
    pad, lab = 12, 26
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception:
        font = big = ImageFont.load_default()
    cols = 4
    W = cols * tw + (cols + 1) * pad
    rows_h = [th + lab] * 2 + [th * 2 + lab, th + lab]
    H = 50 + sum(rows_h) + pad * (len(rows_h) + 1)
    sheet = Image.new("RGB", (W, H), (22, 24, 28)); d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "FILM 003 - The Shadow Market - painted look test v1 (EEVEE 640x360, low-res)", fill=(235, 225, 205), font=big)

    def put(path, x, y, w, h, label):
        if os.path.exists(path):
            sheet.paste(Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS), (x, y + lab))
        d.text((x + 2, y + 4), label, fill=(230, 200, 150), font=font)
    y = 50 + pad
    for row, kind in enumerate(["body", "face"]):
        for i, n in enumerate(names):
            put(os.path.join(OUT, f"{n}_{kind}.png"), pad + i * (tw + pad), y, tw, th,
                f"{n.title()} - {'full body 3/4' if kind == 'body' else 'face close-up'}")
        y += th + lab + pad
    gw = 2 * tw + pad
    put(os.path.join(OUT, "group.png"), pad, y, gw, th * 2, "Group at true heights (Officer 1.80 / Mara 1.65 / Elias 1.20 / Merchant 2.00)")
    put(os.path.join(OUT, "mara_face_raw.png"), pad * 3 + 2 * tw, y, tw, th, "Mara face - RAW Tripo")
    put(os.path.join(OUT, "mara_face.png"), pad * 4 + 3 * tw, y, tw, th, "Mara face - PAINTED")
    y += th * 2 + lab + pad
    out = os.path.join(FILM, "review", "look_test_v1.png")
    sheet.crop((0, 0, W, y)).save(out)
    print("SHEET", out)


# ============================================================================= v2 look (graphic toon, flat albedo)
V2_SHADOW = (0.55, 0.47, 0.86)     # saturated violet-blue shadow multiplier (never black)
V2_LIGHT = (1.22, 1.12, 0.98)      # warm light
V2_CREASE = (0.42, 0.33, 0.62)
V2_HAIR_SHADOW = (0.50, 0.42, 0.75)
V2_REDNESS = (1.0, 0.55, 0.50)


def flatten_albedo(img, strength=0.55, compress=0.30):
    """Remove Tripo's baked lighting from the texture (numpy, once per image):
    1) divide by a heavily blurred luminance (low-frequency shading) -> keeps hue + local detail,
    2) compress the value range toward the mid-tones.  Also returns a per-texel skin mask image."""
    from scipy.ndimage import gaussian_filter
    w, h = img.size
    px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    Y = np.array([0.299, 0.587, 0.114], np.float32)
    lum = rgb @ Y
    blur = gaussian_filter(lum, sigma=w / 40.0)
    mean = float(np.median(lum))
    flat = rgb * ((mean / np.maximum(blur, 0.04)) ** strength)[..., None]
    l2 = flat @ Y
    target = mean + (l2 - mean) * (1 - compress)
    flat = np.clip(flat * (target / np.maximum(l2, 1e-3))[..., None], 0, 1)
    keep = np.clip((0.38 - lum) / 0.18, 0, 1)[..., None]       # dark texels (hair, cloth darks) keep their value
    flat = flat * (1 - keep) + rgb * keep
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue_ok = (r > g) & (g > b * 0.9) & ((g - b) > 0.25 * (r - b))
    skin = (hue_ok & (sat > 0.18) & (sat < 0.62) & (mx > 0.40)).astype(np.float32)
    skin = np.clip(gaussian_filter(skin, 2.0) * 1.6, 0, 1)

    def mk(name, arr3, cs):
        im = bpy.data.images.new(name, w, h, alpha=False)
        im.colorspace_settings.name = cs
        o = np.ones((h, w, 4), np.float32); o[..., :3] = arr3
        im.pixels.foreach_set(o.ravel()); im.pack()
        return im
    return (mk(img.name + "_flat", flat, img.colorspace_settings.name),
            mk(img.name + "_skin", np.repeat(skin[..., None], 3, -1), "Non-Color"))


def paint_material_v2(ob, head_world, head_r):
    """v2: 2-band graphic toon, coloured violet shadow, flattened albedo, smooth painted skin with
    low-frequency blotches + head-relative redness, separate hair treatment, big object-space patches on cloth."""
    src = ob.data.materials[0]
    img = next((n.image for n in src.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage"), None)
    m = bpy.data.materials.new(ob.name + "_paint2"); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()

    def node(t, **kw):
        x = N.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def link(v, sock):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = (*v, 1) if len(v) == 3 and len(sock.default_value) == 4 else v
        else:
            L.new(v, sock)

    def math_(op, a, b=None, c=None):
        x = node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                link(v, x.inputs[i])
        return x.outputs[0]

    def mix(mode, f, A, B):
        x = node("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        link(f, x.inputs["Factor"]); link(A, x.inputs["A"]); link(B, x.inputs["B"])
        return x.outputs["Result"]

    def smooth(v, a, b):
        r_ = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        r_.inputs["From Min"].default_value = a; r_.inputs["From Max"].default_value = b
        link(v, r_.inputs["Value"]); return r_.outputs["Result"]

    def sphere(center, rad, soft=0.5):
        d = node("ShaderNodeVectorMath", operation="DISTANCE")
        L.new(geo.outputs["Position"], d.inputs[0]); d.inputs[1].default_value = tuple(center)
        return smooth(d.outputs["Value"], rad, rad * (1 - soft))   # 1 inside, 0 outside

    out = node("ShaderNodeOutputMaterial")
    tc = node("ShaderNodeTexCoord")
    geo = node("ShaderNodeNewGeometry")
    if img:
        flat, skinim = flatten_albedo(img)
        t1 = node("ShaderNodeTexImage", image=flat); L.new(tc.outputs["UV"], t1.inputs[0])
        t2 = node("ShaderNodeTexImage", image=skinim); L.new(tc.outputs["UV"], t2.inputs[0])
        alb, skin_tex = t1.outputs["Color"], t2.outputs["Color"]
    else:
        rgb = node("ShaderNodeRGB"); rgb.outputs[0].default_value = (0.6, 0.5, 0.45, 1)
        alb, skin_tex = rgb.outputs[0], 0.0

    # ---- head-relative masks (world space; stills are static, characters face +X)
    hx, hy, hz = head_world.x, head_world.y, head_world.z
    r = head_r
    cen = Vector((hx - r * 0.55, hy, hz - r * 0.1))
    head = sphere(cen + Vector((0, 0, r * 0.3)), r * 1.7, 0.25)
    skin = math_("MULTIPLY", skin_tex, sphere(cen, r * 1.6, 0.3))
    sep = node("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    above = smooth(sep.outputs["Z"], hz + r * 0.05, hz + r * 0.35)
    behind = smooth(sep.outputs["X"], hx - r * 0.55, hx - r * 0.95)
    hair = math_("MULTIPLY", math_("MULTIPLY", head, math_("MAXIMUM", above, behind)), math_("SUBTRACT", 1.0, skin))
    hair = math_("MINIMUM", math_("MULTIPLY", hair, 1.5), 1.0)
    face = sphere(cen, r * 1.5, 0.3)
    aov = node("ShaderNodeOutputAOV", aov_name=FACE_AOV); L.new(face, aov.inputs["Value"])

    red = None
    for off, rad, k in [((0.95, 0, -0.35), 0.28, 1.0), ((0.55, 0.45, -0.45), 0.33, 0.8),
                        ((0.55, -0.45, -0.45), 0.33, 0.8), ((-0.2, 0.85, -0.15), 0.3, 0.9),
                        ((-0.2, -0.85, -0.15), 0.3, 0.9), ((0.8, 0, -0.85), 0.18, 0.7)]:
        sp = math_("MULTIPLY", sphere(cen + Vector(off) * r + Vector((r * 0.55, 0, 0.1 * r)), rad * r, 0.8), k)
        red = sp if red is None else math_("MAXIMUM", red, sp)
    red = math_("MULTIPLY", red, skin)
    cool = math_("MULTIPLY", skin, math_("MAXIMUM", smooth(sep.outputs["Z"], hz - r * 0.6, hz - r * 1.0),
                                          math_("MULTIPLY", sphere(cen + Vector((r * 0.85, 0, r * 0.12)), r * 0.55, 0.6), 0.5)))

    diff = node("ShaderNodeBsdfDiffuse")
    s2r = node("ShaderNodeShaderToRGB"); L.new(diff.outputs[0], s2r.inputs[0])
    lum = node("ShaderNodeRGBToBW"); L.new(s2r.outputs["Color"], lum.inputs[0])

    # low-frequency isotropic blotches (no stripes). Skin: head scale, 3 soft steps; cloth: big patches
    nz_skin = node("ShaderNodeTexNoise"); nz_skin.inputs["Scale"].default_value = 1.6 / r
    nz_skin.inputs["Detail"].default_value = 1.0; nz_skin.inputs["Roughness"].default_value = 0.4
    L.new(geo.outputs["Position"], nz_skin.inputs["Vector"])
    blot = math_("ADD", smooth(nz_skin.outputs["Fac"], 0.42, 0.48), smooth(nz_skin.outputs["Fac"], 0.55, 0.61))
    blot = math_("SUBTRACT", math_("MULTIPLY", blot, 0.5), 0.5)
    nz_c = node("ShaderNodeTexNoise"); nz_c.inputs["Scale"].default_value = 3.2
    nz_c.inputs["Detail"].default_value = 2.0; nz_c.inputs["Distortion"].default_value = 0.6
    L.new(geo.outputs["Position"], nz_c.inputs["Vector"])
    vor = node("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 5.0
    vor.inputs["Randomness"].default_value = 0.8
    L.new(nz_c.outputs["Color"], vor.inputs["Vector"])
    patch = math_("SUBTRACT", math_("MULTIPLY_ADD", vor.outputs["Distance"], 0.6, math_("MULTIPLY", nz_c.outputs["Fac"], 0.5)), 0.55)
    field = math_("ADD", math_("MULTIPLY", patch, math_("SUBTRACT", 1.0, skin)), math_("MULTIPLY", blot, skin))

    term = math_("MULTIPLY_ADD", field, 0.10, lum.outputs[0])
    lit = smooth(term, 0.17, 0.21)

    curv = node("ShaderNodeAttribute", attribute_name="curv")
    concave = smooth(curv.outputs["Fac"], 0.40, 0.18)
    convex = smooth(curv.outputs["Fac"], 0.62, 0.85)
    ao = node("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.08
    occ = math_("MAXIMUM", smooth(ao.outputs["AO"], 0.6, 0.4), math_("MULTIPLY", concave, 0.6))

    a = mix("MULTIPLY", math_("MULTIPLY", red, 0.45), alb, V2_REDNESS)
    a = mix("MULTIPLY", math_("MULTIPLY", cool, 0.25), a, (0.85, 0.88, 1.05))
    a = mix("MULTIPLY", 1.0, a, mix("MIX", math_("MULTIPLY_ADD", field, 0.25, 0.5), (0.90, 0.88, 0.92), (1.08, 1.04, 0.98)))
    hs = node("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.85
    hs.inputs["Value"].default_value = 0.85; L.new(a, hs.inputs["Color"])
    a = mix("MIX", hair, a, hs.outputs[0])

    sh = mix("MULTIPLY", 1.0, a, mix("MIX", hair, V2_SHADOW, V2_HAIR_SHADOW))
    lt = mix("MULTIPLY", 1.0, a, mix("MIX", hair, V2_LIGHT, (1.0, 0.97, 0.95)))
    col = mix("MIX", lit, sh, lt)
    col = mix("MIX", math_("MULTIPLY", occ, 0.5), col, mix("MULTIPLY", 1.0, a, V2_CREASE))
    norm = mix("DIVIDE", 1.0, s2r.outputs["Color"], math_("MAXIMUM", lum.outputs[0], 0.05))
    col = mix("MULTIPLY", math_("MULTIPLY", lit, 0.25), col, norm)
    ehi = math_("MULTIPLY", math_("MULTIPLY", convex, lit), math_("MULTIPLY", math_("SUBTRACT", 1.0, hair), 0.30))
    col = mix("SCREEN", ehi, col, mix("MULTIPLY", 1.0, a, EDGE_HI))
    lw = node("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    band = math_("MULTIPLY", math_("MULTIPLY", smooth(lum.outputs[0], 0.55, 0.75), smooth(lw.outputs["Facing"], 0.15, 0.30)),
                 smooth(lw.outputs["Facing"], 0.55, 0.40))
    col = mix("SCREEN", math_("MULTIPLY", math_("MULTIPLY", band, hair), 0.22), col, mix("MULTIPLY", 1.0, a, (1.0, 0.92, 0.8)))
    ink = math_("MULTIPLY", smooth(lw.outputs["Facing"], 0.78, 0.90), math_("MULTIPLY", hair, 0.8))
    col = mix("MIX", ink, col, (0.04, 0.015, 0.03))
    rr = smooth(lw.outputs["Facing"], 0.62, 0.72)
    rim = math_("MULTIPLY", rr, math_("MULTIPLY_ADD", lum.outputs[0], 0.5, 0.1))
    col = mix("SCREEN", math_("MINIMUM", rim, 0.6), col, RIM_COL)

    em = node("ShaderNodeEmission"); L.new(col, em.inputs["Color"]); L.new(em.outputs[0], out.inputs[0])
    ob.data.materials.clear(); ob.data.materials.append(m)
    return m


def setup_render_v2(sc, ink=True, line=1.2):
    """Like v1 but Kuwahara size scales with resolution; faces get a light pass instead of none."""
    setup_render(sc, kuwahara=0, ink=ink, line=line)
    if ink:
        st = bpy.data.linestyles[0]; st.color = (0.035, 0.012, 0.03); st.thickness = 1.7
    tree = sc.compositing_node_group
    N, L = tree.nodes, tree.links
    rl = next(n for n in N if n.bl_idname == "CompositorNodeRLayers")
    consumers = [lk.to_socket for lk in L if lk.from_socket == rl.outputs["Image"]]
    for lk in [lk for lk in L if lk.from_socket == rl.outputs["Image"]]:
        L.remove(lk)
    k = RES[0] / 640.0
    kb = N.new("CompositorNodeKuwahara"); kb.inputs["Size"].default_value = max(2, round(4 * k))
    kf = N.new("CompositorNodeKuwahara"); kf.inputs["Size"].default_value = max(1, round(2 * k))
    for kw in (kb, kf):
        kw.inputs["Type"].default_value = "Anisotropic"
        kw.inputs["Uniformity"].default_value = 4
        kw.inputs["Sharpness"].default_value = 0.9
        kw.inputs["Eccentricity"].default_value = 1.4
        L.new(rl.outputs["Image"], kw.inputs["Image"])
    fmx = N.new("ShaderNodeMix"); fmx.data_type = "RGBA"
    L.new(rl.outputs[FACE_AOV], fmx.inputs["Factor"])
    L.new(kb.outputs[0], fmx.inputs["A"]); L.new(kf.outputs[0], fmx.inputs["B"])
    for to in consumers:
        L.new(fmx.outputs["Result"], to)


def face_camera(sc, ob, name):
    """Close-up framed from the mesh: chin/neck to head top + headroom."""
    hr = CHARS[name][1] * CHARS[name][3]
    eye = head_point(ob, name)
    top = bbox(ob)[1][2]
    bot = eye.z - hr * 1.6
    span = (top - bot) * 1.07
    lens = 85
    dist = (span / 2) * lens / (36 * 9 / 16 / 2)
    return camera(sc, Vector((eye.x - hr * 0.4, eye.y, bot + span / 2)), dist, 25, 2, lens)


def character_stills_v2(name):
    sc = reset()
    ob = load_character(name)
    h = CHARS[name][1]
    eye = head_point(ob, name)
    bake_curvature(ob)
    paint_material_v2(ob, eye, h * CHARS[name][3])
    setup_world(sc)
    setup_lights(Vector((0, 0, h / 2)), h)
    setup_render_v2(sc)
    camera(sc, Vector((0, 0, h * 0.52)), h * 2.3, 35, 4, 50)
    shoot(sc, os.path.join(OUT, f"{name}_body.png"), line=0.45)
    face_camera(sc, ob, name)
    shoot(sc, os.path.join(OUT, f"{name}_face.png"), line=1.3)


def group_still_v2():
    """ORTHOGRAPHIC front lineup: all feet on z=0, same depth, packed by bbox width; 0.25 m height grid overlaid."""
    sc = reset()
    order = ["officer", "mara", "elias", "merchant"]
    obs = [load_character(n) for n in order]
    widths = [bbox(o)[1][1] - bbox(o)[0][1] for o in obs]
    gap = 0.12
    total = sum(widths) + gap * (len(obs) - 1)
    y = -total / 2
    for n, o, w in zip(order, obs, widths):
        o.location.y += y + w / 2
        bpy.context.view_layer.update()
        y += w + gap
        h = CHARS[n][1]
        bake_curvature(o)
        paint_material_v2(o, head_point(o, n), h * CHARS[n][3])
    setup_world(sc)
    setup_lights(Vector((0, 0, 1)), 2)
    setup_render_v2(sc)
    scale = max(total * 1.06, 2.35 * 16 / 9)
    c = bpy.data.cameras.new("ortho"); c.type = "ORTHO"; c.ortho_scale = scale; c.clip_end = 100
    co = bpy.data.objects.new("ortho", c); sc.collection.objects.link(co)
    zc = scale * 9 / 16 / 2 - 0.12          # ground line 0.12 m above frame bottom
    co.location = (6, 0, zc); co.rotation_euler = (math.radians(90), 0, math.radians(90))
    sc.camera = co
    path = os.path.join(OUT, "group.png")
    shoot(sc, path, line=0.7)
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert("RGB"); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except Exception:
        f = ImageFont.load_default()
    ppm = im.width / scale
    for i in range(10):
        z = i * 0.25
        py = im.height / 2 - (z - zc) * ppm
        if py < 0:
            break
        strong = abs(z - round(z)) < 1e-6
        d.line([(0, py), (im.width, py)], fill=(220, 220, 200, 70 if strong else 30), width=1)
        d.text((4, py - 16), f"{z:.2f} m", fill=(230, 220, 190, 210), font=f)
    y = -total / 2
    for n, w in zip(order, widths):
        px = im.width / 2 + (y + w / 2) * ppm   # camera at +X looking -X: world +Y is screen right
        d.text((px - 45, im.height - 20), f"{n.title()} {CHARS[n][1]:.2f} m", fill=(240, 200, 140, 235), font=f)
        y += w + gap
    Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB").save(path)


def assemble_v2():
    from PIL import Image, ImageDraw, ImageFont
    names = list(CHARS)
    tw, th, pad, lab = 480, 270, 12, 26
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception:
        font = big = ImageFont.load_default()
    W = 4 * tw + 5 * pad
    H = 50 + (th + lab + pad) * 5 + th + pad
    sheet = Image.new("RGB", (W, H), (22, 24, 28)); d = ImageDraw.Draw(sheet)
    d.text((pad, 14), "FILM 003 - The Shadow Market - painted look test v2 (EEVEE 640x360, low-res)", fill=(235, 225, 205), font=big)
    V1 = os.path.join(FILM, "review", "look_test", "v1")

    def put(path, x, y, w, h, label):
        if os.path.exists(path):
            sheet.paste(Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS), (x, y + lab))
        d.text((x + 2, y + 4), label, fill=(230, 200, 150), font=font)
    y = 50 + pad
    for kind in ["body", "face"]:
        for i, n in enumerate(names):
            put(os.path.join(OUT, f"{n}_{kind}.png"), pad + i * (tw + pad), y, tw, th,
                f"{n.title()} {CHARS[n][1]:.2f} m - {'full body 3/4' if kind == 'body' else 'face close-up'}")
        y += th + lab + pad
    put(os.path.join(OUT, "group.png"), pad, y, 2 * tw + pad, th * 2, "Group - ORTHOGRAPHIC lineup, one ground line, grid 0.25 m")
    put(os.path.join(V1, "mara_face.png"), pad * 3 + 2 * tw, y, tw, th, "Mara face - v1")
    put(os.path.join(OUT, "mara_face.png"), pad * 4 + 3 * tw, y, tw, th, "Mara face - v2")
    y2 = y + th + lab + pad
    put(os.path.join(V1, "elias_face.png"), pad * 3 + 2 * tw, y2, tw, th, "Elias face - v1")
    put(os.path.join(OUT, "elias_face.png"), pad * 4 + 3 * tw, y2, tw, th, "Elias face - v2")
    y = y2 + th + lab + pad
    out = os.path.join(FILM, "review", "look_test_v2.png")
    sheet.crop((0, 0, W, y)).save(out)
    print("SHEET", out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if VERSION >= 2:
        which = args or list(CHARS) + ["group", "sheet"]
        for w in which:
            if w in CHARS:
                character_stills_v2(w)
            elif w == "group":
                group_still_v2()
            elif w == "sheet":
                assemble_v2()
    else:
        which = args or list(CHARS) + ["group", "raw", "sheet"]
        for w in which:
            if w in CHARS:
                character_stills(w)
            elif w == "group":
                group_still()
            elif w == "raw":
                character_stills("mara", painted=False, suffix="_raw")
            elif w == "sheet":
                assemble()
