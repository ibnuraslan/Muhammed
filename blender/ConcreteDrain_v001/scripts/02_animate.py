"""C22 ConcreteDrain v001, stage B: render settings, light, world, all animation, the one camera.
blender -b build.blend --python 02_animate.py -- OUT.blend
Beats are keyed in their own frame blocks from beats.json (2.4 wps until the client VO arrives)."""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
PIPE = "/home/user/Muhammed/blender/pipeline"
SCR = "/tmp/claude-0/s/450225210630/scratchpad"
OUT = sys.argv[sys.argv.index("--") + 1]
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
exec(open(os.path.join(HERE, "lib_anim.py")).read())
exec(open(os.path.join(HERE, "lib_build.py")).read())   # box(), cyl() helpers
R_ = math.radians
sc = bpy.context.scene; O = bpy.data.objects
L = json.load(open(os.path.join(HERE, "layout.json")))
BEATS = json.load(open(os.path.join(PKG, "beats.json")))
B = {b["beat"]: (b["f0"], b["f1"]) for b in BEATS["beats"]}
FEND = BEATS["frame_end"]
HER = Vector(L["HER"]); TZ = L["TRUNK_Z"]; LZ = L["LAT_Z"]; TRUNK_R = L["TRUNK_R"]

def ground_z(x, y):                      # overrides anim_lib's: street 0.15 lower than verges/lawns
    return -0.15 if 1.15 <= y <= 7.85 else 0.0

# ------------------------------------------------------------------ render settings (fast + premium)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
r.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 48; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.adaptive_min_samples = 12
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.volume_bounces = 0; cy.volume_step_rate = 4.0
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2
try: cy.texture_limit_render = '2048'
except Exception: pass
r.use_motion_blur = True; r.motion_blur_shutter = 0.2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
r.image_settings.file_format = 'PNG'; r.filepath = "//render/C22_"

# ------------------------------------------------------------------ world: partly cloudy HDRI -> storm, keyed strength/tint
W = sc.world or bpy.data.worlds.new("World"); sc.world = W; W.use_nodes = True; nt = W.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(SCR + "/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], env.inputs["Vector"]); mp.inputs["Rotation"].default_value = (0, 0, R_(140))
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'; mix.name = "STORM"
mix.inputs["Factor"].default_value = 0.0; mix.inputs["B"].default_value = (0.36, 0.38, 0.43, 1)
nt.links.new(env.outputs["Color"], mix.inputs["A"])
bgn = nt.nodes.new("ShaderNodeBackground"); bgn.name = "BG"; bgn.inputs["Strength"].default_value = 1.0
outn = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(mix.outputs["Result"], bgn.inputs["Color"]); nt.links.new(bgn.outputs["Background"], outn.inputs["Surface"])
def kv(sock, f, v): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
STORM0, STORM1 = B[5][1] - 260, B[6][0] + 60     # the sky darkens while the camera is underground
CLEAR0, CLEAR1 = B[7][0] - 30, B[7][0] + 120
for f, v in ((1, 0.0), (STORM0, 0.0), (STORM1, 1.0), (CLEAR0, 1.0), (CLEAR1, 0.55)):
    kv(mix.inputs["Factor"], f, v * 0.92)
for f, v in ((1, 1.0), (STORM0, 1.0), (STORM1, 1.5), (CLEAR0, 1.5), (CLEAR1, 1.2)):
    kv(bgn.inputs["Strength"], f, v)

# ------------------------------------------------------------------ lights: warm sun key, cool rim, coloured fills
def light(name, kind, loc, energy, col, size=1.0, rot=None, target=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = col
    if kind == 'AREA': ld.size = size; ld.shape = 'DISK'
    if kind == 'SUN': ld.angle = R_(2.5)
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    elif rot: o.rotation_euler = rot
    return o
SUN = light("SunKey", 'SUN', (0, 0, 30), 3.2, (1.0, 0.86, 0.68), rot=(R_(52), 0, R_(-35)))
RIM = light("SunRim", 'SUN', (0, 0, 30), 1.4, (0.55, 0.75, 1.0), rot=(R_(70), 0, R_(165)))
for f, a_, b_ in ((1, 3.2, 1.4), (STORM0, 3.2, 1.4), (STORM1, 0.6, 1.2), (CLEAR0, 0.6, 1.2), (CLEAR1, 1.6, 1.2)):
    SUN.data.energy = a_; SUN.data.keyframe_insert("energy", frame=f); RIM.data.energy = b_; RIM.data.keyframe_insert("energy", frame=f)
# cross-section fill: a long soft warm area light in front of the cut face + a cool one from below-left
CUTF = light("CutFill", 'AREA', (8, -9, -0.5), 260, (1.0, 0.9, 0.8), size=14, target=(8, 0, -1.8))
CUTF2 = light("CutFill2", 'AREA', (-14, -6, -3.8), 110, (0.6, 0.75, 1.0), size=8, target=(-6, 0, -1.5))
# her shaft: warm light from the mouth + a small one riding with the camera in the pipe (motivated by daylight from the mouth)
SHAFT = light("ShaftLight", 'POINT', (0.28, 8.95, -0.7), 25, (1.0, 0.75, 0.45)); SHAFT.data.shadow_soft_size = 0.15
SHAFT2 = light("ShaftLight2", 'POINT', (-0.28, 8.5, -1.25), 14, (1.0, 0.8, 0.55)); SHAFT2.data.shadow_soft_size = 0.1
PIPEL = light("PipeLight", 'POINT', (0, 8.4, LZ), 6, (1.0, 0.8, 0.55)); PIPEL.data.shadow_soft_size = 0.05
# porch warm practical for the storm and beat 7
PORCH = light("PorchLight", 'POINT', (0.0, 20.9, 3.0), 35, (1.0, 0.7, 0.4)); PORCH.data.shadow_soft_size = 0.3
STREETL = light("StreetLampGlow", 'POINT', (6.0, 8.0, 4.6), 0, (1.0, 0.75, 0.45))
for f, v in ((STORM0, 0), (STORM1, 250), (CLEAR1, 120)): STREETL.data.energy = v; STREETL.data.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ camera (one camera, track-to target, world up)
CAM = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24.0; CAM.data.clip_start = 0.01; CAM.data.clip_end = 500
TGT = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(TGT)
FOC = bpy.data.objects.new("CamFocus", None); sc.collection.objects.link(FOC)
tt = CAM.constraints.new('TRACK_TO'); tt.target = TGT; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = FOC; CAM.data.dof.aperture_blades = 7
CAMKEYS = []      # (frame, pos, target, lens, fstop, focus point)   filled below, baked by bake_camera()
PIPEL.parent = CAM; PIPEL.location = (0.0, 0.06, -0.15)
for f, e in ((1, 0.0), (95, 0.0), (120, 12.0), (360, 12.0), (385, 0.0)): PIPEL.data.energy = e; PIPEL.data.keyframe_insert("energy", frame=f)
if O.get("HedgeSrc"): bpy.data.objects.remove(O["HedgeSrc"], do_unlink=True)
def ck(f, pos, tgt, lens=28, fstop=5.6, focus=None):
    CAMKEYS.append((f, Vector(pos), Vector(tgt), lens, fstop, Vector(focus) if focus is not None else Vector(tgt)))
def bake_camera():
    ks = sorted(CAMKEYS, key=lambda k: k[0])
    fr = [k[0] for k in ks]
    def comp(i, j): return pchip([(k[0], k[i][j]) for k in ks])
    P = [comp(1, j) for j in range(3)]; T = [comp(2, j) for j in range(3)]; Fo = [comp(5, j) for j in range(3)]
    lens = pchip([(k[0], k[3]) for k in ks]); fst = pchip([(k[0], k[4]) for k in ks])
    for f in range(1, FEND + 1):
        ff = min(max(f, fr[0]), fr[-1])
        CAM.location = [P[j](ff) for j in range(3)]; CAM.keyframe_insert("location", frame=f)
        TGT.location = [T[j](ff) for j in range(3)]; TGT.keyframe_insert("location", frame=f)
        FOC.location = [Fo[j](ff) for j in range(3)]; FOC.keyframe_insert("location", frame=f)
        CAM.data.lens = lens(ff); CAM.data.keyframe_insert("lens", frame=f)
        CAM.data.dof.aperture_fstop = fst(ff); CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
    for o in (CAM, TGT, FOC, CAM.data):
        set_interp(o, 'LINEAR')

# ================================================================== props: wheelbarrow pivot, pour stream, cement bag + logo
def world_verts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]
def kq(o, f, q):
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
def kl(o, f, loc): o.location = loc; o.keyframe_insert("location", frame=f)
def ks(o, f, s): o.scale = s; o.keyframe_insert("scale", frame=f)
WB = O["Wheelbarrow"]; bpy.context.view_layer.update()
wv = world_verts(WB)
ymin = min(v.y for v in wv); ymax = max(v.y for v in wv)
wheel = [v for v in wv if v.y < ymin + 0.45 and v.z < 0.45]
AX = Vector((0.0, sum(v.y for v in wheel) / len(wheel), (max(v.z for v in wheel) + min(v.z for v in wheel)) / 2))
hnd = [v for v in wv if v.y > ymax - 0.10]
HL = [v for v in hnd if v.x > 0]; HR = [v for v in hnd if v.x < 0]
HANDLE = {"L": sum(HL, Vector()) / len(HL), "R": sum(HR, Vector()) / len(HR)}
lipv = [v for v in wv if v.y < AX.y + 0.45 and v.z > max(x.z for x in wv) - 0.08]
LIP = sum(lipv, Vector()) / len(lipv) if lipv else AX + Vector((0, 0.2, 0.35))
print("WB axle", AX, "handles", HANDLE, "lip", LIP)
PIV = bpy.data.objects.new("WBPivot", None); sc.collection.objects.link(PIV); PIV.location = AX
WB.parent = PIV; WB.matrix_parent_inverse = Matrix.Translation(-AX)
# concrete load in the tray (a lumpy blob parented to the pivot; it sinks as it pours)
tray = [v for v in wv if v.z > 0.25 and AX.y + 0.15 < v.y < ymax - 0.35]
TC = sum(tray, Vector()) / len(tray)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=(TC.x, TC.y, max(v.z for v in tray) - 0.06))
LOAD = bpy.context.active_object; LOAD.name = "TrayLoad"; LOAD.scale = (0.24, 0.36, 0.08)
LOAD.data.materials.append(bpy.data.materials["concrete_wet"]); bpy.ops.object.shade_smooth()
d_ = LOAD.modifiers.new("lumps", 'DISPLACE'); tx_ = bpy.data.textures.new("load_lumps", 'CLOUDS'); tx_.noise_scale = 0.12; d_.texture = tx_; d_.strength = 0.09
sd_ = LOAD.modifiers.new("sub", 'SUBSURF'); sd_.levels = 1; sd_.render_levels = 2
LOAD.modifiers.move(1, 0)
LOAD.parent = PIV; LOAD.matrix_parent_inverse = Matrix.Translation(-AX)
def tilt(f, deg): kq(PIV, f, Quaternion((1, 0, 0), R_(deg)))
F1 = B[1]
for f, d in ((1, 24), (40, 31), (120, 34), (200, 36), (250, 33), (330, 20), (430, 6), (500, 0)): tilt(f, d)
for f, s in ((1, (0.24, 0.36, 0.08)), (200, (0.2, 0.28, 0.03)), (255, (0.15, 0.2, 0.004))): ks(LOAD, f, s)
vis(LOAD, 1, True); vis(LOAD, 258, False)
def handle_world(s, f):
    sc.frame_set(f); return PIV.matrix_world @ Matrix.Translation(-AX) @ HANDLE[s]
