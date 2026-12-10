"""MeteorDagger v001 stage A2: set detail pass (painted tomb, PBR valley, real anvil and tongs, museum and lab rooms, Earth, impact pieces).
blender -b build.blend --python 01b_detail.py -- <polyhaven_dir> <assets_glb_dir> <out.blend>"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
A = sys.argv[sys.argv.index("--") + 1:]; PH, GLB, OUT = A[0], A[1], A[2]
sc = bpy.context.scene; O = bpy.data.objects; R_ = math.radians; rnd = random.Random(21)
TEX = os.path.join(PKG, "assets", "tex"); GZ = 3.8

def col(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); sc.collection.children.link(c)
    return c
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    col(c).objects.link(o); return o
def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr(name, pid, scale=1.0, tint=(1, 1, 1), sat=1.15, box=True, bump=0.35, rough_add=0.0, coords="Object"):
    """Poly Haven texture set, box-projected in object space, softened for the animated look"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    tdir = os.path.join(PH, pid, "textures")
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs[coords], mp.inputs["Vector"])
    def tex(kind, nc):
        f = [x for x in os.listdir(tdir) if ("_%s_" % kind) in x][0]
        t = N.new("ShaderNodeTexImage"); t.image = img(os.path.join(tdir, f), nc)
        if box and coords == "Object": t.projection = 'BOX'; t.projection_blend = 0.3
        L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = tex("diff", False)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; L.new(d.outputs["Color"], hs.inputs["Color"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    L.new(hs.outputs["Color"], mx.inputs["A"]); mx.inputs["B"].default_value = (*tint, 1); L.new(mx.outputs["Result"], p.inputs["Base Color"])
    r = tex("rough", True); ma = N.new("ShaderNodeMath"); ma.operation = 'ADD'; ma.inputs[1].default_value = rough_add; ma.use_clamp = True
    L.new(r.outputs["Color"], ma.inputs[0]); mx2 = N.new("ShaderNodeMath"); mx2.operation = 'MAXIMUM'; mx2.inputs[1].default_value = 0.35
    L.new(ma.outputs[0], mx2.inputs[0]); L.new(mx2.outputs[0], p.inputs["Roughness"])
    h = tex("disp", True); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
    L.new(h.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
def img_mat(name, path, rough=0.6, hpath=None, bump=0.4, metal=0.0, uvscale=(1, 1), emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (*uvscale, 1); L.new(tc.outputs["UV"], mp.inputs["Vector"])
    t = N.new("ShaderNodeTexImage"); t.image = img(path); L.new(mp.outputs["Vector"], t.inputs["Vector"]); L.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: L.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    if hpath:
        h = N.new("ShaderNodeTexImage"); h.image = img(hpath, True); L.new(mp.outputs["Vector"], h.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
        L.new(h.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    else:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 80; L.new(tc.outputs["Object"], nz.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
def B(name, size, loc, m, c, bevel=0.01, rot=(0, 0, 0)):
    o = box(name, size, loc, m, bevel=bevel, rot=rot); return to_col(o, c)
def C(name, r, h, loc, m, c, rot=(0, 0, 0), verts=32, bevel=0.0):
    o = cyl(name, r, h, loc, m, rot=rot, verts=verts, bevel=bevel); return to_col(o, c)
def light(name, kind, loc, energy, color, c, size=0.5, rot=(0, 0, 0)):
    L_ = bpy.data.lights.new(name, kind); L_.energy = energy; L_.color = color
    if kind == 'AREA': L_.size = size; L_.shape = 'DISK'
    if kind in ('POINT', 'SPOT'): L_.shadow_soft_size = size
    o = bpy.data.objects.new(name, L_); o.location = loc; o.rotation_euler = rot; col(c).objects.link(o); return o
def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()
def uv_cube_scale(o, sx, sy):
    for l in o.data.uv_layers.active.data: l.uv = (l.uv.x * sx, l.uv.y * sy)
def emis(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m

# ================================================================== TOMB: painted walls, star ceiling, relief sarcophagus
def wall_mat(name, ax):
    """painting mapped by the wall's own bounding box (Generated): u along the wall, v up"""
    m = img_mat(name, os.path.join(TEX, "tomb_wall.png"), rough=0.7); N = m.node_tree.nodes; L = m.node_tree.links
    tc = [n for n in N if n.type == 'TEX_COORD'][0]; mp = [n for n in N if n.type == 'MAPPING'][0]
    sp = N.new("ShaderNodeSeparateXYZ"); cb = N.new("ShaderNodeCombineXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    L.new(sp.outputs[ax], cb.inputs[0]); L.new(sp.outputs[2], cb.inputs[1]); L.new(cb.outputs[0], mp.inputs["Vector"]); return m
M_WALLX = wall_mat("TombPaintedX", 0); M_WALLY = wall_mat("TombPaintedY", 1)
M_WALLP = M_WALLX
M_CEIL = img_mat("TombStars", os.path.join(TEX, "tomb_ceiling.png"), rough=0.7, uvscale=(3, 2))
_N = M_CEIL.node_tree.nodes; _tc = [n for n in _N if n.type == 'TEX_COORD'][0]; _mp = [n for n in _N if n.type == 'MAPPING'][0]
M_CEIL.node_tree.links.new(_tc.outputs["Generated"], _mp.inputs["Vector"])
M_REL = img_mat("SarcoRelief", os.path.join(TEX, "sarco_relief.png"), rough=0.45, hpath=os.path.join(TEX, "sarco_relief_h.png"), bump=0.5)
for n in ("T_WallN", "T_WallS"): setmat(O[n], M_WALLX)
for n in ("T_WallE", "T_WallW"): setmat(O[n], M_WALLY)
tc_ = O["T_Ceiling"]; Mi = tc_.matrix_world.inverted()
for v in tc_.data.vertices:
    w = tc_.matrix_world @ v.co
    if w.z > 3.7: v.co = Mi @ Vector((w.x, w.y, 3.72))
setmat(O["T_Ceiling"], M_CEIL); setmat(O["T_Sarco"], M_REL); setmat(O["T_SarcoLid"], M_REL)
setmat(O["T_Floor"], pbr("TombFloor", "plastered_wall_02", scale=0.8, tint=(0.95, 0.75, 0.5)))
# a painted ochre plaster wash over the painting edges is not needed: the box UV maps the full painting on every wall face

# ================================================================== VALLEY: PBR sand and cliff, no pyramids, carved tomb door, sand particles
for o in [o for o in O if o.name.startswith("V_Pyramid")]: bpy.data.objects.remove(o, do_unlink=True)
M_SANDP = pbr("SandPBR", "aerial_sand", scale=0.25, tint=(1.15, 0.78, 0.45), sat=1.3, bump=0.25)
M_CLIFFP = pbr("CliffPBR", "cliff_side", scale=0.12, tint=(1.25, 0.72, 0.42), sat=1.25, bump=0.6)
setmat(O["V_Ground"], M_SANDP); setmat(O["V_SandDrift"], M_SANDP); setmat(O["V_Cliff"], M_CLIFFP)
for o in O:
    if o.name.startswith("V_Boulder"): setmat(o, M_CLIFFP)
M_DOORSTONE = img_mat("DoorRelief", os.path.join(TEX, "sarco_relief.png"), rough=0.6, hpath=os.path.join(TEX, "sarco_relief_h.png"), bump=0.6)
p_ = M_DOORSTONE.node_tree.nodes["Principled BSDF"]
hs = M_DOORSTONE.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.53; hs.inputs["Value"].default_value = 1.4
lk = p_.inputs["Base Color"].links[0]; M_DOORSTONE.node_tree.links.new(lk.from_socket, hs.inputs["Color"]); M_DOORSTONE.node_tree.links.new(hs.outputs["Color"], p_.inputs["Base Color"])
setmat(O["V_DoorFrame"], M_DOORSTONE); setmat(O["V_Lintel"], M_DOORSTONE)
dd = O["V_DoorDark"]; m_ = bpy.data.materials.new("DoorShadow"); m_.use_nodes = True; N = m_.node_tree.nodes; L = m_.node_tree.links; pp = N["Principled BSDF"]
gt = N.new("ShaderNodeTexGradient"); gt.gradient_type = 'LINEAR'; tcd = N.new("ShaderNodeTexCoord"); mpd = N.new("ShaderNodeMapping"); mpd.inputs["Rotation"].default_value = (0, R_(-90), 0)
L.new(tcd.outputs["Generated"], mpd.inputs["Vector"]); L.new(mpd.outputs["Vector"], gt.inputs["Vector"])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.20, 0.09, 0.04, 1); cr.color_ramp.elements[1].color = (0.06, 0.03, 0.02, 1)
L.new(gt.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], pp.inputs["Base Color"]); setmat(dd, m_)
for o in O:
    if o.name.startswith("V_Step"): setmat(o, M_DOORSTONE)
# jambs carved into the rock either side of the door, a cut ramp in the rock
for sx in (-1, 1):
    B("V_Jamb%d" % (sx + 1), (0.45, 1.5, 3.2), (sx * 1.35, 8.6, GZ + 1.0), M_DOORSTONE, "Valley", bevel=0.04)
# drifting sand: a particle emitter of fine grains blowing across the door area during the time-lapse (frames remapped on retime)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.012, location=(0, 0, -200)); grain = bpy.context.active_object; grain.name = "V_Grain"
setmat(grain, mat("GrainMat", (0.95, 0.70, 0.40), rough=0.7)); to_col(grain, "Valley")
bpy.ops.mesh.primitive_plane_add(size=1, location=(-8, 4, GZ + 0.3)); em = bpy.context.active_object; em.name = "V_SandEmitter"; em.scale = (2, 9, 1)
em.rotation_euler = (0, R_(90), 0); to_col(em, "Valley"); em.hide_render = True
ps = em.modifiers.new("sand", 'PARTICLE_SYSTEM').particle_system; st = ps.settings; st.name = "SandDrift"
st.count = 5000; st.frame_start = 494; st.frame_end = 690; st.lifetime = 120; st.emit_from = 'FACE'
st.normal_factor = 3.0; st.factor_random = 1.2; st.effector_weights.gravity = 0.05
st.render_type = 'OBJECT'; st.instance_object = grain; st.particle_size = 1.0; st.size_random = 0.6
em.show_instancer_for_render = False
bpy.ops.object.effector_add(type='WIND', location=(-10, 6, GZ + 0.5)); wind = bpy.context.active_object; wind.name = "V_Wind"
wind.rotation_euler = (0, R_(90), 0); wind.field.strength = 6.0; wind.field.noise = 2.0; to_col(wind, "Valley")
# Valley sky light: warm sun is keyed in stage B

# ================================================================== WORKSHOP: real anvil on a stump, tongs, wood and earth textures
M_PLANK = pbr("PlankPBR", "brown_planks_05", scale=1.2, tint=(1.1, 0.85, 0.6), sat=1.2, bump=0.25)
M_EARTH_F = pbr("EarthFloor", "cracked_red_ground", scale=0.5, tint=(1.2, 0.85, 0.6), sat=1.2, bump=0.3)
M_PLASTER = pbr("MudPlaster", "plastered_wall_02", scale=0.6, tint=(1.15, 0.62, 0.38), sat=1.4, bump=0.4)
for n in ("W_Table", "W_StoolSeat", "W_StoolRung", "W_Post0", "W_Post1", "W_Post2", "W_Post3") + tuple("W_TableLeg%d" % i for i in range(4)) + tuple("W_StoolLeg%d" % i for i in range(4)):
    if n in O: setmat(O[n], M_PLANK)
setmat(O["W_Floor"], M_EARTH_F); setmat(O["W_BackWall"], M_PLASTER); setmat(O["W_SideWall"], M_PLASTER); setmat(O["W_Forge"], M_PLASTER)
WX, WY = 26.0, -24.0
old = O["W_Anvil"]; ANV_TOP_OLD = old.location.z + 0.21; bpy.data.objects.remove(old, do_unlink=True)
anv = imp(os.path.join(GLB, "anvil.glb"), "W_Anvil", target_dim=0.50, axis=None); to_col(anv, "Workshop"); soften(anv, rough_min=0.3)
bpy.context.view_layer.update(); vz_ = [v.co for v in anv.data.vertices]; d_ = Vector([max(v[i] for v in vz_) - min(v[i] for v in vz_) for i in range(3)])
# lay the horn along X, top at the old working height (GZ + 0.42): stump below
long_ax = max(range(2), key=lambda i: d_[i])
if long_ax == 1: anv.rotation_euler = (0, 0, R_(90))
STUMP_H = 0.42 - d_.z
C("W_Stump", 0.21, STUMP_H, (WX, WY + 0.55, GZ + STUMP_H / 2), M_PLANK, "Workshop", bevel=0.02)
anv.location = (WX, WY + 0.55, GZ + STUMP_H)
print("ANVIL dims", tuple(round(x, 3) for x in d_), "stump", round(STUMP_H, 3))
# tongs: two long bars hinged near the jaws; jaws clamp the work blade's tail on the anvil face, handles toward the smith's left hand
M_IRONT = mat("TongIron", (0.12, 0.11, 0.11), rough=0.45, metal=0.9)
tong = bpy.data.objects.new("W_Tongs", None); col("Workshop").objects.link(tong)
for i, dy in enumerate((-0.006, 0.006)):
    bm = bmesh.new()
    pts = [Vector((0.0, dy * 0.4, 0.0)), Vector((0.07, dy, 0.0)), Vector((0.12, dy * 3.0, 0.02)), Vector((0.42, dy * 5.0, 0.07))]
    for a_, b_ in zip(pts, pts[1:]):
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0065, radius2=0.0065, depth=(b_ - a_).length,
                                  matrix=Matrix.Translation((a_ + b_) / 2) @ (b_ - a_).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    me = bpy.data.meshes.new("TongBar%d" % i); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("W_TongBar%d" % i, me); col("Workshop").objects.link(o); o.parent = tong; o.data.materials.append(M_IRONT)
    for p__ in me.polygons: p__.use_smooth = True
C("W_TongPin", 0.012, 0.03, (0.09, 0, 0.01), M_IRONT, "Workshop").parent = tong
O["W_TongPin"].location = (0.09, 0, 0.01)
# placed in stage B (it depends on the work blade and the smith's reach)
kl = light("W_Key", 'AREA', (WX - 1.2, WY - 0.6, GZ + 2.4), 350, (1.0, 0.88, 0.7), "Workshop", size=1.5); aim(kl, (WX - 1.9, WY + 1.6, GZ + 0.8))
# forge smoke: a small low-density volume above the coals (natural volumetric)
bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=2.0, location=(WX + 1.6, WY + 1.8, GZ + 1.7)); sm = bpy.context.active_object; sm.name = "W_Smoke"
ms = bpy.data.materials.new("ForgeSmoke"); ms.use_nodes = True; N = ms.node_tree.nodes; L = ms.node_tree.links; N.remove(N["Principled BSDF"])
vol = N.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.0; vol.inputs["Color"].default_value = (0.8, 0.6, 0.5, 1)
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; tcs = N.new("ShaderNodeTexCoord"); L.new(tcs.outputs["Object"], nz.inputs["Vector"])
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.45; mr.inputs["To Max"].default_value = 0.6; L.new(nz.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs[0], vol.inputs["Density"])
L.new(vol.outputs[0], N["Material Output"].inputs["Volume"]); setmat(sm, ms); to_col(sm, "Workshop"); sm.visible_shadow = False
# more workshop dressing: hanging bronze tools on the back wall, jars
for i in range(5):
    k = O["Khopesh"].copy(); k.name = "W_WallTool%d" % i; col("Workshop").objects.link(k)
    k.location = (WX - 2.4 + i * 0.55, WY + 2.72, GZ + 1.7); k.rotation_euler = (R_(90), R_(80 + rnd.uniform(-8, 8)), 0); k.scale = (0.8,) * 3
for i in range(4):
    v = O["LotusVase"].copy(); v.name = "W_Jar%d" % i; col("Workshop").objects.link(v)
    v.location = (WX + 2.2 + 0.32 * (i % 2), WY + 2.4 - 0.4 * (i // 2), GZ + 0.16); v.scale = (1.2,) * 3

TZ = GZ + 0.75
for i, (dx, dy, rz, src, sc_) in enumerate(((-0.55, 0.15, 30, "Scarab", 1.4), (-0.25, 0.22, -20, "Scarab", 1.1), (0.25, 0.2, 75, "Khopesh", 0.8),
                                             (0.5, -0.12, 10, "LotusVase", 0.8), (-0.6, -0.15, 0, "LotusVase", 0.6))):
    o = O[src].copy(); o.name = "W_Extra%d" % i; col("Workshop").objects.link(o); o.scale = (sc_,) * 3
    o.location = (WX - 1.9 + dx, WY + 1.6 + dy, TZ + o.dimensions.z * sc_ / 2 * (0 if src == "Scarab" else 1) + 0.012); o.rotation_euler = ((R_(90) if src == "Scarab" else 0), 0, R_(rz))
for i in range(4):
    C("W_GoldCup%d" % i, 0.05, 0.12, (WX - 2.45 + 0.28 * i, WY + 1.88, TZ + 0.06), mat("GoldCup", (1.0, 0.68, 0.18), rough=0.2, metal=1.0), "Workshop", bevel=0.01)
# ================================================================== MUSEUM: gallery room, glass case, framed paintings, spots
MX = 300.0
setmat(O["M_Floor"], pbr("GalleryFloor", "brown_planks_05", scale=0.9, tint=(0.9, 0.62, 0.42), sat=1.2, bump=0.15))
gl = bpy.data.materials.new("CaseGlass"); gl.use_nodes = True; pg = gl.node_tree.nodes["Principled BSDF"]
pg.inputs["Transmission Weight"].default_value = 1.0; pg.inputs["Roughness"].default_value = 0.02; pg.inputs["IOR"].default_value = 1.45
pg.inputs["Base Color"].default_value = (0.95, 1.0, 1.0, 1)
gN = gl.node_tree.nodes; gL = gl.node_tree.links; gN.remove(pg)
gt_ = gN.new("ShaderNodeBsdfTransparent"); gg_ = gN.new("ShaderNodeBsdfGlossy"); gg_.inputs["Roughness"].default_value = 0.05
gf_ = gN.new("ShaderNodeLayerWeight"); gf_.inputs["Blend"].default_value = 0.12; gm_ = gN.new("ShaderNodeMixShader")
gL.new(gf_.outputs["Fresnel"], gm_.inputs["Fac"]); gL.new(gt_.outputs[0], gm_.inputs[1]); gL.new(gg_.outputs[0], gm_.inputs[2]); gL.new(gm_.outputs[0], gN["Material Output"].inputs["Surface"])
# glass case on the plinth (open-top frame with glass walls), brass frame
M_BRASS = mat("Brass", (0.95, 0.70, 0.30), rough=0.25, metal=1.0)
cz = 1.05 + 0.20
for nm, s, l in (("M_GlassN", (0.56, 0.006, 0.40), (MX, 0.28, cz)), ("M_GlassS", (0.56, 0.006, 0.40), (MX, -0.28, cz)),
                 ("M_GlassE", (0.006, 0.56, 0.40), (MX + 0.28, 0, cz)), ("M_GlassW", (0.006, 0.56, 0.40), (MX - 0.28, 0, cz))):
    pass   # glass panes dropped: they rendered as dark reflections; the case reads as a brass-framed vitrine
for i, (dx, dy) in enumerate(((-0.28, -0.28), (0.28, -0.28), (-0.28, 0.28), (0.28, 0.28))):
    B("M_CaseEdge%d" % i, (0.014, 0.014, 0.42), (MX + dx, dy, cz), M_BRASS, "Museum", bevel=0.002)
for i in range(3):
    art = img_mat("Art%d" % i, os.path.join(TEX, "art%d.png" % i), rough=0.5)
    fr = B("M_Frame%d" % i, (0.06, 1.25, 1.5), (MX + 4.42, -2.2 + i * 2.2, 2.3), M_BRASS, "Museum", bevel=0.01)
    pa = B("M_Painting%d" % i, (0.02, 1.1, 1.3), (MX + 4.39, -2.2 + i * 2.2, 2.3), art, "Museum", bevel=0)
    light("M_ArtSpot%d" % i, 'SPOT', (MX + 3.2, -2.2 + i * 2.2, 4.6), 300, (1.0, 0.9, 0.75), "Museum", size=0.1).data.spot_size = R_(35)
    aim(O["M_ArtSpot%d" % i], (MX + 4.4, -2.2 + i * 2.2, 2.3))
for i, x in enumerate((-2.5, 2.5)):
    B("M_Bench%d" % i, (1.4, 0.45, 0.08), (MX + x, -2.4, 0.45), M_PLANK, "Museum", bevel=0.01)
    for j, dx in enumerate((-0.6, 0.6)): B("M_BenchLeg%d%d" % (i, j), (0.06, 0.4, 0.41), (MX + x + dx, -2.4, 0.205), O["M_Plinth"].data.materials[0], "Museum", bevel=0.005)
for i in range(4):   # ceiling track spot housings
    C("M_SpotHousing%d" % i, 0.06, 0.18, (MX - 1.5 + i, -1.0, 4.9), mat("SpotBlack", (0.03, 0.03, 0.03), rough=0.3), "Museum")
lp = light("M_PlinthGlow", 'SPOT', (MX, -0.3, 4.5), 600, (1.0, 0.92, 0.75), "Museum", size=0.08); lp.data.spot_size = R_(14); aim(lp, (MX, 0, 1.0))

# ================================================================== LAB: shelves, extra monitors with graphs, cabinets
LX = 400.0; BENCH_Z = 0.92
def graph_mat(name, seed):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6 + seed; wv.inputs["Distortion"].default_value = 6
    L.new(tc.outputs["UV"], wv.inputs["Vector"]); gr = N.new("ShaderNodeTexBrick"); gr.inputs["Scale"].default_value = 12; gr.inputs["Mortar Size"].default_value = 0.02
    gr.inputs["Color1"].default_value = (0.01, 0.04, 0.12, 1); gr.inputs["Color2"].default_value = (0.01, 0.05, 0.14, 1); gr.inputs["Mortar"].default_value = (0.05, 0.25, 0.45, 1)
    L.new(tc.outputs["UV"], gr.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.9; cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = ((0.2, 1, 0.5, 1) if seed % 2 else (1, 0.5, 0.2, 1))
    L.new(wv.outputs["Fac"], cr.inputs["Fac"]); ad = N.new("ShaderNodeMix"); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs["Factor"].default_value = 1
    L.new(gr.outputs["Color"], ad.inputs["A"]); L.new(cr.outputs["Color"], ad.inputs["B"]); L.new(ad.outputs["Result"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 2.0
    p.inputs["Base Color"].default_value = (0, 0, 0, 1); return m
for i, (x, rz) in enumerate(((LX + 1.25, R_(-60)), (LX - 1.05, R_(10)))):
    mon = B("L_Monitor%d" % (i + 2), (0.5, 0.035, 0.32), (x, 0.25, BENCH_Z + 0.42), O["L_ScannerCase"].data.materials[0], "Lab", bevel=0.01, rot=(0, 0, rz))
    bpy.ops.mesh.primitive_plane_add(size=1); sp = bpy.context.active_object; sp.name = "L_Screen%d" % (i + 2)
    sp.parent = mon; sp.location = (0, -0.0185, 0); sp.rotation_euler = (R_(90), 0, 0); sp.scale = (0.46, 0.28, 1); setmat(sp, graph_mat("Graph%d" % i, i)); to_col(sp, "Lab")
    C("L_MonStand%d" % (i + 2), 0.025, 0.42, (x, 0.25, BENCH_Z + 0.2), O["L_MonStand"].data.materials[0], "Lab")
M_SHELF = mat("ShelfWhite", (0.9, 0.9, 0.92), rough=0.4)
for k in range(3):
    B("L_Shelf%d" % k, (2.6, 0.35, 0.03), (LX, 3.0, 1.2 + 0.5 * k), M_SHELF, "Lab", bevel=0.005)
    for j in range(7):
        c_ = ((0.1, 0.6, 0.9), (0.9, 0.3, 0.5), (0.95, 0.8, 0.2), (0.3, 0.8, 0.4))[(j + k) % 4]
        C("L_Bottle%d_%d" % (k, j), 0.04 + 0.01 * (j % 2), 0.18 + 0.05 * (j % 3), (LX - 1.1 + j * 0.36, 3.0, 1.22 + 0.5 * k + 0.1), mat("Bottle%d%d" % (k, j), c_, rough=0.2), "Lab")
for i in range(4):
    B("L_Cabinet%d" % i, (0.6, 0.5, 0.9), (LX - 3.6, -2.0 + i * 0.65, 0.45), mat("CabinetWhite", (0.88, 0.9, 0.95), rough=0.35), "Lab", bevel=0.01)
setmat(O["L_Floor"], pbr("LabFloor", "plastered_wall_02", scale=0.5, tint=(0.75, 0.78, 0.9), sat=0.6, bump=0.05))
for i in range(3):
    pl = B("L_CeilPanel%d" % i, (1.2, 0.6, 0.02), (LX - 1.5 + i * 1.5, 0, 3.39), emis("CeilLight", (0.95, 0.95, 1.0), 4.0), "Lab", bevel=0)

scr = O["L_Screen"]; scr.parent = None
scr.matrix_world = Matrix.Translation((LX + 0.75, 0.05, BENCH_Z + 0.48)) @ Matrix.Rotation(R_(-25), 4, 'Z') @ Matrix.Translation((0, -0.0215, 0)) @ Matrix.Rotation(R_(90), 4, 'X') @ Matrix.Diagonal((1.14, 0.72, 1, 1))
for n in ("L_Screen2", "L_Screen3"):
    o = O[n]; mon = o.parent; Mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Mw
# ================================================================== SPACE: Earth with clouds and atmosphere, nebula dome, bigger meteorite
SX = 2000.0; E = O["S_Earth"]; ER = 300.0
# continents: sharper land/ocean split with bump, desert and green land
me_ = E.data.materials[0]; N = me_.node_tree.nodes; L = me_.node_tree.links
for n in N:
    if n.type == 'TEX_NOISE' and n.inputs["Scale"].default_value == 3.5: n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = 0.62
clouds = bpy.data.objects.new("S_Clouds", bpy.data.meshes.new("Clouds")); col("Space").objects.link(clouds)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=ER * 1.012); bm.to_mesh(clouds.data); bm.free()
for f_ in clouds.data.polygons: f_.use_smooth = True
clouds.location = E.location
mc = bpy.data.materials.new("CloudsMat"); mc.use_nodes = True; N = mc.node_tree.nodes; L = mc.node_tree.links; pc = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 5; nzc.inputs["Detail"].default_value = 8; L.new(tc.outputs["Generated"], nzc.inputs["Vector"])
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.60; mr.inputs["From Max"].default_value = 0.75; mr.inputs["To Max"].default_value = 0.8; L.new(nzc.outputs["Fac"], mr.inputs["Value"])
pc.inputs["Base Color"].default_value = (1, 1, 1, 1); pc.inputs["Roughness"].default_value = 0.9; L.new(mr.outputs[0], pc.inputs["Alpha"])
setmat(clouds, mc); clouds.visible_shadow = False
atm = bpy.data.objects.new("S_Atmosphere", bpy.data.meshes.new("Atmo")); col("Space").objects.link(atm)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=ER * 1.05); bm.to_mesh(atm.data); bm.free()
for f_ in atm.data.polygons: f_.use_smooth = True
atm.location = E.location
ma = bpy.data.materials.new("AtmoMat"); ma.use_nodes = True; N = ma.node_tree.nodes; L = ma.node_tree.links; N.clear()
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.55
em_ = N.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0.25, 0.55, 1.0, 1); em_.inputs["Strength"].default_value = 0.8
tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(pw.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2])
out_ = N.new("ShaderNodeOutputMaterial"); L.new(mx.outputs[0], out_.inputs["Surface"]); setmat(atm, ma); atm.visible_shadow = False
# nebula tint on the space dome (separate material from the night valley dome)
sd = O["S_StarDome"]; sd.data = sd.data.copy(); mn = bpy.data.materials["NightSky"].copy(); mn.name = "SpaceSky"; setmat(sd, mn)
N = mn.node_tree.nodes; L = mn.node_tree.links
for n in N:
    if n.type == 'TEX_VORONOI': n.inputs["Scale"].default_value = 0.12
nb = N.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value = 0.004; nb.inputs["Detail"].default_value = 6; tcn = [n for n in N if n.type == 'TEX_COORD'][0]
L.new(tcn.outputs["Object"], nb.inputs["Vector"]); crn = N.new("ShaderNodeValToRGB"); crn.color_ramp.elements[0].color = (0.05, 0.02, 0.15, 1); crn.color_ramp.elements[1].color = (0.45, 0.10, 0.45, 1)
crn.color_ramp.elements[0].position = 0.45; L.new(nb.outputs["Fac"], crn.inputs["Fac"])
addn = [n for n in N if n.type == 'MIX' and n.blend_type == 'ADD'][0]; L.new(crn.outputs["Color"], addn.inputs["A"])
O["Meteorite"].scale = (1.0, 1.0, 1.0)

# ================================================================== IMPACT: shockwave ring, dust plume columns, crater bowl
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=64, minor_segments=12, location=(0, 0, -100))
ring = bpy.context.active_object; ring.name = "V_Shockwave"; ring.scale = (1, 1, 0.4)
setmat(ring, emis("ShockGlow", (1.0, 0.75, 0.45), 6.0)); to_col(ring, "Valley"); ring.visible_shadow = False
DUSTM = O["V_DustRing"].data.materials[0]
for i in range(6):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -100)); pl = bpy.context.active_object; pl.name = "V_Plume%d" % i
    setmat(pl, DUSTM); d2 = pl.modifiers.new("lumpy", 'DISPLACE'); d2.texture = bpy.data.textures["dusttex"]; d2.strength = 0.5
    bpy.ops.object.shade_smooth(); to_col(pl, "Valley")
cb = O["V_CraterRim"]; cb.scale = (1, 1, 0.3); setmat(cb, M_CLIFFP)
glow = bpy.data.objects.new("V_CraterGlow", bpy.data.meshes.new("CraterGlow")); col("Valley").objects.link(glow)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=3.5); bm.to_mesh(glow.data); bm.free()
setmat(glow, emis("CraterHot", (1.0, 0.35, 0.05), 6.0)); glow.location = (0, 0, -100)

def plasma(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6; nz.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1.0, 0.75, 0.15, 1); cr.color_ramp.elements[1].color = (0.8, 0.05, 0.01, 1)
    e3 = cr.color_ramp.elements.new(0.30); e3.color = (1.0, 0.30, 0.02, 1); L.new(sp.outputs[2], cr.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); L.new(cr.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 2.2
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    fade = N.new("ShaderNodeMath"); fade.operation = 'MULTIPLY'; L.new(lw.outputs["Facing"], fade.inputs[0])
    inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(sp.outputs[2], inv.inputs[1])
    L.new(inv.outputs[0], fade.inputs[1])
    f2 = N.new("ShaderNodeMath"); f2.operation = 'MULTIPLY'; L.new(fade.outputs[0], f2.inputs[0]); L.new(nz.outputs["Fac"], f2.inputs[1])
    f3 = N.new("ShaderNodeMath"); f3.operation = 'MULTIPLY'; f3.inputs[1].default_value = 6.0; f3.use_clamp = True; L.new(f2.outputs[0], f3.inputs[0])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(f3.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out = N.new("ShaderNodeOutputMaterial"); L.new(mx.outputs[0], out.inputs["Surface"]); return m
PL = plasma("PlasmaTrail")
for n in ("S_Trail", "V_FallTrail"): setmat(O[n], PL)
mb = bpy.data.materials["Bandage"]; N = mb.node_tree.nodes; L = mb.node_tree.links; p = N["Principled BSDF"]
for n in list(N):
    if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): N.remove(n)
tc = N.new("ShaderNodeTexCoord")
def bands(rot, scale, dist):
    mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = rot; L.new(tc.outputs["Object"], mp.inputs["Vector"])
    w = N.new("ShaderNodeTexWave"); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.wave_profile = 'SAW'; w.inputs["Scale"].default_value = scale
    w.inputs["Distortion"].default_value = dist; w.inputs["Detail"].default_value = 2; L.new(mp.outputs["Vector"], w.inputs["Vector"]); return w
w1 = bands((R_(4), R_(3), 0), 22, 0.4); w2 = bands((R_(-35), R_(20), 0), 9, 0.6)
mxw = N.new("ShaderNodeMath"); mxw.operation = 'MINIMUM'; L.new(w1.outputs["Fac"], mxw.inputs[0]); mxw.inputs[1].default_value = 1.0
dirt = N.new("ShaderNodeTexNoise"); dirt.inputs["Scale"].default_value = 9; dirt.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], dirt.inputs["Vector"])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.30, 0.19, 0.09, 1); cr.color_ramp.elements[1].color = (0.62, 0.47, 0.28, 1); cr.color_ramp.elements[0].position = 0.02; cr.color_ramp.elements[1].position = 0.12
L.new(mxw.outputs[0], cr.inputs["Fac"])
dm = N.new("ShaderNodeMix"); dm.data_type = 'RGBA'; dm.blend_type = 'MULTIPLY'; L.new(cr.outputs["Color"], dm.inputs["A"])
dr = N.new("ShaderNodeValToRGB"); dr.color_ramp.elements[0].color = (0.62, 0.50, 0.38, 1); dr.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(dirt.outputs["Fac"], dr.inputs["Fac"])
L.new(dr.outputs["Color"], dm.inputs["B"]); dm.inputs["Factor"].default_value = 1.0; L.new(dm.outputs["Result"], p.inputs["Base Color"])
wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 400; L.new(tc.outputs["Object"], wv.inputs["Vector"])
bh = N.new("ShaderNodeMath"); bh.operation = 'ADD'; L.new(mxw.outputs[0], bh.inputs[0]); L.new(wv.outputs["Fac"], bh.inputs[1])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.004; L.new(bh.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
p.inputs["Roughness"].default_value = 0.85; p.inputs["Sheen Weight"].default_value = 0.3
# fire materials: deeper colours (AgX washes bright orange to cream)
pf = bpy.data.materials["FireballMat"].node_tree.nodes["Principled BSDF"]; pf.inputs["Emission Strength"].default_value = 1.6
for n in bpy.data.materials["FireballMat"].node_tree.nodes:
    if n.type == 'VALTORGB': n.color_ramp.elements[0].color = (1.0, 0.25, 0.02, 1); n.color_ramp.elements[1].color = (1.0, 0.60, 0.08, 1)
sg = bpy.data.materials["ShockGlow"].node_tree.nodes["Emission"]; sg.inputs[0].default_value = (1.0, 0.45, 0.12, 1); sg.inputs[1].default_value = 2.5
ss = bpy.data.materials["ShootGlow"].node_tree.nodes["Emission"]; ss.inputs[0].default_value = (0.55, 0.8, 1.0, 1); ss.inputs[1].default_value = 12
O["ShootingStar"].data.materials[0] = plasma("ShootTail")
n_ = O["ShootingStar"].data.materials[0].node_tree.nodes
for n in n_:
    if n.type == 'VALTORGB':
        n.color_ramp.elements[0].color = (0.9, 0.97, 1.0, 1); n.color_ramp.elements[1].color = (0.1, 0.3, 1.0, 1); n.color_ramp.elements[2].color = (0.4, 0.7, 1.0, 1)
    if n.type == 'EMISSION': n.inputs["Strength"].default_value = 8.0
for n in bpy.data.materials["NightSky"].node_tree.nodes:
    if n.type == 'MAP_RANGE' and n.inputs["To Min"].default_value > 5: n.inputs["To Min"].default_value = 40.0
for n in bpy.data.materials["SpaceSky"].node_tree.nodes:
    if n.type == 'MAP_RANGE' and n.inputs["To Min"].default_value > 5: n.inputs["To Min"].default_value = 40.0
# ---- fiery streak: flickering plasma (keyed "Flicker" mapping), white-hot core, dark smoke trail
def add_flicker(m):
    N = m.node_tree.nodes; L = m.node_tree.links
    nz = [n for n in N if n.type == 'TEX_NOISE'][0]; tc = [n for n in N if n.type == 'TEX_COORD'][0]
    mp = N.new("ShaderNodeMapping"); mp.name = "Flicker"; L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
add_flicker(PL)
def core_mat():
    m = plasma("PlasmaCore"); add_flicker(m)
    for n in m.node_tree.nodes:
        if n.type == 'VALTORGB':
            n.color_ramp.elements[0].color = (1.0, 1.0, 0.85, 1); n.color_ramp.elements[1].color = (1.0, 0.35, 0.02, 1); n.color_ramp.elements[2].color = (1.0, 0.8, 0.3, 1)
        if n.type == 'EMISSION': n.inputs["Strength"].default_value = 7.0
    return m
CORE = core_mat()
def smoke_mat():
    m = bpy.data.materials.new("SmokeTrail"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.10, 0.08, 0.07, 1); p.inputs["Roughness"].default_value = 1.0
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "Flicker"; L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.5; nz.inputs["Detail"].default_value = 6; L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    a1 = N.new("ShaderNodeMath"); a1.operation = 'MULTIPLY'; L.new(lw.outputs["Facing"], a1.inputs[0]); L.new(nz.outputs["Fac"], a1.inputs[1])
    inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(sp.outputs[2], inv.inputs[1])
    a2 = N.new("ShaderNodeMath"); a2.operation = 'MULTIPLY'; L.new(a1.outputs[0], a2.inputs[0]); L.new(inv.outputs[0], a2.inputs[1])
    a3 = N.new("ShaderNodeMath"); a3.operation = 'MULTIPLY'; a3.inputs[1].default_value = 2.5; a3.use_clamp = True; L.new(a2.outputs[0], a3.inputs[0])
    L.new(a3.outputs[0], p.inputs["Alpha"]); return m
SMK = smoke_mat()
for base in ("S_Trail", "V_FallTrail"):
    t = O[base]
    t.modifiers.new("sub", 'SUBSURF').levels = 2
    dm = t.modifiers.new("lick", 'DISPLACE'); tx = bpy.data.textures.new(base + "_lick", 'CLOUDS'); tx.noise_scale = 0.35; dm.texture = tx; dm.strength = 0.35
    core = t.copy(); core.data = t.data; core.name = base + "_Core"; col(t.users_collection[0].name).objects.link(core); core.data = t.data.copy(); setmat(core, CORE)
    core.modifiers.clear(); core.scale = (0.45, 0.45, 0.6)
    core.visible_shadow = False
# ---- dark dust plume: a local noise-displaced volume
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, -100)); vp = bpy.context.active_object; vp.name = "V_DustVolume"; to_col(vp, "Valley")
mv = bpy.data.materials.new("DustPlumeVol"); mv.use_nodes = True; N = mv.node_tree.nodes; L = mv.node_tree.links; N.remove(N["Principled BSDF"])
vol = N.new("ShaderNodeVolumePrincipled"); vol.inputs["Color"].default_value = (0.80, 0.55, 0.34, 1)
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "Flicker"; L.new(tc.outputs["Object"], mp.inputs["Vector"])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; L.new(mp.outputs["Vector"], nz.inputs["Vector"])
ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(tc.outputs["Object"], ln.inputs[0])
fo = N.new("ShaderNodeMapRange"); fo.inputs["From Min"].default_value = 0.55; fo.inputs["From Max"].default_value = 1.0; fo.inputs["To Min"].default_value = 1.0; fo.inputs["To Max"].default_value = 0.0
L.new(ln.outputs["Value"], fo.inputs["Value"])
dn = N.new("ShaderNodeMapRange"); dn.inputs["From Min"].default_value = 0.42; dn.inputs["From Max"].default_value = 0.65; dn.inputs["To Max"].default_value = 0.9; L.new(nz.outputs["Fac"], dn.inputs["Value"])
mu = N.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; L.new(dn.outputs[0], mu.inputs[0]); L.new(fo.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], vol.inputs["Density"])
NODE_MU = mu
vol.inputs["Color"].default_value = (1.0, 0.86, 0.66, 1); vol.inputs["Emission Color"].default_value = (0.9, 0.62, 0.36, 1)
em_k = N.new("ShaderNodeMath"); em_k.operation = 'MULTIPLY'; em_k.inputs[1].default_value = 0.25
L.new(NODE_MU.outputs[0], em_k.inputs[0]); L.new(em_k.outputs[0], vol.inputs["Emission Strength"])
L.new(vol.outputs[0], N["Material Output"].inputs["Volume"]); setmat(vp, mv); vp.visible_shadow = True
# hero light for the iron dagger on the bronze table, gleam light for the gold mask (aimed in stage B)
hl = light("W_DaggerHero", 'SPOT', (WX - 1.75, WY + 0.9, GZ + 1.9), 250, (0.85, 0.92, 1.0), "Workshop", size=0.05); hl.data.spot_size = R_(18)
aim(hl, (WX - 1.75, WY + 1.45, GZ + 0.78))
light("T_MaskGleam", 'POINT', (-1.0, 0.45, 1.45), 25, (1.0, 0.75, 0.4), "Tomb", size=0.05)
# night: brighter stars and shooting star
for n in CORE.node_tree.nodes:
    if n.type == 'VALTORGB':
        n.color_ramp.elements[0].color = (1.0, 0.85, 0.35, 1); n.color_ramp.elements[1].color = (0.7, 0.04, 0.0, 1); n.color_ramp.elements[2].color = (1.0, 0.35, 0.02, 1)
    if n.type == 'EMISSION': n.inputs["Strength"].default_value = 4.0
for n in bpy.data.materials["ShootTail"].node_tree.nodes:
    if n.type == 'EMISSION': n.inputs["Strength"].default_value = 25.0
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("DETAIL_DONE", OUT)

