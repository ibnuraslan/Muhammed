"""TitanicIceberg v015 stage A (from scratch): sets, props and the three characters.
blender -b --python 01_build.py -- <dl_dir> <polyhaven_dir> <out.blend>

World layout (metres, z up, sea level z=0):
  SHIP   his steamship, stationary, centreline y=+20, bow +X, deck z=DZ. The berg-side rail is near y=+10.
         The steward stands at (0, 10.75) facing -Y; his bellows camera sits on the rail cap in front of him, lens -Y.
  BERG   the iceberg, centre (0,-140). A low spur sticks out toward the ship lane; its tip is the contact point.
         The red hull-paint smear lives on the spur at the waterline. Its reveal is a keyed object property
         ("reveal": 0 = clean ice, 1 = full smear), read by an Attribute node (nothing reads the scene clock).
  LINER  the four-funnel liner of the night replay, heading +X, its starboard side 10 cm off the spur tip.
  ROOMS  the darkroom and the office next door, far away at x=5000 (closed rooms, no daylight reaches them).
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
DL, PH, OUT = a[0], a[1], a[2]
PKG = os.path.dirname(HERE)
BRAND = os.path.join(os.path.dirname(PKG), "assets", "brand")
random.seed(35)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
END = 1464
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
DZ = 6.0
R0 = Vector((5000.0, 0.0, 0.0))     # rooms origin

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_SEA, C_SHIP, C_BERG, C_LINER, C_ROOM, C_CHAR = (col(n) for n in ("SEA", "SHIP", "BERG", "LINER", "ROOMS", "CHARS"))
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    return o
def light(name, kind, energy, loc, rot=(0, 0, 0), size=1.0, color=(1, 1, 1), c=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    if kind == 'SUN': ld.angle = math.radians(size)
    if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); (c or sc.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o

# ================================================================== texture materials (Poly Haven, diffuse + bump only)
def texmat(name, tid, scale=1.0, tint=(1, 1, 1), rough=0.55, bump=0.25, coat=0.0, sat=1.25):
    m = mat(name, (1, 1, 1), rough=rough, coat=coat)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    im = bpy.data.images.load(os.path.join(PH, tid, "textures", "%s_diff_1k.jpg" % tid)); im.name = tid + "_diff"
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.projection = 'BOX'; tx.projection_blend = 0.25
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs['B'].default_value = (*tint, 1)
    nt.links.new(tx.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(tx.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

M_DECK = texmat("M_Deck", "wood_floor_deck", scale=0.35, tint=(1.05, 0.80, 0.55), rough=0.5)
M_TEAK = texmat("M_Teak", "wood_table_worn", scale=1.5, tint=(0.95, 0.55, 0.30), rough=0.35, coat=0.3)
M_BENCH = texmat("M_Bench", "old_wood_floor", scale=0.8, tint=(0.80, 0.38, 0.16), rough=0.4, sat=1.5)
M_FLOORW = texmat("M_FloorWood", "old_wood_floor", scale=0.6, tint=(0.9, 0.5, 0.25), rough=0.4, coat=0.2)
M_WHITE = mat("M_WhitePaint", (0.88, 0.86, 0.80), rough=0.35, coat=0.2)
M_BLACK = mat("M_HullBlack", (0.012, 0.014, 0.02), rough=0.3, coat=0.4)
M_BRASS = mat("M_Brass", (0.95, 0.62, 0.20), rough=0.25, metal=1.0)
M_IRON = mat("M_Iron", (0.03, 0.03, 0.035), rough=0.4, metal=0.6)
M_FUNNEL = mat("M_Funnel", (0.85, 0.55, 0.06), rough=0.4, coat=0.2)

# ================================================================== the SEA (Ocean modifier, time keyed linearly)
def sea_mat(name):
    m = mat(name, (0.004, 0.06, 0.16), rough=0.06, coat=0.0)
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["IOR"].default_value = 1.33
    p.inputs["Specular IOR Level"].default_value = 0.35
    nt = m.node_tree
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.0, 0.10, 0.20, 1); cr.color_ramp.elements[1].color = (0.01, 0.03, 0.10, 1)
    nt.links.new(lw.outputs["Facing"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    return m
M_SEA = sea_mat("M_Sea")
bpy.ops.mesh.primitive_plane_add(size=1, location=(-200, -260, 0))   # the Ocean tile grows +X/+Y from its origin: this centres it on (0,-60)
SEA = bpy.context.active_object; SEA.name = "SEA_Ocean"
oc = SEA.modifiers.new("Ocean", 'OCEAN'); oc.geometry_mode = 'GENERATE'
oc.resolution = 12; oc.spatial_size = 80; oc.repeat_x = 6; oc.repeat_y = 6
oc.wave_scale = 0.55; oc.choppiness = 0.9; oc.wind_velocity = 9.0; oc.random_seed = 35; oc.use_normals = True
oc.time = 0.0; oc.keyframe_insert("time", frame=1); oc.time = END / 60.0 * 0.8; oc.keyframe_insert("time", frame=END)
def _fcurves(action):
    try:
        for fc in action.fcurves: yield fc
    except AttributeError:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves: yield fc
for fc in _fcurves(SEA.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
SEA.data.materials.append(M_SEA)
for p_ in SEA.data.polygons: p_.use_smooth = True
to_col(SEA, C_SEA)
bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, -0.02))
FAR = bpy.context.active_object; FAR.name = "SEA_Far"; FAR.data.materials.append(M_SEA); to_col(FAR, C_SEA)
# punch a hole in the far plane under the ocean tile so the two never fight (the tile spans 480 m)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=1); bpy.ops.object.mode_set(mode='OBJECT')
bm = bmesh.new(); bm.from_mesh(FAR.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=40, use_grid_fill=True)
kill = [f for f in bm.faces if abs(f.calc_center_median().x) < 220 and abs(f.calc_center_median().y + 60) < 220]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(FAR.data); bm.free()

# ================================================================== the ICEBERG
def ice_mat():
    m = mat("M_Ice", (0.85, 0.95, 1.0), rough=0.42, coat=0.15)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gm = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(gm.outputs["Normal"], sep.inputs[0])
    nz0 = nt.nodes.new("ShaderNodeTexNoise"); nz0.inputs["Scale"].default_value = 0.15; nz0.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Object"], nz0.inputs["Vector"])
    fz = nt.nodes.new("ShaderNodeMath"); fz.operation = 'MULTIPLY_ADD'; fz.inputs[1].default_value = 0.5; fz.inputs[2].default_value = 0.5
    L(sep.outputs["Z"], fz.inputs[0])
    fz2 = nt.nodes.new("ShaderNodeMath"); fz2.operation = 'ADD'; L(fz.outputs[0], fz2.inputs[0])
    nzs = nt.nodes.new("ShaderNodeMath"); nzs.operation = 'MULTIPLY_ADD'; nzs.inputs[1].default_value = 0.35; nzs.inputs[2].default_value = -0.17
    L(nz0.outputs["Fac"], nzs.inputs[0]); L(nzs.outputs[0], fz2.inputs[1])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.04, 0.32, 0.80, 1); cr.color_ramp.elements[0].position = 0.12
    cr.color_ramp.elements[1].color = (0.98, 0.99, 1.0, 1); cr.color_ramp.elements[1].position = 0.80
    e_ = cr.color_ramp.elements.new(0.45); e_.color = (0.55, 0.86, 1.0, 1)
    L(fz2.outputs[0], cr.inputs["Fac"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.8; vor.feature = 'DISTANCE_TO_EDGE'
    L(tc.outputs["Object"], vor.inputs["Vector"])
    snow = bpy.data.images.load(os.path.join(PH, "snow_02", "textures", "snow_02_diff_1k.jpg")); snow.name = "snow_02_diff"
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = snow; tx.projection = 'BOX'; tx.projection_blend = 0.3
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.25, 0.25, 0.25)
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], tx.inputs["Vector"])
    up = nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.75; up.inputs["From Max"].default_value = 0.95
    up.inputs["To Max"].default_value = 0.6
    L(sep.outputs["Z"], up.inputs["Value"])
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = 'RGBA'; L(up.outputs["Result"], mix1.inputs["Factor"])
    L(cr.outputs["Color"], mix1.inputs["A"]); L(tx.outputs["Color"], mix1.inputs["B"])
    # waterline: a wet, deeper turquoise band just above the sea
    sepo = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sepo.inputs[0])
    wl = nt.nodes.new("ShaderNodeMapRange"); wl.inputs["From Min"].default_value = -0.2; wl.inputs["From Max"].default_value = 0.5
    wl.inputs["To Min"].default_value = 1.0; wl.inputs["To Max"].default_value = 0.0; L(sepo.outputs["Z"], wl.inputs["Value"])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = 'RGBA'; L(wl.outputs["Result"], mix2.inputs["Factor"])
    L(mix1.outputs["Result"], mix2.inputs["A"]); mix2.inputs["B"].default_value = (0.02, 0.22, 0.55, 1)
    # ---- the red hull-paint smear: band at the waterline, on the spur, revealed along +X by the keyed property
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = 'OBJECT'; attr.attribute_name = '["reveal"]'
    zb = nt.nodes.new("ShaderNodeTexNoise"); zb.inputs["Scale"].default_value = 0.6; zb.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Object"], zb.inputs["Vector"])
    def m_(op, a_, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    zz = m_('ADD', sepo.outputs["Z"], m_('MULTIPLY', m_('SUBTRACT', zb.outputs["Fac"], 0.5), 2.2))
    band = m_('MULTIPLY', m_('GREATER_THAN', zz, SMEAR_Z[0]), m_('LESS_THAN', zz, SMEAR_Z[1]))
    yy = m_('GREATER_THAN', sepo.outputs["Y"], SPUR_Y - 7.0)
    xr = m_('ADD', SMEAR_X[0], m_('MULTIPLY', attr.outputs["Fac"], SMEAR_X[1] - SMEAR_X[0]))
    xm = m_('MULTIPLY', m_('LESS_THAN', m_('ADD', sepo.outputs["X"], m_('MULTIPLY', m_('SUBTRACT', zb.outputs["Fac"], 0.5), 3.0)), xr), m_('GREATER_THAN', sepo.outputs["X"], SMEAR_X[0] - 0.5))
    # streaks: noise stretched along x (the scrape direction)
    st = nt.nodes.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 2.2; st.inputs["Detail"].default_value = 10.0
    st.inputs["Roughness"].default_value = 0.6
    smp = nt.nodes.new("ShaderNodeMapping"); smp.inputs["Scale"].default_value = (0.07, 1.0, 3.2)
    smp.inputs["Rotation"].default_value = (0.0, math.radians(4.0), 0.0)
    L(tc.outputs["Object"], smp.inputs["Vector"]); L(smp.outputs["Vector"], st.inputs["Vector"])
    st2 = nt.nodes.new("ShaderNodeTexNoise"); st2.inputs["Scale"].default_value = 0.6; st2.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Object"], st2.inputs["Vector"])
    # density: 1 on a wavering core line ~1.45 m up, falling to 0 at the band edges; streak threshold rises with distance from it
    core_z = m_('ADD', 1.45, m_('MULTIPLY', m_('SUBTRACT', st2.outputs["Fac"], 0.5), 0.8))
    dist = m_('ABSOLUTE', m_('SUBTRACT', sepo.outputs["Z"], core_z))
    thr = m_('ADD', 0.36, m_('MULTIPLY', dist, 0.22))
    streak = m_('GREATER_THAN', st.outputs["Fac"], thr)
    st3 = nt.nodes.new("ShaderNodeTexNoise"); st3.inputs["Scale"].default_value = 1.1; st3.inputs["Detail"].default_value = 6.0
    sm3 = nt.nodes.new("ShaderNodeMapping"); sm3.inputs["Scale"].default_value = (0.35, 1.0, 1.4); L(tc.outputs["Object"], sm3.inputs["Vector"]); L(sm3.outputs["Vector"], st3.inputs["Vector"])
    # the core is worn through in ragged patches (a scrape, not a painted stripe)
    core = m_('MULTIPLY', m_('LESS_THAN', dist, m_('ADD', 0.10, m_('MULTIPLY', st2.outputs["Fac"], 0.16))), m_('GREATER_THAN', st3.outputs["Fac"], 0.42))
    mask = m_('MULTIPLY', m_('MULTIPLY', band, yy), m_('MULTIPLY', xm, m_('MAXIMUM', streak, core)))
    mix3 = nt.nodes.new("ShaderNodeMix"); mix3.data_type = 'RGBA'; L(mask, mix3.inputs["Factor"])
    L(mix2.outputs["Result"], mix3.inputs["A"]); mix3.inputs["B"].default_value = (*PAINT_RED, 1)
    L(mix3.outputs["Result"], p.inputs["Base Color"])
    ro = nt.nodes.new("ShaderNodeMapRange"); ro.inputs["To Min"].default_value = 0.22; ro.inputs["To Max"].default_value = 0.5
    L(mask, ro.inputs["Value"]); L(ro.outputs["Result"], p.inputs["Roughness"])
    # faint cyan glow in the crevices (cheap stand-in for ice translucency)
    em = nt.nodes.new("ShaderNodeMapRange"); em.inputs["From Min"].default_value = 0.0; em.inputs["From Max"].default_value = 0.06
    em.inputs["To Min"].default_value = 0.35; em.inputs["To Max"].default_value = 0.0; L(vor.outputs["Distance"], em.inputs["Value"])
    p.inputs["Emission Color"].default_value = (0.1, 0.6, 1.0, 1)
    L(m_('ADD', m_('MULTIPLY', m_('MULTIPLY', fz.outputs[0], 0.02), m_('SUBTRACT', 1.0, mask)), m_('MULTIPLY', mask, 0.35)), p.inputs["Emission Strength"])
    _ec = nt.nodes.new("ShaderNodeMix"); _ec.data_type = 'RGBA'; L(mask, _ec.inputs["Factor"]); _ec.inputs["A"].default_value = (0.1, 0.6, 1.0, 1); _ec.inputs["B"].default_value = (*PAINT_RED, 1)
    L(_ec.outputs["Result"], p.inputs["Emission Color"])
    # crystal bump (fine voronoi + noise), stronger facets
    v2 = nt.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 4.0; L(tc.outputs["Object"], v2.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9.0; L(tc.outputs["Object"], n2.inputs["Vector"])
    hsum = m_('ADD', m_('MULTIPLY', v2.outputs["Distance"], 0.7), m_('MULTIPLY', n2.outputs["Fac"], 0.3))
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.03
    L(hsum, bp.inputs["Height"]); L(bp.outputs["Normal"], p.inputs["Normal"])
    return m

PAINT_RED = (0.78, 0.06, 0.02)
def blob(loc, scale, subd=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subd, radius=1.0, location=loc)
    o = bpy.context.active_object; o.scale = scale; bpy.ops.object.transform_apply(scale=True)
    return o
parts = [blob((0, -140, 2), (27, 22, 20)), blob((-9, -146, 10), (15, 13, 26)), blob((10, -136, 6), (14, 12, 15)),
         blob((0, -124, 3.0), (21.0, 12.5, 11.0)), blob((-14, -128, 3), (10, 9, 10))]
BERG = join(parts, "BERG_Ice"); to_col(BERG, C_BERG)
rm = BERG.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.55
t1 = bpy.data.textures.new("berg_facets", 'VORONOI'); t1.noise_scale = 9.0; t1.distance_metric = 'DISTANCE'
d1 = BERG.modifiers.new("facets", 'DISPLACE'); d1.texture = t1; d1.strength = 4.5; d1.mid_level = 0.5; d1.texture_coords = 'GLOBAL'
t2 = bpy.data.textures.new("berg_noise", 'CLOUDS'); t2.noise_scale = 2.5; t2.noise_depth = 3
d2 = BERG.modifiers.new("noise", 'DISPLACE'); d2.texture = t2; d2.strength = 0.9; d2.mid_level = 0.5; d2.texture_coords = 'GLOBAL'
dc = BERG.modifiers.new("facet_cut", 'DECIMATE'); dc.decimate_type = 'COLLAPSE'; dc.ratio = 0.3
bpy.context.view_layer.objects.active = BERG
for md in list(BERG.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
sdb = BERG.modifiers.new("soften", 'SUBSURF'); sdb.levels = 2; sdb.render_levels = 2
t3 = bpy.data.textures.new("berg_ice_noise", 'CLOUDS'); t3.noise_scale = 1.6; t3.noise_depth = 4; t3.noise_basis = 'VORONOI_F2'
d3 = BERG.modifiers.new("ice_noise", 'DISPLACE'); d3.texture = t3; d3.strength = 0.55; d3.mid_level = 0.5; d3.texture_coords = 'GLOBAL'
t4 = bpy.data.textures.new("berg_ice_fine", 'CLOUDS'); t4.noise_scale = 0.45; t4.noise_depth = 2
d4 = BERG.modifiers.new("ice_fine", 'DISPLACE'); d4.texture = t4; d4.strength = 0.14; d4.mid_level = 0.5; d4.texture_coords = 'GLOBAL'
for md in list(BERG.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
# keep everything above z=3.5 leaning AWAY from the liner lane; the spur's waterline tip is the only contact
me = BERG.data
low = [v.co.y for v in me.vertices if 0.4 < v.co.z < 3.2 and abs(v.co.x) < 6]
SPUR_Y = max(low) - 1.5
from mathutils import noise as mnoise, Vector
# the berg's lane side is one steep ice cliff: the waterline foot is the contact, the face above leans back;
# the face keeps small irregular facets (only ever pushed AWAY from the lane)
_wall = []
for v in me.vertices:
    lim = SPUR_Y - 0.15 if v.co.z < 3.5 else SPUR_Y - 1.2 - 0.22 * (v.co.z - 3.5)
    if v.co.y > lim + 0.6: _wall.append(v.index)          # near the cliff plane: these get the cliff's own ice texture
    if v.co.y > lim:
        _wall.append(v.index)
        v.co.y = lim - (v.co.y - lim) * 0.05 - 0.32 * (1.0 + max(-1.0, min(1.0, 1.4 * mnoise.fractal(Vector((v.co.x * 0.16, v.co.z * 0.22, 3.1)), 0.5, 2.0, 2)))) * (0.4 if v.co.z < 3.5 else 1.0)
# the clamped cliff gets the same natural ice as the rest: smoothed seams, then an INWARD-only displacement
# (mid level 1.0: every offset points away from the lane), only on the cliff's vertex group
vg = BERG.vertex_groups.new(name="cliff"); vg.add(sorted(set(_wall)), 1.0, 'REPLACE')
sm_ = BERG.modifiers.new("cliff_smooth", 'SMOOTH'); sm_.factor = 0.6; sm_.iterations = 6; sm_.vertex_group = "cliff"
d5 = BERG.modifiers.new("cliff_ice", 'DISPLACE'); d5.texture = t3; d5.strength = 0.5; d5.mid_level = 1.0
d5.texture_coords = 'GLOBAL'; d5.vertex_group = "cliff"
d6 = BERG.modifiers.new("cliff_fine", 'DISPLACE'); d6.texture = t4; d6.strength = 0.12; d6.mid_level = 1.0
d6.texture_coords = 'GLOBAL'; d6.vertex_group = "cliff"
bpy.context.view_layer.objects.active = BERG
for md in list(BERG.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
me = BERG.data
SPUR_Y = max(v.co.y for v in me.vertices if v.co.z > -12)
for p_ in me.polygons: p_.use_smooth = True
SMEAR_Z = (0.6, 2.6)
_wx = [v.co.x for v in me.vertices if v.co.y > SPUR_Y - 0.9 and 0.5 < v.co.z < 2.5]
SMEAR_X = (min(_wx) + 1.5, max(_wx) - 1.5)
print("LOG cliff contact x range", round(min(_wx), 1), round(max(_wx), 1))
BERG["reveal"] = 1.0
BERG.data.materials.append(ice_mat())
print("LOG berg faces", len(me.polygons), "spur tip y", round(SPUR_Y, 3))
sc["SPUR_Y"] = SPUR_Y

# ================================================================== his STEAMSHIP (procedural hull + deck + rail; stationary)
SY = 20.0; HL = 70.0
def hb(x):
    if x >= 0: return 10.0 * max(0.0, 1 - (x / HL) ** 2.2) ** 0.6
    return 10.0 * max(0.0, 1 - (-x / HL) ** 4) ** 0.5
def hull_mesh():
    bm = bmesh.new(); xs = [(-HL + 0.02) + i * 1.0 for i in range(int(2 * HL) - 1)] + [HL - 0.02]
    prof = [(1.0, DZ), (1.0, DZ - 2.5), (0.97, 0.0), (0.9, -4.0), (0.6, -6.5), (0.0, -7.0)]
    rings = []
    for x in xs:
        h = max(hb(x), 0.05); r = []
        for s in (1, -1):
            pts = prof if s == 1 else list(reversed(prof))
            for k, z in pts:
                if s == -1 and k == 0.0: continue
                r.append(bm.verts.new((x, SY - s * h * k, z)))
        rings.append(r)
    n = len(rings[0])
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
    for r in (rings[0], rings[-1]):
        bm.faces.new(r)
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me_ = bpy.data.meshes.new("SHIP_Hull"); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new("SHIP_Hull", me_); C_SHIP.objects.link(o)
    return o
HULL = hull_mesh()
def hull_paint():
    m = mat("M_Hull", (0.012, 0.014, 0.02), rough=0.3, coat=0.4)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    def m_(op, a_, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    # portholes: a row of round brass-rimmed glass every 2.4 m, 1.8 m below the deck edge
    fx = m_('SUBTRACT', m_('FRACT', m_('DIVIDE', sep.outputs["X"], 2.4)), 0.5)
    dz = m_('DIVIDE', m_('SUBTRACT', sep.outputs["Z"], DZ - 1.8), 2.4)
    r = m_('SQRT', m_('ADD', m_('MULTIPLY', fx, fx), m_('MULTIPLY', dz, dz)))
    glass = m_('LESS_THAN', r, 0.09); rim = m_('MULTIPLY', m_('LESS_THAN', r, 0.12), m_('SUBTRACT', 1.0, glass))
    stripe = m_('MULTIPLY', m_('GREATER_THAN', sep.outputs["Z"], DZ - 0.45), m_('LESS_THAN', sep.outputs["Z"], DZ - 0.25))
    c1 = nt.nodes.new("ShaderNodeMix"); c1.data_type = 'RGBA'; L(stripe, c1.inputs["Factor"])
    c1.inputs["A"].default_value = (0.012, 0.014, 0.02, 1); c1.inputs["B"].default_value = (0.9, 0.88, 0.82, 1)
    c2 = nt.nodes.new("ShaderNodeMix"); c2.data_type = 'RGBA'; L(rim, c2.inputs["Factor"]); L(c1.outputs["Result"], c2.inputs["A"])
    c2.inputs["B"].default_value = (0.95, 0.62, 0.2, 1)
    c3 = nt.nodes.new("ShaderNodeMix"); c3.data_type = 'RGBA'; L(glass, c3.inputs["Factor"]); L(c2.outputs["Result"], c3.inputs["A"])
    c3.inputs["B"].default_value = (0.25, 0.45, 0.6, 1)
    L(c3.outputs["Result"], p.inputs["Base Color"]); L(rim, p.inputs["Metallic"])
    return m
HULL.data.materials.append(hull_paint())
for p_ in HULL.data.polygons: p_.use_smooth = True
bv = HULL.modifiers.new("bev", 'BEVEL'); bv.width = 0.05; bv.segments = 2; bv.limit_method = 'ANGLE'
# deck: the hull outline at z=DZ, planked
def outline(inset=0.0, step=1.0):
    pts = []
    xs = [(-HL + 0.4) + i * step for i in range(int((2 * HL - 0.8) / step) + 1)]
    for x in xs: pts.append((x, SY - max(hb(x) - inset, 0.02)))
    for x in reversed(xs): pts.append((x, SY + max(hb(x) - inset, 0.02)))
    return pts
bm = bmesh.new(); vs = [bm.verts.new((x, y, DZ + 0.001)) for x, y in outline(0.05)]
bm.faces.new(vs); me_ = bpy.data.meshes.new("SHIP_Deck"); bm.to_mesh(me_); bm.free()
DECK = bpy.data.objects.new("SHIP_Deck", me_); C_SHIP.objects.link(DECK); DECK.data.materials.append(M_DECK)
so = DECK.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.08; so.offset = -1.0
# the rail: teak cap (curve, rectangular profile) + two round bars + stanchions, following the outline 0.1 m inboard
def rail_curve(name, z, prof_w, prof_h, material, round_=False, inset=0.1):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp_ = cu.splines.new('POLY'); pts = outline(inset, 0.5); sp_.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts): sp_.points[i].co = (x, y, z, 1)
    sp_.use_cyclic_u = True
    if round_:
        cu.bevel_depth = prof_w; cu.bevel_resolution = 3
    else:
        cu.bevel_mode = 'PROFILE'; cu.bevel_depth = 0.0
        pc = bpy.data.curves.new(name + "_prof", 'CURVE'); ps = pc.splines.new('POLY'); ps.points.add(3)
        for i, (u, v) in enumerate(((-prof_w / 2, -prof_h / 2), (prof_w / 2, -prof_h / 2), (prof_w / 2, prof_h / 2), (-prof_w / 2, prof_h / 2))):
            ps.points[i].co = (u, v, 0, 1)
        ps.use_cyclic_u = True; po = bpy.data.objects.new(name + "_prof", pc); C_SHIP.objects.link(po); po.hide_render = True; po.hide_viewport = True
        cu.bevel_mode = 'OBJECT'; cu.bevel_object = po
    o = bpy.data.objects.new(name, cu); C_SHIP.objects.link(o); cu.materials.append(material)
    return o
RAIL_TOP = DZ + 1.05
RAILCAP = rail_curve("SHIP_RailCap", RAIL_TOP - 0.03, 0.16, 0.06, M_TEAK)
rail_curve("SHIP_RailBar1", DZ + 0.70, 0.016, 0, M_WHITE, round_=True)
rail_curve("SHIP_RailBar2", DZ + 0.36, 0.016, 0, M_WHITE, round_=True)
stan = []
for x, y in outline(0.1, 1.5):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=1.02, location=(x, y, DZ + 0.51), vertices=10)
    stan.append(bpy.context.active_object)
STAN = join(stan, "SHIP_Stanchions"); STAN.data.materials.append(M_WHITE); to_col(STAN, C_SHIP)
RAIL_Y = SY - (hb(0.0) - 0.1)          # rail centre line at the steward (x=0)
# deckhouses (two tiers, white with rows of windows) + bridge
def windows_mat(name, z0, pitch=2.0, wz=0.9, ww=0.55):
    m = mat(name, (0.88, 0.86, 0.80), rough=0.35, coat=0.2)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    def m_(op, a_, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    u = m_('ADD', sep.outputs["X"], sep.outputs["Y"])
    fx = m_('ABSOLUTE', m_('SUBTRACT', m_('FRACT', m_('DIVIDE', u, pitch)), 0.5))
    wz_ = m_('ABSOLUTE', m_('SUBTRACT', sep.outputs["Z"], z0))
    win = m_('MULTIPLY', m_('LESS_THAN', fx, ww / pitch / 2), m_('LESS_THAN', wz_, wz / 2))
    c = nt.nodes.new("ShaderNodeMix"); c.data_type = 'RGBA'; L(win, c.inputs["Factor"])
    c.inputs["A"].default_value = (0.88, 0.86, 0.80, 1); c.inputs["B"].default_value = (0.05, 0.10, 0.16, 1)
    L(c.outputs["Result"], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; rr.inputs["To Max"].default_value = 0.05
    L(win, rr.inputs["Value"]); L(rr.outputs["Result"], p.inputs["Roughness"])
    return m
DH1 = box("SHIP_House1", (68, 12.0, 3.0), (-4, SY, DZ + 1.5), windows_mat("M_House1", DZ + 1.6), bevel=0.06)
DH2 = box("SHIP_House2", (50, 10.0, 2.6), (-6, SY, DZ + 4.3), windows_mat("M_House2", DZ + 4.4, pitch=2.6), bevel=0.06)
BR = box("SHIP_Bridge", (6, 13.0, 2.4), (21, SY, DZ + 6.8), windows_mat("M_Bridge", DZ + 6.9, pitch=1.4, ww=0.9), bevel=0.05)
for o in (DH1, DH2, BR): to_col(o, C_SHIP)
for nm, size, loc in (("SHIP_HouseCap1", (68.6, 12.6, 0.12), (-4, SY, DZ + 3.06)), ("SHIP_HouseCap2", (50.6, 10.6, 0.12), (-6, SY, DZ + 5.66)),
                      ("SHIP_BridgeCap", (6.8, 14.0, 0.14), (21, SY, DZ + 8.07))):
    to_col(box(nm, size, loc, M_TEAK, bevel=0.02), C_SHIP)
# the funnel: mustard with a black top and two rivet bands
FUN = cyl("SHIP_Funnel", 2.6, 14.0, (-8, SY, DZ + 5.6 + 7.0), M_FUNNEL, verts=48)
FUN.scale = (1.0, 0.82, 1.0); FUN.rotation_euler = (0, math.radians(-8), 0); to_col(FUN, C_SHIP)
FTOP = cyl("SHIP_FunnelTop", 2.63, 2.6, (-8 - 1.8, SY, DZ + 5.6 + 12.9), M_BLACK, verts=48)
FTOP.scale = (1.0, 0.82, 1.0); FTOP.rotation_euler = (0, math.radians(-8), 0); to_col(FTOP, C_SHIP)
for k, zz in enumerate(()):
    b_ = cyl("SHIP_FunnelBand%d" % k, 2.66, 0.18, (-8 - (zz - DZ - 5.6) * math.tan(math.radians(8)), SY, zz), M_BLACK, verts=48)
    b_.scale = (1.0, 0.82, 1.0); b_.rotation_euler = (0, math.radians(-8), 0); to_col(b_, C_SHIP)
# masts with a yard, stays down to the deck edge
M_MAST = texmat("M_Mast", "wood_table_worn", scale=2.0, tint=(0.9, 0.6, 0.35), rough=0.4)
for k, x in enumerate((48.0, -50.0)):
    to_col(cyl("SHIP_Mast%d" % k, 0.32, 30, (x, SY, DZ + 15), M_MAST, verts=16), C_SHIP)
    to_col(cyl("SHIP_Yard%d" % k, 0.14, 11, (x, SY, DZ + 22), M_MAST, rot=(math.radians(90), 0, 0), verts=12), C_SHIP)
    for s in (1, -1):
        for dx in (-3.0, 3.0):
            cu = bpy.data.curves.new("stay", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.025
            sp_ = cu.splines.new('POLY'); sp_.points.add(1)
            sp_.points[0].co = (x, SY, DZ + 28, 1); sp_.points[1].co = (x + dx, SY + s * (hb(x + dx) - 0.15), DZ + 1.0, 1)
            o = bpy.data.objects.new("SHIP_Stay", cu); C_SHIP.objects.link(o); cu.materials.append(M_IRON)
# ventilator cowls (curved pipe + bell mouth), white with red-lead... (kept white/black, no red near the story red)
def cowl(name, x, y, h):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.35; cu.bevel_resolution = 4; cu.use_fill_caps = False
    sp_ = cu.splines.new('BEZIER'); sp_.bezier_points.add(1)
    a_, b_ = sp_.bezier_points
    a_.co = (x, y, DZ); a_.handle_left = (x, y, DZ - 0.5); a_.handle_right = (x, y, DZ + h * 0.8)
    b_.co = (x + 0.9, y, DZ + h + 0.6); b_.handle_left = (x + 0.2, y, DZ + h + 0.6); b_.handle_right = (x + 1.4, y, DZ + h + 0.6)
    tp = bpy.data.curves.new(name + "_taper", 'CURVE'); ts = tp.splines.new('POLY'); ts.points.add(2)
    for i, (u, v) in enumerate(((0, 1.0), (0.75, 1.0), (1.0, 1.9))): ts.points[i].co = (u, v, 0, 1)
    to_ = bpy.data.objects.new(name + "_taper", tp); C_SHIP.objects.link(to_); to_.hide_render = True; to_.hide_viewport = True
    cu.taper_object = to_
    o = bpy.data.objects.new(name, cu); C_SHIP.objects.link(o); cu.materials.append(M_WHITE)
    so_ = o.modifiers.new("solid", 'SOLIDIFY'); so_.thickness = 0.04
    return o
for k, (x, h) in enumerate(((10, 2.4), (-20, 2.6), (33, 2.0), (-36, 2.2))):
    cowl("SHIP_Cowl%d" % k, x, SY - 7.4 if k % 2 == 0 else SY + 7.4, h)
# lifeboats on the upper house (simple clinker-like hulls), white with teak gunwales
def boat(name, loc):
    bm = bmesh.new(); L_ = 7.5; prev = None; rows = []
    for i in range(16):
        u = i / 15; x = (u - 0.5) * L_; w = 1.0 * math.sin(math.pi * max(0.02, min(0.98, u))) ** 0.6
        row = [bm.verts.new((x, s * w * k, -0.9 * (1 - k ** 2) ** 0.5)) for s, k in ((-1, 1.0), (-1, 0.6), (1, 0.0), (1, 0.6), (1, 1.0))]
        row[2].co.y = 0.0; rows.append(row)
    for r1, r2 in zip(rows, rows[1:]):
        for j in range(4): bm.faces.new((r1[j], r1[j + 1], r2[j + 1], r2[j]))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); C_SHIP.objects.link(o); o.location = loc
    o.data.materials.append(M_WHITE); so_ = o.modifiers.new("solid", 'SOLIDIFY'); so_.thickness = 0.05
    sd_ = o.modifiers.new("subd", 'SUBSURF'); sd_.levels = 1; sd_.render_levels = 2
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
for k, x in enumerate((-26, -16, 2, 12)):
    for s in (1, -1):
        boat("SHIP_Boat%d%s" % (k, "a" if s > 0 else "b"), (x, SY + s * 4.2, DZ + 6.9))

# ---- the steward's spot: bellows camera on the rail cap, a lifebuoy and the DA KRAS FILMS name board on the rail
CAMR = imp(os.path.join(DL, "camera", "camera.glb"), "PROP_BellowsCamera", target_dim=0.36, axis=1)
soften(CAMR, rough_min=0.3)
CAM_BASE = Vector((0.0, RAIL_Y + 0.02, RAIL_TOP))
CAMR.location = CAM_BASE; to_col(CAMR, C_SHIP); bpy.context.view_layer.update()
bb = [CAMR.matrix_world @ Vector(c) for c in CAMR.bound_box]
print("LOG camera prop bbox y", round(min(p.y for p in bb), 3), round(max(p.y for p in bb), 3), "z top", round(max(p.z for p in bb), 3))
sc["CAM_LENS"] = (0.0, min(p.y for p in bb) - 0.01, RAIL_TOP + 0.5 * (max(p.z for p in bb) - RAIL_TOP))
sc["CAM_BACK_Y"] = max(p.y for p in bb); sc["CAM_TOP_Z"] = max(p.z for p in bb)
sc["CAM_HALF_X"] = max(p.x for p in bb)
BUOY = imp(os.path.join(DL, "lifebuoy", "lifebuoy.glb"), "PROP_Lifebuoy", target_dim=0.76)
BUOY.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.objects.active = BUOY; bpy.ops.object.select_all(action='DESELECT'); BUOY.select_set(True)
bpy.ops.object.transform_apply(rotation=True)
bbz = [Vector(c) for c in BUOY.bound_box]
BUOY.location = (-1.20, RAIL_Y - 0.12 - max(v.y for v in bbz), RAIL_TOP - 0.06 - max(v.z for v in bbz)); to_col(BUOY, C_SHIP)
def logo_mat(name, dark=True, base=(0.93, 0.91, 0.85), rough=0.35):
    m = mat(name, base, rough=rough, coat=0.3)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    im = bpy.data.images.load(os.path.join(BRAND, "DaKrasFilms_logo_dark.png" if dark else "DaKrasFilms_logo_white.png"))
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.extension = 'CLIP'
    uv = nt.nodes.new("ShaderNodeUVMap")
    nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(tx.outputs["Alpha"], mx.inputs["Factor"]); mx.inputs["A"].default_value = (*base, 1)
    nt.links.new(tx.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    return m
def logo_plane(name, w, h, loc, rot, material, margin=0.12):
    """a plane w x h whose UVs map the logo (aspect 967:414) centred with a margin"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    la = 967 / 414; lw = w * (1 - 2 * margin); lh = lw / la
    if lh > h * (1 - 2 * margin): lh = h * (1 - 2 * margin); lw = lh * la
    uvl = o.data.uv_layers.active
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index].co
            uvl.data[li].uv = (0.5 + v.x / lw, 0.5 + v.y / lh)
    o.data.materials.append(material)
    return o
