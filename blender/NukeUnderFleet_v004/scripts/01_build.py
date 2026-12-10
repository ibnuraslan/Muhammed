"""NukeUnderFleet v004 stage A (from scratch): lagoon, fleet, LSM-60, the bomb, three sailors, the FX rigs, the look.
blender -b --python 01_build.py -- <models_dir> <hdri.hdr> <out.blend>

Layout (metres, Z up, water at z=0):
  GZ        ground zero (0,0). LSM-60 sits on it, bow +X. The bomb caisson hangs 27 m (90 ft) below it on a cable
            from a davit boom over LSM-60's starboard side (y=-7.2).
  FLEET     battleship BB_A (220, 150), destroyer DD_A (-170, 190), cruiser CA_A (330, -230),
            battleship BB_B (-330, -300), carrier CV_A (-520, 330), destroyer DD_B (520, 120), cruiser CA_B (60, -480).
  ATOLL     a ring of low sand islands with palms at radius 2.6-4.5 km; a nearer islet at (-1500, 1900).
  SEABED    z=-55 (sand, seen only from under water).
  FX        everything is driven by keyed empties / keyed node values (retime-safe; nothing reads Scene Time)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
MOD, HDRI, OUT = os.path.abspath(a[0]), os.path.abspath(a[1]), os.path.abspath(a[2])
random.seed(1946)
R_ = math.radians
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2530
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_ENV, C_SHIP, C_LSM, C_FX, C_CHAR, C_PROP = col("ENV"), col("FLEET"), col("LSM60"), col("FX"), col("CHAR"), col("PROPS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def mesh_obj(name, bm, c, mat_=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if mat_: me.materials.append(mat_)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o
def empty(name, loc=(0, 0, 0), c=None, typ='PLAIN_AXES', size=1.0):
    e = bpy.data.objects.new(name, None); e.empty_display_type = typ; e.empty_display_size = size
    e.location = loc; (c or C_FX).objects.link(e); return e
def nodes_clear(m):
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    return nt, nt.nodes["Material Output"]

# ================================================================== UNDER-WATER FOG (shader group, no volumes)
# points below the water line, seen from a camera that is itself under water, fade to the deep-blue fog colour by
# view distance. Above water this does nothing (the water surface is opaque from above).
FOG_COL = (0.0, 0.06, 0.22)
def fog_group():
    g = bpy.data.node_groups.get("UWFog")
    if g: return g
    g = bpy.data.node_groups.new("UWFog", 'ShaderNodeTree')
    g.interface.new_socket("Shader", in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket("Shader", in_out='OUTPUT', socket_type='NodeSocketShader')
    N, L = g.nodes, g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ")
    cam = N.new("ShaderNodeCameraData")
    below = N.new("ShaderNodeMath"); below.operation = 'LESS_THAN'; below.inputs[1].default_value = 0.05
    L.new(geo.outputs["Position"], sep.inputs[0]); L.new(sep.outputs["Z"], below.inputs[0])
    # fog = 1 - exp(-d / 34)
    dv = N.new("ShaderNodeMath"); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = -22.0
    L.new(cam.outputs["View Distance"], dv.inputs[0])
    ex = N.new("ShaderNodeMath"); ex.operation = 'EXPONENT'; L.new(dv.outputs[0], ex.inputs[0])
    om = N.new("ShaderNodeMath"); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; L.new(ex.outputs[0], om.inputs[1])
    # depth darkening: deeper points get a darker fog
    dz = N.new("ShaderNodeMapRange"); dz.inputs["From Min"].default_value = 0.0; dz.inputs["From Max"].default_value = -60.0
    dz.inputs["To Min"].default_value = 0.0; dz.inputs["To Max"].default_value = 1.0
    L.new(sep.outputs["Z"], dz.inputs["Value"])
    fc = N.new("ShaderNodeMix"); fc.data_type = 'RGBA'; fc.inputs["A"].default_value = (0.0, 0.26, 0.55, 1); fc.inputs["B"].default_value = (*FOG_COL, 1)
    L.new(dz.outputs[0], fc.inputs["Factor"])
    em = N.new("ShaderNodeEmission"); L.new(fc.outputs["Result"], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    fac = N.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'
    L.new(below.outputs[0], fac.inputs[0]); L.new(om.outputs[0], fac.inputs[1])
    mx = N.new("ShaderNodeMixShader"); L.new(fac.outputs[0], mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], go.inputs[0])
    return g
def add_fog(m):
    """wrap a material's surface output in the under-water fog"""
    nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    if not out.inputs["Surface"].links: return m
    src = out.inputs["Surface"].links[0].from_socket
    if src.node.type == 'GROUP' and src.node.node_tree and src.node.node_tree.name == "UWFog": return m
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = fog_group()
    nt.links.new(src, gn.inputs[0]); nt.links.new(gn.outputs[0], out.inputs["Surface"])
    return m

# ================================================================== WORLD (sky above, deep ocean below)
w = bpy.data.worlds.new("W_Lagoon"); sc.world = w; w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
wo = nt.nodes["World Output"]
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.abspath(HDRI))
tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, 0, R_(150))
nt.links.new(tcw.outputs["Generated"], mpw.inputs[0]); nt.links.new(mpw.outputs[0], env.inputs[0])
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35; hs.inputs["Value"].default_value = 1.0
nt.links.new(env.outputs[0], hs.inputs["Color"])
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0; nt.links.new(hs.outputs[0], bg.inputs[0])
sepw = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcw.outputs["Generated"], sepw.inputs[0])
lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = -0.02; nt.links.new(sepw.outputs["Z"], lt.inputs[0])
bgd = nt.nodes.new("ShaderNodeBackground"); bgd.inputs["Color"].default_value = (*FOG_COL, 1); bgd.inputs["Strength"].default_value = 1.0
mxw = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lt.outputs[0], mxw.inputs[0]); nt.links.new(bg.outputs[0], mxw.inputs[1]); nt.links.new(bgd.outputs[0], mxw.inputs[2])
# the sky tint key (day -> late-afternoon in the aftermath): a keyed multiply colour
skt = nt.nodes.new("ShaderNodeMix"); skt.data_type = 'RGBA'; skt.blend_type = 'MULTIPLY'; skt.name = "SKY_TINT"
skt.inputs["Factor"].default_value = 0.0; skt.inputs["B"].default_value = (1.0, 0.80, 0.58, 1)
nt.links.new(hs.outputs[0], skt.inputs["A"]); nt.links.new(skt.outputs["Result"], bg.inputs[0])
nt.links.new(mxw.outputs[0], wo.inputs["Surface"])

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); C_ENV.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = R_(1.5); sun.data.color = (1.0, 0.95, 0.86)
sun.rotation_euler = (R_(38), R_(0), R_(-35))
rim = bpy.data.objects.new("RimSun", bpy.data.lights.new("RimSun", 'SUN')); C_ENV.objects.link(rim)
rim.data.energy = 1.6; rim.data.angle = R_(3); rim.data.color = (0.75, 0.88, 1.0); rim.rotation_euler = (R_(62), R_(0), R_(150))
rim.data.use_shadow = True

# ================================================================== WATER (radial mesh, dense at GZ; GN waves + ring)
def radial_water(name, r0=0.35, ratio=1.026, rmax=40000.0, seg=1024):
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0)); rings = []; r = r0
    while r < rmax:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)])
        r *= ratio
    for i in range(seg):
        bm.faces.new((c, rings[0][i], rings[0][(i + 1) % seg]))
    for k in range(len(rings) - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(seg):
            bm.faces.new((A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]))
    print("WATER rings", len(rings), "verts", len(bm.verts))
    return bm
WATER = mesh_obj("Water", radial_water("Water"), C_ENV)
for p in WATER.data.polygons: p.use_smooth = True
WATER.visible_shadow = False

# FX driver empties (all keyed in stage B; GN and shaders read them, so a VO retime moves every event with them)
FX_T = empty("FX_Time")          # location.x = seconds of idle wave motion (keyed linear)
FX_RING = empty("FX_Ring")       # location: x = ring-wave radius, y = amplitude, z = width
FX_DOME = empty("FX_Dome")       # scale: x = dome radius, z = dome height
FX_COL = empty("FX_Column")      # scale: x = column radius, z = column height; location.z = 0
FX_CAP = empty("FX_Cap")         # location.z = cap height, scale = cap radius
FX_SURGE = empty("FX_Surge")     # scale.x = base-surge radius, scale.z = surge height; location.x = greenness
FX_SPRAY = empty("FX_Spray")     # scale.x = spray-jet length, location.x = opacity
FX_FALL = empty("FX_Fall")       # location.x = 0..1 how far the column has collapsed
FX_RINGS = empty("FX_Rings")     # location: x = settle-ring radius, y = amplitude (the ending)

