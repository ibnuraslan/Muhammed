"""Painted, animated stylised fire for every set (candles, sconces / torches, braziers, hearths).

One call builds one flame object (+ an optional flickering point light):

    import fx_fire
    r = fx_fire.make_flame("Sconce_01", (x, y, z), kind="torch", seed=3, coll=C_atmos, light_coll=C_lights)
    r["flame"], r["light"]           # objects (light is None with light=False)

Look (built for the painted cel style + Kuwahara/bloom post):
  * every flame is a few licking "tongues"; each tongue is two nested teardrop shells: a wide outer shell
    (dark red rim -> orange) and a narrow hot core (yellow -> near white). Both are additive (transparent +
    emission, order independent, no depth sorting issues, cast no shadow) with a stepped colour ramp, so
    they read as flat painted bands of colour: hot core -> orange -> red-tinted ragged edges.
  * the heat is (facing the camera) x (low in the flame) + animated noise: the silhouette edges and the
    tip dissolve in torn, licking shapes that rise through the flame.
  * animation is a shared Geometry Nodes modifier driven by Scene Time (no python drivers, no baking,
    renders correctly on any frame): 4D noise sways / stretches the tongues (anchored at the base), the
    time is stored as attribute "fire_t" so the shaders' noise scrolls up in sync.
  * optional embers: GN points rising from the base, drifting, shrinking and cooling (red) as they die.
  * optional soft glow: a sphere whose additive emission falls off from its centre -> a soft round halo
    from every view angle (the compositor bloom does the rest).
  * optional coal bed (brazier / hearth): lumpy glowing coals with dark crust cracks, pulsing.
  * fire_light(): a point light with a two-band flicker (slow breathing + fast flutter) and a small
    position jitter (shadows dance), fcurve noise modifiers only.

Cost: a brazier is ~1.5k verts and 1 object; all flames share 5 materials and 1 node group.
Flames are meant to live in an ink-excluded collection (no Freestyle lines on fire).
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

# ----------------------------------------------------------------------------- presets
# size: flame height in metres. tongues: number of licks. amp: sway (fraction of height). speed: time scale.
# energy: light watts. glow: halo radius (x size). embers: count.
KINDS = {
    "candle": dict(size=0.075, tongues=1, spread=0.0, rad=0.2, amp=0.08, speed=1.4, embers=0, glow=1.5,
                   glow_str=0.35, energy=4.0, light_r=0.02, coals=False, ember_rise=2.0),
    "torch": dict(size=0.34, tongues=3, spread=0.16, rad=0.24, amp=0.16, speed=1.25, embers=7, glow=1.3,
                  glow_str=0.25, energy=30.0, light_r=0.08, coals=False, ember_rise=2.6),
    "brazier": dict(size=0.62, tongues=6, spread=0.3, rad=0.24, amp=0.17, speed=1.05, embers=22, glow=1.15,
                    glow_str=0.2, energy=220.0, light_r=0.22, coals=True, ember_rise=3.2),
    "hearth": dict(size=0.6, tongues=11, spread=0.0, rad=0.2, amp=0.16, speed=1.1, embers=14, glow=1.0,
                   glow_str=0.18, energy=180.0, light_r=0.3, coals=True, ember_rise=2.2),
}
FIRE_COLOR = (1.0, 0.56, 0.26)          # default light colour (warm practical)

# painted bands, cool -> hot (linear RGB)
PAL_OUTER = [(0.0, (0.22, 0.015, 0.008)), (0.22, (0.62, 0.07, 0.02)), (0.42, (1.0, 0.22, 0.03)),
             (0.66, (1.0, 0.45, 0.07)), (0.86, (1.0, 0.68, 0.22))]
PAL_CORE = [(0.0, (1.0, 0.35, 0.05)), (0.35, (1.0, 0.55, 0.12)), (0.62, (1.0, 0.74, 0.3)),
            (0.88, (1.0, 0.88, 0.6))]


# ----------------------------------------------------------------------------- node helpers (shader + GN)
def _m(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mr(nt, v, f0, f1, t0=0.0, t1=1.0, clamp=True):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.clamp = clamp
    for k, x in (("From Min", f0), ("From Max", f1), ("To Min", t0), ("To Max", t1)):
        n.inputs[k].default_value = x
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _vm(nt, op, a, b=None, scale=None):
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (tuple, list)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    if scale is not None:
        if isinstance(scale, (int, float)):
            n.inputs["Scale"].default_value = scale
        else:
            nt.links.new(scale, n.inputs["Scale"])
    return n.outputs["Vector"] if op != "DOT_PRODUCT" else n.outputs["Value"]


def _xyz(nt, x=0.0, y=0.0, z=0.0):
    n = nt.nodes.new("ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _noise4(nt, vec, w, scale=1.0, detail=1.0, rough=0.5, distortion=0.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    nt.links.new(vec, n.inputs["Vector"])
    if isinstance(w, (int, float)):
        n.inputs["W"].default_value = w
    else:
        nt.links.new(w, n.inputs["W"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = distortion
    return n


def _attr(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "GEOMETRY"
    a.attribute_name = name
    return a.outputs["Fac"]


def _additive(m):
    for attr, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        if hasattr(m, attr):
            try:
                setattr(m, attr, v)
            except Exception:
                pass
    if hasattr(m, "use_backface_culling"):
        m.use_backface_culling = False
    if hasattr(m, "use_transparency_overlap"):
        m.use_transparency_overlap = True
    if hasattr(m, "shadow_method"):
        m.shadow_method = "NONE"


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


# ----------------------------------------------------------------------------- materials
def _flame_mat(name, pal, bias, strength, body, edge=(0.06, 0.24)):
    """Additive painted flame shell. heat = facing x (1 - height) + scrolling noise + bias -> stepped ramp.
    body: how much the shell darkens what is behind it (0 = pure additive)."""
    m, nt = _new_mat(name)
    m.diffuse_color = (*pal[-2][1], 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    fh, fs, ft = _attr(nt, "fh"), _attr(nt, "fs"), _attr(nt, "fire_t")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # object space scrolls downward through the noise -> licks rise through the flame
    vec = _vm(nt, "SUBTRACT", _vm(nt, "MULTIPLY", tc.outputs["Object"], (1.0, 1.0, 0.55)),
              _xyz(nt, 0.0, 0.0, _m(nt, "MULTIPLY", ft, 1.6)))
    w = _m(nt, "ADD", _m(nt, "MULTIPLY", ft, 0.45), _m(nt, "MULTIPLY", fs, 7.0))
    nz = _noise4(nt, vec, w, scale=2.6, detail=2.0, rough=0.55, distortion=0.4)
    n = _m(nt, "SUBTRACT", nz.outputs[0], 0.5)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    centre = _m(nt, "SUBTRACT", 1.0, _m(nt, "POWER", lw.outputs["Facing"], 1.3))
    low = _m(nt, "SUBTRACT", 1.0, _m(nt, "MULTIPLY", _m(nt, "POWER", fh, 1.4), 0.8))
    heat = _m(nt, "MULTIPLY_ADD", n, 1.35, _m(nt, "ADD", _m(nt, "MULTIPLY", centre, low), bias))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position, cr.elements[0].color = pal[0][0], (*pal[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = pal[1][0], (*pal[1][1], 1)
    for p, c in pal[2:]:
        e = cr.elements.new(p)
        e.color = (*c, 1)
    nt.links.new(heat, ramp.inputs[0])
    # alpha: ragged edge + torn, dissolving tip
    edge = _mr(nt, heat, edge[0], edge[1])
    tip = _mr(nt, _m(nt, "MULTIPLY_ADD", n, 1.5, fh), 0.55, 0.95, 1.0, 0.0)
    alpha = _m(nt, "MULTIPLY", edge, tip)
    # brighter where hotter (AgX rolls the hottest band toward white)
    st = _m(nt, "MULTIPLY", _mr(nt, heat, 0.1, 1.0, 0.55, 1.4), strength)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(_m(nt, "MULTIPLY", st, alpha), em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    g = _m(nt, "SUBTRACT", 1.0, _m(nt, "MULTIPLY", alpha, body))
    nt.links.new(_xyz(nt, g, g, g), tr.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    _additive(m)
    return m


def _glow_mat(name, color=(1.0, 0.45, 0.12)):
    """Soft halo: additive emission ~ (centre of the sphere as seen)^3, breathing with the fire."""
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    c = _m(nt, "POWER", _m(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), 3.0)
    ft = _attr(nt, "fire_t")
    gs = _attr(nt, "glow")              # per-flame strength stored on the glow sphere vertices
    nz = _noise4(nt, _xyz(nt, 0.0, 0.0, 0.0), _m(nt, "MULTIPLY", ft, 2.2), scale=1.0, detail=0.0)
    br = _mr(nt, nz.outputs[0], 0.3, 0.7, 0.7, 1.2)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    nt.links.new(_m(nt, "MULTIPLY", _m(nt, "MULTIPLY", c, br), gs), em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    _additive(m)
    return m


def _coal_mat(name):
    """Coal bed: dark crust plates (voronoi) with glowing cracks, hot spots pulsing slowly."""
    m, nt = _new_mat(name)
    m.diffuse_color = (0.3, 0.05, 0.01, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ft = _attr(nt, "fire_t")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    crack = _mr(nt, vo.outputs["Distance"], 0.0, 0.09, 1.0, 0.0)
    nz = _noise4(nt, tc.outputs["Object"], _m(nt, "MULTIPLY", ft, 0.5), scale=4.0, detail=1.0)
    hot = _mr(nt, nz.outputs[0], 0.38, 0.68)
    lv = _m(nt, "MAXIMUM", _m(nt, "MULTIPLY", crack, 0.9), _m(nt, "MULTIPLY", hot, 0.55))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.02, 0.006, 0.004, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (1.0, 0.62, 0.18, 1)
    e = cr.elements.new(0.35)
    e.color = (0.3, 0.03, 0.01, 1)
    e = cr.elements.new(0.65)
    e.color = (1.0, 0.22, 0.03, 1)
    nt.links.new(lv, ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 3.0
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _ember_mat(name):
    """Embers: yellow-hot when born, cooling to dim red as they rise (attribute ember_life 0..1)."""
    m, nt = _new_mat(name)
    m.diffuse_color = (1.0, 0.4, 0.1, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    life = _attr(nt, "ember_life")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (1.0, 0.8, 0.35, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (0.5, 0.04, 0.01, 1)
    e = cr.elements.new(0.45)
    e.color = (1.0, 0.32, 0.05, 1)
    nt.links.new(life, ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(_mr(nt, life, 0.0, 1.0, 9.0, 1.5), em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def materials():
    """Shared fire materials (created once per blend file)."""
    spec = {
        "outer": ("FX_Fire_Outer", lambda n: _flame_mat(n, PAL_OUTER, -0.05, 1.5, 0.3)),
        "core": ("FX_Fire_Core", lambda n: _flame_mat(n, PAL_CORE, 0.15, 1.7, 0.0, edge=(0.3, 0.75))),
        "glow": ("FX_Fire_Glow", _glow_mat),
        "coals": ("FX_Fire_Coals", _coal_mat),
        "ember": ("FX_Fire_Embers", _ember_mat),
    }
    return {k: (bpy.data.materials.get(nm) or fn(nm)) for k, (nm, fn) in spec.items()}


# ----------------------------------------------------------------------------- geometry nodes animation
def _gn_group():
    """Shared modifier group: sway/stretch the tongues (anchored at fh = 0) with 4D noise over Scene Time,
    store fire_t for the shaders, and emit rising embers."""
    ng = bpy.data.node_groups.get("FX_Fire_GN")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("FX_Fire_GN", "GeometryNodeTree")
    it = ng.interface
    it.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nm, d in (("Speed", 1.0), ("Amp", 0.1), ("Seed", 0.0), ("Ember Rise", 2.5), ("Ember Spread", 0.3),
                  ("Ember Size", 0.012)):
        s = it.new_socket(nm, in_out="INPUT", socket_type="NodeSocketFloat")
        s.default_value = d
    s = it.new_socket("Embers", in_out="INPUT", socket_type="NodeSocketInt")
    s.default_value = 0
    it.new_socket("Ember Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    it.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    tm = N.new("GeometryNodeInputSceneTime")
    t = _m(ng, "MULTIPLY_ADD", tm.outputs["Seconds"], gi.outputs["Speed"], _m(ng, "MULTIPLY", gi.outputs["Seed"], 13.37))
    pos = N.new("GeometryNodeInputPosition").outputs[0]

    def nattr(name):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs["Name"].default_value = name
        return a.outputs["Attribute"]

    fh, fs = nattr("fh"), nattr("fs")
    # sway: low-frequency 4D noise scrolling up the flame, amplitude grows toward the tip
    v = _vm(ng, "SUBTRACT", _vm(ng, "MULTIPLY", pos, (1.3, 1.3, 0.8)), _xyz(ng, 0.0, 0.0, _m(ng, "MULTIPLY", t, 1.3)))
    nz = _noise4(ng, v, _m(ng, "ADD", _m(ng, "MULTIPLY", t, 0.5), _m(ng, "MULTIPLY", fs, 3.0)), scale=1.6, detail=3.0, rough=0.6)
    off = _vm(ng, "SUBTRACT", nz.outputs["Color"], (0.5, 0.5, 0.5))
    k = _m(ng, "MULTIPLY", _m(ng, "POWER", fh, 1.5), gi.outputs["Amp"])
    off = _vm(ng, "MULTIPLY", off, _xyz(ng, _m(ng, "MULTIPLY", k, 2.4), _m(ng, "MULTIPLY", k, 2.4), _m(ng, "MULTIPLY", k, 0.6)))
    # finer licking wobble on the silhouette (faster, smaller)
    v2 = _vm(ng, "SUBTRACT", _vm(ng, "MULTIPLY", pos, (4.0, 4.0, 2.2)), _xyz(ng, 0.0, 0.0, _m(ng, "MULTIPLY", t, 3.2)))
    nz2 = _noise4(ng, v2, _m(ng, "ADD", _m(ng, "MULTIPLY", t, 0.9), fs), scale=1.0, detail=1.0)
    k2 = _m(ng, "MULTIPLY", _m(ng, "POWER", fh, 0.8), _m(ng, "MULTIPLY", gi.outputs["Amp"], 0.9))
    off = _vm(ng, "ADD", off, _vm(ng, "MULTIPLY", _vm(ng, "SUBTRACT", nz2.outputs["Color"], (0.5, 0.5, 0.5)),
                                  _xyz(ng, k2, k2, _m(ng, "MULTIPLY", k2, 0.3))))
    # per-tongue height flicker (stretch up / slump)
    n2 = _noise4(ng, _xyz(ng, fs, _m(ng, "MULTIPLY", fs, 1.7), 0.0), _m(ng, "MULTIPLY", t, 1.6), scale=1.0, detail=0.5)
    st = _m(ng, "MULTIPLY", _m(ng, "MULTIPLY", _m(ng, "SUBTRACT", n2.outputs[0], 0.5), fh), 0.75)
    off = _vm(ng, "ADD", off, _xyz(ng, 0.0, 0.0, st))
    sp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs["Geometry"], sp.inputs["Geometry"])
    L.new(off, sp.inputs["Offset"])
    sa = N.new("GeometryNodeStoreNamedAttribute")
    sa.data_type = "FLOAT"
    sa.domain = "POINT"
    sa.inputs["Name"].default_value = "fire_t"
    L.new(sp.outputs[0], sa.inputs["Geometry"])
    L.new(t, sa.inputs["Value"])
    # ---- embers
    pts = N.new("GeometryNodePoints")
    L.new(gi.outputs["Embers"], pts.inputs["Count"])
    idx = N.new("GeometryNodeInputIndex").outputs[0]
    seed_i = N.new("FunctionNodeFloatToInt")
    L.new(gi.outputs["Seed"], seed_i.inputs[0])

    def rnd(dtype, lo, hi, salt):
        r = N.new("FunctionNodeRandomValue")
        r.data_type = dtype
        r.inputs["Min"].default_value = lo
        r.inputs["Max"].default_value = hi
        L.new(idx, r.inputs["ID"])
        ad = N.new("FunctionNodeIntegerMath") if hasattr(bpy.types, "FunctionNodeIntegerMath") else None
        if ad is not None:
            ad.operation = "ADD"
            L.new(seed_i.outputs[0], ad.inputs[0])
            ad.inputs[1].default_value = salt
            L.new(ad.outputs[0], r.inputs["Seed"])
        else:
            L.new(seed_i.outputs[0], r.inputs["Seed"])
        return r.outputs["Value"]

    r1 = rnd("FLOAT", 0.0, 1.0, 1)
    r3 = rnd("FLOAT", 0.55, 1.3, 2)
    r2 = rnd("FLOAT_VECTOR", (-1.0, -1.0, 0.0), (1.0, 1.0, 1.0), 3)
    life = _m(ng, "FRACT", _m(ng, "MULTIPLY_ADD", _m(ng, "MULTIPLY", t, 0.42), r3, r1))
    spread = _m(ng, "MULTIPLY", gi.outputs["Ember Spread"], _m(ng, "ADD", life, 0.25))
    wob = _noise4(ng, _vm(ng, "MULTIPLY", r2, (3.0, 3.0, 3.0)), _m(ng, "MULTIPLY_ADD", t, 0.7, _m(ng, "MULTIPLY", r1, 9.0)),
                  scale=1.0, detail=0.0)
    wv = _vm(ng, "MULTIPLY", _vm(ng, "SUBTRACT", wob.outputs["Color"], (0.5, 0.5, 0.5)),
             _xyz(ng, _m(ng, "MULTIPLY", life, 1.2), _m(ng, "MULTIPLY", life, 1.2), 0.0))
    rise = _m(ng, "MULTIPLY", _m(ng, "POWER", life, 0.85), gi.outputs["Ember Rise"])
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(r2, sep.inputs[0])
    ep = _vm(ng, "ADD", _xyz(ng, _m(ng, "MULTIPLY", sep.outputs[0], spread), _m(ng, "MULTIPLY", sep.outputs[1], spread),
                            _m(ng, "ADD", rise, 0.15)), wv)
    sp2 = N.new("GeometryNodeSetPosition")
    L.new(pts.outputs[0], sp2.inputs["Geometry"])
    L.new(ep, sp2.inputs["Position"])
    sl = N.new("GeometryNodeStoreNamedAttribute")
    sl.data_type = "FLOAT"
    sl.domain = "POINT"
    sl.inputs["Name"].default_value = "ember_life"
    L.new(sp2.outputs[0], sl.inputs["Geometry"])
    L.new(life, sl.inputs["Value"])
    ico = N.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Subdivisions"].default_value = 1
    ip = N.new("GeometryNodeInstanceOnPoints")
    L.new(sl.outputs[0], ip.inputs["Points"])
    L.new(ico.outputs["Mesh"], ip.inputs["Instance"])
    esz = _m(ng, "MULTIPLY", gi.outputs["Ember Size"], _m(ng, "POWER", _m(ng, "SUBTRACT", 1.0, life), 0.6))
    L.new(_xyz(ng, esz, esz, esz), ip.inputs["Scale"])
    rl = N.new("GeometryNodeRealizeInstances")
    L.new(ip.outputs[0], rl.inputs[0])
    sm = N.new("GeometryNodeSetMaterial")
    L.new(rl.outputs[0], sm.inputs["Geometry"])
    L.new(gi.outputs["Ember Material"], sm.inputs["Material"])
    j = N.new("GeometryNodeJoinGeometry")
    L.new(sm.outputs[0], j.inputs[0])
    L.new(sa.outputs[0], j.inputs[0])
    L.new(j.outputs[0], go.inputs[0])
    return ng


def _set_mod_inputs(mod, ng, values):
    for item in ng.interface.items_tree:
        if getattr(item, "in_out", None) == "INPUT" and item.name in values:
            try:
                getattr(mod.properties.inputs, item.identifier).value = values[item.name]   # Blender 5.x
            except AttributeError:
                mod[item.identifier] = values[item.name]


# ----------------------------------------------------------------------------- mesh
def _tongue(bm, lay_fh, lay_fs, cx, cy, h, r, lean, phase, z0=0.0, seg=10, rings=11):
    """Teardrop shell: rounded base, widest low, tapering to a sharp tip; lean bends the tip."""
    verts_rings = []
    bot = bm.verts.new((cx, cy, z0 - r * 0.35))
    bot[lay_fh], bot[lay_fs] = 0.0, phase
    for i in range(1, rings):
        u = i / rings
        rr = r * (min(1.0, (u / 0.22)) ** 0.55) * (1.0 - u) ** 1.05 * 1.25
        z = z0 - r * 0.35 + u * (h + r * 0.35)
        ox, oy = lean[0] * u * u, lean[1] * u * u
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v = bm.verts.new((cx + ox + rr * math.cos(a), cy + oy + rr * math.sin(a), z))
            v[lay_fh], v[lay_fs] = max(0.0, (z - z0) / h), phase
            ring.append(v)
        verts_rings.append(ring)
    tip = bm.verts.new((cx + lean[0], cy + lean[1], z0 + h))
    tip[lay_fh], tip[lay_fs] = 1.0, phase
    for k in range(seg):
        k2 = (k + 1) % seg
        bm.faces.new((bot, verts_rings[0][k2], verts_rings[0][k]))
        for a, b in zip(verts_rings[:-1], verts_rings[1:]):
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
        bm.faces.new((verts_rings[-1][k], verts_rings[-1][k2], tip))


def _layout(kind, P, rnd, width):
    """Tongue placements (local, unit = flame height): (x, y, h, r, lean)."""
    n = P["tongues"]
    out = []
    if kind == "hearth":
        w = (width or 1.2) / P["size"]
        for i in range(n):
            x = (i / max(1, n - 1) - 0.5) * w * 0.85 + rnd.uniform(-0.05, 0.05)
            mid = 1.0 - abs(x) / (w * 0.5) * 0.45
            out.append((x, rnd.uniform(-0.1, 0.1), mid * rnd.uniform(0.55, 1.0), P["rad"] * rnd.uniform(0.8, 1.25),
                        (rnd.uniform(-0.18, 0.18), rnd.uniform(-0.08, 0.08))))
        return out
    out.append((0.0, 0.0, 1.0, P["rad"] * 1.1, (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04))))
    for i in range(n - 1):
        a = 2 * math.pi * i / (n - 1) + rnd.uniform(-0.3, 0.3)
        d = P["spread"] * rnd.uniform(0.7, 1.05)
        x, y = d * math.cos(a), d * math.sin(a)
        out.append((x, y, rnd.uniform(0.4, 0.85), P["rad"] * rnd.uniform(0.65, 1.0),
                    (x * 0.45 + rnd.uniform(-0.06, 0.06), y * 0.45 + rnd.uniform(-0.06, 0.06))))
    return out


def _build_mesh(name, kind, P, seed, glow, coals, width):
    rnd = random.Random(seed * 7919 + 17)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lay_fh = bm.verts.layers.float.new("fh")
    lay_fs = bm.verts.layers.float.new("fs")
    lay_gl = bm.verts.layers.float.new("glow")
    seg = 8 if kind == "candle" else 10

    groups = []
    for (x, y, h, r, lean) in _layout(kind, P, rnd, width):
        ph = rnd.uniform(0, 10)
        n0 = len(bm.faces)
        _tongue(bm, lay_fh, lay_fs, x, y, h, r, lean, ph, seg=seg)
        groups.append((n0, len(bm.faces), 0))
        n0 = len(bm.faces)
        _tongue(bm, lay_fh, lay_fs, x + lean[0] * 0.15, y + lean[1] * 0.15, h * 0.58, r * 0.52,
                (lean[0] * 0.4, lean[1] * 0.4), ph + 0.37, seg=seg, rings=8)
        groups.append((n0, len(bm.faces), 1))
    if glow:
        n0 = len(bm.faces)
        res = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=P["glow"] * 0.5)
        for v in res["verts"]:
            v.co.z += 0.38
            v[lay_fh], v[lay_fs], v[lay_gl] = 0.0, 0.0, P["glow_str"]
        groups.append((n0, len(bm.faces), 2))
    if coals:
        n0 = len(bm.faces)
        if kind == "hearth":
            w = (width or 1.2) / P["size"]
            cr = (w * 0.5, 0.35)
        else:
            cr = (P["spread"] + P["rad"] * 1.3,) * 2
        res = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=6, radius=1.0)
        for v in res["verts"]:
            c = v.co.copy()
            bump = 1.0 + 0.18 * math.sin(c.x * 9.1 + seed) * math.cos(c.y * 7.3 + seed * 0.7)
            v.co = Vector((c.x * cr[0], c.y * cr[1], max(c.z, -0.2) * 0.14 * bump - 0.02))
            v[lay_fh], v[lay_fs] = 0.0, 0.0
        groups.append((n0, len(bm.faces), 3))
    bm.faces.ensure_lookup_table()
    for a, b, mi in groups:
        for i in range(a, b):
            bm.faces[i].material_index = mi
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


# ----------------------------------------------------------------------------- lights
def fire_light(name, coll, loc, energy, color=FIRE_COLOR, radius=0.1, seed=0, amount=0.22, shadow=False,
               jitter=0.02):
    """Point light with a fire flicker: slow breathing + fast flutter on the energy, small position jitter
    (shadows dance). Pure fcurve noise modifiers (no drivers). Returns the object."""
    ld = bpy.data.lights.new(name, "POINT")
    ld.use_shadow = shadow
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    if hasattr(ld, "use_soft_falloff"):
        ld.use_soft_falloff = True
    o = bpy.data.objects.new(name, ld)
    coll.objects.link(o)
    o.location = loc
    ld.keyframe_insert("energy", frame=1)
    fcs = _fcurves(ld)
    for fc in fcs:
        if fc.data_path == "energy":
            for sc_, st_, ph in ((9.0, 0.6, 0.0), (1.6, 0.4, 3.3)):
                mod = fc.modifiers.new("NOISE")
                mod.scale = sc_
                mod.strength = energy * amount * st_ * 2.0
                mod.phase = seed * 7.31 + ph
                mod.depth = 1
    if jitter > 0:
        o.keyframe_insert("location", frame=1)
        for fc in _fcurves(o):
            if fc.data_path == "location":
                mod = fc.modifiers.new("NOISE")
                mod.scale = 3.0
                mod.strength = jitter * (2.0 if fc.array_index < 2 else 1.0)
                mod.phase = seed * 3.1 + fc.array_index * 11.0
    return o


def _fcurves(idb):
    try:
        from env_tools import fcurves_of
        return fcurves_of(idb)
    except Exception:
        ad = idb.animation_data
        act = ad.action if ad else None
        if act is None:
            return []
        if hasattr(act, "fcurves"):
            return list(act.fcurves)
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out


# ----------------------------------------------------------------------------- public API
def make_flame(name, location, size=None, kind="candle", seed=0, light=True, parent=None, coll=None,
               light_coll=None, embers=None, glow=True, coals=None, width=None, energy=None,
               light_color=FIRE_COLOR, shadow=False, speed=None, light_offset=None):
    """Build one animated painted fire.

    name, location (base of the flame, world), size = flame height in metres (default per kind),
    kind in candle | torch | brazier | hearth, seed (variation + animation phase), width (hearth row length,
    metres), embers (count, default per kind), glow (soft halo), coals (glowing bed, default brazier/hearth),
    light (add a flickering point light ~0.45 x size above the base; energy / light_color / shadow),
    parent (object: flame + light are parented keeping their world position), coll / light_coll
    (collections; default the scene collection; put flames in an ink-excluded collection).
    Returns dict(flame=obj, light=obj | None)."""
    P = dict(KINDS[kind])
    if size:
        P["size"] = size
    if speed:
        P["speed"] = speed
    coll = coll or bpy.context.scene.collection
    light_coll = light_coll or coll
    M = materials()
    coals = P["coals"] if coals is None else coals
    me = _build_mesh(name, kind, P, seed, glow, coals, width)
    for k in ("outer", "core", "glow", "coals"):
        me.materials.append(M[k])
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.location = location
    o.scale = (P["size"],) * 3
    o.visible_shadow = False
    for attr in ("visible_volume_scatter",):
        if hasattr(o, attr):
            setattr(o, attr, False)
    ng = _gn_group()
    mod = o.modifiers.new("FX_Fire", "NODES")
    mod.node_group = ng
    ne = P["embers"] if embers is None else embers
    _set_mod_inputs(mod, ng, {"Speed": float(P["speed"]), "Amp": float(P["amp"]), "Seed": float(seed % 97),
                              "Ember Rise": float(P["ember_rise"]), "Ember Spread": float(P["spread"] + 0.15),
                              "Ember Size": 0.022 if kind != "candle" else 0.01, "Embers": int(ne),
                              "Ember Material": M["ember"]})
    L = None
    if light:
        lo = Vector(location) + Vector((0, 0, P["size"] * 0.45)) + Vector(light_offset or (0, 0, 0))
        L = fire_light(name + "_Light", light_coll, tuple(lo), energy if energy is not None else P["energy"],
                       color=light_color, radius=P["light_r"], seed=seed, shadow=shadow,
                       jitter=0.0 if kind == "candle" else P["size"] * 0.04)
    if parent is not None:
        for ob in (o, L):
            if ob is None:
                continue
            ob.parent = parent          # keep the world placement (basis stays the world transform)
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return {"flame": o, "light": L}