BOARD = box("PROP_NameBoard", (0.56, 0.035, 0.24), (-0.50, RAIL_Y - 0.10, RAIL_TOP - 0.24), M_TEAK, bevel=0.01)
to_col(BOARD, C_SHIP)
LOGO1 = logo_plane("PROP_NameBoardLogo", 0.50, 0.19, (-0.50, RAIL_Y - 0.10 - 0.0185, RAIL_TOP - 0.24), (math.radians(90), 0, 0),
                   logo_mat("M_LogoBoard", base=(0.95, 0.93, 0.86)), margin=0.05)
to_col(LOGO1, C_SHIP)

# ================================================================== floating DEBRIS beside the hull (keyed bobbing in 02)
CHAIR = imp(os.path.join(DL, "deckchair", "deckchair.glb"), "DEB_Chair0", target_dim=1.1)
CRATE = imp(os.path.join(DL, "crate", "crate.glb"), "DEB_Crate0", target_dim=0.9)
BUOY2 = BUOY.copy(); BUOY2.data = BUOY.data; BUOY2.name = "DEB_Buoy0"; C_SHIP.objects.link(BUOY2)
for o in (CHAIR, CRATE, BUOY2): soften(o, rough_min=0.4)
def plank(name, L_):
    o = box(name, (L_, 0.22, 0.06), (0, 0, 0), M_TEAK, bevel=0.01); return o