def lip_world(f):
    sc.frame_set(f); return PIV.matrix_world @ Matrix.Translation(-AX) @ LIP
# the pour stream: bezier from the lip down into the drain (keyed point positions), thick while pouring, thinning out
ST = O["PourStream"]; spl = ST.data.splines[0]; spl.bezier_points.add(4); bp = spl.bezier_points
ST.data.bevel_depth = 0.05
RADS = [1.45, 0.7, 1.35, 0.62, 1.3, 0.8]
for f in range(1, 262, 4):
    lp = lip_world(f) + Vector((0, -0.04, 0.0))
    end = Vector((0.0, HER.y + 0.1, LZ - 0.25))
    for i_ in range(6):
        u = i_ / 5.0
        p_ = Vector((0.012 * math.sin(f * 0.21 + i_ * 1.7), lp.y + (HER.y + 0.08 - lp.y) * min(1.0, u * 1.6), lp.z + (end.z - lp.z) * (u ** 1.6)))
        h_ = Vector((0, 0, 0.06))
        bp[i_].co = p_; bp[i_].handle_left = p_ + h_; bp[i_].handle_right = p_ - h_
        bp[i_].radius = RADS[(i_ + f // 8) % 6]
        for k_ in ("co", "handle_left", "handle_right", "radius"): bp[i_].keyframe_insert(k_, frame=f)
for f, r_ in ((1, 0.05), (200, 0.052), (235, 0.03), (258, 0.005)):
    ST.data.bevel_depth = r_; ST.data.keyframe_insert("bevel_depth", frame=f)
vis(ST, 1, True); vis(ST, 262, False)

# cement bag stood up against nothing: upright, its printed face to the street, the logo decal on that face
BAG = O["CementBag"]; bag_root = BAG
kraft = bpy.data.materials.new("bag_kraft"); kraft.use_nodes = True; kp = kraft.node_tree.nodes["Principled BSDF"]
kp.inputs["Base Color"].default_value = (0.62, 0.45, 0.26, 1); kp.inputs["Roughness"].default_value = 0.75
for i_ in range(len(BAG.data.materials)): BAG.data.materials[i_] = kraft
while bag_root.parent: bag_root = bag_root.parent
bag_root.rotation_euler = (R_(78), 0, R_(-12)); bag_root.location = (-1.25, 10.3, 0.0); bpy.context.view_layer.update()
bz = min((BAG.matrix_world @ Vector(c)).z for c in BAG.bound_box); bag_root.location.z -= bz - 0.005; bpy.context.view_layer.update()
bb = [BAG.matrix_world @ Vector(c) for c in BAG.bound_box]
front_y = min(v.y for v in bb); cz = (min(v.z for v in bb) + max(v.z for v in bb)) / 2; cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); LG = bpy.context.active_object; LG.name = "LogoBag"
LG.scale = (0.40, 0.40 * 414 / 967, 1); bpy.ops.object.transform_apply(scale=True)
lm = bpy.data.materials.new("logo_bag"); lm.use_nodes = True; lnt = lm.node_tree; lpp = lnt.nodes["Principled BSDF"]
lti = lnt.nodes.new("ShaderNodeTexImage"); lti.image = bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png", check_existing=True); lti.extension = 'CLIP'
lnt.links.new(lti.outputs["Color"], lpp.inputs["Base Color"]); lnt.links.new(lti.outputs["Alpha"], lpp.inputs["Alpha"]); lpp.inputs["Roughness"].default_value = 0.7
LG.data.materials.append(lm)
# a plane facing -y, leaning back like the bag (12 deg), 3 mm in front of the bag face
LG.rotation_euler = (R_(78), 0, R_(-12)); LG.location = (cx, front_y + 0.045, cz + 0.06)
LG.parent = bag_root; LG.matrix_parent_inverse = bag_root.matrix_world.inverted()
print("BAG front", front_y, "logo at", LG.location)

# ================================================================== concrete fills + hardening
def grow(o, f0, f1, axis=2, ease=True):
    s0 = list(o.scale); s1 = list(o.scale); s0[axis] = 0.001
    ks(o, f0 - 1, s0); vis(o, f0 - 1, False); vis(o, f0, True); ks(o, f0, s0); ks(o, f1, s1)
    if not ease: set_interp(o, 'LINEAR', "scale")
cm_ = bpy.data.materials["concrete_wet"]; cnt = cm_.node_tree
try: cm_.displacement_method = 'BOTH'
except Exception: cm_.cycles.displacement_method = 'BOTH'
cnz = cnt.nodes.new("ShaderNodeTexNoise"); cnz.inputs["Scale"].default_value = 14.0; cnz.inputs["Detail"].default_value = 3
cdp = cnt.nodes.new("ShaderNodeDisplacement"); cdp.inputs["Scale"].default_value = 0.018; cdp.inputs["Midlevel"].default_value = 0.5
cnt.links.new(cnz.outputs["Fac"], cdp.inputs["Height"]); cnt.links.new(cdp.outputs["Displacement"], cnt.nodes["Material Output"].inputs["Displacement"])
cnt.nodes["WET"].inputs["B"].default_value = 0.42
ST.data.resolution_u = 24; ST.data.bevel_resolution = 6
for nm_ in ("ConcShaft", "ConcLat", "ConcTrunkL", "ConcTrunkR"):
    o_ = O[nm_]; bm_ = bmesh.new(); bm_.from_mesh(o_.data)
    longe = [e for e in bm_.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) > 0.9]
    bmesh.ops.subdivide_edges(bm_, edges=longe, cuts=24, use_grid_fill=True); bm_.to_mesh(o_.data); bm_.free()
    md_ = o_.modifiers.get("lumps"); md_.strength = 0.035; md_.texture.noise_scale = 0.14