def gn_water():
    g = bpy.data.node_groups.new("GN_Water", 'GeometryNodeTree')
    g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    pos = N.new("GeometryNodeInputPosition"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    def obj_loc(o):
        oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = o; oi.transform_space = 'ORIGINAL'
        s = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Location"], s.inputs[0])
        s2 = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Scale"], s2.inputs[0])
        return s, s2
    tL, _ = obj_loc(FX_T); rL, _ = obj_loc(FX_RING); sL, _ = obj_loc(FX_RINGS); _, dS = obj_loc(FX_DOME)
    def M(op, a_, b_=None, c_=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    # radius from GZ
    r = M('SQRT', M('ADD', M('MULTIPLY', sep.outputs["X"], sep.outputs["X"]), M('MULTIPLY', sep.outputs["Y"], sep.outputs["Y"])))
    t = tL.outputs["X"]
    # idle swell: three directional sines (amplitude ~0.25 m) + small noise chop
    def swell(kx, ky, w_, amp):
        ph = M('SUBTRACT', M('ADD', M('MULTIPLY', sep.outputs["X"], kx), M('MULTIPLY', sep.outputs["Y"], ky)), M('MULTIPLY', t, w_))
        return M('MULTIPLY', M('SINE', ph), amp)
    z = M('ADD', M('ADD', swell(0.11, 0.05, 1.1, 0.16), swell(-0.04, 0.13, 1.3, 0.11)), swell(0.21, -0.17, 2.0, 0.05))
    # ring wave: A * exp(-((r-R)/w)^2) * cos((r-R)*2pi/(1.6w))
    d = M('SUBTRACT', r, rL.outputs["X"])
    q = M('DIVIDE', d, M('MAXIMUM', rL.outputs["Z"], 0.5))
    env_ = M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -1.0))
    cs = M('COSINE', M('MULTIPLY', q, 3.9))
    ring = M('MULTIPLY', M('MULTIPLY', env_, cs), rL.outputs["Y"])
    # ending: settling concentric ripples (radius sL.x, amp sL.y), a train of 4 rings behind the front
    d2 = M('SUBTRACT', r, sL.outputs["X"])
    env2 = M('MULTIPLY', M('LESS_THAN', d2, 0.0), M('EXPONENT', M('MULTIPLY', M('MINIMUM', d2, 0.0), 0.0035)))
    rip = M('MULTIPLY', M('MULTIPLY', env2, M('SINE', M('MULTIPLY', d2, 0.3))), sL.outputs["Y"])
    # under the dome base the water rises with the dome (keeps the dome seated, no gap)
    dr = M('MAXIMUM', dS.outputs["X"], 0.001)
    under = M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', 1.0, M('DIVIDE', r, M('MULTIPLY', dr, 1.25))), 0.0), M('MULTIPLY', dS.outputs["Z"], 0.0))
    zt = M('ADD', M('ADD', M('ADD', z, ring), rip), under)
    off = N.new("ShaderNodeCombineXYZ"); L.new(zt, off.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition"); L.new(gi.outputs[0], sp.inputs["Geometry"]); L.new(off.outputs[0], sp.inputs["Offset"])
    crest = M('ADD', M('DIVIDE', ring, M('MAXIMUM', rL.outputs["Y"], 0.5)), M('DIVIDE', rip, M('MAXIMUM', sL.outputs["Y"], 0.05)))
    st = N.new("GeometryNodeStoreNamedAttribute"); st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs["Name"].default_value = "crest"
    L.new(sp.outputs[0], st.inputs["Geometry"]); L.new(crest, st.inputs["Value"])
    L.new(st.outputs[0], go.inputs[0])
    return g
gm = WATER.modifiers.new("GN_Water", 'NODES'); gm.node_group = gn_water()

def water_mat():
    m = bpy.data.materials.new("M_Water"); m.use_nodes = True
    nt, out = nodes_clear(m); N, L = nt.nodes, nt.links
    p = N.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.3; p.inputs["IOR"].default_value = 1.33
    p.inputs["Coat Weight"].default_value = 0.0
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    vl = N.new("ShaderNodeVectorMath"); vl.operation = 'LENGTH'
    cxy = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs["X"], cxy.inputs["X"]); L.new(sep.outputs["Y"], cxy.inputs["Y"]); L.new(cxy.outputs[0], vl.inputs[0])
    # lagoon colour: deep teal-blue in the lagoon, bright turquoise shallows toward the islands (r 2.2-2.8 km)
    cr = N.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.002, 0.07, 0.26, 1)
    E[1].position = 0.30; E[1].color = (0.004, 0.12, 0.33, 1)
    e = E.new(0.42); e.color = (0.02, 0.38, 0.50, 1)
    e = E.new(0.50); e.color = (0.05, 0.50, 0.58, 1)
    e = E.new(0.77); e.color = (0.03, 0.40, 0.52, 1)
    e = E.new(0.92); e.color = (0.004, 0.10, 0.30, 1)   # past the reef (r > 4.6 km): open ocean, deep blue to the horizon
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 6000.0
    L.new(vl.outputs["Value"], mr.inputs["Value"]); L.new(mr.outputs[0], cr.inputs[0])
    # contamination tint (sickly green), keyed in stage B through this node's factor
    gt = N.new("ShaderNodeMix"); gt.data_type = 'RGBA'; gt.name = "GREEN_TINT"; gt.inputs["Factor"].default_value = 0.0
    gt.inputs["B"].default_value = (0.10, 0.42, 0.06, 1); L.new(cr.outputs["Color"], gt.inputs["A"])
    L.new(gt.outputs["Result"], p.inputs["Base Color"])
    # small-scale ripple bump
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 6.0
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.4
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.08
    # the shock "slick": a dark ring racing out at detonation (radius keyed on node SLICK_R, strength on SLICK_A)
    sr = N.new("ShaderNodeValue"); sr.name = "SLICK_R"; sr.outputs[0].default_value = 0.0
    sa = N.new("ShaderNodeValue"); sa.name = "SLICK_A"; sa.outputs[0].default_value = 0.0
    d = N.new("ShaderNodeMath"); d.operation = 'SUBTRACT'; L.new(vl.outputs["Value"], d.inputs[0]); L.new(sr.outputs[0], d.inputs[1])
    ab = N.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; L.new(d.outputs[0], ab.inputs[0])
    sm = N.new("ShaderNodeMapRange"); sm.inputs["From Min"].default_value = 0.0; sm.inputs["From Max"].default_value = 9.0
    sm.inputs["To Min"].default_value = 1.0; sm.inputs["To Max"].default_value = 0.0; L.new(ab.outputs[0], sm.inputs["Value"])
    inn = N.new("ShaderNodeMath"); inn.operation = 'LESS_THAN'; L.new(vl.outputs["Value"], inn.inputs[0]); L.new(sr.outputs[0], inn.inputs[1])
    inn2 = N.new("ShaderNodeMath"); inn2.operation = 'MULTIPLY'; inn2.inputs[1].default_value = 0.55; L.new(inn.outputs[0], inn2.inputs[0])
    mxs = N.new("ShaderNodeMath"); mxs.operation = 'MAXIMUM'; L.new(sm.outputs[0], mxs.inputs[0]); L.new(inn2.outputs[0], mxs.inputs[1])
    sk = N.new("ShaderNodeMath"); sk.operation = 'MULTIPLY'; L.new(mxs.outputs[0], sk.inputs[0]); L.new(sa.outputs[0], sk.inputs[1])
    # the flash glow under the surface (radius ~ 60 m around GZ), strength keyed on FLASH
    fl = N.new("ShaderNodeValue"); fl.name = "FLASH"; fl.outputs[0].default_value = 0.0
    fr = N.new("ShaderNodeMapRange"); fr.inputs["From Min"].default_value = 0.0; fr.inputs["From Max"].default_value = 90.0
    fr.inputs["To Min"].default_value = 1.0; fr.inputs["To Max"].default_value = 0.0; L.new(vl.outputs["Value"], fr.inputs["Value"])
    fe = N.new("ShaderNodeMath"); fe.operation = 'MULTIPLY'; L.new(fr.outputs[0], fe.inputs[0]); L.new(fl.outputs[0], fe.inputs[1])
    p.inputs["Emission Color"].default_value = (0.75, 0.95, 1.0, 1); L.new(fe.outputs[0], p.inputs["Emission Strength"])
    # foam: white churn near GZ after the blast (radius FOAM_R, keyed), plus ring-wave crests via the slick ring
    fo = N.new("ShaderNodeValue"); fo.name = "FOAM_R"; fo.outputs[0].default_value = 0.0
    fdist = N.new("ShaderNodeMath"); fdist.operation = 'DIVIDE'; L.new(vl.outputs["Value"], fdist.inputs[0]); L.new(fo.outputs[0], fdist.inputs[1])
    fnz = N.new("ShaderNodeTexNoise"); fnz.inputs["Scale"].default_value = 0.3; fnz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], fnz.inputs["Vector"])
    fadd = N.new("ShaderNodeMath"); fadd.operation = 'ADD'; L.new(fdist.outputs[0], fadd.inputs[0]); L.new(fnz.outputs["Fac"], fadd.inputs[1])
    fstep = N.new("ShaderNodeMapRange"); fstep.inputs["From Min"].default_value = 1.2; fstep.inputs["From Max"].default_value = 1.0
    L.new(fadd.outputs[0], fstep.inputs["Value"])
    fpos = N.new("ShaderNodeMath"); fpos.operation = 'GREATER_THAN'; fpos.inputs[1].default_value = 0.5; L.new(fo.outputs[0], fpos.inputs[0])
    fmask0 = N.new("ShaderNodeMath"); fmask0.operation = 'MULTIPLY'; L.new(fstep.outputs[0], fmask0.inputs[0]); L.new(fpos.outputs[0], fmask0.inputs[1])
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "crest"
    cm = N.new("ShaderNodeMapRange"); cm.inputs["From Min"].default_value = 0.55; cm.inputs["From Max"].default_value = 0.95; L.new(at.outputs["Fac"], cm.inputs["Value"])
    # break the crest foam into streaks and patches (no clean white hoops)
    cnz = N.new("ShaderNodeTexNoise"); cnz.inputs["Scale"].default_value = 0.5; cnz.inputs["Detail"].default_value = 5
    cnz.inputs["Roughness"].default_value = 0.65; L.new(tc.outputs["Object"], cnz.inputs["Vector"])
    cnr = N.new("ShaderNodeMapRange"); cnr.inputs["From Min"].default_value = 0.42; cnr.inputs["From Max"].default_value = 0.62
    L.new(cnz.outputs["Fac"], cnr.inputs["Value"])
    cn2 = N.new("ShaderNodeMath"); cn2.operation = 'MULTIPLY'; L.new(cm.outputs[0], cn2.inputs[0]); L.new(cnr.outputs[0], cn2.inputs[1])
    cn3 = N.new("ShaderNodeMath"); cn3.operation = 'MULTIPLY'; cn3.inputs[1].default_value = 0.8; L.new(cn2.outputs[0], cn3.inputs[0])
    fmask = N.new("ShaderNodeMath"); fmask.operation = 'MAXIMUM'; fmask.use_clamp = True; L.new(fmask0.outputs[0], fmask.inputs[0]); L.new(cn3.outputs[0], fmask.inputs[1])
    foam = N.new("ShaderNodeBsdfDiffuse"); foam.inputs["Color"].default_value = (0.85, 0.92, 0.95, 1)
    dark = N.new("ShaderNodeBsdfDiffuse"); dark.inputs["Color"].default_value = (0.02, 0.06, 0.08, 1)
    m1 = N.new("ShaderNodeMixShader"); L.new(sk.outputs[0], m1.inputs[0]); L.new(p.outputs[0], m1.inputs[1]); L.new(dark.outputs[0], m1.inputs[2])
    m2 = N.new("ShaderNodeMixShader"); L.new(fmask.outputs[0], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(foam.outputs[0], m2.inputs[2])
    # from below (backfacing): the bright silvery-teal underside of the surface
    geo = N.new("ShaderNodeNewGeometry")
    und = N.new("ShaderNodeEmission"); und.inputs["Color"].default_value = (0.10, 0.55, 0.80, 1); und.inputs["Strength"].default_value = 1.2
    unz = N.new("ShaderNodeTexVoronoi"); unz.inputs["Scale"].default_value = 0.35; L.new(tc.outputs["Object"], unz.inputs["Vector"])
    unr = N.new("ShaderNodeMapRange"); unr.inputs["To Min"].default_value = 0.8; unr.inputs["To Max"].default_value = 1.8
    L.new(unz.outputs["Distance"], unr.inputs["Value"]); L.new(unr.outputs[0], und.inputs["Strength"])
    m3 = N.new("ShaderNodeMixShader"); L.new(geo.outputs["Backfacing"], m3.inputs[0]); L.new(m2.outputs[0], m3.inputs[1]); L.new(und.outputs[0], m3.inputs[2])
    L.new(m3.outputs[0], out.inputs["Surface"])
    return m
M_WATER = water_mat(); WATER.data.materials.append(M_WATER)

# seabed
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=700)
for v in bm.verts:
    v.co.z = -55 + 2.5 * math.sin(v.co.x * 0.03) * math.cos(v.co.y * 0.025)
M_SAND = mat("M_Seabed", (0.30, 0.38, 0.36), rough=0.9); add_fog(M_SAND)
SEABED = mesh_obj("Seabed", bm, C_ENV, M_SAND, smooth=True)