deb = []
rng = random.Random(4)
spots = [(0, 0)] * 22
kinds = ["chair", "plank", "crate", "buoy", "plank", "chair", "plank", "crate", "plank", "chair", "plank", "buoy",
         "chair", "plank", "crate", "plank", "chair", "buoy", "plank", "crate", "plank", "chair"]
for i, ((x, y), k) in enumerate(zip(spots, kinds)):
    if k == "chair": o = CHAIR if i == 0 else CHAIR.copy()
    elif k == "crate": o = CRATE if i == 2 else CRATE.copy()
    elif k == "buoy": o = BUOY2 if i == 3 else BUOY2.copy()
    else: o = plank("DEB_Plank%d" % i, rng.uniform(1.4, 2.6))
    o.name = "DEB_%s%d" % (k.capitalize(), i)
    o["home"] = (x, RAIL_Y - 4.0 + y * 0.9 - 2.0, 0.0)
    o["kind"] = k
    to_col(o, C_SHIP); deb.append(o)

# ================================================================== the LINER (four funnels; night replay only)
def not_lettering(o):
    """the model carries the ship's name and port as separate letter meshes on the bow and stern: leave them out"""
    mn = o.data.materials[0].name if o.data.materials and o.data.materials[0] else ""
    if not (mn == "material" or (mn.startswith("material.") and mn[9:].isdigit())): return True
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    if len(vs) < 100: return True
    xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
    zspan = max(zs) - min(zs); hspan = max(max(xs) - min(xs), max(ys) - min(ys))
    letter = 8 < zspan < 60 and hspan < 80 and (min(xs) > 1400 or max(xs) < -6500) and max(zs) < 2100
    if letter: LETTERS.append(o.name)
    return not letter