# concrete spilling out of the lateral into the trunk (visible from the cross-section)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.26, segments=32, ring_count=16, location=(0, 0.28, LZ - 0.05))
BLOB = bpy.context.active_object; BLOB.name = "ConcSpill"; BLOB.data.materials.append(cm_); bpy.ops.object.shade_smooth()
db_ = BLOB.modifiers.new("lumps", 'DISPLACE'); db_.texture = O["ConcLat"].modifiers["lumps"].texture; db_.strength = 0.04
for f, sc_ in ((1, (0.01, 0.01, 0.01)), (345, (0.01, 0.01, 0.01)), (365, (1.0, 0.7, 1.0)), (395, (1.5, 0.9, 1.3)), (440, (1.6, 0.95, 1.35))): ks(BLOB, f, sc_)
vis(BLOB, 1, False)   # the spill ball read as a stone: kept hidden, the fills carry the beat
bpy.ops.mesh.primitive_cone_add(radius1=0.34, radius2=0.05, depth=0.3, vertices=40, location=(0, 8.72, LZ - 0.35))
PILE = bpy.context.active_object; PILE.name = "ConcPile"; PILE.data.materials.append(cm_); bpy.ops.object.shade_smooth()
PILE.data.transform(Matrix.Translation((0, 0, 0.15))); PILE.location.z = LZ - 0.35
sp_ = PILE.modifiers.new("sub", 'SUBSURF'); sp_.levels = 2; sp_.render_levels = 2
dp_ = PILE.modifiers.new("lumps", 'DISPLACE'); dp_.texture = O["ConcLat"].modifiers["lumps"].texture; dp_.strength = 0.05
for f, sz in ((1, 0.05), (100, 0.4), (250, 1.0)): ks(PILE, f, (min(1.0, 0.4 + sz * 0.6), min(1.0, 0.4 + sz * 0.6), sz))
grow(O["ConcShaft"], 262, 440); grow(O["ConcLat"], 250, 330, ease=False); grow(O["ConcTrunkL"], 352, 440); grow(O["ConcTrunkR"], 352, 440)
CM = bpy.data.materials["concrete_wet"]; cp = CM.node_tree.nodes["Principled BSDF"]; wet = CM.node_tree.nodes["WET"]
H0, H1 = B[5][0], B[5][0] + 110           # "once the concrete hardened": wet gloss -> matte
for f, v in ((1, 1.0), (H0, 1.0), (H1, 0.0)): kv(wet.inputs["Factor"], f, v)
G0 = B[5][0] + 70                            # red glow of the plug while the water slams into it
ringm = bpy.data.materials.new("warning_ring"); ringm.use_nodes = True; rpb = ringm.node_tree.nodes["Principled BSDF"]
rpb.inputs["Base Color"].default_value = (0.8, 0.05, 0.02, 1); rpb.inputs["Emission Color"].default_value = (1.0, 0.06, 0.02, 1)
for xr in (-1.62, 1.62):
    bpy.ops.mesh.primitive_torus_add(major_radius=TRUNK_R - 0.07, minor_radius=0.022, location=(xr, 0, TZ), rotation=(0, R_(90), 0))
    rg_ = bpy.context.active_object; rg_.name = "PlugRing%+d" % int(xr); rg_.data.materials.append(ringm)
    bm_ = bmesh.new(); bm_.from_mesh(rg_.data); bm_.transform(rg_.matrix_world)
    bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0.002, 0), plane_no=(0, 1, 0), clear_inner=True)
    bm_.transform(rg_.matrix_world.inverted()); bm_.to_mesh(rg_.data); bm_.free()
    vis(rg_, 1, False); vis(rg_, G0, True); vis(rg_, B[6][0] + 40, False)
for f, v in ((G0, 0.0), (G0 + 20, 4.0), (G0 + 45, 1.5), (G0 + 70, 4.0), (G0 + 95, 1.5), (G0 + 120, 4.0)): kv(rpb.inputs["Emission Strength"], f, v)