# ================================================================== ATOLL (low sand islands + palms on the horizon)
M_ISAND = mat("M_IslandSand", (0.95, 0.86, 0.62), rough=0.85)
M_IGRASS = mat("M_IslandGreen", (0.10, 0.42, 0.10), rough=0.8)
def islet(name, cx, cy, rx, ry, h, rot):
    bm = bmesh.new(); seg = 40; rings = []
    for k in range(1, 9):
        rr = k / 8.0
        rings.append([bm.verts.new((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)])
    c = bm.verts.new((0, 0, 0))
    for i in range(seg): bm.faces.new((c, rings[0][i], rings[0][(i + 1) % seg]))
    for k in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[k][i], rings[k + 1][i], rings[k + 1][(i + 1) % seg], rings[k][(i + 1) % seg]))
    for v in bm.verts:
        r = v.co.length
        wob = 1.0 + 0.12 * math.sin(math.atan2(v.co.y, v.co.x) * 3 + cx)
        v.co.z = h * max(0.0, 1 - (r / 0.8) ** 2) ** 0.6 - 2.0 * max(0.0, r - 0.8) / 0.2
        v.co.x *= rx * wob; v.co.y *= ry * wob
    o = mesh_obj(name, bm, C_ENV, M_ISAND, smooth=True)
    o.data.materials.append(M_IGRASS)
    for p in o.data.polygons:
        if p.center.z > h * 0.35: p.material_index = 1
    o.location = (cx, cy, 0); o.rotation_euler = (0, 0, rot)
    return o
ISLANDS = []
for k in range(26):
    ang = 2 * math.pi * k / 26 + random.uniform(-0.08, 0.08)
    if 0.55 < ang < 1.05: continue          # the lagoon entrance (open sea to the north-east)
    rr = random.uniform(2900, 4200)
    ISLANDS.append(islet("Islet%02d" % k, rr * math.cos(ang), rr * math.sin(ang), random.uniform(250, 520), random.uniform(60, 120), random.uniform(5, 8), ang + math.pi / 2))
ISLANDS.append(islet("IsletNear", -1500, 1900, 380, 120, 7, R_(-40)))


# ================================================================== imported models
def import_glb(path, name, c):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):        # no national flags or ensigns anywhere (director note 1)
        if o.type == 'MESH' and any(k in o.name.lower() for k in ("flag", "jp navy", "jp_navy", "ensign")):
            print("REMOVED flag mesh", o.name); new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        c.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob
def recenter(ob, length_axis, length, keel_z_frac=None, waterline=0.0):
    """scale to real length, bow +X, keel on z=-draft; returns the object (origin at hull centre on the waterline)"""
    bb = [Vector(c) for c in ob.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    return mn, mx

# palms (CC-BY, Arvid Klint): linked copies scattered over each islet's green crown
PALM = import_glb(os.path.join(MOD, "palm.glb"), "Palm", C_ENV)
_cs = [v.co for v in PALM.data.vertices]; _mnz = min(c.z for c in _cs)
PALM.data.transform(Matrix.Translation(Vector((0, 0, -_mnz))))
for m in PALM.data.materials:
    if m: tint(m, (1.15, 1.25, 1.1))
PALM.location = (0, 0, -500)
for isl in ISLANDS:
    tops = [isl.matrix_world @ p.center for p in isl.data.polygons if p.material_index == 1]
    random.shuffle(tops)
    for k, pt in enumerate(tops[:22]):
        pc = PALM.copy(); C_ENV.objects.link(pc)
        pc.location = pt - Vector((0, 0, 0.3)); pc.rotation_euler = (0, 0, random.uniform(0, 6.28)); s_ = random.uniform(0.8, 1.25); pc.scale = (s_, s_, s_)
PALM.hide_render = True; PALM.hide_viewport = True

# haze-grey navy paint with a black boot-top and red anti-fouling below the waterline (by object Z)
def navy_paint(name, base=(0.30, 0.34, 0.39), deck=(0.17, 0.19, 0.22), draft=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, out = nodes_clear(m); N, L = nt.nodes, nt.links
    p = N.new("ShaderNodeBsdfPrincipled"); p.inputs["Roughness"].default_value = 0.5; p.inputs["Metallic"].default_value = 0.15
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    geo = N.new("ShaderNodeNewGeometry"); nsp = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nsp.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'; E = cr.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.42, 0.07, 0.05, 1)
    E[1].position = 0.47; E[1].color = (0.02, 0.02, 0.025, 1)
    e = E.new(0.53); e.color = (*base, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -draft; mr.inputs["From Max"].default_value = draft
    L.new(sp.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs[0], cr.inputs[0])
    up = N.new("ShaderNodeMath"); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.8; L.new(nsp.outputs["Z"], up.inputs[0])
    mxc = N.new("ShaderNodeMix"); mxc.data_type = 'RGBA'; L.new(up.outputs[0], mxc.inputs["Factor"]); L.new(cr.outputs["Color"], mxc.inputs["A"])
    mxc.inputs["B"].default_value = (*deck, 1)
    # contamination glow (keyed per ship material in stage B) and rust/scorch (keyed)
    gt = N.new("ShaderNodeMix"); gt.data_type = 'RGBA'; gt.name = "GREEN_TINT"; gt.inputs["Factor"].default_value = 0.0
    gt.inputs["B"].default_value = (0.30, 0.42, 0.16, 1); L.new(mxc.outputs["Result"], gt.inputs["A"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    gm_ = N.new("ShaderNodeMath"); gm_.operation = 'MULTIPLY'; L.new(nz.outputs["Fac"], gm_.inputs[0])
    gv = N.new("ShaderNodeValue"); gv.name = "GREEN"; gv.outputs[0].default_value = 0.0; L.new(gv.outputs[0], gm_.inputs[1])
    L.new(gm_.outputs[0], gt.inputs["Factor"])
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 0.35; br.offset = 0.5
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 0.6; br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.93, 0.93, 0.93, 1); br.inputs["Mortar"].default_value = (0.62, 0.62, 0.62, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    mn_ = N.new("ShaderNodeTexNoise"); mn_.inputs["Scale"].default_value = 0.15; mn_.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], mn_.inputs["Vector"])
    mr2 = N.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value = 0.88; mr2.inputs["To Max"].default_value = 1.08; L.new(mn_.outputs["Fac"], mr2.inputs["Value"])
    pm = N.new("ShaderNodeMix"); pm.data_type = 'RGBA'; pm.blend_type = 'MULTIPLY'; pm.inputs["Factor"].default_value = 1.0
    L.new(gt.outputs["Result"], pm.inputs["A"]); L.new(br.outputs["Color"], pm.inputs["B"])
    pm2 = N.new("ShaderNodeMix"); pm2.data_type = 'RGBA'; pm2.blend_type = 'MULTIPLY'; pm2.inputs["Factor"].default_value = 1.0
    L.new(pm.outputs["Result"], pm2.inputs["A"]); L.new(mr2.outputs[0], pm2.inputs["B"])
    L.new(pm2.outputs["Result"], p.inputs["Base Color"])
    bpn = N.new("ShaderNodeBump"); bpn.inputs["Strength"].default_value = 0.3; bpn.inputs["Distance"].default_value = 0.02
    L.new(br.outputs["Fac"], bpn.inputs["Height"]); L.new(bpn.outputs[0], p.inputs["Normal"])
    p.inputs["Emission Color"].default_value = (0.45, 0.85, 0.30, 1)
    ge = N.new("ShaderNodeMath"); ge.operation = 'MULTIPLY'; ge.inputs[1].default_value = 0.18; L.new(gm_.outputs[0], ge.inputs[0])
    gq = N.new("ShaderNodeMath"); gq.operation = 'MULTIPLY'; L.new(ge.outputs[0], gq.inputs[0]); L.new(gm_.outputs[0], gq.inputs[1])
    L.new(gq.outputs[0], p.inputs["Emission Strength"])
    L.new(p.outputs[0], out.inputs["Surface"])
    return m

SHIPS = {}
def place_ship(name, glb, real_len, loc, heading, draft, paint, flags_off=(), keep_tex=False, up_axis=None):
    ob = import_glb(os.path.join(MOD, glb), name, C_SHIP)
    def vbb():
        cs = [v.co for v in ob.data.vertices]
        return Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))), Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
    mn, mx = vbb(); size = mx - mn
    if size.y > size.x:
        ob.data.transform(Matrix.Rotation(R_(-90), 4, 'Z'))
    mn, mx = vbb()
    s = real_len / (mx.x - mn.x)
    cen = (mn + mx) / 2
    ob.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(Vector((-cen.x, -cen.y, -mn.z))))
    ob.data.transform(Matrix.Translation(Vector((0, 0, -draft))))
    if not keep_tex:
        ob.data.materials.clear(); ob.data.materials.append(paint)
    ob.location = Vector(loc); ob.rotation_euler = (0, 0, R_(heading))
    for p in ob.data.polygons: p.use_smooth = False
    SHIPS[name] = ob
    print("SHIP", name, "len", real_len, "height", round((mx.z - mn.z) * s, 1))
    return ob
M_NAVY = navy_paint("M_Navy_A"); M_NAVY2 = navy_paint("M_Navy_B", base=(0.33, 0.37, 0.42)); M_NAVY3 = navy_paint("M_Navy_C", base=(0.26, 0.30, 0.36))
M_NAVY4 = navy_paint("M_Navy_D"); M_NAVY5 = navy_paint("M_Navy_E", base=(0.31, 0.35, 0.40))
BB_A = place_ship("BB_A", "nc.glb", 175.0, (230, 150, 0), 28, 7.5, M_NAVY)
DD_A = place_ship("DD_A", "samidare.glb", 106.0, (-170, 195, 0), -40, 3.6, M_NAVY2)
CA_A = place_ship("CA_A", "cleveland.glb", 186.0, (360, -230, 0), 165, 6.5, M_NAVY3)
BB_B = place_ship("BB_B", "sdakota.glb", 180.0, (-380, -300, 0), 200, 8.0, M_NAVY4)
CV_A = place_ship("CV_A", "enterprise.glb", 262.0, (-560, 330, 0), -20, 7.0, M_NAVY5)
def flight_deck(m):
    nt = m.node_tree; N, L = nt.nodes, nt.links
    pm2 = [n for n in N if n.type == 'MIX' and n.blend_type == 'MULTIPLY' and n.inputs["A"].links and n.inputs["A"].links[0].from_node.blend_type == 'MULTIPLY'][0]
    tc = [n for n in N if n.type == 'TEX_COORD'][0]
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    geo = N.new("ShaderNodeNewGeometry"); ns = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], ns.inputs[0])
    up = N.new("ShaderNodeMath"); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.85; L.new(ns.outputs["Z"], up.inputs[0])
    hi = N.new("ShaderNodeMath"); hi.operation = 'GREATER_THAN'; hi.inputs[1].default_value = 10.0; L.new(sp.outputs["Z"], hi.inputs[0])
    dk = N.new("ShaderNodeMath"); dk.operation = 'MULTIPLY'; L.new(up.outputs[0], dk.inputs[0]); L.new(hi.outputs[0], dk.inputs[1])
    pl = N.new("ShaderNodeTexBrick"); pl.inputs["Scale"].default_value = 0.6; pl.inputs["Brick Width"].default_value = 2.5; pl.inputs["Row Height"].default_value = 0.18
    pl.inputs["Color1"].default_value = (0.22, 0.20, 0.17, 1); pl.inputs["Color2"].default_value = (0.19, 0.17, 0.15, 1); pl.inputs["Mortar"].default_value = (0.12, 0.11, 0.10, 1)
    pl.inputs["Mortar Size"].default_value = 0.01; L.new(tc.outputs["Object"], pl.inputs["Vector"])
    ay = N.new("ShaderNodeMath"); ay.operation = 'ABSOLUTE'; L.new(sp.outputs["Y"], ay.inputs[0])
    cl = N.new("ShaderNodeMath"); cl.operation = 'LESS_THAN'; cl.inputs[1].default_value = 0.45; L.new(ay.outputs[0], cl.inputs[0])
    dash = N.new("ShaderNodeMath"); dash.operation = 'PINGPONG'; dash.inputs[1].default_value = 6.0; L.new(sp.outputs["X"], dash.inputs[0])
    dsh = N.new("ShaderNodeMath"); dsh.operation = 'GREATER_THAN'; dsh.inputs[1].default_value = 2.5; L.new(dash.outputs[0], dsh.inputs[0])
    cl2 = N.new("ShaderNodeMath"); cl2.operation = 'MULTIPLY'; L.new(cl.outputs[0], cl2.inputs[0]); L.new(dsh.outputs[0], cl2.inputs[1])
    mxd = N.new("ShaderNodeMix"); mxd.data_type = 'RGBA'; L.new(cl2.outputs[0], mxd.inputs["Factor"]); L.new(pl.outputs["Color"], mxd.inputs["A"])
    mxd.inputs["B"].default_value = (0.85, 0.85, 0.80, 1)
    fin = N.new("ShaderNodeMix"); fin.data_type = 'RGBA'; L.new(dk.outputs[0], fin.inputs["Factor"]); L.new(pm2.outputs["Result"], fin.inputs["A"]); L.new(mxd.outputs["Result"], fin.inputs["B"])
    pr = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]; L.new(fin.outputs["Result"], pr.inputs["Base Color"])