LETTERS = []
LIN = imp(os.path.join(DL, "titanic", "titanic.glb"), "LINER_Titanic", keep=not_lettering)
print("LOG liner lettering meshes left out", len(LETTERS))
# the ship's name and port are small gold letter islands in the gold sheer-line mesh: delete the small gold islands
gold = {i for i, m in enumerate(LIN.data.materials) if m and m.name.startswith("Color_D06")}
bm = bmesh.new(); bm.from_mesh(LIN.data); bm.faces.ensure_lookup_table()
seen = set(); kill = []
for f0 in bm.faces:
    if f0.index in seen or f0.material_index not in gold: continue
    st_ = [f0]; comp = []; seen.add(f0.index)
    while st_:
        f_ = st_.pop(); comp.append(f_)
        for e_ in f_.edges:
            for g_ in e_.link_faces:
                if g_.index not in seen and g_.material_index in gold: seen.add(g_.index); st_.append(g_)
    vs_ = {v for f_ in comp for v in f_.verts}
    span = max(max(v.co[i] for v in vs_) - min(v.co[i] for v in vs_) for i in range(3))
    if span < 150.0: kill.extend(comp)          # model units: letters are < 1.5 m; the sheer line and funnels are far longer
GOLD_C = [f_.calc_center_median().copy() for f_ in kill]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(LIN.data); bm.free()
print("LOG liner gold lettering faces removed", len(kill))
# imp() puts the origin at the bottom centre; scale to 269 m
ext = [LIN.matrix_world @ Vector(c) for c in LIN.bound_box]
Lx = max(p.x for p in ext) - min(p.x for p in ext); s_ = 269.0 / Lx
LIN.data.transform(Matrix.Scale(s_, 4))
# waterline: 1.6 m of the red boot-topping shows above the sea (model units: red top at 1409, keel at 907)
red_top = (1409 - 907) / 10719.14 * 269.0
LIN.data.transform(Matrix.Translation((0, 0, -(red_top - 1.6))))
for m in LIN.data.materials:
    if not m or not m.use_nodes: continue
    p = m.node_tree.nodes.get("Principled BSDF")
    if not p: continue
    if m.name.startswith("Color_B11"): p.inputs["Base Color"].default_value = (*PAINT_RED, 1); p.inputs["Roughness"].default_value = 0.4
    if m.name.startswith("Color_008"): p.inputs["Base Color"].default_value = (0.022, 0.024, 0.03, 1); p.inputs["Roughness"].default_value = 0.35
    if m.name.startswith("Color_008") or m.name.startswith("Color_B11"):
        nt_ = m.node_tree; L_ = nt_.links.new
        tc_ = nt_.nodes.new("ShaderNodeTexCoord"); mp_ = nt_.nodes.new("ShaderNodeMapping")
        mp_.inputs["Scale"].default_value = (1.0 / 360.0, 1.0, 1.0 / 90.0)          # model units: plates ~9 m x 2.3 m
        L_(tc_.outputs["Object"], mp_.inputs["Vector"])
        sw_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); L_(mp_.outputs["Vector"], sw_.inputs[0])
        cxz = nt_.nodes.new("ShaderNodeCombineXYZ"); L_(sw_.outputs["X"], cxz.inputs[0]); L_(sw_.outputs["Z"], cxz.inputs[1])
        br_ = nt_.nodes.new("ShaderNodeTexBrick"); br_.inputs["Scale"].default_value = 1.0; br_.inputs["Mortar Size"].default_value = 0.008
        br_.inputs["Brick Width"].default_value = 1.0; br_.inputs["Row Height"].default_value = 0.25; br_.offset = 0.5
        br_.inputs["Color1"].default_value = (1, 1, 1, 1); br_.inputs["Color2"].default_value = (0.86, 0.86, 0.86, 1); br_.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1)
        L_(cxz.outputs[0], br_.inputs["Vector"])
        def mm_(op, a, b):
            n_ = nt_.nodes.new("ShaderNodeMath"); n_.operation = op
            for i_, x_ in enumerate((a, b)):
                if isinstance(x_, (int, float)): n_.inputs[i_].default_value = x_
                else: L_(x_, n_.inputs[i_])
            return n_.outputs[0]
        sx_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); L_(cxz.outputs[0], sx_.inputs[0])
        rr_ = nt_.nodes.new("ShaderNodeMath"); rr_.operation = 'MULTIPLY'
        L_(mm_('GREATER_THAN', mm_('COSINE', mm_('MULTIPLY', sx_.outputs["X"], 6.2832 * 60.0), 0), 0.93), rr_.inputs[0])
        L_(mm_('GREATER_THAN', mm_('COSINE', mm_('MULTIPLY', sx_.outputs["Y"], 6.2832 * 8.0), 0), 0.80), rr_.inputs[1])
        # no Bump node (it cost ~10 s a frame): dark seam lines and plate tone in the colour, rivet heads lighter and glossier
        tone = nt_.nodes.new("ShaderNodeMix"); tone.data_type = 'RGBA'; tone.blend_type = 'MULTIPLY'; tone.inputs["Factor"].default_value = 1.0
        tone.inputs["A"].default_value = p.inputs["Base Color"].default_value[:]; L_(br_.outputs["Color"], tone.inputs["B"])
        riv = nt_.nodes.new("ShaderNodeMix"); riv.data_type = 'RGBA'; riv.blend_type = 'MIX'; L_(rr_.outputs[0], riv.inputs["Factor"])
        L_(tone.outputs["Result"], riv.inputs["A"]); riv.inputs["B"].default_value = tuple(min(1.0, c_ * 2.6) for c_ in p.inputs["Base Color"].default_value[:3]) + (1,)
        L_(riv.outputs["Result"], p.inputs["Base Color"])
        rgh = nt_.nodes.new("ShaderNodeMapRange"); L_(rr_.outputs[0], rgh.inputs["Value"])
        rgh.inputs["To Min"].default_value = p.inputs["Roughness"].default_value; rgh.inputs["To Max"].default_value = 0.18
        L_(rgh.outputs["Result"], p.inputs["Roughness"])
    if m.name.startswith("Color_D06"): p.inputs["Base Color"].default_value = (0.95, 0.62, 0.12, 1)
    if "Glass" in m.name: p.inputs["Emission Color"].default_value = (1.0, 0.75, 0.4, 1); p.inputs["Emission Strength"].default_value = 3.0