# ================================================================== water network (beats 3-5)
WM = bpy.data.materials["water_pipe"]; flow = WM.node_tree.nodes["FLOW"]
for n_ in WM.node_tree.nodes:
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY_ADD': n_.inputs[1].default_value = 0.6; n_.inputs[2].default_value = 0.12
WM.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.03; WM.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.55; WM.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33; WM.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.22, 0.6, 1); WM.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
for f, x in ((1, 0.0), (FEND, -FEND * 0.035)): kv(flow.inputs["Location"], f, (x, 0, 0))
for fc in iter_fcurves(WM.node_tree.animation_data.action): [setattr(k, "interpolation", 'LINEAR') for k in fc.keyframe_points]
def half_water(name, x0, x1, level, r=0.36, z=TZ):
    """water in the halved trunk: a half cylinder (y>=0) below `level`, origin at x0 so scale.x grows it toward x1"""
    L_ = abs(x1 - x0); sgn = 1 if x1 > x0 else -1
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L_, vertices=40, location=(0, 0, 0), rotation=(0, R_(90), 0))
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(rotation=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: v.co.x += L_ / 2 * sgn; v.co.z += z
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.001, 0), plane_no=(0, 1, 0), clear_inner=True)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, level), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bm.to_mesh(o.data); bm.free(); o.location = (x0, 0, 0); o.data.materials.append(WM); return o
WD = half_water("WaterDown", 1.62, 32.6, TZ - 0.05)                 # downstream of the plug, always flowing to the pond
WU = half_water("WaterUp", -48.0, -1.62, TZ - 0.05)                 # upstream: advances toward the plug
WUF = half_water("WaterUpFull", -48.0, -1.62, TZ + 0.40)            # upstream backed up to the crown (beat 5)
for f, sx in ((1, 0.15), (B[3][0], 0.35), (B[5][0] + 40, 1.0)): ks(WU, f, (sx, 1, 1))
vis(WUF, 1, False); vis(WUF, B[5][0] + 60, True); vis(WU, B[5][0] + 60, False)
WUF.scale = (1, 1, 1)
for f, sz in ((B[5][0] + 59, 0.55), (B[5][0] + 120, 1.0)): ks(WUF, f, (1, 1, sz))
WUF.data.transform(Matrix.Translation((0, 0, -(TZ - 0.36)))); WUF.location.z = TZ - 0.36   # scale z from the invert
# riser columns (halved) rising in beat 5
RIS = []
for i, x in enumerate(L["RISERS"]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.265, depth=1.0, vertices=40, location=(0, 0, 0.5))
    o = bpy.context.active_object; o.name = "RiserWater%d" % i; bpy.ops.object.transform_apply(location=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.001, 0), plane_no=(0, 1, 0), clear_inner=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
    o.location = (x, 0, TZ + 0.35); o.data.materials.append(WM)
    h = -0.04 - (TZ + 0.35)
    if x > 0:     # downstream riser: just a trickle level
        o.scale = (1, 1, 0.25)
    else:
        d0 = B[5][0] + 90 + int(abs(x) * 2)
        ks(o, 1, (1, 1, 0.02)); ks(o, d0, (1, 1, 0.02)); ks(o, d0 + 110, (1, 1, h))
    RIS.append(o)
# pond outfall gush: a curved stream of water from the trunk end into the pond (visible beats 3-5)
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); GU = bpy.context.active_object; GU.name = "OutfallGush"
g = GU.data.splines[0].bezier_points
g[0].co = (32.55, 0.18, TZ - 0.12); g[0].handle_left = (32.1, 0.18, TZ - 0.12); g[0].handle_right = (32.9, 0.18, TZ - 0.12)
g[1].co = (33.4, 0.25, L["POND"][2]); g[1].handle_left = (33.1, 0.25, L["POND"][2] + 0.25); g[1].handle_right = (33.6, 0.25, L["POND"][2] - 0.1)
GU.data.bevel_depth = 0.09; GU.data.materials.append(WM)

# ================================================================== flood (beat 6): a displaced sheet rising out of the street
bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=120, size=1, location=(-9.0, 15.5, 0))
FL = bpy.context.active_object; FL.name = "Flood"; FL.scale = (78, 31, 1); bpy.ops.object.transform_apply(scale=True)
FL.data.materials.append(bpy.data.materials["water_flood"])
dsp = FL.modifiers.new("puddles", 'DISPLACE'); txf = bpy.data.textures.new("puddles", 'CLOUDS'); txf.noise_scale = 1.6
dsp.texture = txf; dsp.strength = 0.06; dsp.texture_coords = 'GLOBAL'
F6 = B[6][0]
for f, z in ((1, -0.30), (F6 - 10, -0.30), (F6 + 20, -0.16), (F6 + 150, 0.06), (F6 + 260, 0.16), (FEND, 0.17)): kl(FL, f, (0, 0, z))
vis(FL, 1, False); vis(FL, F6 - 10, True)
# rain ripples: 4D noise W keyed
fm = bpy.data.materials["water_flood"]; fpb = fm.node_tree.nodes["Principled BSDF"]
fpb.inputs["Base Color"].default_value = (0.16, 0.18, 0.13, 1); fpb.inputs["Transmission Weight"].default_value = 0.0; fpb.inputs["Alpha"].default_value = 1.0
fpb.inputs["Roughness"].default_value = 0.3; fpb.inputs["Specular IOR Level"].default_value = 0.12; fpb.inputs["Specular IOR Level"].default_value = 0.2; fnz = [n for n in fm.node_tree.nodes if n.type == 'TEX_NOISE'][0]; fnz.noise_dimensions = '4D'
for f, w in ((1, 0.0), (FEND, 60.0)): kv(fnz.inputs["W"], f, w)
for fc in iter_fcurves(fm.node_tree.animation_data.action): [setattr(k, "interpolation", 'LINEAR') for k in fc.keyframe_points]
# geysers out of the kerb inlets: short white-water columns pulsing up
GEY = []
for i, x in enumerate([x for x in L["RISERS"] if x < 0]):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.3, subdivisions=4, location=(x, 0.32, -0.05))
    o = bpy.context.active_object; o.name = "Geyser%d" % i; o.scale = (1.2, 0.95, 0.28)
    foam = bpy.data.materials.get("foam") or bpy.data.materials.new("foam"); foam.use_nodes = True
    fp_ = foam.node_tree.nodes["Principled BSDF"]; fp_.inputs["Base Color"].default_value = (0.6, 0.58, 0.5, 1); fp_.inputs["Roughness"].default_value = 0.45; fp_.inputs["Transmission Weight"].default_value = 0.3
    o.data.materials.append(foam)
    d3 = o.modifiers.new("foam", 'DISPLACE'); t3 = bpy.data.textures.new("foam%d" % i, 'CLOUDS'); t3.noise_scale = 0.04; d3.texture = t3; d3.strength = 0.07
    bpy.ops.object.shade_smooth()
    f0 = F6 - 20
    ks(o, 1, (1, 1, 0.01)); ks(o, f0, (1, 1, 0.01))
    for k in range(10): ks(o, f0 + 12 + k * 14, (1, 1, 1.0 + 0.35 * ((k % 2) * 2 - 1)))
    ks(o, f0 + 200, (1, 1, 0.3)); ks(o, f0 + 260, (1, 1, 0.01))
    GEY.append(o)

# ================================================================== rain (beat 6) and mosquitoes
def emitter(name, size, loc):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); e = bpy.context.active_object; e.name = name; e.scale = size
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); e.location = loc; e.show_instancer_for_render = False; e.show_instancer_for_viewport = False; return e
bpy.ops.mesh.primitive_cylinder_add(radius=0.005, depth=0.36, vertices=6, location=(0, 0, -50))
DROP = bpy.context.active_object; DROP.name = "RainDrop"
DROP.data.materials.append(bpy.data.materials.new("rain")); rm = DROP.data.materials[0]; rm.use_nodes = True
rp = rm.node_tree.nodes["Principled BSDF"]; rp.inputs["Base Color"].default_value = (0.75, 0.82, 0.95, 1); rp.inputs["Roughness"].default_value = 0.1
rp.inputs["Alpha"].default_value = 0.45
RE = emitter("RainEmitter", (40, 30, 1), (-6.0, 14.0, 13.0))
ps = RE.modifiers.new("rain", 'PARTICLE_SYSTEM').particle_system; pst = ps.settings
pst.count = 90000; pst.frame_start = B[5][1] - 40; pst.frame_end = B[7][0] + 40; pst.lifetime = 60
pst.normal_factor = 0; pst.object_align_factor = (0, 0, -16); pst.effector_weights.gravity = 0.0
pst.render_type = 'OBJECT'; pst.instance_object = DROP; pst.particle_size = 1.0; pst.size_random = 0.3
pst.use_rotations = True; pst.rotation_mode = 'VEL'; pst.emit_from = 'FACE'; pst.physics_type = 'NEWTON'
pst.use_dead = False; ps.seed = 7
# kill drops at the flood surface: simple: their lifetime is tuned so they fall 13 m (16 m/s * 0.81 s = 48 frames)
pst.lifetime = 49
# mosquito: the hero (full model) + a decimated swarm copy
MQ = O.get("Mosquito")
if MQ is None:
    exec(open(os.path.join(HERE, "lib_build.py")).read().split("# ------------------------------------------------------------------ characters")[0].split("def mat(")[0])
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SCR + "/models/mosquito.glb")
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o not in ms: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    MQ = bpy.context.active_object; MQ.name = "Mosquito"; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bbm = [v.co for v in MQ.data.vertices]; mn = Vector([min(v[i] for v in bbm) for i in range(3)]); mx = Vector([max(v[i] for v in bbm) for i in range(3)])
    MQ.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    MQ.data.transform(Matrix.Scale(0.06 / max(mx - mn), 4))      # 18 mm across the legs (a hero-sized but real mosquito)