M_CV = M_NAVY5.copy(); M_CV.name = "M_Navy_CV"; CV_A.data.materials[0] = M_CV; flight_deck(M_CV)
DD_B = place_ship("DD_B", "samidare.glb", 106.0, (560, 120, 0), 75, 3.6, M_NAVY2)
CA_B = place_ship("CA_B", "cleveland.glb", 186.0, (80, -520, 0), 10, 6.5, M_NAVY)
# the Samidare carries a foreign ensign and markings in its textures: it is repainted, and any flag geometry is removed
for nm in ("DD_A", "DD_B"):
    ob = SHIPS[nm]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bb_ = [v.co for v in bm.verts]; zmax = max(c.z for c in bb_)
    bm.free()

# ================================================================== LSM-60 (built from parts so it can come apart)
L_LEN, L_HB = 62.0, 5.2
def half_breadth(x):
    if x > 17.0: return L_HB - 0.010 * (x - 17.0) ** 2
    if x < -27.0: return L_HB - 0.05 * (-27.0 - x) ** 2
    return L_HB
def bottom_z(x):
    if x > 23.0: return -2.1 + (x - 23.0) ** 1.5 * 0.08
    if x < -26.0: return -2.1 + (-26.0 - x) * 0.18
    return -2.1
DECK_Z, WELL_Z = 3.0, 0.9
def floor_z(x): return WELL_Z if -17.0 < x < 21.0 else DECK_Z - 0.05
def hull_profile(x):
    B = half_breadth(x); zb = bottom_z(x); fz = floor_z(x); wall = 0.35
    half = [(0.0, zb), (B - 1.0, zb), (B - 0.45, zb + 0.15), (B - 0.12, zb + 0.6), (B, zb + 1.4), (B, DECK_Z + 0.15),
            (B - wall, DECK_Z + 0.15), (B - wall, fz), (0.0, fz)]
    return half
def loft_section(name, x0, x1, n, mat_):
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    bm = bmesh.new(); rings = []
    for x in xs:
        h = hull_profile(x)
        loop = [Vector((x, y, z)) for y, z in h] + [Vector((x, -y, z)) for y, z in reversed(h[1:-1])]
        rings.append([bm.verts.new(c) for c in loop])
    m = len(rings[0])
    for k in range(len(rings) - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(m):
            bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = mesh_obj(name, bm, C_LSM, mat_)
    return o
M_LSM = navy_paint("M_LSM", base=(0.34, 0.39, 0.45), deck=(0.20, 0.23, 0.27), draft=2.6); add_fog(M_LSM)
M_LSMD = mat("M_LSM_Dark", (0.12, 0.13, 0.15), rough=0.5, metal=0.3)
M_WHITE = mat("M_HullNumber", (0.92, 0.92, 0.90), rough=0.4)
LSM = empty("LSM60", (0, 0, 0), C_LSM, 'ARROWS', 6)
LSM_PARTS = []
for nm, x0, x1 in (("LSM_Stern", -31.0, -17.0), ("LSM_MidA", -17.0, -4.0), ("LSM_MidB", -4.0, 9.0), ("LSM_MidC", 9.0, 21.0), ("LSM_Bow", 21.0, 31.0)):
    o = loft_section(nm, x0, x1, max(4, int((x1 - x0) / 0.8)), M_LSM); o.parent = LSM; LSM_PARTS.append(o)
    # bulkhead plates at the well ends so the open well reads as a ship
def box(name, cx, cy, cz, sx, sy, sz, m, parent=None, bevel=0.05):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    o = mesh_obj(name, bm, C_LSM, m); o.location = (cx, cy, cz)
    if bevel > 0:
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = bevel; bv.segments = 2
    if parent: o.parent = parent
    return o
def cyl(name, cx, cy, z0, r, h, m, parent=None, seg=32, cap=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=h)
    for v in bm.verts: v.co.z += h / 2
    o = mesh_obj(name, bm, C_LSM, m, smooth=True); o.location = (cx, cy, z0)
    if parent: o.parent = parent
    return o
# the round conning tower (LSM signature) on the starboard side, with its pilot house and open bridge
TOWER = cyl("LSM_Tower", -6.0, -2.9, DECK_Z - 2.2, 2.4, 8.6, M_LSM, LSM, seg=48); LSM_PARTS.append(TOWER)
box("LSM_PilotHouse", -6.0, -2.9, DECK_Z + 7.4, 3.4, 3.2, 1.6, M_LSM, TOWER).parent = TOWER
PH = TOWER.children[0]; PH.location = (0, 0, 9.6 - 0.8 + 0.8)
for i in range(5):
    w_ = box("LSM_Window%d" % i, -0.9 + i * 0.45 - 0.0, 1.62, 0.25, 0.34, 0.04, 0.32, M_LSMD, PH, bevel=0.0)
# rails round the bridge top
MAST = cyl("LSM_Mast", -4.6, -2.9, DECK_Z + 8.0, 0.16, 11.0, M_LSM, LSM, seg=12); LSM_PARTS.append(MAST)
box("LSM_Yard", 0, 0, 8.6, 0.18, 5.0, 0.16, M_LSM, MAST, bevel=0.0).parent = MAST
MAST.children[0].location = (0, 0, 8.6)
# stern deckhouse and the bow gun tub
DH = box("LSM_Deckhouse", -24.0, 0.0, DECK_Z + 1.2, 7.0, 7.4, 2.4, M_LSM, LSM, bevel=0.12); LSM_PARTS.append(DH)
GT = cyl("LSM_GunTub", 25.5, 0.0, DECK_Z, 1.6, 1.15, M_LSM, LSM, seg=32); LSM_PARTS.append(GT)
for s_ in (-0.22, 0.22):
    b_ = cyl("LSM_Barrel", 0.0, s_, 1.25, 0.07, 3.0, M_LSMD, GT, seg=10)
    b_.rotation_euler = (0, R_(78), 0)
# the bow doors (two leaves with a seam) on the blunt bow
for s_ in (-1, 1):
    d_ = box("LSM_BowDoor", 30.95, s_ * 1.35, 0.9, 0.14, 2.6, 3.6, M_LSM, LSM, bevel=0.06)
    LSM_PARTS.append(d_)
# railings (posts + two rails) along both gunwales of the well
M_RAIL = mat("M_Rail", (0.30, 0.34, 0.39), rough=0.45, metal=0.3)
def rail_run(name, pts, h=1.0, post_every=2.0, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.03; cu.bevel_resolution = 2
    for dz in (h * 0.5, h):
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2] + dz, 1)
    total = 0.0
    for i in range(len(pts) - 1):
        a_, b_ = Vector(pts[i]), Vector(pts[i + 1]); L_ = (b_ - a_).length; n = max(1, int(L_ / post_every))
        for k in range(n + 1):
            p = a_.lerp(b_, k / n); sp = cu.splines.new('POLY'); sp.points.add(1)
            sp.points[0].co = (p.x, p.y, p.z, 1); sp.points[1].co = (p.x, p.y, p.z + h, 1)
    o = bpy.data.objects.new(name, cu); C_LSM.objects.link(o); cu.materials.append(M_RAIL)
    if parent: o.parent = parent
    return o
for nm, x0, x1 in (("LSM_Stern", -31.0, -17.0), ("LSM_MidA", -17.0, -4.0), ("LSM_MidB", -4.0, 9.0), ("LSM_MidC", 9.0, 21.0), ("LSM_Bow", 21.0, 30.5)):
    par = bpy.data.objects[nm]
    for s_ in (-1, 1):
        pts = [(x, s_ * (half_breadth(x) - 0.18), DECK_Z + 0.15) for x in [x0 + (x1 - x0) * i / 6 for i in range(7)]]
        rail_run("Rail_%s_%d" % (nm, s_), pts, parent=par)
# hull number "60" on both bow sides (painted white)
def hull_number(side):
    cu = bpy.data.curves.new("HN", 'FONT'); cu.body = "60"; cu.size = 2.4; cu.extrude = 0.02; cu.align_x = 'CENTER'
    o = bpy.data.objects.new("LSM_Num%s" % ("P" if side > 0 else "S"), cu); C_LSM.objects.link(o)
    x = 19.0; y = side * (half_breadth(x) + 0.03)
    o.location = (x, y, 0.75); o.rotation_euler = (R_(90), 0, R_(180) if side > 0 else 0)
    cu.materials.append(M_WHITE)
    o.parent = bpy.data.objects["LSM_MidC"]
    return o
HN_P = hull_number(1); HN_S = hull_number(-1)
# davit boom over the starboard side (the bomb cable hangs from it)
DAV = box("LSM_Davit", 1.5, -6.2, DECK_Z + 4.2, 0.35, 3.0, 0.35, M_LSMD, LSM, bevel=0.04); LSM_PARTS.append(DAV)
DAVP = box("LSM_DavitPost", 1.5, -4.9, DECK_Z + 2.1, 0.4, 0.4, 4.2, M_LSMD, DAV, bevel=0.04); DAVP.parent = DAV
DAVP.location = (0, 1.3, -2.1)
CABLE_TOP = Vector((1.5, -7.5, DECK_Z + 4.0))