# plates of hull paint over the letter recesses: ray-sample the hull's outer envelope (window max ignores the recesses)
from mathutils.bvhtree import BVHTree as _BVH
GW = [c * s_ + Vector((0, 0, -(red_top - 1.6))) for c in GOLD_C]
_bm = bmesh.new(); _bm.from_mesh(LIN.data); TREE = _BVH.FromBMesh(_bm); _bm.free()
xs_all = [v.co.x for v in LIN.data.vertices]; XHI, XLO = max(xs_all), min(xs_all)
clusters = {"bowS": [c for c in GW if c.x > 0 and c.y < 0], "bowP": [c for c in GW if c.x > 0 and c.y > 0], "stern": [c for c in GW if c.x < 0 and c.z > 5.0]}
blk = [i for i, m in enumerate(LIN.data.materials) if m and m.name.startswith("Color_008")]
plates = []
for key, pts in clusters.items():
    if len(pts) < 5: continue
    lo = Vector([min(p_[i] for p_ in pts) for i in range(3)]); hi = Vector([max(p_[i] for p_ in pts) for i in range(3)])
    stern = key == "stern"
    a0, a1 = ((lo.y, hi.y) if stern else (lo.x, hi.x)); z0, z1 = lo.z - 0.15, hi.z + 0.15; a0 -= 0.25; a1 += 0.25
    na = max(2, int((a1 - a0) / 0.08)); nz = max(2, int((z1 - z0) / 0.08))
    depth = [[None] * (nz + 1) for _ in range(na + 1)]
    for i in range(na + 1):
        for j in range(nz + 1):
            a = a0 + (a1 - a0) * i / na; z = z0 + (z1 - z0) * j / nz
            if stern: h_ = TREE.ray_cast(Vector((XLO - 20, a, z)), Vector((1, 0, 0)), 60.0); d_ = h_[0].x if h_[0] else None
            else:
                sy = -1 if key == "bowS" else 1
                h_ = TREE.ray_cast(Vector((a, sy * 40.0, z)), Vector((0, -sy, 0)), 60.0); d_ = abs(h_[0].y) if h_[0] else None
            depth[i][j] = d_
    W_ = 5
    me_ = bpy.data.meshes.new("plate_" + key); bm_ = bmesh.new(); grid = {}
    for i in range(na + 1):
        for j in range(nz + 1):
            win = [depth[ii][jj] for ii in range(max(0, i - W_), min(na, i + W_) + 1) for jj in range(max(0, j - 2), min(nz, j + 2) + 1) if depth[ii][jj] is not None]
            if not win: continue
            a = a0 + (a1 - a0) * i / na; z = z0 + (z1 - z0) * j / nz
            if stern: co = Vector((min(win) - 0.02, a, z))
            else: sy = -1 if key == "bowS" else 1; co = Vector((a, sy * (max(win) + 0.02), z))
            grid[(i, j)] = bm_.verts.new(co)
    for i in range(na):
        for j in range(nz):
            q = [grid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if all(q): bm_.faces.new(q)
    bm_.to_mesh(me_); bm_.free()
    pl = bpy.data.objects.new("plate_" + key, me_); sc.collection.objects.link(pl)
    pl.data.materials.append(LIN.data.materials[blk[0]] if blk else M_BLACK)
    for p_ in pl.data.polygons: p_.use_smooth = True
    plates.append(pl)
    print("LOG lettering plate", key, "area", [round(v, 2) for v in (a0, a1, z0, z1)])
if plates:
    bpy.ops.object.select_all(action='DESELECT')
    for pl in plates: pl.select_set(True)
    LIN.select_set(True); bpy.context.view_layer.objects.active = LIN; bpy.ops.object.join()
# starboard half-beam at the waterline band (z -1..5): the lane is set so this side passes 10 cm off the spur tip
vs = [v.co for v in LIN.data.vertices if -1.0 < v.co.z < 5.0]
LIN_HB = -min(v.y for v in vs)
LIN_LEN = 269.0
LIN_BOW = max(v.co.x for v in LIN.data.vertices)
LANE_Y = SPUR_Y + 0.10 + LIN_HB
LIN.location = (-400, LANE_Y, 0.0)
sc["LANE_Y"] = LANE_Y; sc["LIN_BOW"] = LIN_BOW
to_col(LIN, C_LINER)
print("LOG liner half-beam", round(LIN_HB, 2), "lane y", round(LANE_Y, 2), "bow x local", round(LIN_BOW, 2))
# scrape effects: an emitter that rides the contact point (sparks) + ice chunks + splash rings
bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0, SPUR_Y + 0.05, 1.6), rotation=(math.radians(90), 0, 0))
EMI = bpy.context.active_object; EMI.name = "FX_SparkEmitter"; to_col(EMI, C_LINER)
M_SPARK = mat("M_Spark", (1.0, 0.5, 0.1), emit=((1.0, 0.45, 0.08), 25.0))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.022, location=(0, 0, -50))
SPK = bpy.context.active_object; SPK.name = "FX_Spark"; SPK.data.materials.append(M_SPARK); SPK.scale = (1, 1, 2.5); to_col(SPK, C_LINER)
ps = EMI.modifiers.new("sparks", 'PARTICLE_SYSTEM').particle_system; pst = ps.settings
pst.count = 900; pst.frame_start = 726; pst.frame_end = 806; pst.lifetime = 22; pst.lifetime_random = 0.5
pst.emit_from = 'FACE'; pst.normal_factor = 6.0; pst.factor_random = 4.0; pst.object_align_factor = (14.0, 0, 0)
pst.render_type = 'OBJECT'; pst.instance_object = SPK; pst.particle_size = 1.0; pst.size_random = 0.6
pst.use_rotations = True; pst.rotation_mode = 'VEL'
pst.effector_weights.gravity = 1.0
EMI.show_instancer_for_render = False
M_ICECHUNK = BERG.data.materials[0]
for i in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -60))
    o = bpy.context.active_object; o.name = "FX_Chunk%d" % i
    tch = bpy.data.textures.get("chunk_facets") or bpy.data.textures.new("chunk_facets", 'VORONOI')
    dch = o.modifiers.new("facets", 'DISPLACE'); dch.texture = tch; dch.strength = 0.35
    sz = random.uniform(0.22, 0.55); o.scale = (sz * random.uniform(0.8, 1.4), sz, sz * random.uniform(0.7, 1.2))
    for v in o.data.vertices: v.co *= random.uniform(0.75, 1.15)
    o.data.materials.append(M_ICECHUNK); to_col(o, C_LINER)