for m in MQ.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Roughness"].default_value = max(0.35, n.inputs["Roughness"].default_value)
SW = MQ.copy(); SW.data = MQ.data.copy(); SW.name = "MosquitoSwarmUnit"; sc.collection.objects.link(SW)
dec = SW.modifiers.new("dec", 'DECIMATE'); dec.ratio = 0.03
SW.location = (0, 0, -60); SW.scale = (1.5, 1.5, 1.5)
MQ_SPOT = Vector((-6.4, 2.6, 0.0))
FM0 = B[6][0] + 330                              # hero mosquito lands on the standing water
def flood_z(f):
    sc.frame_set(f); return FL.location.z + 0.002
MQ.rotation_euler = (0, 0, R_(30))
for f, p in ((FM0 - 70, MQ_SPOT + Vector((0.14, 0.05, 0.2))), (FM0 - 40, MQ_SPOT + Vector((0.08, -0.03, 0.14))), (FM0 - 10, MQ_SPOT + Vector((0.05, 0.02, 0.04))), (FM0, MQ_SPOT),
             (FM0 + 70, MQ_SPOT), (FM0 + 95, MQ_SPOT + Vector((0.45, 0.35, 0.5)))):
    kl(MQ, f, (p.x, p.y, p.z + (flood_z(f) if p.z < 0.05 else flood_z(FM0))))
vis(MQ, 1, False); vis(MQ, FM0 - 70, True); vis(MQ, FM0 + 96, False)
# the hovering buzz: a tiny fast jitter while airborne
for f in range(FM0 - 70, FM0 - 8, 2):
    MQ.rotation_euler = (R_(random.uniform(-6, 6)), R_(random.uniform(-6, 6)), R_(30 + random.uniform(-8, 8))); MQ.keyframe_insert("rotation_euler", frame=f)
# the swarm: particles off the water surface, brownian, rising toward the neighbour
SE = emitter("SwarmEmitter", (1.3, 1.3, 1), (-7.6, 4.25, 0.9))
ps2 = SE.modifiers.new("swarm", 'PARTICLE_SYSTEM').particle_system; s2 = ps2.settings
s2.count = 300; s2.frame_start = FM0 + 30; s2.frame_end = FM0 + 90; s2.lifetime = 400
s2.normal_factor = 0.25; s2.effector_weights.gravity = 0.0; s2.brownian_factor = 1.6; s2.damping = 0.08
s2.render_type = 'OBJECT'; s2.instance_object = SW; s2.particle_size = 1.0; s2.size_random = 0.4
s2.use_rotations = True; s2.rotation_mode = 'VEL'; ps2.seed = 3
SE.location.z = 0.2
for f in (FM0 + 30,):
    kl(SE, f - 1, (-7.6, 4.25, 0.9))

# ================================================================== the sinkhole on her lawn (beat 2)
SH = Vector((1.75, 11.95, 0.0))
bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=1.0, depth=1.2, vertices=40, location=(SH.x, SH.y, -0.55))
SC_ = bpy.context.active_object; SC_.name = "SinkCutter"
d4 = SC_.modifiers.new("ragged", 'DISPLACE'); t4 = bpy.data.textures.new("ragged", 'CLOUDS'); t4.noise_scale = 0.1; d4.texture = t4; d4.strength = 0.26
SC_.hide_render = True; SC_.display_type = 'WIRE'; SC_.data.materials.append(bpy.data.materials["mud"])
for tgt_ in ("Lawns", "Soil"):
    md = O[tgt_].modifiers.new("sinkhole", 'BOOLEAN'); md.object = SC_; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
S0 = B[2][0] + 110
for f, s in ((1, 0.12), (S0, 0.12), (S0 + 40, 0.3), (S0 + 120, 0.55), (B[3][0], 0.6)): ks(SC_, f, (s, s, 1.0))
# clods tumbling in
mudm = bpy.data.materials["mud"]; grassm = bpy.data.materials["grass"]
for k in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.012, 0.024), subdivisions=1)
    c_ = bpy.context.active_object; c_.name = "Clod%d" % k; c_.data.materials.append(mudm); c_.scale = (random.uniform(0.8, 1.5), random.uniform(0.6, 1.1), random.uniform(0.5, 0.9))
    d5 = c_.modifiers.new("rough", 'DISPLACE'); d5.strength = 0.03; d5.texture = t4
    a = random.uniform(0, 6.28); r0 = random.uniform(0.18, 0.4)
    st_ = SH + Vector((math.cos(a) * r0, math.sin(a) * r0, 0.03)); en = SH + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, -0.45))
    f0 = S0 + random.randint(0, 100)
    kl(c_, 1, st_); kl(c_, f0, st_); kl(c_, f0 + 10, st_ + Vector((0, 0, -0.02)) + (en - st_) * 0.15); kl(c_, f0 + 28, en)
    c_.rotation_euler = (0, 0, 0); c_.keyframe_insert("rotation_euler", frame=f0)
    c_.rotation_euler = (random.uniform(2, 5), random.uniform(2, 5), 0); c_.keyframe_insert("rotation_euler", frame=f0 + 28)
    vis(c_, 1, False); vis(c_, S0 - 1, True); vis(c_, B[3][0] + 10, False)

# ================================================================== the LED sign: total ticks up (one instance visible at a time)
SIGN = O["Sign"]; SIGN.location = (3.9, 13.4, 0.0); SIGN.rotation_euler = (0, 0, R_(175))
tot = [o for o in O if o.name.startswith("SignTotal")]; tot.sort(key=lambda o: o.name)
T0 = B[7][0] + 330
L1 = O["SignLine1"]; vis(L1, 1, False); vis(L1, T0 - 50, True)   # the panel stays dark until the payoff
for i_, o in enumerate(tot):
    on = T0 + i_ * 36; vis(o, 1, False); vis(o, on, True)
    if i_ < len(tot) - 1: vis(o, on + 36, False)

def key_face_strong(rig, f, smile=0.0, brow=0.0, squint=0.0, k=2.3):
    up = Vector((0, 0, 1))
    for s_, sx in (("L", 1), ("R", -1)):
        out = Vector((sx, 0, 0))
        for b_, amt in (("risorius03." + s_, 14), ("oris04." + s_, 8)):
            if b_ in rig.pose.bones:
                q = nudge_q(rig, b_, up + out * 0.9, amt * k * (1.25 if s_ == "L" else 0.75)); pb = rig.pose.bones[b_]
                pb.rotation_quaternion = Quaternion().slerp(q, smile); pb.keyframe_insert("rotation_quaternion", frame=f)