# ================================================================== THE BOMB (watertight caisson) + cable
M_BOMB = mat("M_Caisson", (0.22, 0.25, 0.20), rough=0.38, metal=0.6); add_fog(M_BOMB)
M_BAND = mat("M_CaissonBand", (0.95, 0.70, 0.04), rough=0.35, metal=0.2); add_fog(M_BAND)
M_STEEL = mat("M_Steel", (0.45, 0.46, 0.48), rough=0.3, metal=0.9); add_fog(M_STEEL)
BOMB = empty("Bomb", (CABLE_TOP.x, CABLE_TOP.y, -27.0), C_PROP, 'SPHERE', 1.0)
def lathe(name, prof, m, seg=48, parent=None):
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for k in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[k][i], rings[k][(i + 1) % seg], rings[k + 1][(i + 1) % seg], rings[k + 1][i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    o = mesh_obj(name, bm, C_PROP, m, smooth=True)
    if parent: o.parent = parent
    return o
# the bomb hangs nose-down: a rounded Fat-Man-type body (axis Z), a box-fin tail on top, lifting lugs, one yellow band
prof = [(0.0, -1.35)] + [(0.76 * math.sin(R_(a_)), -0.55 - 0.80 * math.cos(R_(a_))) for a_ in range(8, 90, 8)] + \
       [(0.76, -0.55), (0.76, 0.25)] + [(0.76 * math.cos(R_(a_)) + 0.0, 0.25 + 0.55 * math.sin(R_(a_))) for a_ in range(10, 80, 10)] + \
       [(0.30, 0.95), (0.22, 1.05), (0.22, 1.55), (0.0, 1.58)]
CAIS = lathe("BombBody", prof, M_BOMB, parent=BOMB)
lathe("BombBand", [(0.763, -0.25), (0.768, -0.22), (0.768, -0.02), (0.763, 0.0)], M_BAND, parent=BOMB)
lathe("BombSeam", [(0.762, 0.24), (0.785, 0.25), (0.785, 0.29), (0.762, 0.30)], M_STEEL, parent=BOMB)
# box-fin tail: four plates forming a square box round the tail cone, with diagonal struts
for k in range(4):
    ang = k * math.pi / 2; cx_, cy_ = 0.52 * math.cos(ang), 0.52 * math.sin(ang)
    fin = box("BombFin%d" % k, 0, 0, 0, 0.04 if k % 2 == 0 else 1.08, 1.08 if k % 2 == 0 else 0.04, 0.7, M_BOMB, None, bevel=0.01)
    to_col(fin, C_PROP); fin.parent = BOMB; fin.location = (cx_, cy_, 1.25)
    st = box("BombStrut%d" % k, 0, 0, 0, 0.05, 0.62, 0.05, M_STEEL, None, bevel=0.0)
    to_col(st, C_PROP); st.parent = BOMB; st.location = (0.26 * math.cos(ang), 0.26 * math.sin(ang), 1.25); st.rotation_euler = (0, 0, ang + math.pi / 2)
for z_ in (-0.9, -0.5, 0.0, 0.5):
    lathe("BombRivets", [(0.762, z_ - 0.012), (0.772, z_ - 0.006), (0.772, z_ + 0.006), (0.762, z_ + 0.012)], M_STEEL, parent=BOMB)
# lifting eye + shackle on top
eye = bpy.data.objects.new("CaissonEye", None)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.045, location=(0, 0, 1.74), rotation=(R_(90), 0, 0))
ey = bpy.context.active_object; ey.name = "CaissonEye"; to_col(ey, C_PROP); ey.parent = BOMB; ey.data.materials.append(M_STEEL)
# cable: a single straight steel wire from the eye to the davit tip (hooked to the bomb in stage B)
cu = bpy.data.curves.new("Cable", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.045; cu.bevel_resolution = 3
sp = cu.splines.new('POLY'); sp.points.add(1)
sp.points[0].co = (0, 0, 0, 1); sp.points[1].co = (0, 0, 1, 1)
CABLE = bpy.data.objects.new("Cable", cu); C_PROP.objects.link(CABLE); cu.materials.append(M_STEEL)
hk = CABLE.modifiers.new("hook", 'HOOK')

# ================================================================== the crate with the logo (on the LSM's stern deck)
M_CRATE = mat("M_CrateWood", (0.32, 0.36, 0.14), rough=0.7)
M_CRATE2 = mat("M_CrateBatten", (0.24, 0.28, 0.10), rough=0.7)
CRATE = empty("Crate", (-14.2, 1.6, DECK_Z + 0.0), C_PROP, 'CUBE', 0.5)
CRATE.parent = bpy.data.objects["LSM_MidB"]
# the crate sits on the well-deck floor just aft of the tower, its logo face toward +Y (the sailors' walk side)
CRATE.location = (2.4, 3.3, WELL_Z)
CW, CD, CH = 1.25, 2.1, 1.25
def plank_box():
    parts = []
    # planks on each face, small gaps; battens on the corners
    for i in range(5):
        z0 = 0.02 + i * (CH - 0.04) / 5
        for s_ in (-1, 1):
            parts.append(box("CratePlankY", 0, s_ * CD / 2, z0 + (CH - 0.04) / 10, CW - 0.02, 0.025, (CH - 0.04) / 5 - 0.012, M_CRATE, CRATE, bevel=0.006))
            parts.append(box("CratePlankX", s_ * CW / 2, 0, z0 + (CH - 0.04) / 10, 0.025, CD - 0.02, (CH - 0.04) / 5 - 0.012, M_CRATE, CRATE, bevel=0.006))
    parts.append(box("CrateLid", 0, 0, CH - 0.015, CW + 0.02, CD + 0.02, 0.03, M_CRATE, CRATE, bevel=0.008))
    parts.append(box("CrateBase", 0, 0, 0.02, CW, CD, 0.04, M_CRATE2, CRATE, bevel=0.006))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box("CrateBatten", sx * (CW / 2 + 0.005), sy * (CD / 2 + 0.005), CH / 2, 0.06, 0.06, CH, M_CRATE2, CRATE, bevel=0.01))
    for p in parts:
        p.location = Vector(p.location)
    return parts
plank_box()
# stencilled DA KRAS FILMS on the +Y face (white logo on olive drab), a thin decal card just off the planks
logo_img = bpy.data.images.load(LOGO_W)
ml = bpy.data.materials.new("M_CrateLogo"); ml.use_nodes = True; ml.blend_method = 'BLEND' if hasattr(ml, "blend_method") else None
ntl, outl = nodes_clear(ml)
ti = ntl.nodes.new("ShaderNodeTexImage"); ti.image = logo_img; ti.extension = 'CLIP'
pl = ntl.nodes.new("ShaderNodeBsdfPrincipled"); pl.inputs["Roughness"].default_value = 0.6
pl.inputs["Base Color"].default_value = (0.92, 0.90, 0.84, 1)
tr = ntl.nodes.new("ShaderNodeBsdfTransparent"); mxl = ntl.nodes.new("ShaderNodeMixShader")
ntl.links.new(ti.outputs["Alpha"], mxl.inputs[0]); ntl.links.new(tr.outputs[0], mxl.inputs[1]); ntl.links.new(pl.outputs[0], mxl.inputs[2])
ntl.links.new(mxl.outputs[0], outl.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1.0)
LG = bpy.context.active_object; LG.name = "CrateLogo"; to_col(LG, C_PROP); LG.data.materials.append(ml)
LG.parent = CRATE; LG.scale = (1.9, 1.9 * 414 / 967, 1); LG.rotation_euler = (R_(90), 0, R_(90)); LG.location = (CW / 2 + 0.035, 0, CH * 0.52)
LG.visible_shadow = False

# ================================================================== the whaleboat (the crew leaves in it)
WB = import_glb(os.path.join(MOD, "whaleboat.glb"), "Whaleboat", C_PROP)
_cs = [v.co for v in WB.data.vertices]
mn = Vector((min(c.x for c in _cs), min(c.y for c in _cs), min(c.z for c in _cs))); mx = Vector((max(c.x for c in _cs), max(c.y for c in _cs), max(c.z for c in _cs)))
WB.data.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z - 0.55))))
for m in WB.data.materials:
    tint(m, (1.3, 1.35, 1.45)) if m else None
WB.location = (-36.0, -9.0, 0.0)
add_fog(WB.data.materials[0]) if WB.data.materials else None
# the boat's wake: a V of churned foam trailing the stern (parented to the boat; grown in stage B once it moves)
def wake_mesh(name, nu=40, nv=16, x0=-3.6, length=42.0, w0=1.1, w1=10.0):
    me = bpy.data.meshes.new(name); vs, fs, uvs = [], [], []
    for i in range(nu + 1):
        u = i / nu
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            vs.append((x0 - length * u, v * (w0 + (w1 - w0) * u), 0.14)); uvs.append((u, v))
    for i in range(nu):
        for j in range(nv):
            a_ = i * (nv + 1) + j; fs.append((a_, a_ + nv + 1, a_ + nv + 2, a_ + 1))
    me.from_pydata(vs, [], fs); uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices: uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    return me
M_WAKE = bpy.data.materials.new("M_Wake"); M_WAKE.use_nodes = True
ntw, outw = nodes_clear(M_WAKE); Nw, Lw = ntw.nodes, ntw.links
def wm(op, a_, b_=None, clamp=False):
    n = Nw.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a_, b_)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: Lw.new(v, n.inputs[i])
    return n.outputs[0]
uvw = Nw.new("ShaderNodeUVMap"); sxw = Nw.new("ShaderNodeSeparateXYZ"); Lw.new(uvw.outputs[0], sxw.inputs[0])
U_, V_ = sxw.outputs["X"], sxw.outputs["Y"]
av = wm('ABSOLUTE', V_)
arms = wm('POWER', wm('MAXIMUM', wm('SUBTRACT', av, 0.55), 0.0), 1.0); arms = wm('MULTIPLY', arms, 2.2, True)   # bright V edges
churn = wm('MULTIPLY', wm('SUBTRACT', 1.0, av, True), wm('POWER', wm('SUBTRACT', 1.0, U_, True), 3.0))         # prop wash behind the stern
fade = wm('POWER', wm('SUBTRACT', 1.0, U_, True), 1.3)
tcw = Nw.new("ShaderNodeTexCoord"); nzw = Nw.new("ShaderNodeTexNoise"); nzw.inputs["Scale"].default_value = 0.9; nzw.inputs["Detail"].default_value = 6
Lw.new(tcw.outputs["Object"], nzw.inputs["Vector"])
nrw = Nw.new("ShaderNodeMapRange"); nrw.inputs["From Min"].default_value = 0.38; nrw.inputs["From Max"].default_value = 0.62; Lw.new(nzw.outputs["Fac"], nrw.inputs["Value"])
alw = wm('MULTIPLY', wm('MULTIPLY', wm('MAXIMUM', arms, churn), fade), nrw.outputs[0], True)
alw = wm('MULTIPLY', alw, 0.9, True)
fdw = Nw.new("ShaderNodeBsdfDiffuse"); fdw.inputs["Color"].default_value = (0.86, 0.92, 0.95, 1)
trw = Nw.new("ShaderNodeBsdfTransparent"); mxw = Nw.new("ShaderNodeMixShader")
Lw.new(alw, mxw.inputs[0]); Lw.new(trw.outputs[0], mxw.inputs[1]); Lw.new(fdw.outputs[0], mxw.inputs[2]); Lw.new(mxw.outputs[0], outw.inputs["Surface"])
WAKE = bpy.data.objects.new("WB_Wake", wake_mesh("WB_Wake")); C_PROP.objects.link(WAKE)
WAKE.data.materials.append(M_WAKE); WAKE.visible_shadow = False
WAKE.parent = WB; WAKE.matrix_parent_inverse = Matrix.Identity(4)