M_FOAM = mat("M_Foam", (0.95, 0.98, 1.0), rough=0.6, emit=((0.8, 0.9, 1.0), 0.4))
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=32, minor_segments=6, location=(0, 0, -60))
    o = bpy.context.active_object; o.name = "FX_Splash%d" % i; o.data.materials.append(M_FOAM); to_col(o, C_LINER)

# ================================================================== ROOMS: the darkroom (x 4998.4..5001.6) and the office (to the east)
def room_box(name, x0, x1, y0, y1, h, mat_wall, mat_floor, mat_ceil, holes=()):
    """walls as slabs (0.1 m) with optional rectangular holes [(wall, a0, a1, z0, z1)], floor and ceiling"""
    objs = []
    t = 0.1
    def slab(nm, lo, hi):
        c_ = [(lo[i] + hi[i]) / 2 for i in range(3)]; s_ = [hi[i] - lo[i] for i in range(3)]
        objs.append(box(nm, s_, c_, mat_wall, bevel=0.0))
    for wall in ("N", "S", "E", "W"):
        hs = [h_ for h_ in holes if h_[0] == wall]
        if wall in "NS":
            y = y1 if wall == "N" else y0; a0, a1 = x0 - t, x1 + t
            segs = [(a0, a1, 0, h)] if not hs else None
            if hs:
                _, b0, b1, z0, z1 = hs[0]; segs = [(a0, b0, 0, h), (b1, a1, 0, h), (b0, b1, z1, h)]
            for k, (u0, u1, z0, z1) in enumerate(segs):
                slab("%s_%s%d" % (name, wall, k), (u0, y - t / 2 + (t / 2 if wall == "N" else -t / 2), z0), (u1, y + t / 2 + (t / 2 if wall == "N" else -t / 2), z1))
        else:
            x = x1 if wall == "E" else x0; a0, a1 = y0, y1
            segs = [(a0, a1, 0, h)] if not hs else None
            if hs:
                _, b0, b1, z0, z1 = hs[0]; segs = [(a0, b0, 0, h), (b1, a1, 0, h), (b0, b1, z1, h)]
            for k, (u0, u1, z0, z1) in enumerate(segs):
                off = t / 2 if wall == "E" else -t / 2
                slab("%s_%s%d" % (name, wall, k), (x - t / 2 + off, u0, z0), (x + t / 2 + off, u1, z1))
    W_ = join(objs, name + "_Walls")
    F_ = box(name + "_Floor", (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, -0.025), mat_floor, bevel=0.0)
    Cc = box(name + "_Ceiling", (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.025), mat_ceil, bevel=0.0)
    for o in (W_, F_, Cc): to_col(o, C_ROOM)
    return W_
def plaster(name, c1, c2, scale=6.0):
    m = texmat(name, "painted_plaster_wall", scale=0.7, tint=c1, rough=0.8, bump=0.15, sat=0.6)
    return m
X0 = R0.x
M_DRWALL = plaster("M_DarkroomWall", (0.10, 0.30, 0.34), None)      # deep teal (reads deep crimson-teal under the safelight)
M_OFWALL = plaster("M_OfficeWall", (0.05, 0.32, 0.16), None)          # deep bottle green
M_CEIL = mat("M_Ceiling", (0.80, 0.74, 0.62), rough=0.9)
DOOR_Y = (-1.15, -0.15)
room_box("DR", X0 - 1.6, X0 + 1.6, -1.25, 1.8, 2.6, M_DRWALL, M_FLOORW, M_CEIL, holes=[("E", DOOR_Y[0], DOOR_Y[1], 0, 2.15)])
room_box("OF", X0 + 1.7, X0 + 8.0, -4.6, 2.0, 3.0, M_OFWALL, M_FLOORW, M_CEIL, holes=[("W", DOOR_Y[0], DOOR_Y[1], 0, 2.15)])
# door frames (white) and a short passage between the two walls
for nm, size, loc in (("RM_DoorJambS", (0.32, 0.08, 2.2), (X0 + 1.65, DOOR_Y[0] - 0.04, 1.1)), ("RM_DoorJambN", (0.32, 0.08, 2.2), (X0 + 1.65, DOOR_Y[1] + 0.04, 1.1)),
                      ("RM_DoorHead", (0.32, 1.16, 0.08), (X0 + 1.65, sum(DOOR_Y) / 2, 2.19))):
    to_col(box(nm, size, loc, M_WHITE, bevel=0.005), C_ROOM)
# ---- darkroom bench along the south wall (top z 0.92, front edge y = -0.45), three trays, bottles, a safelight
BENCH_TOP = 0.92; BENCH_FRONT = -0.45
to_col(box("DR_BenchTop", (2.6, 0.80, 0.05), (X0 - 0.15, -0.85, BENCH_TOP - 0.025), M_BENCH, bevel=0.006), C_ROOM)
for x in (-1.35, 1.05):
    to_col(box("DR_BenchLeg%.0f" % (x * 10), (0.07, 0.07, BENCH_TOP - 0.05), (X0 + x, BENCH_FRONT - 0.06, (BENCH_TOP - 0.05) / 2), M_BENCH, bevel=0.003), C_ROOM)
to_col(box("DR_BenchSkirt", (2.6, 0.03, 0.14), (X0 - 0.15, BENCH_FRONT - 0.02, BENCH_TOP - 0.12), M_BENCH, bevel=0.003), C_ROOM)
M_TRAY = mat("M_Tray", (0.92, 0.90, 0.86), rough=0.15, coat=0.6)        # white enamel
M_DEV = mat("M_Developer", (0.20, 0.12, 0.05), rough=0.02)
M_DEV.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
def tray(name, cx, cy, w=0.44, d=0.34, h=0.06):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h + h / 2))
    top = [f for f in bm.faces if f.normal.z > 0.5]; bmesh.ops.delete(bm, geom=top, context='FACES')
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); C_ROOM.objects.link(o); o.location = (cx, cy, BENCH_TOP)
    so_ = o.modifiers.new("solid", 'SOLIDIFY'); so_.thickness = 0.006; so_.offset = 1.0
    bv_ = o.modifiers.new("bev", 'BEVEL'); bv_.width = 0.008; bv_.segments = 3
    o.data.materials.append(M_TRAY)
    return o