# ================================================================== characters
def rest_arms(Hm, f, pos, yaw, spread=0.0, fwd=0.0, side=("L", "R")):
    """arms hanging relaxed with a slight elbow bend, hands beside the thighs (no mannequin arms)"""
    Rz = Matrix.Rotation(R_(yaw), 3, 'Z')
    for s in side:
        sx = 1 if s == "L" else -1
        W = Vector(pos) + Rz @ Vector((sx * (0.165 + spread), -0.07 - fwd, 0.0)); W.z = pos[2] + 0.80
        d = Rz @ Vector((0.0, -0.25, -1.0)); n = Rz @ Vector((-sx * 1.0, 0.0, 0.0))
        Hm.key_hand(s, f, W, d, n, pole=Vector(pos) + Rz @ Vector((sx * 0.5, 0.5, 1.0)))
        apply_pose(Hm.r.o, s, "relaxed", f)
def stand(Hm, f, pos, yaw, crouch=0.0, flex=0.0, head=(0.0, 0.0), feet_w=0.11, twist=0.0):
    Rz = Matrix.Rotation(R_(yaw), 3, 'Z'); p = Vector(pos)
    for s, sx in (("L", 1), ("R", -1)):
        xy = (p + Rz @ Vector((sx * feet_w, 0.02, 0))).to_2d()
        Hm.key_foot(s, f, xy, yaw)
    Hm.key_root(f, Vector((p.x, p.y, ground_z(p.x, p.y) + Hm.root_head.z - crouch)), yaw=yaw, flex=flex * 0.4)
    Hm.key_spine(f, flex=flex, head=head, twist=twist)

CH = {}
for nm in ("Ruth", "Neighbour", "Official"):
    rig = O[nm]; Rg = make_human_ctrl(rig); add_hand_limits(rig); CH[nm] = Human(Rg)
    for c in rig.children:     # MPFB elbow rest ~46 deg: open the IK limits so arms can straighten naturally
        pass
RU, NBh, OFh = CH["Ruth"], CH["Neighbour"], CH["Official"]

# ---- Ruth, beats 1-2: tipping the wheelbarrow, lowering it, then the satisfied nod
RPOS = Vector((0.0, 10.78, 0.0))
for f in (1, 120, 200, 260, 330, 400, 470, 505):
    tl = {1: 24, 120: 34, 200: 36, 260: 32, 330: 20, 400: 10, 470: 3, 505: 0}[f]
    crouch = 0.04 + max(0, (20 - tl)) * 0.011; flex = 10 + max(0, (24 - tl)) * 0.9
    stand(RU, f, RPOS, 0.0, crouch=crouch, flex=flex, head=(-10 - max(0, (20 - tl)) * 0.3, 0))
for f in range(1, 506, 6):
    for s in "LR":
        hw = handle_world(s, f)
        rep = grip_object(O["Ruth"], s, f, WB, hw + Vector((0, 0.0, 0.012)), (0, 0.15, -1.0))
release = 512
for s in "LR": apply_pose(O["Ruth"], s, "relaxed", release)
stand(RU, release, RPOS, 0.0, crouch=0.2, flex=26, head=(-14, 0))
stand(RU, 560, RPOS, 0.0, crouch=0.02, flex=4, head=(-6, 0))
rest_arms(RU, 560, RPOS, 0.0)
# a tiny step back, then idle + the satisfied nods at the drain
stand(RU, 640, RPOS + Vector((0.0, 0.08, 0)), 0.0, flex=3, head=(-14, -8))
for f, hd in ((700, (-16, -10)), (760, (-12, 4)), (820, (-4, 0)), (840, (-16, 0)), (860, (-4, 0)), (880, (-16, 0)), (905, (-5, 0)), (944, (-8, 2))):
    stand(RU, f, RPOS + Vector((0.0, 0.08, 0)), 0.0, flex=3, head=hd)
    rest_arms(RU, f, RPOS + Vector((0.0, 0.08, 0)), 0.0)
key_face(O["Ruth"], 1, smile=0.0, brow=-0.3, squint=0.2)
key_face(O["Ruth"], 600, smile=0.0, brow=-0.2)
key_face(O["Ruth"], 760, smile=0.15)
key_face(O["Ruth"], 830, smile=0.3, squint=0.6, brow=0.1)
key_face(O["Ruth"], 944, smile=0.3, squint=0.55, brow=0.1)
# beat 7 position (moved while the camera is underground in the cross-section)
R7 = Vector((-2.0, 12.85, 0.0)); TELE = B[3][0] + 160
for f_, sm_ in ((760, 0.0), (830, 1.0), (944, 1.0), (TELE - 1, 1.0), (TELE, 0.0)): key_face_strong(O["Ruth"], f_, smile=sm_)
stand(RU, TELE - 1, RPOS + Vector((0.0, 0.08, 0)), 0.0, flex=3, head=(-8, 2)); rest_arms(RU, TELE - 1, RPOS + Vector((0.0, 0.08, 0)), 0.0)
stand(RU, TELE, R7, 0.0, flex=2, head=(-2, 0)); rest_arms(RU, TELE, R7, 0.0)
key_face(O["Ruth"], TELE - 1, smile=0.65, squint=0.2); key_face(O["Ruth"], TELE, smile=0.0)
blinks(O["Ruth"], [90, 300, 610, 790, 925, 2470, 2560, 2735])

# ---- Official, beat 7: holds the notice out; she takes it
OPOS = Vector((-2.02, 11.72, 0.0)); NT = O["Notice"]; NT.rotation_mode = 'XYZ'
nmt = NT.data.materials[0].node_tree; npb = nmt.nodes["Principled BSDF"]; nti = [n for n in nmt.nodes if n.type == 'TEX_IMAGE'][0]
geo = nmt.nodes.new("ShaderNodeNewGeometry"); bmx = nmt.nodes.new("ShaderNodeMix"); bmx.data_type = 'RGBA'
bmx.inputs["B"].default_value = (0.93, 0.92, 0.88, 1); nmt.links.new(geo.outputs["Backfacing"], bmx.inputs["Factor"])
nmt.links.new(nti.outputs["Color"], bmx.inputs["A"]); nmt.links.new(bmx.outputs["Result"], npb.inputs["Base Color"])
F7 = B[7][0]
for f in (F7 - 60, F7, F7 + 70, F7 + 100, F7 + 160, F7 + 260):
    stand(OFh, f, OPOS, 180.0, flex=4, head=(-6, 0))
for f in (F7 + 330, FEND):
    stand(OFh, f, OPOS + Vector((-1.6, -0.9, 0)), 210.0, flex=4, head=(-6, 0)); rest_arms(OFh, f, OPOS + Vector((-1.6, -0.9, 0)), 210.0)
# his right hand (world -x side when facing +y... facing +y his right is +x)
NOTE_OUT = Vector((-2.05, 12.28, 1.12))
def notice_at(f, c, tilt=0.0):
    NT.rotation_euler = (R_(90 - tilt), 0, R_(180)); NT.location = c
    NT.keyframe_insert("location", frame=f); NT.keyframe_insert("rotation_euler", frame=f)
notice_at(1, NOTE_OUT); notice_at(F7 + 70, NOTE_OUT)
OS = "R"
for f in (F7 - 60, F7, F7 + 70):
    rest_arms(OFh, f, OPOS, 180.0, side=("L",))
    place_hand(O["Official"], OS, f, NOTE_OUT + Vector((0.09, 0.0, 0.10)), (0, 0, -1), (-0.3, 1.0, 0))
    apply_pose(O["Official"], OS, "pinch", f)