# ================================================================== FX meshes (keyed in stage B)
M_SPRAY = bpy.data.materials.new("M_Spray"); M_SPRAY.use_nodes = True
def cloud_mat(m, col=(0.93, 0.95, 0.97), shadow=(0.55, 0.62, 0.70), emit=0.25, name_green="SPRAY_GREEN", low=(0.62, 0.70, 0.76),
              under=(0.50, 0.50, 0.55), under_amt=0.5, soft=True, hrange=260.0, soft_lo=0.05, soft_hi=0.95):
    nt, out = nodes_clear(m); N, L = nt.nodes, nt.links
    df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*col, 1)
    tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (*col, 1)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*shadow, 1); em.inputs["Strength"].default_value = emit
    gr = N.new("ShaderNodeMix"); gr.data_type = 'RGBA'; gr.name = name_green; gr.inputs["Factor"].default_value = 0.0
    gr.inputs["B"].default_value = (0.72, 0.86, 0.58, 1)
    geo_ = N.new("ShaderNodeNewGeometry"); sz_ = N.new("ShaderNodeSeparateXYZ"); L.new(geo_.outputs["Position"], sz_.inputs[0])
    nz_ = N.new("ShaderNodeSeparateXYZ"); L.new(geo_.outputs["Normal"], nz_.inputs[0])
    hz = N.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.0; hz.inputs["From Max"].default_value = hrange
    L.new(sz_.outputs["Z"], hz.inputs["Value"])
    hr = N.new("ShaderNodeValToRGB"); hr.color_ramp.elements[0].color = (*low, 1); hr.color_ramp.elements[1].color = (*col, 1)
    L.new(hz.outputs[0], hr.inputs[0])
    dn = N.new("ShaderNodeMapRange"); dn.inputs["From Min"].default_value = -0.7; dn.inputs["From Max"].default_value = 0.2
    dn.inputs["To Min"].default_value = 1.0; dn.inputs["To Max"].default_value = 0.0; L.new(nz_.outputs["Z"], dn.inputs["Value"])
    dm_ = N.new("ShaderNodeMath"); dm_.operation = 'MULTIPLY'; dm_.inputs[1].default_value = under_amt; L.new(dn.outputs[0], dm_.inputs[0])
    um = N.new("ShaderNodeMix"); um.data_type = 'RGBA'; L.new(dm_.outputs[0], um.inputs["Factor"]); L.new(hr.outputs["Color"], um.inputs["A"])
    um.inputs["B"].default_value = (*under, 1)
    L.new(um.outputs["Result"], gr.inputs["A"])
    L.new(gr.outputs["Result"], df.inputs["Color"]); L.new(gr.outputs["Result"], tl.inputs["Color"])
    # churned-spray surface: a fine noise bump so no puff reads as a smooth cotton ball up close
    btc = N.new("ShaderNodeTexCoord"); bnz = N.new("ShaderNodeTexNoise"); bnz.inputs["Scale"].default_value = 3.0
    bnz.inputs["Detail"].default_value = 8; bnz.inputs["Roughness"].default_value = 0.7; L.new(btc.outputs["Object"], bnz.inputs["Vector"])
    bbp = N.new("ShaderNodeBump"); bbp.inputs["Strength"].default_value = 0.75; L.new(bnz.outputs["Fac"], bbp.inputs["Height"])
    L.new(bbp.outputs[0], df.inputs["Normal"]); L.new(bbp.outputs[0], tl.inputs["Normal"])
    a1 = N.new("ShaderNodeMixShader"); a1.inputs[0].default_value = 0.25; L.new(df.outputs[0], a1.inputs[1]); L.new(tl.outputs[0], a1.inputs[2])
    a2 = N.new("ShaderNodeAddShader"); L.new(a1.outputs[0], a2.inputs[0]); L.new(em.outputs[0], a2.inputs[1])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    sr = N.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = soft_lo if soft else 5.0; sr.inputs["From Max"].default_value = soft_hi if soft else 6.0
    sr.inputs["To Min"].default_value = 0.0; sr.inputs["To Max"].default_value = 1.0; L.new(lw.outputs["Facing"], sr.inputs["Value"])
    if soft:     # wispy edges: noise breaks up each puff's silhouette so neighbouring puffs blend
        wnz = N.new("ShaderNodeTexNoise"); wnz.inputs["Scale"].default_value = 0.15; wnz.inputs["Detail"].default_value = 6
        wml = N.new("ShaderNodeMath"); wml.operation = 'MULTIPLY'; wml.inputs[1].default_value = 0.35; L.new(wnz.outputs["Fac"], wml.inputs[0])
        wad = N.new("ShaderNodeMath"); wad.operation = 'ADD'; L.new(lw.outputs["Facing"], wad.inputs[0]); L.new(wml.outputs[0], wad.inputs[1])
        L.new(wad.outputs[0], sr.inputs["Value"])
    trn = N.new("ShaderNodeBsdfTransparent"); a3 = N.new("ShaderNodeMixShader")
    L.new(sr.outputs[0], a3.inputs[0]); L.new(a2.outputs[0], a3.inputs[1]); L.new(trn.outputs[0], a3.inputs[2])
    L.new(a3.outputs[0], out.inputs["Surface"])
    return m
cloud_mat(M_SPRAY, low=(0.36, 0.32, 0.28), hrange=520.0, under=(0.40, 0.37, 0.34), under_amt=0.55, soft=False)
M_CAPMAT = cloud_mat(bpy.data.materials.new("M_CapCloud"), col=(0.97, 0.95, 0.93), shadow=(0.55, 0.5, 0.55), emit=0.3, low=(0.90, 0.88, 0.86),
                     under=(0.42, 0.36, 0.33), under_amt=0.85, soft=False)
M_SURGE = cloud_mat(bpy.data.materials.new("M_Surge"), col=(0.90, 0.93, 0.95), shadow=(0.50, 0.58, 0.62), emit=0.3, soft_lo=0.62, soft_hi=1.0)
M_SURGEP = cloud_mat(bpy.data.materials.new("M_SurgePuff"), col=(0.90, 0.93, 0.95), shadow=(0.50, 0.58, 0.62), emit=0.3, soft=False)
M_DOME = cloud_mat(bpy.data.materials.new("M_Dome"), col=(0.92, 0.96, 0.98), shadow=(0.45, 0.62, 0.70), emit=0.25, name_green="DOME_GREEN", soft=False)
M_GLOW = mat("M_FlashCore", (1, 1, 1), emit=((0.85, 0.97, 1.0), 40.0)); add_fog(M_GLOW)

# dome: a displaced hemisphere seated on the water, scaled by FX_Dome
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.0)
DOME = bpy.context.active_object; DOME.name = "FX_DomeMesh"; to_col(DOME, C_FX)
bm = bmesh.new(); bm.from_mesh(DOME.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.35], context='VERTS'); bm.to_mesh(DOME.data); bm.free()   # foot goes under the water (no gap)
for p in DOME.data.polygons: p.use_smooth = True
tex = bpy.data.textures.new("T_DomeNoise", 'CLOUDS'); tex.noise_scale = 0.09; tex.noise_depth = 4
dm = DOME.modifiers.new("lumps", 'DISPLACE'); dm.texture = tex; dm.strength = 0.07; dm.texture_coords = 'LOCAL'
DOME.data.materials.append(M_DOME)
cn = DOME.constraints.new('COPY_SCALE'); cn.target = FX_DOME
DOME.location = (0, 0, -0.3)

# flash core under water
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(CABLE_TOP.x, CABLE_TOP.y, -27.0))
FLASH = bpy.context.active_object; FLASH.name = "FX_FlashCore"; to_col(FLASH, C_FX); FLASH.data.materials.append(M_GLOW)
FLASH.scale = (0.001, 0.001, 0.001)

# column, cap and base surge: geometry-nodes puff clouds driven by the FX empties
def puff_mesh():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)     # 320 faces: render budget
    p = bpy.context.active_object; p.name = "FX_Puff"; to_col(p, C_FX)
    t_ = bpy.data.textures.new("T_Puff", 'CLOUDS'); t_.noise_scale = 0.32; t_.noise_depth = 3
    d_ = p.modifiers.new("d", 'DISPLACE'); d_.texture = t_; d_.strength = 0.55
    for pp in p.data.polygons: pp.use_smooth = True
    p.hide_render = True; p.hide_viewport = True
    return p