TR = [tray("DR_Tray%d" % i, X0 + x, -0.80, ) for i, x in enumerate((-0.75, -0.15, 0.45))]
# print in the developer tray (the centre one, under his face): paper + image (factor keyed in 02)
def print_mat(name, border=0.06, img=None):
    m = mat(name, (0.95, 0.93, 0.86), rough=0.65, coat=0.0)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Specular IOR Level"].default_value = 0.2
    im = bpy.data.images.get("PhotoPrint") or bpy.data.images.new("PhotoPrint", 900, 1200)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.name = "PHOTO"
    uv = nt.nodes.new("ShaderNodeUVMap"); nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "DEVELOP"; mx.inputs["Factor"].default_value = 1.0
    mx.inputs["A"].default_value = (0.95, 0.93, 0.86, 1); nt.links.new(tx.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    return m
def print_plane(name, w, h, loc, rot, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material); to_col(o, C_ROOM)
    return o
PR_W, PR_H = 0.24, 0.32
M_PRINT_TRAY = print_mat("M_PrintTray")
PRINT_TRAY = print_plane("DR_PrintInTray", PR_W, PR_H, (X0 - 0.15, -0.80, BENCH_TOP + 0.012), (0, 0, math.radians(180)), M_PRINT_TRAY)
for i, tr in enumerate(TR):
    liq = print_plane("DR_Liquid%d" % i, 0.425, 0.325, (tr.location.x, -0.80, BENCH_TOP + 0.03), (0, 0, 0), mat("M_Liquid%d" % i, (0.25, 0.16, 0.10), rough=0.03))
    liq.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.10
# bottles on a shelf, a print line with prints drying, the safelight lamp housing over the bench
M_BOTTLE = mat("M_BrownGlass", (0.35, 0.12, 0.02), rough=0.08, coat=0.6)
to_col(box("DR_Shelf", (2.2, 0.22, 0.03), (X0 - 0.2, -1.08, 1.62), M_BENCH, bevel=0.004), C_ROOM)
for i in range(6):
    b_ = cyl("DR_Bottle%d" % i, 0.045, 0.22, (X0 - 1.0 + i * 0.3, -1.08, 1.745), M_BOTTLE, verts=20, bevel=0.01); to_col(b_, C_ROOM)
    nk = cyl("DR_BottleNeck%d" % i, 0.018, 0.07, (X0 - 1.0 + i * 0.3, -1.08, 1.89), M_BOTTLE, verts=12); to_col(nk, C_ROOM)
M_SAFE = mat("M_Safelight", (0.9, 0.05, 0.02), emit=((1.0, 0.05, 0.01), 18.0))
to_col(box("DR_SafeHousing", (0.34, 0.20, 0.24), (X0 + 0.95, -1.0, 2.15), M_IRON, bevel=0.01), C_ROOM)
SAFEGL = box("DR_SafeGlass", (0.28, 0.01, 0.18), (X0 + 0.95, -0.895, 2.15), M_SAFE, bevel=0.0); to_col(SAFEGL, C_ROOM)
light("DR_SafeKey", 'AREA', 260.0, (X0 + 0.7, -0.7, 2.25), rot=(math.radians(25), math.radians(-18), 0), size=0.5, color=(1.0, 0.07, 0.02), c=C_ROOM)
light("DR_SafeFill", 'AREA', 90.0, (X0 - 0.4, 0.9, 2.2), rot=(math.radians(-40), 0, 0), size=1.2, color=(1.0, 0.18, 0.08), c=C_ROOM)
light("DR_TrayAmber", 'AREA', 14.0, (X0 - 0.15, -0.95, 1.50), rot=(math.radians(-30), 0, 0), size=0.6, color=(1.0, 0.55, 0.28), c=C_ROOM)
light("OF_DoorGlow", 'POINT', 25.0, (X0 + 2.4, -0.7, 2.2), size=0.3, color=(1.0, 0.8, 0.6), c=C_ROOM)
light("DR_FaceFill", 'AREA', 40.0, (X0 + 0.2, -1.05, 1.35), rot=(math.radians(-90), 0, 0), size=0.6, color=(1.0, 0.35, 0.22), c=C_ROOM)
cu = bpy.data.curves.new("DR_Line", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.002
sp_ = cu.splines.new('POLY'); sp_.points.add(1); sp_.points[0].co = (X0 - 1.55, 1.2, 2.05, 1); sp_.points[1].co = (X0 + 1.2, 1.2, 2.05, 1)
o = bpy.data.objects.new("DR_Line", cu); C_ROOM.objects.link(o); cu.materials.append(M_IRON)
for i, x in enumerate((-1.1, -0.6, -0.1)):
    pp = print_plane("DR_Drying%d" % i, 0.2, 0.26, (X0 + x, 1.2, 1.9), (math.radians(90), 0, 0), mat("M_Drying%d" % i, (0.9, 0.86, 0.78), rough=0.4))
# ---- the office: wooden desk with the mounted print under a stand magnifier, a lamp, a display table with the liner model, an easel
DESK = imp(os.path.join(DL, "desk", "desk.glb"), "OF_Desk", target_dim=0.80, axis=2)
DESK.rotation_euler = (0, 0, math.radians(90)); DESK.location = (X0 + 4.6, 0.25, 0.0); to_col(DESK, C_ROOM)
bpy.context.view_layer.update()
dbb = [DESK.matrix_world @ Vector(c) for c in DESK.bound_box]
DESK_TOP = max(p.z for p in dbb); DESK_Y = (min(p.y for p in dbb), max(p.y for p in dbb)); DESK_X = (min(p.x for p in dbb), max(p.x for p in dbb))
print("LOG desk top", round(DESK_TOP, 3), "y", [round(v, 3) for v in DESK_Y], "x", [round(v, 3) for v in DESK_X])
sc["DESK_TOP"] = DESK_TOP; sc["DESK_Y"] = DESK_Y; sc["DESK_X"] = DESK_X
# mount card (cream, with the DA KRAS FILMS studio stamp at the bottom) + the print on it
MOUNT_W, MOUNT_H = 0.40, 0.56
MC = Vector((X0 + 4.85, (DESK_Y[0] + DESK_Y[1]) / 2 - 0.12, DESK_TOP + 0.004))
MOUNT = box("OF_Mount", (MOUNT_W, MOUNT_H, 0.006), MC + Vector((0, 0, -0.001)), mat("M_Mount", (0.86, 0.80, 0.66), rough=0.6), bevel=0.001)
to_col(MOUNT, C_ROOM)
M_PRINT_DESK = print_mat("M_PrintDesk")
PRINT_DESK = print_plane("OF_PrintOnMount", 0.30, 0.40, MC + Vector((0, 0.05, 0.0035)), (0, 0, 0), M_PRINT_DESK)
LOGO2 = logo_plane("OF_MountStamp", 0.30, 0.10, MC + Vector((0, -0.225, 0.0032)), (0, 0, 0), logo_mat("M_LogoMount", base=(0.86, 0.80, 0.66), rough=0.6), margin=0.02)
to_col(LOGO2, C_ROOM)
# stand magnifier: brass foot, column, arm, the lens head (imported magnifier with its handle in the arm's clamp)
MAG = imp(os.path.join(DL, "magnifier", "magnifier.glb"), "OF_MagnifierHead", target_dim=0.36, axis=2)
soften(MAG, rough_min=0.2)
FOOT = cyl("OF_MagFoot", 0.08, 0.02, (MC.x + 0.33, MC.y + 0.22, DESK_TOP + 0.01), M_BRASS, verts=32, bevel=0.004); to_col(FOOT, C_ROOM)
COLM = cyl("OF_MagColumn", 0.009, 0.34, (MC.x + 0.33, MC.y + 0.22, DESK_TOP + 0.19), M_BRASS, verts=16); to_col(COLM, C_ROOM)
ARM = cyl("OF_MagArm", 0.007, 0.26, (MC.x + 0.21, MC.y + 0.16, DESK_TOP + 0.345), M_BRASS, verts=12,
          rot=(0, math.radians(90), math.atan2(-0.06, -0.12))); to_col(ARM, C_ROOM)
# the magnifier head lies flat-ish over the print: handle toward the arm, lens 26 cm above the print
MAG.rotation_euler = (math.radians(90), 0, math.radians(90 + 27)); MAG.location = (MC.x + 0.10, MC.y + 0.05, DESK_TOP + 0.255)
to_col(MAG, C_ROOM)
LAMP = imp(os.path.join(DL, "lamp", "lamp.glb"), "OF_DeskLamp", target_dim=0.42, axis=2)
LAMP.location = (DESK_X[0] + 0.28, DESK_Y[1] - 0.22, DESK_TOP); LAMP.rotation_euler = (0, 0, math.radians(200)); to_col(LAMP, C_ROOM)
# books and an ink stand on the desk (colour)
for i, (c_, sz, lc) in enumerate((((0.55, 0.05, 0.05), (0.26, 0.19, 0.05), (DESK_X[1] - 0.30, DESK_Y[1] - 0.20, DESK_TOP + 0.025)),
                                  ((0.05, 0.15, 0.45), (0.25, 0.18, 0.04), (DESK_X[1] - 0.29, DESK_Y[1] - 0.21, DESK_TOP + 0.07)),
                                  ((0.75, 0.50, 0.05), (0.22, 0.16, 0.035), (DESK_X[1] - 0.31, DESK_Y[1] - 0.20, DESK_TOP + 0.108)))):
    to_col(box("OF_Book%d" % i, sz, lc, mat("M_Book%d" % i, c_, rough=0.5), bevel=0.004), C_ROOM)
# display table with the liner model (the same model, 1.5 m), on two brass cradles; an easel with the enlargement behind it
TB_C = Vector((X0 + 5.1, -2.55, 0.0)); TB_TOP = 0.86
to_col(box("OF_TableTop", (2.0, 0.6, 0.05), TB_C + Vector((0, 0, TB_TOP - 0.025)), M_BENCH, bevel=0.008), C_ROOM)
for dx in (-0.92, 0.92):
    for dy in (-0.25, 0.25):
        to_col(box("OF_TableLeg", (0.06, 0.06, TB_TOP - 0.05), TB_C + Vector((dx, dy, (TB_TOP - 0.05) / 2)), M_BENCH, bevel=0.004), C_ROOM)
MODEL = bpy.data.objects.new("OF_LinerModel", LIN.data); C_ROOM.objects.link(MODEL)
MODEL_S = 1.5 / 269.0
# the model sits on cradles with its keel 6 cm above the table: model z0 = table + cradle - keel depth
keel = min(v.co.z for v in LIN.data.vertices)
MODEL.scale = (MODEL_S,) * 3
MODEL.location = (TB_C.x - 0.02, TB_C.y + 0.02, TB_TOP + 0.06 - keel * MODEL_S)
sc["MODEL_BAND_Z"] = MODEL.location.z + 0.8 * MODEL_S       # red-band middle on the model (0.8 m above the sea line, scaled)
for dx in (-0.45, 0.45):
    to_col(box("OF_Cradle", (0.05, 0.12, 0.07), (MODEL.location.x + dx, MODEL.location.y, TB_TOP + 0.035), M_BRASS, bevel=0.006), C_ROOM)
M_PRINT_BIG = print_mat("M_PrintBig")
EZ_W, EZ_H = 0.72, 0.96
EASEL_C = Vector((X0 + 7.3, MODEL.location.y, 0.0))
_before = set(bpy.data.objects)
to_col(box("OF_EaselBoard", (EZ_W + 0.08, 0.02, EZ_H + 0.08), (EASEL_C.x, EASEL_C.y + 0.012, 1.40), M_BENCH, bevel=0.005), C_ROOM)
BIG = print_plane("OF_PrintBig", EZ_W, EZ_H, (EASEL_C.x, EASEL_C.y, 1.40), (math.radians(90), 0, 0), M_PRINT_BIG)
for dx in (-0.36, 0.36):
    to_col(cyl("OF_EaselLeg", 0.018, 1.95, (EASEL_C.x + dx, EASEL_C.y + 0.05, 0.96), M_BENCH, rot=(math.radians(-6), 0, 0), verts=10), C_ROOM)
to_col(box("OF_EaselLedge", (EZ_W + 0.1, 0.07, 0.03), (EASEL_C.x, EASEL_C.y - 0.02, 1.40 - EZ_H / 2 - 0.03), M_BENCH, bevel=0.004), C_ROOM)
EZ = bpy.data.objects.new("OF_Easel", None); C_ROOM.objects.link(EZ); EZ.location = EASEL_C
bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o not in _before and o is not EZ]:
    mw = o.matrix_world.copy(); o.parent = EZ; o.matrix_parent_inverse = EZ.matrix_world.inverted(); o.matrix_world = mw
EZ.rotation_euler.z = math.radians(-90)
sc["EASEL"] = (EASEL_C.x, EASEL_C.y, 1.40)
# office lights: warm practical, a window-like key from the north-east, a cool rim
light("OF_LampLight", 'POINT', 30.0, (LAMP.location.x + 0.05, LAMP.location.y - 0.12, DESK_TOP + 0.33), size=0.08, color=(1.0, 0.72, 0.42), c=C_ROOM)
light("OF_Key", 'AREA', 200.0, (X0 + 3.4, -2.2, 2.6), rot=(math.radians(55), 0, math.radians(-35)), size=1.6, color=(1.0, 0.88, 0.72), c=C_ROOM)
light("OF_Fill", 'AREA', 120.0, (X0 + 6.8, -3.2, 2.5), rot=(math.radians(50), 0, math.radians(40)), size=1.8, color=(0.85, 0.92, 1.0), c=C_ROOM)
light("OF_Rim", 'AREA', 45.0, (X0 + 4.6, 1.8, 2.5), rot=(math.radians(-45), 0, 0), size=2.0, color=(1.0, 0.85, 0.7), c=C_ROOM)
light("OF_TableKey", 'AREA', 60.0, (X0 + 5.1, -3.6, 1.6), rot=(math.radians(80), 0, 0), size=1.0, color=(1.0, 0.92, 0.82), c=C_ROOM)
light("OF_EaselKey", 'AREA', 70.0, (X0 + 6.2, -3.4, 2.2), rot=(math.radians(60), 0, math.radians(-60)), size=1.0, color=(1.0, 0.92, 0.82), c=C_ROOM)
# wall pictures (sea charts: plain coloured frames, no text) and a wainscot
for i, (x, c_) in enumerate(((X0 + 3.2, (0.12, 0.30, 0.55)), (X0 + 6.0, (0.55, 0.38, 0.12)))):
    to_col(box("OF_Frame%d" % i, (0.9, 0.04, 0.65), (x, 1.93, 1.9), M_BENCH, bevel=0.01), C_ROOM)
    to_col(box("OF_Chart%d" % i, (0.78, 0.01, 0.53), (x, 1.905, 1.9), texmat("M_Chart%d" % i, "painted_plaster_wall", scale=1.0, tint=c_, rough=0.7, sat=0.8), bevel=0.0), C_ROOM)
to_col(box("OF_Wainscot", (6.3, 0.03, 0.9), (X0 + 4.85, 1.935, 0.45), M_BENCH, bevel=0.004), C_ROOM)

# ================================================================== CHARACTERS (one model each, all film)
def dress(rig, tints, hair_tint):
    eye_fix(rig)
    for c in rig.children:
        if c.type != 'MESH': continue
        n = c.name.lower()
        for key, tn in tints.items():
            if key in n:
                for m in c.data.materials: tint(m, tn)
        if any(k in n for k in ("short", "bob", "ponytail", "braid", "eyebrow")):
            for m in c.data.materials: tint(m, hair_tint)
        if "teeth" in n:
            for m in c.data.materials: tint(m, (1.4, 1.35, 1.3))
        if any(k in n for k in ("suit", "shoes", "fedora")):
            so_ = c.modifiers.new("solid", 'SOLIDIFY'); so_.thickness = 0.003; so_.offset = 1.0; so_.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    for c in rig.children: to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
STW, STB = human("Steward", 1.0, 0.42, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short02/short02.mhclo",
                 "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.5,
                 clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes02/shoes02.mhclo", "fedora01/fedora01.mhclo"])
dress(STW, {"elegantsuit": (0.30, 0.42, 1.1), "fedora": (0.55, 0.42, 0.30)}, (0.30, 0.18, 0.10))
EXA, EXAB = human("ExpertA", 1.0, 0.85, {"asian": 0.05, "caucasian": 0.80, "african": 0.15}, "short04/short04.mhclo",
                  "old_caucasian_male/old_caucasian_male.mhmat", "eyebrow007/eyebrow007.mhclo", height=0.5, weight=0.6,
                  clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"])
dress(EXA, {"elegantsuit": (1.25, 0.75, 0.40)}, (1.6, 1.6, 1.6))
EXB, EXBB = human("ExpertB", 0.0, 0.55, {"asian": 0.10, "caucasian": 0.55, "african": 0.35}, "ponytail01/ponytail01.mhclo",
                  "middleage_african_female/middleage_african_female.mhmat", "eyebrow010/eyebrow010.mhclo", height=0.45,
                  clothes=["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes03/shoes03.mhclo"])
dress(EXB, {"elegantsuit": (0.55, 1.15, 0.85)}, (0.25, 0.15, 0.10))
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96

# ================================================================== world, suns, look, render settings
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 28; cy.adaptive_min_samples = 14; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
try:
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_bounces = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
L = nt.links.new
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
# day: a dawn gradient (warm peach horizon -> deep saturated blue)
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.45; L(sp.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (1.0, 0.42, 0.16, 1); cr.color_ramp.elements[1].color = (0.01, 0.09, 0.55, 1)
cr.color_ramp.elements[0].position = 0.0
e = cr.color_ramp.elements.new(0.06); e.color = (1.0, 0.55, 0.28, 1)
e = cr.color_ramp.elements.new(0.16); e.color = (0.85, 0.32, 0.50, 1)
e = cr.color_ramp.elements.new(0.40); e.color = (0.12, 0.30, 0.85, 1)
L(mr.outputs["Result"], cr.inputs["Fac"])
bgd = nt.nodes.new("ShaderNodeBackground"); bgd.inputs["Strength"].default_value = 1.0; L(cr.outputs["Color"], bgd.inputs["Color"])
# night: deep purple-blue with stars
mrn = nt.nodes.new("ShaderNodeMapRange"); mrn.inputs["From Min"].default_value = 0.0; mrn.inputs["From Max"].default_value = 0.6; L(sp.outputs["Z"], mrn.inputs["Value"])
crn = nt.nodes.new("ShaderNodeValToRGB")
crn.color_ramp.elements[0].color = (0.07, 0.05, 0.24, 1); crn.color_ramp.elements[1].color = (0.004, 0.008, 0.05, 1)
L(mrn.outputs["Result"], crn.inputs["Fac"])
star = nt.nodes.new("ShaderNodeTexVoronoi"); star.inputs["Scale"].default_value = 600.0; L(tc.outputs["Generated"], star.inputs["Vector"])
stc = nt.nodes.new("ShaderNodeMapRange"); stc.inputs["From Min"].default_value = 0.0; stc.inputs["From Max"].default_value = 0.05
stc.inputs["To Min"].default_value = 9.0; stc.inputs["To Max"].default_value = 0.0; L(star.outputs["Distance"], stc.inputs["Value"])
stm = nt.nodes.new("ShaderNodeMath"); stm.operation = 'MULTIPLY'; L(stc.outputs["Result"], stm.inputs[0]); L(mrn.outputs["Result"], stm.inputs[1])
adn = nt.nodes.new("ShaderNodeMix"); adn.data_type = 'RGBA'; adn.blend_type = 'ADD'; adn.inputs["Factor"].default_value = 1.0
L(crn.outputs["Color"], adn.inputs["A"]); L(stm.outputs[0], adn.inputs["B"])
bgn = nt.nodes.new("ShaderNodeBackground"); bgn.inputs["Strength"].default_value = 1.0; L(adn.outputs["Result"], bgn.inputs["Color"])
mxw = nt.nodes.new("ShaderNodeMixShader"); mxw.name = "DAYNIGHT"; mxw.inputs["Fac"].default_value = 0.0
L(bgd.outputs[0], mxw.inputs[1]); L(bgn.outputs[0], mxw.inputs[2])
L(mxw.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_WORLD'][0].inputs["Surface"])
# suns: dawn sun low beyond-left of the berg (lights his face from the front-left and the berg's ship side),
#       a moon for the night replay (from behind the night camera)
def sun_dir_rot(d):
    return Vector(d).normalized().to_track_quat('-Z', 'Y').to_euler()
SUN = light("SUN_Dawn", 'SUN', 4.2, (0, 0, 50), rot=sun_dir_rot((-0.85, -0.25, -0.35)), size=1.5, color=(1.0, 0.72, 0.48), c=C_SEA)
light("SHIP_FaceFill", 'AREA', 160.0, (0.6, 7.4, DZ + 2.3), rot=sun_dir_rot((-0.2, 0.9, -0.35)), size=2.5, color=(1.0, 0.82, 0.68), c=C_SHIP)
MOON = light("SUN_Moon", 'SUN', 0.0, (0, 0, 60), rot=sun_dir_rot((-0.70, 0.35, -0.55)), size=1.0, color=(0.55, 0.68, 1.0), c=C_SEA)
# finale mist: a thin homogeneous volume slab over the sea (hidden until the finale, keyed in 02)
bpy.ops.mesh.primitive_cylinder_add(radius=330, depth=14, location=(0, -120, 5), vertices=48)
MIST = bpy.context.active_object; MIST.name = "FX_Mist"
mm = bpy.data.materials.new("M_Mist"); mm.use_nodes = True; ntm = mm.node_tree
for n in list(ntm.nodes):
    if n.type != 'OUTPUT_MATERIAL': ntm.nodes.remove(n)
vs_ = ntm.nodes.new("ShaderNodeVolumePrincipled"); vs_.inputs["Density"].default_value = 0.0025; vs_.inputs["Color"].default_value = (0.85, 0.88, 1.0, 1)
vs_.name = "MISTVOL"
ntm.links.new(vs_.outputs[0], ntm.nodes["Material Output"].inputs["Volume"])
MIST.data.materials.append(mm); to_col(MIST, C_SEA); MIST.hide_render = True; MIST.hide_viewport = True
# the film camera (one camera, keyed in 02) and the photographer's camera view (for the print image)
cd = bpy.data.cameras.new("CAM_Film"); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24.0; cd.clip_start = 0.02; cd.clip_end = 4000
CAM = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(CAM); sc.camera = CAM
pd = bpy.data.cameras.new("CAM_Photo"); pd.sensor_fit = 'VERTICAL'; pd.sensor_height = 24.0; pd.lens = 28.0; pd.clip_end = 4000
PC = bpy.data.objects.new("CAM_Photo", pd); sc.collection.objects.link(PC)
lens = Vector(sc["CAM_LENS"]); PC.location = lens + Vector((0, -0.02, 0))
tgt = Vector((0.0, -135.0, 9.0)); PC.rotation_euler = (tgt - PC.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.film_transparent = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_DONE", OUT)