# Ruth reaches with both hands and takes the bottom corners
rest_arms(RU, F7, R7, 0.0)
for s, sx in (("L", 1), ("R", -1)):
    RU.key_hand(s, F7 + 30, R7 + Vector((sx * 0.2, -0.25, 1.02)), Vector((0, -1, -0.2)), Vector((-sx, 0, 0)), pole=R7 + Vector((sx * 0.5, 0.5, 1.0)))
for s, sx in (("L", 1), ("R", -1)):
    for f in (F7 + 60, F7 + 70):
        place_hand(O["Ruth"], s, f, NOTE_OUT + Vector((sx * 0.085, 0.004, -0.11)), (0, -1, 0), (-sx * 0.4, 0, 1.0))
        apply_pose(O["Ruth"], s, "pinch", f)
# hand-over: from F7+71 she owns it; he lets go and drops his arm
NOTE_READ = Vector((-2.0, 12.47, 1.3))
notice_at(F7 + 110, NOTE_READ, tilt=-12)
NOTE_LOW = NOTE_READ + Vector((0, 0.06, -0.3))
notice_at(F7 + 230, NOTE_READ, tilt=-12); notice_at(F7 + 262, NOTE_LOW, tilt=-40)
for f in (F7 + 262, FEND):
    for s, sx in (("L", 1), ("R", -1)):
        place_hand(O["Ruth"], s, f, NOTE_LOW + Vector((sx * 0.112, 0.01, 0.02)), (-sx * 1.0, -0.3, 0.0), (0, -0.2, 1.0))
        apply_pose(O["Ruth"], s, "pinch", f)
for f in (F7 + 110, F7 + 160, F7 + 230):
    for s, sx in (("L", 1), ("R", -1)):
        place_hand(O["Ruth"], s, f, NOTE_READ + Vector((sx * 0.112, 0.006, 0.02)), (-sx * 1.0, -0.3, 0.0), (0, -0.2, 1.0))
        apply_pose(O["Ruth"], s, "pinch", f)
for f in (F7 + 100, F7 + 160): rest_arms(OFh, f, OPOS, 180.0)
for f, hd, sm, br, jw in ((F7, (-2, 0), 0.0, 0.0, 0.0), (F7 + 110, (-14, 0), 0.0, 0.0, 0.0), (F7 + 200, (-16, 0), -0.2, 0.9, 0.0),
                          (F7 + 230, (-12, 0), -0.3, 1.0, 0.55), (F7 + 300, (-6, 0), -0.3, 1.0, 0.6), (FEND, (-8, 4), -0.3, 0.9, 0.45)):
    stand(RU, f, R7, 0.0, flex=2, head=hd); key_face(O["Ruth"], f, smile=sm, brow=br, jaw=jw)
cbm = bpy.data.materials.new("clipboard"); cbm.use_nodes = True; cbm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.2, 0.08, 1)
CB = box("Clipboard", (0.23, 0.012, 0.32), (0, 0, 0), cbm, bevel=0.003)
pap = box("ClipPaper", (0.20, 0.002, 0.26), (0, -0.0075, -0.015), bpy.data.materials.get("bag_kraft") or cbm, bevel=0.0); pap.data.materials[0] = bpy.data.materials.new("clip_paper")
pap.data.materials[0].diffuse_color = (0.95, 0.95, 0.92, 1); pap.data.materials[0].use_nodes = True; pap.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.95, 0.95, 0.92, 1)
pap.parent = CB
for f_ in (F7 - 60, F7, F7 + 70, F7 + 100, F7 + 160, F7 + 330, FEND): apply_pose(O["Official"], "L", "pinch", f_)
sc.frame_set(F7); Wm = O["Official"].matrix_world @ O["Official"].pose.bones["wrist.L"].matrix
hdn = (Wm.to_3x3() @ Vector((0, 1, 0))).normalized()
CB.matrix_world = Matrix.Translation(Wm.translation + hdn * 0.2) @ Wm.to_3x3().to_4x4()
cc_ = CB.constraints.new('CHILD_OF'); cc_.target = O["Official"]; cc_.subtarget = "wrist.L"
cc_.inverse_matrix = (O["Official"].matrix_world @ O["Official"].pose.bones["wrist.L"].matrix).inverted()
for o_ in (CB, pap): vis(o_, 1, False); vis(o_, B[5][0] + 170, True)
vis(O["Official"], 1, False); vis(O["Official"], B[5][0] + 170, True)
for c in O["Official"].children: vis(c, 1, False); vis(c, B[5][0] + 170, True)
vis(NT, 1, False); vis(NT, B[5][0], True)
vis(SIGN, 1, False); vis(SIGN, B[5][0] + 170, True)
for c in SIGN.children:
    if not c.name.startswith(("SignTotal", "SignLine")): vis(c, 1, False); vis(c, B[5][0] + 170, True)

# ---- Neighbour, beat 6: wades knee-deep, then swats at the swarm
NB0 = Vector((-12.4, 4.7, -0.15)); NB1 = Vector((-8.0, 4.35, -0.15))
WD0, WD1 = B[6][0] + 70, B[6][0] + 300
path = lambda f: NB0.lerp(NB1, smooth((f - WD0) / (WD1 - WD0)))
NBh.walk(path, lambda f: 90.0, WD0, WD1, stride=0.55, lift=0.14, bob=0.03, crouch=0.06, lean=8.0)
for k_, f in enumerate(range(WD0, WD1 + 1, 18)):
    for sd in ("L", "R"):
        rest_arms(NBh, f, path(f), 90.0, spread=0.07, fwd=(0.16 if (k_ + (sd == 'R')) % 2 else -0.06), side=(sd,))
stand(NBh, 1, NB0, 90.0); rest_arms(NBh, 1, NB0, 90.0)
SW0 = FM0 + 60
for k, f in enumerate(range(SW0, B[6][1] + 40, 9)):
    stand(NBh, f, NB1, 90.0 + (8 if k % 2 else -8), flex=6, head=(8, (10 if k % 2 else -10)))
    rest_arms(NBh, f, NB1, 90.0, side=("L",))
    Rz = Matrix.Rotation(R_(90), 3, 'Z')
    W = NB1 + Rz @ Vector((-0.5, -0.08 - (0.12 if k % 2 else 0.0), 0)) ; W.z = NB1.z + 1.9 + (0.1 if k % 2 else -0.05)
    NBh.key_hand("R", f, W, Rz @ Vector((0.3, -0.4, 0.8)), Rz @ Vector((0.0, -1.0, 0.0)), pole=NB1 + Rz @ Vector((-0.6, 0.2, 1.0)))
    apply_pose(O["Neighbour"], "R", "flat_palm", f)
key_face(O["Neighbour"], 1, brow=0.0); key_face(O["Neighbour"], SW0, brow=-0.6, squint=0.6, jaw=0.25)
blinks(O["Neighbour"], [B[6][0] + 120, SW0 + 30])
for o in [O["Neighbour"]] + list(O["Neighbour"].children): vis(o, 1, False); vis(o, B[5][0], True)

NBF = light("NeighbourFill", 'AREA', (-6.2, 2.6, 2.2), 60, (1.0, 0.88, 0.75), size=1.5, target=(-8.0, 4.35, 1.5))
# ================================================================== the one camera (framings per beat, PCHIP between them)
b1, b2, b3, b4, b5, b6, b7 = (B[i] for i in range(1, 8))
FACE_R = lambda f: O["Ruth"].matrix_world @ O["Ruth"].pose.bones["head"].head
def head_at(nm, f):
    sc.frame_set(f); rg = O[nm]; return rg.matrix_world @ rg.pose.bones["head"].tail.lerp(rg.pose.bones["head"].head, 0.55)