PUFF = puff_mesh()
bpy.context.view_layer.objects.active = PUFF
bpy.ops.object.modifier_apply(modifier="d")
def gn_cloud(name, kind, m, count, seed):
    """kind: 'column' (a tube of puffs from the water to height FX_Column.scale.z, radius scale.x, with a rough
    fountain lip), 'cap' (a cauliflower dome at FX_Cap), 'surge' (a low torus of puffs at radius FX_Surge.scale.x),
    'spray' (radial jets at the column foot, length FX_Spray.scale.x). Collapse (FX_Fall.x) drops puffs back down."""
    g = bpy.data.node_groups.new("GN_" + name, 'GeometryNodeTree')
    g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    def M(op, a_, b_=None, c_=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def oinfo(o):
        oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = o; oi.transform_space = 'ORIGINAL'
        sl = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Location"], sl.inputs[0])
        ss = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Scale"], ss.inputs[0])
        return sl, ss
    pts = N.new("GeometryNodeMeshLine"); pts.inputs["Count"].default_value = count
    mp = N.new("GeometryNodeMeshToPoints"); L.new(pts.outputs[0], mp.inputs[0])
    idx = N.new("GeometryNodeInputIndex")
    def rnd(sd, lo=0.0, hi=1.0):
        r = N.new("FunctionNodeRandomValue"); r.data_type = 'FLOAT'; r.inputs["Min"].default_value = lo; r.inputs["Max"].default_value = hi
        r.inputs["Seed"].default_value = sd; L.new(idx.outputs[0], r.inputs["ID"]); return r.outputs[0]
    u1, u2, u3, u4 = rnd(seed), rnd(seed + 1), rnd(seed + 2), rnd(seed + 3)
    ang = M('MULTIPLY', u1, 2 * math.pi)
    fl, _ = oinfo(FX_FALL); fall = fl.outputs["X"]
    if kind == 'column':
        _, cs = oinfo(FX_COL); R0, H = cs.outputs["X"], cs.outputs["Z"]
        h = M('MULTIPLY', M('POWER', u2, 0.8), H)                        # height along the column
        flare = M('ADD', 1.0, M('MULTIPLY', M('DIVIDE', h, M('MAXIMUM', H, 1.0)), 0.35))
        rr = M('MULTIPLY', M('MULTIPLY', R0, flare), M('ADD', 0.78, M('MULTIPLY', u3, 0.3)))
        # collapse: puffs slump down and outward
        hz = M('MULTIPLY', h, M('SUBTRACT', 1.0, M('MULTIPLY', fall, M('ADD', 0.55, M('MULTIPLY', u4, 0.4)))))
        rr = M('MULTIPLY', rr, M('ADD', 1.0, M('MULTIPLY', fall, 0.35)))
        x = M('MULTIPLY', M('COSINE', ang), rr); y = M('MULTIPLY', M('SINE', ang), rr); z = hz
        size = M('MULTIPLY', R0, M('ADD', 0.06, M('MULTIPLY', M('POWER', u4, 2.2), 0.13)))
    elif kind == 'cap':
        cl, cs = oinfo(FX_CAP); CZ, CR = cl.outputs["Z"], cs.outputs["X"]
        el = M('MULTIPLY', M('POWER', u2, 0.6), 1.45)                    # elevation 0..83 deg
        rr = M('MULTIPLY', CR, M('ADD', 0.75, M('MULTIPLY', u3, 0.35)))
        x = M('MULTIPLY', M('MULTIPLY', M('COSINE', ang), M('COSINE', el)), rr)
        y = M('MULTIPLY', M('MULTIPLY', M('SINE', ang), M('COSINE', el)), rr)
        z = M('ADD', M('MULTIPLY', M('MULTIPLY', M('SINE', el), rr), 0.62), M('MULTIPLY', CZ, M('SUBTRACT', 1.0, M('MULTIPLY', fall, 0.45))))
        size = M('MULTIPLY', CR, M('ADD', 0.065, M('MULTIPLY', M('POWER', u4, 2.0), 0.14)))
    elif kind == 'surge':
        sl, ss = oinfo(FX_SURGE); SR, SH = ss.outputs["X"], ss.outputs["Z"]
        rr = M('MULTIPLY', SR, M('ADD', 0.80, M('MULTIPLY', M('POWER', u3, 0.8), 0.16)))       # along the crest of the surge body
        x = M('MULTIPLY', M('COSINE', ang), rr); y = M('MULTIPLY', M('SINE', ang), rr)
        z = M('MULTIPLY', SH, M('ADD', 0.9, M('MULTIPLY', u2, 0.8)))
        size = M('MULTIPLY', SH, M('ADD', 0.15, M('MULTIPLY', M('POWER', u4, 2.0), 0.30)))
    elif kind == 'fall':
        cl, cs = oinfo(FX_CAP); CZ, CR = cl.outputs["Z"], cs.outputs["X"]
        rr = M('MULTIPLY', CR, M('ADD', 0.55, M('MULTIPLY', u3, 0.45)))
        x = M('MULTIPLY', M('COSINE', ang), rr); y = M('MULTIPLY', M('SINE', ang), rr)
        z = M('MULTIPLY', CZ, M('SUBTRACT', 0.9, M('MULTIPLY', M('POWER', u2, 1.4), 0.55)))
        size = M('MULTIPLY', CR, M('ADD', 0.0012, M('MULTIPLY', M('POWER', u4, 1.5), 0.0032)))
        flen = M('ADD', 4.0, M('MULTIPLY', rnd(seed + 7), 12.0))         # streak length varies 4..16x
    else:  # spray jets
        sl, ss = oinfo(FX_SPRAY); SL = ss.outputs["X"]
        _, cs = oinfo(FX_COL); R0 = cs.outputs["X"]
        el = M('ADD', 0.35, M('MULTIPLY', u2, 0.9))                       # 20..72 deg
        t_ = M('POWER', u3, 0.7)
        rr = M('ADD', M('MULTIPLY', R0, 0.9), M('MULTIPLY', M('MULTIPLY', SL, t_), M('COSINE', el)))
        x = M('MULTIPLY', M('COSINE', ang), rr); y = M('MULTIPLY', M('SINE', ang), rr)
        zz = M('MULTIPLY', M('MULTIPLY', SL, t_), M('SINE', el))
        z = M('SUBTRACT', zz, M('MULTIPLY', M('MULTIPLY', t_, t_), M('MULTIPLY', SL, 0.45)))
        z = M('MAXIMUM', z, 0.0)
        size = M('MULTIPLY', M('ADD', 2.0, M('MULTIPLY', SL, 0.012)), M('ADD', 0.4, M('MULTIPLY', u4, 0.6)))
    fl2, _ = oinfo(FX_FALL); dis = fl2.outputs["Y"]
    u5 = rnd(seed + 5)
    keep = M('MAXIMUM', M('MINIMUM', M('MULTIPLY', M('SUBTRACT', M('ADD', u5, 0.25), M('MULTIPLY', dis, 1.25)), 4.0), 1.0), 0.0)
    size = M('MULTIPLY', size, keep)
    cxyz = N.new("ShaderNodeCombineXYZ"); L.new(x, cxyz.inputs["X"]); L.new(y, cxyz.inputs["Y"]); L.new(z, cxyz.inputs["Z"])
    sp_ = N.new("GeometryNodeSetPosition"); L.new(mp.outputs[0], sp_.inputs["Geometry"]); L.new(cxyz.outputs[0], sp_.inputs["Position"])
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = PUFF
    inst = N.new("GeometryNodeInstanceOnPoints"); L.new(sp_.outputs[0], inst.inputs["Points"]); L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    if kind == 'fall':
        scv = N.new("ShaderNodeCombineXYZ"); L.new(size, scv.inputs["X"]); L.new(size, scv.inputs["Y"]); L.new(M('MULTIPLY', size, flen), scv.inputs["Z"])
        L.new(scv.outputs[0], inst.inputs["Scale"])
    elif kind == 'spray':
        dvx = N.new("ShaderNodeCombineXYZ"); L.new(M('MULTIPLY', M('COSINE', ang), M('COSINE', el)), dvx.inputs["X"])
        L.new(M('MULTIPLY', M('SINE', ang), M('COSINE', el)), dvx.inputs["Y"]); L.new(M('SINE', el), dvx.inputs["Z"])
        al = N.new("FunctionNodeAlignEulerToVector"); al.axis = 'Z'; L.new(dvx.outputs[0], al.inputs["Vector"])
        L.new(al.outputs[0], inst.inputs["Rotation"])
        scv = N.new("ShaderNodeCombineXYZ"); L.new(size, scv.inputs["X"]); L.new(size, scv.inputs["Y"]); L.new(M('MULTIPLY', size, 1.9), scv.inputs["Z"])
        L.new(scv.outputs[0], inst.inputs["Scale"])
    else:
        L.new(size, inst.inputs["Scale"])
        rv = N.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT_VECTOR'; rv.inputs["Max"].default_value = (6.3, 6.3, 6.3)
        rv.inputs["Seed"].default_value = seed + 9; L.new(rv.outputs[0], inst.inputs["Rotation"])
    # hide everything while the driver scale is ~0 (nothing pops: the keyed scales grow from 0)
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m; L.new(inst.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], go.inputs[0])
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); C_FX.objects.link(o)
    md = o.modifiers.new("GN", 'NODES'); md.node_group = g
    return o