# beat 1: pour macro -> dive into the drain -> chased down the lateral -> out into the cross-section
ck(1, (-1.3, 7.25, 1.05), (0.0, 9.55, 0.55), 24, 4.0, (0.0, 8.9, 0.35))
ck(70, (-1.15, 7.5, 1.0), (0.0, 9.3, 0.4), 24, 4.0, (0.0, 8.85, 0.25))
ck(120, (-0.3, 8.15, 0.8), (0.0, 8.8, -0.3), 24, 5.6)
ck(150, (-0.02, 8.42, 0.50), (0.0, 8.95, -1.0), 22, 5.6)
ck(200, (0.0, 8.42, -0.55), (0.0, 8.98, -2.0), 20, 5.6)
ck(236, (0.0, 8.36, -1.40), (0.0, 9.40, -1.05), 18, 5.6)
ck(262, (0.0, 7.10, -1.45), (0.0, 9.0, -1.45), 18, 5.6)
ck(286, (0.0, 0.45, -1.45), (0.0, 3.0, -1.45), 18, 5.6)
ck(314, (0.0, -0.95, -1.55), (0.0, 2.0, -1.55), 20, 4.0)
ck(444, (-1.6, -3.4, -1.3), (0.0, 0.2, -1.9), 30, 4.0)
# beat 2: rise over the kerb, skim the street, the sinkhole macro, her satisfied face
ck(520, (-1.2, -2.6, 0.65), (0.0, 4.0, 0.2), 26, 5.6)
ck(585, (0.3, 2.5, 0.55), (1.7, 11.9, 0.0), 30, 5.6)
ck(660, (1.45, 10.55, 0.80), (1.75, 11.9, -0.15), 32, 2.4, (1.75, 11.85, -0.05))
ck(735, (2.25, 10.95, 0.55), (1.75, 11.95, -0.2), 32, 2.4, (1.75, 11.95, -0.1))
hp = head_at('Ruth', 810); ck(755, (2.1, 10.6, 0.8), (0.25, 10.95, 0.75), 30, 4.0, (0.1, 10.9, 0.9))
ck(778, (1.9, 10.2, 1.15), (0.2, 10.85, 1.25), 40, 4.0, (0.1, 10.8, 1.3))
ck(810, hp + Vector((1.2, -1.0, -0.08)), hp, 50, 2.8, hp + Vector((0, -0.08, 0.02)))
hp = head_at('Ruth', 944); ck(944, hp + Vector((0.42, -0.95, 0.0)), hp, 70, 2.8, hp + Vector((0, -0.08, 0.02)))
# beat 3: pull up and drop in front of the cut
ck(1010, (0.9, 6.2, 3.0), (0.0, 9.6, 0.6), 28, 6.0)
ck(1048, (0.5, 1.6, 2.3), (0.0, 9.2, 0.6), 28, 6.0)
ck(1085, (0.0, -2.5, 0.8), (0.0, 2.0, -1.6), 26, 6.0)
ck(1150, (0.0, -4.6, -1.4), (0.0, 0.0, -1.8), 24, 6.0)
ck(1219, (2.0, -5.5, -1.5), (4.0, 0.0, -1.8), 26, 6.0)
# beat 4: dolly right along the network to the pond, then a wide
ck(1300, (9.0, -5.2, -1.4), (11.0, 0.0, -1.6), 26, 6.0)
ck(1380, (17.0, -5.6, -1.0), (19.0, 0.0, -1.6), 26, 6.0)
ck(1500, (31.0, -7.0, -1.4), (33.5, 0.0, -2.0), 26, 5.6)
ck(1594, (22.0, -15.0, 0.8), (18.0, 0.0, -0.6), 22, 8.0)
# beat 5: whip back to the plug, push in, rise with the water in the riser beside it
ck(1645, (-1.0, -3.0, -1.6), (-0.8, 0.0, -2.0), 30, 4.0)
ck(1705, (-2.6, -2.2, -1.9), (-1.6, 0.0, -2.0), 35, 2.8, (-1.62, 0.1, -2.0))
ck(1765, (-4.9, -2.4, -1.6), (-5.0, 0.0, -1.4), 30, 4.0)
ck(1844, (-3.7, -2.2, 0.35), (-5.0, 0.5, 0.0), 28, 5.6)
# beat 6: storm, flooding street, the neighbour wades, mosquito macro, the swarm
ck(1905, (-3.4, -1.1, 1.3), (-5.0, 3.0, 0.0), 24, 6.0)
ck(1995, (-5.6, 0.9, 1.05), (-9.5, 4.5, 0.9), 32, 5.6, (-10.2, 4.6, 1.1))
ck(2085, (-6.6, 2.1, 0.75), (-8.6, 4.3, 0.95), 35, 4.0, (-8.9, 4.4, 1.2))
ck(FM0 - 62, (-7.05, 2.35, 0.75), (-6.4, 2.6, 0.22), 35, 4.0, (-6.4, 2.6, 0.22))
ck(FM0 - 30, (-6.95, 2.5, 0.42), (-6.4, 2.6, 0.2), 45, 2.8, (-6.4, 2.6, 0.2))
ck(FM0 + 50, (-6.82, 2.56, 0.34), (-6.4, 2.6, 0.21), 50, 2.8, (-6.4, 2.6, 0.2))
ck(FM0 + 78, (-6.3, 2.45, 0.8), (-7.7, 4.15, 1.3), 35, 5.6, (-7.8, 4.25, 1.45))
ck(FM0 + 110, (-5.9, 2.4, 1.1), (-7.7, 4.1, 1.35), 30, 5.6, (-7.8, 4.2, 1.45))
ck(b6[1] - 30, (-4.6, 5.0, 2.2), (-2.2, 12.6, 1.3), 28, 5.6)
ck(b6[1], (-3.8, 7.2, 2.3), (-2.0, 12.6, 1.3), 28, 5.6)
# beat 7: the notice hand-over, the notice macro, her face, then the LED fine sign ticking up
ck(b7[0] + 70, (0.35, 12.25, 1.6), (-2.0, 12.25, 1.35), 28, 4.0, (-2.02, 12.28, 1.2))
ck(b7[0] + 140, (-1.75, 13.35, 1.85), (-2.05, 12.47, 1.3), 28, 2.8, (-2.0, 12.47, 1.3))
ck(b7[0] + 215, (-1.8, 13.25, 1.82), (-2.05, 12.47, 1.28), 30, 2.8, (-2.0, 12.47, 1.3))
ck(b7[0] + 258, (-0.9, 12.95, 1.62), (-2.0, 12.75, 1.45), 40, 2.8, (-2.0, 12.75, 1.5))
hp = head_at('Ruth', b7[0] + 300); ck(b7[0] + 300, hp + Vector((0.55, -0.95, 0.05)), hp, 50, 2.8, hp + Vector((0, -0.08, 0.02)))
ck(b7[0] + 380, (-2.5, 10.75, 1.8), (-1.15, 15.0, 1.8), 26, 5.6, (-2.0, 12.8, 1.55))
ck(FEND, (-2.45, 10.95, 1.75), (-1.15, 15.0, 1.75), 26, 5.6, (-2.0, 12.8, 1.55))
SIGN.location = (-0.4, 16.2, 0.0); SIGN.rotation_euler = (0, 0, 0)
bake_camera()

# ================================================================== finish
for o in bpy.data.objects:
    if o.type == 'ARMATURE': quat_continuity(o) if 'quat_continuity' in globals() else None
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT, "frames", sc.frame_start, sc.frame_end)