COLUMN = gn_cloud("FX_ColumnCloud", 'column', M_SPRAY, 7500, 11)
CAP = gn_cloud("FX_CapCloud", 'cap', M_CAPMAT, 4000, 21)
SURGE = gn_cloud("FX_SurgeCloud", 'surge', M_SURGEP, 3000, 31)
def gn_surge_body():
    g = bpy.data.node_groups.new("GN_SurgeBody", 'GeometryNodeTree')
    g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links; go = N.new("NodeGroupOutput")
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = FX_SURGE; oi.transform_space = 'ORIGINAL'
    ss = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Scale"], ss.inputs[0])
    cc = N.new("GeometryNodeCurvePrimitiveCircle"); cc.inputs["Resolution"].default_value = 400
    r_ = N.new("ShaderNodeMath"); r_.operation = 'MULTIPLY'; r_.inputs[1].default_value = 0.88; L.new(ss.outputs["X"], r_.inputs[0]); L.new(r_.outputs[0], cc.inputs["Radius"])
    pc = N.new("GeometryNodeCurvePrimitiveCircle"); pc.inputs["Resolution"].default_value = 40
    pr = N.new("ShaderNodeMath"); pr.operation = 'MULTIPLY'; pr.inputs[1].default_value = 1.7; L.new(ss.outputs["Z"], pr.inputs[0]); L.new(pr.outputs[0], pc.inputs["Radius"])
    wf = N.new("ShaderNodeMath"); wf.operation = 'DIVIDE'; L.new(ss.outputs["X"], wf.inputs[0]); L.new(pr.outputs[0], wf.inputs[1])
    wf2 = N.new("ShaderNodeMath"); wf2.operation = 'MULTIPLY'; wf2.inputs[1].default_value = 0.16; L.new(wf.outputs[0], wf2.inputs[0])
    wf3 = N.new("ShaderNodeMath"); wf3.operation = 'MINIMUM'; wf3.inputs[1].default_value = 12.0; L.new(wf2.outputs[0], wf3.inputs[0])
    sv = N.new("ShaderNodeCombineXYZ"); L.new(wf3.outputs[0], sv.inputs["Y"]); sv.inputs["X"].default_value = 1.0; sv.inputs["Z"].default_value = 1.0
    tg = N.new("GeometryNodeTransform"); L.new(pc.outputs[0], tg.inputs["Geometry"]); L.new(sv.outputs[0], tg.inputs["Scale"])
    cm = N.new("GeometryNodeCurveToMesh"); L.new(cc.outputs[0], cm.inputs["Curve"]); L.new(tg.outputs[0], cm.inputs["Profile Curve"])
    pos = N.new("GeometryNodeInputPosition"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.012; nz.inputs["Detail"].default_value = 8
    L.new(pos.outputs[0], nz.inputs["Vector"])
    nrm = N.new("GeometryNodeInputNormal")
    sub = N.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.4; L.new(nz.outputs["Fac"], sub.inputs[0])
    am = N.new("ShaderNodeMath"); am.operation = 'MULTIPLY'; L.new(sub.outputs[0], am.inputs[0]); L.new(pr.outputs[0], am.inputs[1])
    vs = N.new("ShaderNodeVectorMath"); vs.operation = 'SCALE'; L.new(nrm.outputs[0], vs.inputs[0]); L.new(am.outputs[0], vs.inputs["Scale"])
    sp = N.new("GeometryNodeSetPosition"); L.new(cm.outputs[0], sp.inputs["Geometry"]); L.new(vs.outputs[0], sp.inputs["Offset"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = M_SURGE; L.new(sp.outputs[0], sm.inputs["Geometry"])
    ssm = N.new("GeometryNodeSetShadeSmooth"); L.new(sm.outputs[0], ssm.inputs["Geometry"])
    L.new(ssm.outputs[0], go.inputs[0])
    o = bpy.data.objects.new("FX_SurgeBody", bpy.data.meshes.new("FX_SurgeBody")); C_FX.objects.link(o)
    o.modifiers.new("GN", 'NODES').node_group = g
    return o
SURGE_BODY = gn_surge_body()
FALLSPRAY = gn_cloud("FX_FallSpray", 'fall', M_SPRAY, 900, 51)
# translucent mist shells: a soft single-scatter look round the column and the cap (emission + transparency by facing)
M_SHELL = bpy.data.materials.new("M_MistShell"); M_SHELL.use_nodes = True
nts_, outs_ = nodes_clear(M_SHELL)
lw_ = nts_.nodes.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.5
# opacity = 0.6 * (1 - facing)^2.2: thickest face-on, fading smoothly to 0 at the silhouette (no hard glass edge)
f1_ = nts_.nodes.new("ShaderNodeMath"); f1_.operation = 'SUBTRACT'; f1_.inputs[0].default_value = 1.0
nts_.links.new(lw_.outputs["Facing"], f1_.inputs[1])
f2_ = nts_.nodes.new("ShaderNodeMath"); f2_.operation = 'POWER'; f2_.inputs[1].default_value = 2.2; f2_.use_clamp = True
nts_.links.new(f1_.outputs[0], f2_.inputs[0])
mr_ = nts_.nodes.new("ShaderNodeMath"); mr_.operation = 'MULTIPLY'; mr_.inputs[1].default_value = 0.6
nts_.links.new(f2_.outputs[0], mr_.inputs[0])
nzs = nts_.nodes.new("ShaderNodeTexNoise"); nzs.inputs["Scale"].default_value = 0.02; nzs.inputs["Detail"].default_value = 5
mls = nts_.nodes.new("ShaderNodeMath"); mls.operation = 'MULTIPLY'; nts_.links.new(mr_.outputs[0], mls.inputs[0]); nts_.links.new(nzs.outputs["Fac"], mls.inputs[1])
ems_ = nts_.nodes.new("ShaderNodeEmission"); ems_.inputs["Color"].default_value = (0.86, 0.90, 0.94, 1); ems_.inputs["Strength"].default_value = 0.9
dfs_ = nts_.nodes.new("ShaderNodeBsdfDiffuse"); dfs_.inputs["Color"].default_value = (0.92, 0.94, 0.96, 1)
ads_ = nts_.nodes.new("ShaderNodeAddShader"); nts_.links.new(ems_.outputs[0], ads_.inputs[0]); nts_.links.new(dfs_.outputs[0], ads_.inputs[1])
trs_ = nts_.nodes.new("ShaderNodeBsdfTransparent"); mxs_ = nts_.nodes.new("ShaderNodeMixShader")
nts_.links.new(mls.outputs[0], mxs_.inputs[0]); nts_.links.new(trs_.outputs[0], mxs_.inputs[1]); nts_.links.new(ads_.outputs[0], mxs_.inputs[2])
nts_.links.new(mxs_.outputs[0], outs_.inputs["Surface"])
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.15, depth=1.0, location=(0, 0, 0.5), end_fill_type='NOTHING')
SHC = bpy.context.active_object; SHC.name = "FX_ColumnShell"; to_col(SHC, C_FX)
SHC.data.transform(Matrix.Translation(Vector((0, 0, 0.5)))); SHC.location = (0, 0, 0)
SHC.data.materials.append(M_SHELL); SHC.visible_shadow = False
for pp in SHC.data.polygons: pp.use_smooth = True
c_ = SHC.constraints.new('COPY_SCALE'); c_.target = FX_COL
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
SHP = bpy.context.active_object; SHP.name = "FX_CapShell"; to_col(SHP, C_FX); SHP.data.materials.append(M_SHELL); SHP.visible_shadow = False
SHP.data.transform(Matrix.Scale(1.25, 4) @ Matrix.Diagonal((1, 1, 0.62, 1)))
for pp in SHP.data.polygons: pp.use_smooth = True
c_ = SHP.constraints.new('COPY_LOCATION'); c_.target = FX_CAP
c_ = SHP.constraints.new('COPY_SCALE'); c_.target = FX_CAP
SPRAY = gn_cloud("FX_SprayJets", 'spray', M_SPRAY, 2600, 41)

# small debris chunks (keyed in stage B), steel-grey bits of LSM-60
M_DEB = mat("M_Debris", (0.28, 0.31, 0.35), rough=0.5, metal=0.4)
DEBRIS = []
for i in range(40):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    d_ = bpy.context.active_object; d_.name = "Debris%02d" % i; to_col(d_, C_FX)
    d_.scale = (random.uniform(0.6, 2.6), random.uniform(0.15, 0.5), random.uniform(0.6, 2.0))
    bm = bmesh.new(); bm.from_mesh(d_.data)
    for v in bm.verts: v.co += Vector((random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15)))
    bm.to_mesh(d_.data); bm.free()
    d_.data.materials.append(M_DEB); d_.hide_render = True
    DEBRIS.append(d_)

# light shafts under water (emissive fading cards, fogged), visible only from below the surface
M_SHAFT = bpy.data.materials.new("M_Shaft"); M_SHAFT.use_nodes = True
nts, outs = nodes_clear(M_SHAFT)
tcs = nts.nodes.new("ShaderNodeTexCoord"); grd = nts.nodes.new("ShaderNodeTexGradient"); grd.gradient_type = 'LINEAR'
mps = nts.nodes.new("ShaderNodeMapping"); mps.inputs["Rotation"].default_value = (0, R_(-90), 0)
nts.links.new(tcs.outputs["UV"], mps.inputs[0]); nts.links.new(mps.outputs[0], grd.inputs[0])
crs = nts.nodes.new("ShaderNodeValToRGB"); crs.color_ramp.elements[0].color = (0, 0, 0, 1); crs.color_ramp.elements[1].color = (1, 1, 1, 1)
nts.links.new(tcs.outputs["UV"], grd.inputs[0]); nts.links.new(grd.outputs["Fac"], crs.inputs[0])
ems = nts.nodes.new("ShaderNodeEmission"); ems.inputs["Color"].default_value = (0.55, 0.9, 1.0, 1); ems.inputs["Strength"].default_value = 0.9
trs = nts.nodes.new("ShaderNodeBsdfTransparent"); mxs = nts.nodes.new("ShaderNodeMixShader")
mul = nts.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.35
nts.links.new(crs.outputs["Color"], mul.inputs[0]); nts.links.new(mul.outputs[0], mxs.inputs[0])
nts.links.new(trs.outputs[0], mxs.inputs[1]); nts.links.new(ems.outputs[0], mxs.inputs[2]); nts.links.new(mxs.outputs[0], outs.inputs["Surface"])
for i in range(14):
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    s_ = bpy.context.active_object; s_.name = "Shaft%02d" % i; to_col(s_, C_ENV)
    s_.scale = (random.uniform(0.8, 2.5), 30.0, 1); s_.rotation_euler = (R_(90 + random.uniform(-8, 8)), R_(random.uniform(-10, 10)), R_(random.uniform(0, 180)))
    s_.location = (CABLE_TOP.x + random.uniform(-16, 16), CABLE_TOP.y + random.uniform(-16, 16), -15.5)
    s_.data.materials.append(M_SHAFT); s_.visible_shadow = False
    s_.visible_diffuse = False; s_.visible_glossy = False
    s_.hide_render = True; s_.hide_viewport = True     # removed: the flat shaft cards read as glass panels

# bubbles stream behind the sinking bomb (instanced spheres, keyed in stage B)
M_BUB = mat("M_Bubble", (0.85, 0.95, 1.0), rough=0.05, emit=((0.6, 0.9, 1.0), 0.6)); add_fog(M_BUB)
BUBBLES = []
for i in range(36):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=random.uniform(0.04, 0.16))
    b_ = bpy.context.active_object; b_.name = "Bubble%02d" % i; to_col(b_, C_FX); b_.data.materials.append(M_BUB)
    BUBBLES.append(b_)

# ================================================================== SAILORS (one model each)
SAILORS = []
SPEC = [("Sailor1", {"caucasian": 0.85, "african": 0.05, "asian": 0.10}, "short02/short02.mhclo", "young_caucasian_male/young_caucasian_male.mhmat",
         "eyebrow001/eyebrow001.mhclo", 0.52, 0.45, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], (0.30, 0.18, 0.08)),
        ("Sailor2", {"african": 0.80, "caucasian": 0.15, "asian": 0.05}, "short01/short01.mhclo", "young_african_male/young_african_male.mhmat",
         "eyebrow002/eyebrow002.mhclo", 0.58, 0.5, ["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"], (0.05, 0.04, 0.03)),
        ("Sailor3", {"caucasian": 0.70, "asian": 0.25, "african": 0.05}, "short04/short04.mhclo", "young_caucasian_male/young_caucasian_male.mhmat",
         "eyebrow003/eyebrow003.mhclo", 0.48, 0.48, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], (0.12, 0.08, 0.05)),
        # two deck hands at LSM-60's bow rail, watching the cable go down (seen from the water as the camera surfaces, f205-360)
        ("Deck1", {"caucasian": 0.75, "african": 0.10, "asian": 0.15}, "short03/short03.mhclo", "young_caucasian_male/young_caucasian_male.mhmat",
         "eyebrow001/eyebrow001.mhclo", 0.55, 0.5, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], (0.22, 0.14, 0.07)),
        ("Deck2", {"asian": 0.55, "caucasian": 0.40, "african": 0.05}, "short02/short02.mhclo", "young_asian_male/young_asian_male.mhmat",
         "eyebrow002/eyebrow002.mhclo", 0.5, 0.45, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], (0.04, 0.03, 0.03))]
for nm, rc, hr, sk_, eb, ht, wt, cl, hcol in SPEC:
    r_, b_ = human(nm, 1.0, 0.42, rc, hr, sk_, eb, height=ht, weight=wt, muscle=0.55, clothes=cl)
    bake_keys(b_); eye_fix(r_)
    for c in r_.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("short", "eyebrow")):
            for m in c.data.materials: tint(m, hcol)
        if "casualsuit01" in nl:
            for m in c.data.materials: tint(m, (1.25, 1.35, 1.55))      # chambray work shirt over dungarees
        if "casualsuit06" in nl:
            tee = bpy.data.images.get("sailor_tee_diffuse") or bpy.data.images.load(os.path.join(os.path.dirname(HERE), "assets/tex/sailor_tee_diffuse.png"))
            tee.name = "sailor_tee_diffuse"
            for m in c.data.materials:
                for nd in m.node_tree.nodes:      # the MakeHuman prints painted out (00_textures.py)
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = tee
                tint(m, (1.05, 1.05, 1.08))
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        to_col(c, C_CHAR)
    to_col(r_, C_CHAR)
    # the white "Dixie cup" hat: a lathed brim + crown, Child Of the head bone (seated in stage B on the hair)
    prof = [(0.0, 0.118), (0.06, 0.116), (0.086, 0.106), (0.096, 0.075), (0.098, 0.0), (0.100, -0.005), (0.112, 0.0), (0.118, 0.035),
            (0.112, 0.036), (0.104, 0.004), (0.096, 0.004), (0.090, 0.075), (0.081, 0.102), (0.056, 0.110), (0.0, 0.112)]
    M_HAT = mat("M_DixieHat", (0.95, 0.95, 0.93), rough=0.75, sheen=0.2)
    hat = lathe(nm + "_Hat", prof, M_HAT, seg=40)
    to_col(hat, C_CHAR)
    SAILORS.append((r_, b_, hat))
eye_group_fix()

# ================================================================== render look + save
cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.use_denoising = True
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.25
for o in bpy.data.objects:      # the slow clouds need no motion blur (render budget)
    if o.name.startswith("FX_"): o.cycles.use_motion_blur = False
sc["CABLE_TOP"] = list(CABLE_TOP)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
