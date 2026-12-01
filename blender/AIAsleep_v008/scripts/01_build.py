"""AIAsleep v008 stage A (from scratch): one man, one car cabin at night, one macro eye set.
blender -b --factory-startup --python 01_build.py -- <out.blend>

CABIN (origin): a left-hand-drive car cabin. The car stands still; the world scrolls past (+Y) on the keyed empty
`WorldScroll`. Car floor z=0, the car faces -Y. The driver sits at x=0 (his left = +X = the driver door), the centre
console is at x=-0.40 and the passenger seat at x=-0.80 (the camera's side). The dash screen (driver-monitor icons) sits
at the centre of the dash; the driver-monitor camera sits on the steering column.
MACRO (x=+30): a real-scale cutaway specimen of his left eye region (skin, orbicularis muscle, fat pad, eyeball, iris,
cornea, lashes) against a clean sky-blue gradient. The lids are shape keys (Basis = wide open; `relax` = relaxed lid
with the epicanthic fold covering the inner-upper iris; `closed`). A keyed box cutter (Boolean) reveals the section
through the fold. The AI's iris ring and tracking brackets float in front of the eye."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
PKG = os.path.dirname(HERE); TEX = os.path.join(PKG, "assets/tex")
random.seed(29)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2040
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
MX = Vector((30.0, 0.0, 0.0))
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CAB, C_MAC = col("CABIN"), col("MACRO")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
def new_in(c):
    o = bpy.context.active_object; to_col(o, c); return o

# ================================================================== the man (ONE model for the whole film)
M, MB = human("Man", 1.0, 0.5, {"asian": 0.95, "caucasian": 0.03, "african": 0.02}, "short02/short02.mhclo",
              "young_asian_male/young_asian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.5, weight=0.55, muscle=0.5,
              clothes=["male_casualsuit02/male_casualsuit02.mhclo", "shoes02/shoes02.mhclo"])
eye_fix(M); eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for m in [m for c in M.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
            n.inputs["IrisMajorColor"].default_value = (0.10, 0.045, 0.015, 1); n.inputs["IrisMinorColor"].default_value = (0.04, 0.018, 0.006, 1)
for c in M.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short02", "eyebrow")):
        for m in c.data.materials: tint(m, (0.18, 0.15, 0.14))
for m in MB.data.materials: tint(m, (1.0, 0.86, 0.72))
for c in M.children:
    if c.type == 'MESH' and "teeth" in c.name:
        for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
SUIT = [c for c in M.children if c.type == 'MESH' and "casualsuit" in c.name][0]
SUIT.name = "Man.clothes"
tee = bpy.data.images.load(os.path.join(TEX, "man_tee_diffuse.png")); tee.name = "man_tee_diffuse"
for m in SUIT.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = tee
        if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.4
for c in M.children:
    if c.type == 'MESH' and ("clothes" in c.name or "shoes" in c.name):
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
for c in M.children: to_col(c, C_CAB)
to_col(M, C_CAB)

# ================================================================== materials
def noise_mat(name, c1, c2, scale=40.0, rough=0.6, bump=0.15, coat=0.0, metal=0.0):
    m = mat(name, c1, rough=rough, coat=coat, metal=metal)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.001
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
def leather(name, c1, c2): return noise_mat(name, c1, c2, scale=260.0, rough=0.42, bump=0.35, coat=0.15)
def emis(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def thin_glass(name, tint=(0.80, 0.90, 0.95), refl=0.05):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = refl / 0.04
    nt.links.new(fr.outputs[0], mm.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mm.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.use_transparent_shadow = True if hasattr(m, "use_transparent_shadow") else None
    return m

M_SEAT = leather("M_SeatLeather", (0.30, 0.075, 0.02), (0.42, 0.12, 0.035))          # cognac leather
M_SEAT_IN = leather("M_SeatInsert", (0.20, 0.045, 0.012), (0.28, 0.07, 0.02))
M_DASH = noise_mat("M_Dash", (0.012, 0.022, 0.060), (0.018, 0.030, 0.075), scale=300, rough=0.55, bump=0.2)   # deep navy soft-touch
M_DASH_TOP = noise_mat("M_DashTop", (0.010, 0.012, 0.025), (0.016, 0.018, 0.034), scale=300, rough=0.6, bump=0.2)
M_TRIM = mat("M_TrimAlu", (0.80, 0.80, 0.82), rough=0.22, metal=1.0)
M_HEAD = noise_mat("M_Headliner", (0.10, 0.10, 0.12), (0.13, 0.13, 0.15), scale=500, rough=0.9, bump=0.1)
M_DOOR = noise_mat("M_DoorPanel", (0.014, 0.024, 0.065), (0.02, 0.032, 0.08), scale=300, rough=0.55, bump=0.2)
M_CARPET = noise_mat("M_Carpet", (0.02, 0.02, 0.03), (0.04, 0.04, 0.05), scale=900, rough=0.95, bump=0.3)
M_WHEEL = leather("M_WheelLeather", (0.012, 0.012, 0.014), (0.03, 0.028, 0.03))
M_BLACK = mat("M_BlackPlastic", (0.01, 0.01, 0.012), rough=0.35)
M_GLASS = thin_glass("M_Glass")
M_PAINT = mat("M_CarPaint", (0.45, 0.01, 0.02), rough=0.18, metal=0.6, coat=1.0)     # deep candy red outside
M_LED_C = emis("M_AmbientCyan", (0.05, 0.75, 1.0), 6.0)
M_LED_M = emis("M_AmbientMagenta", (1.0, 0.10, 0.55), 5.0)
M_LENS = mat("M_Lens", (0.0, 0.0, 0.0), rough=0.05, coat=1.0)
M_IRLED = emis("M_MonitorLED", (0.2, 0.9, 1.0), 8.0)

# ================================================================== CABIN geometry (procedural, solid, bevelled)
B = []
def cb(name, size, loc, m, bevel=0.012, rot=(0, 0, 0)):
    o = box(name, size, loc, m, bevel=bevel, rot=rot); to_col(o, C_CAB); B.append(o); return o
def cy(name, r, h, loc, m, rot=(0, 0, 0), verts=32, bevel=0.0):
    o = cyl(name, r, h, loc, m, rot=rot, verts=verts, bevel=bevel); to_col(o, C_CAB); B.append(o); return o
R = math.radians
# floor, tunnel, firewall
cb("CB_Floor", (2.0, 2.6, 0.04), (-0.40, 0.10, -0.02), M_CARPET, bevel=0.0)
cb("CB_Tunnel", (0.24, 1.40, 0.30), (-0.40, -0.10, 0.15), M_CARPET, bevel=0.03)
cb("CB_Console", (0.22, 0.55, 0.20), (-0.40, 0.22, 0.38), M_DASH, bevel=0.03)
cb("CB_ConsoleTrim", (0.225, 0.56, 0.012), (-0.40, 0.22, 0.485), M_TRIM, bevel=0.004)
cb("CB_Armrest", (0.20, 0.30, 0.06), (-0.40, 0.38, 0.52), M_SEAT, bevel=0.025)
cb("CB_Firewall", (2.0, 0.05, 0.60), (-0.40, -0.92, 0.30), M_CARPET, bevel=0.0)
# dashboard: a lower body, a sculpted upper roll toward the windscreen, the centre stack, the ambient strip
cb("CB_DashLow", (2.0, 0.34, 0.30), (-0.40, -0.72, 0.62), M_DASH, bevel=0.05)
cb("CB_DashTop", (2.0, 0.40, 0.12), (-0.40, -0.74, 0.86), M_DASH_TOP, bevel=0.05, rot=(R(-6), 0, 0))
cb("CB_DashTrim", (1.96, 0.012, 0.018), (-0.40, -0.545, 0.79), M_TRIM, bevel=0.004)
cb("CB_AmbientStrip", (1.90, 0.006, 0.006), (-0.40, -0.538, 0.775), M_LED_C, bevel=0.0)
cb("CB_Stack", (0.26, 0.20, 0.32), (-0.40, -0.58, 0.62), M_DASH, bevel=0.03)
# instrument binnacle behind the wheel (low, so it never hides his face)
cb("CB_Binnacle", (0.40, 0.20, 0.10), (0.0, -0.60, 0.90), M_DASH_TOP, bevel=0.04)
cb("CB_Cluster", (0.30, 0.01, 0.07), (0.0, -0.50, 0.905), emis("M_Cluster", (0.02, 0.25, 0.45), 2.0), bevel=0.01, rot=(R(-12), 0, 0))
# the centre dash screen (icons): a framed tablet, tilted toward the driver, square to the dash
SCREEN_C = Vector((-0.36, -0.53, 0.98)); SCREEN_ROT = (R(78), 0, R(-160))
cb("CB_ScreenBezel", (0.25, 0.165, 0.016), SCREEN_C, M_BLACK, bevel=0.008, rot=SCREEN_ROT)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); SCR = bpy.context.active_object; SCR.name = "CB_Screen"; to_col(SCR, C_CAB)
SCR.scale = (0.228, 0.148, 1); bpy.ops.object.transform_apply(scale=True)
SCR.rotation_euler = SCREEN_ROT; SCR.location = SCREEN_C
bpy.context.view_layer.update()
SCR.location = SCREEN_C + SCR.matrix_world.to_3x3() @ Vector((0, 0, 0.0085))
cb("CB_ScreenMount", (0.06, 0.06, 0.08), (-0.36, -0.58, 0.92), M_BLACK, bevel=0.01)
# the screen material: three icon images; the state value 0 = neutral (cyan open eye), 1 = alarm (red closed eye), 2 = ok (green)
ms = bpy.data.materials.new("M_Screen"); ms.use_nodes = True; nt = ms.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tcs = nt.nodes.new("ShaderNodeTexCoord")
imgs = []
for nm in ("icon_neutral", "icon_alarm", "icon_ok"):
    im = bpy.data.images.load(os.path.join(TEX, nm + ".png")); im.name = nm
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = 'CLIP'; nt.links.new(tcs.outputs["UV"], t.inputs["Vector"]); imgs.append(t)
st = nt.nodes.new("ShaderNodeValue"); st.name = "ScreenState"; st.outputs[0].default_value = 0.0
def cmp_(v):
    a = nt.nodes.new("ShaderNodeMath"); a.operation = 'COMPARE'; a.inputs[1].default_value = v; a.inputs[2].default_value = 0.5
    nt.links.new(st.outputs[0], a.inputs[0]); return a
m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; nt.links.new(cmp_(1).outputs[0], m1.inputs["Factor"])
nt.links.new(imgs[0].outputs["Color"], m1.inputs["A"]); nt.links.new(imgs[1].outputs["Color"], m1.inputs["B"])
m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; nt.links.new(cmp_(2).outputs[0], m2.inputs["Factor"])
nt.links.new(m1.outputs["Result"], m2.inputs["A"]); nt.links.new(imgs[2].outputs["Color"], m2.inputs["B"])
pulse = nt.nodes.new("ShaderNodeValue"); pulse.name = "ScreenPulse"; pulse.outputs[0].default_value = 1.0
em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(m2.outputs["Result"], em.inputs["Color"])
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2.2
nt.links.new(pulse.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs["Strength"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.08; gl.inputs["Color"].default_value = (0.3, 0.3, 0.3, 1)
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])      # pure emission: no reflections on the screen
SCR.data.materials.append(ms)
# windscreen frame: A-pillars, roof header, roof, the windscreen glass (sloped), the side windows
WS_BOT = (-0.86, 0.92); WS_TOP = (-0.20, 1.27)          # (y, z) bottom and top edges of the windscreen
def slab_between(name, p0, p1, width, thick, x, m, bevel=0.01):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; ln = d.length; ang = math.atan2(d.y, d.x)   # in the (y,z) plane
    return cb(name, (width, ln, thick), (x, (p0.x + p1.x) / 2, (p0.y + p1.y) / 2), m, bevel=bevel, rot=(ang, 0, 0))
GL_WS = slab_between("CB_Windscreen", WS_BOT, WS_TOP, 1.72, 0.006, -0.40, thin_glass("M_GlassWS", refl=0.0), bevel=0.0)   # no grazing-angle mirror of the dash
GL_WS.visible_shadow = False
for nm, x in (("CB_PillarL", 0.46), ("CB_PillarR", -1.26)):
    slab_between(nm, (WS_BOT[0] + 0.02, WS_BOT[1]), (WS_TOP[0] + 0.02, WS_TOP[1]), 0.09, 0.07, x, M_HEAD)
cb("CB_Roof", (1.86, 1.25, 0.05), (-0.40, 0.42, 1.30), M_HEAD, bevel=0.02)
cb("CB_RoofHeader", (1.86, 0.10, 0.06), (-0.40, -0.19, 1.27), M_HEAD, bevel=0.02)
# driver door (x=+0.44): panel below the belt line, cognac insert, alu handle, armrest, window glass above, B-pillar
cb("CB_DoorL", (0.06, 1.30, 0.62), (0.47, 0.05, 0.55), M_DOOR, bevel=0.03)
cb("CB_DoorLInsert", (0.012, 0.70, 0.16), (0.438, 0.05, 0.68), M_SEAT, bevel=0.01)
cb("CB_DoorLArm", (0.08, 0.40, 0.05), (0.43, 0.10, 0.60), M_DOOR, bevel=0.02)
cb("CB_DoorLHandle", (0.02, 0.12, 0.025), (0.44, -0.28, 0.76), M_TRIM, bevel=0.006)
cb("CB_DoorLStrip", (0.006, 1.10, 0.006), (0.437, 0.05, 0.775), M_LED_M, bevel=0.0)
cb("CB_GlassL", (0.006, 1.00, 0.40), (0.48, 0.05, 1.06), M_GLASS, bevel=0.0).visible_shadow = False
cb("CB_PillarBL", (0.08, 0.10, 0.48), (0.47, 0.60, 1.06), M_HEAD, bevel=0.02)
# passenger door (x=-1.24), mirror image (seen only at the frame edge)
cb("CB_DoorR", (0.06, 1.30, 0.62), (-1.27, 0.05, 0.55), M_DOOR, bevel=0.03)
cb("CB_DoorRStrip", (0.006, 1.10, 0.006), (-1.237, 0.05, 0.775), M_LED_M, bevel=0.0)
cb("CB_GlassR", (0.006, 1.00, 0.40), (-1.28, 0.05, 1.06), M_GLASS, bevel=0.0).visible_shadow = False
cb("CB_PillarBR", (0.08, 0.10, 0.48), (-1.27, 0.60, 1.06), M_HEAD, bevel=0.02)
# rear: a parcel shelf / rear bench silhouette and the rear window
cb("CB_RearBench", (1.70, 0.50, 0.45), (-0.40, 1.15, 0.35), M_SEAT, bevel=0.06)
cb("CB_RearBack", (1.70, 0.18, 0.55), (-0.40, 1.38, 0.80), M_SEAT, bevel=0.06)
cb("CB_RearWall", (1.86, 0.05, 1.30), (-0.40, 1.62, 0.65), M_HEAD, bevel=0.0)
# passenger seat (empty), cognac
cb("CB_PSeatBase", (0.50, 0.52, 0.12), (-0.80, 0.30, 0.25), M_SEAT, bevel=0.05)
cb("CB_PSeatBack", (0.50, 0.12, 0.66), (-0.80, 0.60, 0.62), M_SEAT, bevel=0.05, rot=(R(-16), 0, 0))
cb("CB_PSeatHead", (0.26, 0.10, 0.16), (-0.80, 0.70, 1.05), M_SEAT, bevel=0.04, rot=(R(-12), 0, 0))
# no rear-view mirror: it would sit between the camera and his face (lens blocker)

# ---- the steering wheel (rim, hub, three spokes, column) and the driver-monitor camera on the column
WHEEL_C = Vector((0.0, -0.17, 0.80)); WHEEL_TILT = R(24)        # rim plane tilted: its top leans toward the driver
WR_MAJ, WR_MIN = 0.185, 0.016
bpy.ops.mesh.primitive_torus_add(major_radius=WR_MAJ, minor_radius=WR_MIN, major_segments=96, minor_segments=20)
RIM = bpy.context.active_object; RIM.name = "CB_WheelRim"; to_col(RIM, C_CAB); RIM.data.materials.append(M_WHEEL)
bpy.ops.object.shade_smooth()
WHEEL = bpy.data.objects.new("SteeringWheel", None); C_CAB.objects.link(WHEEL)
WHEEL.location = WHEEL_C; WHEEL.rotation_euler = (-(R(90) - WHEEL_TILT), 0, 0)    # local Z = the steering axis (toward the driver, up 24 deg)
RIM.parent = WHEEL
hub = cyl("CB_WheelHub", 0.065, 0.05, (0, 0, -0.012), M_BLACK, verts=40, bevel=0.012); to_col(hub, C_CAB); hub.parent = WHEEL
hubt = cyl("CB_WheelHubTrim", 0.040, 0.012, (0, 0, 0.016), M_TRIM, verts=40, bevel=0.003); to_col(hubt, C_CAB); hubt.parent = WHEEL
for ang in (R(90), R(30), R(150)):                      # spokes at 6, 4 and 8 o'clock (local +Y is down; clear of the 9/3 grips)
    sp = box("CB_WheelSpoke", (WR_MAJ - 0.06, 0.04, 0.018), (math.cos(ang) * (WR_MAJ / 2 + 0.03), math.sin(ang) * (WR_MAJ / 2 + 0.03), -0.004),
             M_WHEEL, bevel=0.007, rot=(0, 0, ang)); to_col(sp, C_CAB); sp.parent = WHEEL
COL = cyl("CB_Column", 0.045, 0.40, (0, 0, 0), M_BLACK, verts=24); COL.parent = None
bpy.context.view_layer.update()
COL.matrix_world = Matrix.Translation(WHEEL_C + (WHEEL.matrix_world.to_3x3() @ Vector((0, 0, -0.23)))) @ WHEEL.matrix_world.to_3x3().to_4x4()
# the driver-monitor camera: a small black pod on top of the column, its lens looking up at his face
POD_C = WHEEL_C + WHEEL.matrix_world.to_3x3() @ Vector((0, 0.0, -0.14)) + Vector((0, 0, 0.065))
pod = cb("CB_MonitorPod", (0.09, 0.06, 0.035), POD_C, M_BLACK, bevel=0.012, rot=(R(20), 0, 0))
lens = cy("CB_MonitorLens", 0.011, 0.012, POD_C + Vector((0, 0.03, 0.006)), M_LENS, rot=(R(-70), 0, 0), verts=32, bevel=0.002)
for k, dx in enumerate((-0.028, 0.028)):
    cy("CB_MonitorLED%d" % k, 0.004, 0.006, POD_C + Vector((dx, 0.03, 0.006)), M_IRLED, rot=(R(-70), 0, 0), verts=16)

# ---- outside the cabin: hood, fenders, door skins, side mirror (all in paint), the dark wheel arches
cb("EX_Hood", (1.80, 1.30, 0.05), (-0.40, -1.55, 0.86), M_PAINT, bevel=0.03, rot=(R(-5), 0, 0))
cb("EX_Cowl", (1.80, 0.20, 0.06), (-0.40, -0.92, 0.89), M_BLACK, bevel=0.02)
for nm, x in (("EX_DoorSkinL", 0.52), ("EX_DoorSkinR", -1.32)):
    cb(nm, (0.03, 2.8, 0.55), (x, -0.20, 0.55), M_PAINT, bevel=0.01)
cb("EX_BeltL", (0.05, 1.3, 0.025), (0.515, 0.05, 0.86), M_TRIM, bevel=0.005)
cb("EX_BeltR", (0.05, 1.3, 0.025), (-1.315, 0.05, 0.86), M_TRIM, bevel=0.005)

# ================================================================== the night road (scrolls past on WorldScroll)
SCROLL = bpy.data.objects.new("WorldScroll", None); C_CAB.objects.link(SCROLL)
M_ASPH = noise_mat("M_Asphalt", (0.020, 0.020, 0.024), (0.045, 0.045, 0.05), scale=60, rough=0.75, bump=0.4)
M_PAINTLINE = mat("M_LaneLine", (0.85, 0.82, 0.70), rough=0.5)
M_RAIL = mat("M_Guardrail", (0.55, 0.57, 0.60), rough=0.3, metal=1.0)
M_POLE = mat("M_LampPole", (0.18, 0.19, 0.21), rough=0.4, metal=0.8)
M_SODIUM = emis("M_LampHead", (1.0, 0.55, 0.15), 60.0)
M_GRASS = noise_mat("M_Verge", (0.006, 0.020, 0.010), (0.012, 0.035, 0.015), scale=4, rough=0.9, bump=0.0)
ROAD_LEN = 2400.0
def scroll_box(name, size, loc, m, arr=None, bevel=0.0):
    o = box(name, size, loc, m, bevel=bevel); to_col(o, C_CAB); o.parent = SCROLL
    if arr:
        cnt, step = arr
        a_ = o.modifiers.new("arr", 'ARRAY'); a_.count = cnt; a_.use_relative_offset = False; a_.use_constant_offset = True
        a_.constant_offset_displace = (0, step, 0)
    return o
scroll_box("RD_Road", (14.0, ROAD_LEN, 0.05), (-1.6, -ROAD_LEN / 2 + 150, -0.36), M_ASPH)
scroll_box("RD_Verge", (60.0, ROAD_LEN, 0.05), (-1.6, -ROAD_LEN / 2 + 150, -0.40), M_GRASS)
scroll_box("RD_Dash", (0.14, 3.0, 0.01), (-2.1, 150.0 - ROAD_LEN, -0.33), M_PAINTLINE, arr=(int(ROAD_LEN / 12), 12.0))
scroll_box("RD_EdgeL", (0.14, ROAD_LEN, 0.01), (1.9, -ROAD_LEN / 2 + 150, -0.33), M_PAINTLINE)
scroll_box("RD_RailL", (0.06, ROAD_LEN, 0.30), (3.4, -ROAD_LEN / 2 + 150, 0.25), M_RAIL)
scroll_box("RD_RailR", (0.06, ROAD_LEN, 0.30), (-7.2, -ROAD_LEN / 2 + 150, 0.25), M_RAIL)
LAMP_STEP = 30.0
NLAMP = int(ROAD_LEN / LAMP_STEP)
for side, x, armdir in (("L", 3.9, -1), ("R", -7.7, 1)):
    y0 = 150.0 - ROAD_LEN + (0 if side == "L" else LAMP_STEP / 2)
    scroll_box("RD_Pole" + side, (0.16, 0.16, 8.5), (x, y0, 3.9), M_POLE, arr=(NLAMP, LAMP_STEP))
    scroll_box("RD_Arm" + side, (1.6, 0.10, 0.10), (x + armdir * 0.75, y0, 8.1), M_POLE, arr=(NLAMP, LAMP_STEP))
    scroll_box("RD_Head" + side, (0.70, 0.28, 0.10), (x + armdir * 1.45, y0, 8.02), M_SODIUM, arr=(NLAMP, LAMP_STEP))
# distant city skyline (static: far away, barely any parallax): towers with lit windows, both sides
def windows_mat(name, base, lit):
    """tower facade: dark cladding, a grid of windows (3 m bays, 3.5 m floors), about 40 % lit, warm or cool"""
    m = mat(name, base, rough=0.6)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    def mth(op, a_, b_=None):
        n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n_.inputs[i].default_value = v
            else: nt.links.new(v, n_.inputs[i])
        return n_.outputs[0]
    h = mth('ADD', sp.outputs["X"], sp.outputs["Y"])
    u = mth('DIVIDE', h, 3.0); v = mth('DIVIDE', sp.outputs["Z"], 3.5)
    win = mth('MULTIPLY', mth('LESS_THAN', mth('FRACT', u), 0.55), mth('LESS_THAN', mth('FRACT', v), 0.45))
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(mth('FLOOR', u), cmb.inputs[0]); nt.links.new(mth('FLOOR', v), cmb.inputs[1])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = '3D'; nt.links.new(cmb.outputs[0], wn.inputs["Vector"])
    lit_ = mth('MULTIPLY', win, mth('GREATER_THAN', wn.outputs["Value"], 0.60))
    p.inputs["Emission Color"].default_value = (*lit, 1)
    nt.links.new(mth('MULTIPLY', lit_, 2.5), p.inputs["Emission Strength"])
    return m
WM = [windows_mat("M_Tower%d" % i, b_, l_) for i, (b_, l_) in enumerate((((0.02, 0.025, 0.05), (1.0, 0.75, 0.35)),
                                                                         ((0.025, 0.02, 0.045), (0.55, 0.85, 1.0)),
                                                                         ((0.03, 0.02, 0.03), (1.0, 0.55, 0.75))))]
rnd = random.Random(7)
for i in range(70):
    sd = 1 if i % 2 == 0 else -1
    x = sd * rnd.uniform(160, 320) + (-1.6 if sd < 0 else 0); y = rnd.uniform(-500, 300)
    w, d_, h = rnd.uniform(14, 34), rnd.uniform(14, 34), rnd.uniform(25, 140)
    o = box("CT_Tower%02d" % i, (w, d_, h), (x, y, h / 2 - 1.0), WM[i % 3], bevel=0.0); to_col(o, C_CAB)

# ================================================================== CABIN lights (night: cool moon fill, screen glow, passing sodium lamps)
def light(name, kind, energy, loc, rot=(0, 0, 0), size=1.0, color=(1, 1, 1), c=C_CAB, parent=None):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == 'AREA': L.size = size
    elif kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    o = bpy.data.objects.new(name, L); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.visible_camera = False                       # a light never shows as a panel in frame
    if parent: o.parent = parent
    return o
light("CB_Moon", 'SUN', 0.35, (0, 0, 10), rot=(R(55), R(-25), R(-70)), color=(0.55, 0.70, 1.0))
# soft key on his face from the passenger side (screen / cabin glow), warm-neutral; rim from his door window (cool)
light("CB_Key", 'AREA', 12.0, (-0.62, -0.30, 1.12), rot=(R(70), 0, R(-120)), size=0.45, color=(1.0, 0.86, 0.74))
light("CB_Rim", 'AREA', 7.0, (0.70, 0.55, 1.15), rot=(R(80), 0, R(65)), size=0.5, color=(0.35, 0.65, 1.0))
light("CB_Fill", 'AREA', 2.5, (-0.30, -0.45, 0.70), rot=(R(-60), 0, R(-20)), size=0.4, color=(0.45, 0.75, 1.0))
# the screen light: its colour and strength are keyed with the screen state (cyan / red flood / green)
SL = light("CB_ScreenLight", 'AREA', 6.0, SCREEN_C + Vector((0.03, 0.06, 0.0)), size=0.30, color=(0.30, 0.75, 1.0))
SL.data.shape = 'RECTANGLE'; SL.data.size_y = 0.2
SL.visible_glossy = False                      # no glare patch reflected in the screen glass
SL.rotation_mode = 'QUATERNION'; SL.rotation_quaternion = (Vector((0.0, 0.12, 1.02)) - SL.location).to_track_quat('-Z', 'Y')   # at his face
light("CB_AlarmWash", 'AREA', 0.0, (-0.35, 0.20, 1.17), rot=(0, 0, 0), size=0.45, color=(1.0, 0.03, 0.02))
# passing street lamps: one warm light rides the lamp rhythm past the driver window (keyed in stage B)
light("CB_LampSweep", 'AREA', 0.0, (3.0, -20.0, 5.0), rot=(R(-40), R(55), 0), size=1.6, color=(1.0, 0.55, 0.18))
light("CB_LampSweepR", 'AREA', 0.0, (-6.0, -20.0, 5.0), rot=(R(-40), R(-55), 0), size=1.6, color=(1.0, 0.55, 0.18))
# the face-scan projector: a narrow spot from the monitor pod with a crisp cyan grid gobo (only adds light; skin keeps its colour)
sp = bpy.data.lights.new("CB_ScanGrid", 'SPOT'); sp.energy = 0.0; sp.color = (0.2, 0.95, 1.0)
sp.spot_size = R(16); sp.spot_blend = 0.25; sp.shadow_soft_size = 0.0
sp.use_nodes = True; lnt = sp.node_tree
lem = [n for n in lnt.nodes if n.type == 'EMISSION'][0]
ltc = lnt.nodes.new("ShaderNodeTexCoord"); lsep = lnt.nodes.new("ShaderNodeSeparateXYZ"); lnt.links.new(ltc.outputs["Normal"], lsep.inputs[0])
def line_mask(sock, freq):
    a_ = lnt.nodes.new("ShaderNodeMath"); a_.operation = 'MULTIPLY'; a_.inputs[1].default_value = freq; lnt.links.new(sock, a_.inputs[0])
    f_ = lnt.nodes.new("ShaderNodeMath"); f_.operation = 'FRACT'; lnt.links.new(a_.outputs[0], f_.inputs[0])
    d_ = lnt.nodes.new("ShaderNodeMath"); d_.operation = 'PINGPONG'; d_.inputs[1].default_value = 0.5; lnt.links.new(f_.outputs[0], d_.inputs[0])
    s_ = lnt.nodes.new("ShaderNodeMath"); s_.operation = 'LESS_THAN'; s_.inputs[1].default_value = 0.06; lnt.links.new(d_.outputs[0], s_.inputs[0])
    return s_
gx = line_mask(lsep.outputs["X"], 22.0); gy = line_mask(lsep.outputs["Y"], 22.0)
gm = lnt.nodes.new("ShaderNodeMath"); gm.operation = 'MAXIMUM'; lnt.links.new(gx.outputs[0], gm.inputs[0]); lnt.links.new(gy.outputs[0], gm.inputs[1])
# a bright horizontal sweep band (its position keyed: ScanBand = band centre in gobo Y)
band = lnt.nodes.new("ShaderNodeValue"); band.name = "ScanBand"; band.outputs[0].default_value = -1.0
sb = lnt.nodes.new("ShaderNodeMath"); sb.operation = 'SUBTRACT'; lnt.links.new(lsep.outputs["Y"], sb.inputs[0]); lnt.links.new(band.outputs[0], sb.inputs[1])
sab = lnt.nodes.new("ShaderNodeMath"); sab.operation = 'ABSOLUTE'; lnt.links.new(sb.outputs[0], sab.inputs[0])
slt = lnt.nodes.new("ShaderNodeMath"); slt.operation = 'LESS_THAN'; slt.inputs[1].default_value = 0.012; lnt.links.new(sab.outputs[0], slt.inputs[0])
sbm = lnt.nodes.new("ShaderNodeMath"); sbm.operation = 'MULTIPLY'; sbm.inputs[1].default_value = 3.0; lnt.links.new(slt.outputs[0], sbm.inputs[0])
tot = lnt.nodes.new("ShaderNodeMath"); tot.operation = 'ADD'; lnt.links.new(gm.outputs[0], tot.inputs[0]); lnt.links.new(sbm.outputs[0], tot.inputs[1])
lnt.links.new(tot.outputs[0], lem.inputs["Strength"])
SPO = bpy.data.objects.new("CB_ScanGrid", sp); C_CAB.objects.link(SPO); SPO.location = POD_C + Vector((0, 0.04, 0.02))

# ================================================================== MACRO: the eye-region specimen (real scale, local frame at MX)
XI, XO, ZI, ZO = -0.0145, 0.0150, -0.0004, 0.0013        # inner (nasal, viewer's left) and outer canthus
OPEN_L = 0.0042
REYE = 0.0120
def eye_front(x, z):
    """y of the front surface of the eyeball + cornea (camera looks from -Y)"""
    r2 = x * x + z * z
    ys = -math.sqrt(max(REYE * REYE - r2, 0.0)) if r2 < REYE * REYE else 0.0
    rc2 = 0.0080 ** 2
    yc = (-0.0055 - math.sqrt(rc2 - r2)) if r2 < rc2 else 0.0
    return min(ys, yc)
def zline(x): t = (x - XI) / (XO - XI); return ZI + (ZO - ZI) * t
def lower_z(x):
    t = min(max((x - XI) / (XO - XI), 0.0), 1.0); return zline(x) - OPEN_L * math.sin(math.pi * t) ** 0.9
def fold_w(x):
    """where the epicanthic fold lies: strongest over the inner third"""
    u = (x - XI) / 0.012
    return max(0.0, math.sin(math.pi * min(max(u, 0.0), 1.0))) ** 1.2 if u < 1.0 else 0.0
STATES = {   # upper-lid opening, fold strength (0..1), closed flag
    "Basis": dict(up=0.0080, fold=0.45, closed=0.0),
    "relax": dict(up=0.0052, fold=1.0, closed=0.0),
    "closed": dict(up=0.0052, fold=0.45, closed=1.0),
    "c33": dict(up=0.0080, fold=0.45, closed=0.33),     # in-betweens: the lid slides ON the eyeball (no chord through it)
    "c66": dict(up=0.0070, fold=0.45, closed=0.66),
}
def upper_z(x, S):
    t = min(max((x - XI) / (XO - XI), 0.0), 1.0)
    zo = zline(x) + S["up"] * math.sin(math.pi * t) ** 0.75
    zo -= 0.0030 * S["fold"] * fold_w(x)                       # the fold drapes the inner upper lid down over the iris
    zc = lower_z(x) + 0.00025
    return zo + (zc - zo) * S["closed"]
NT, NV = 120, 34
def ring_pt(i, S):
    """margin point i (0..NT-1): i in [0, NT/2] upper lid from outer to inner corner; the rest the lower lid back"""
    th = 2 * math.pi * i / NT
    xc, a_ = (XI + XO) / 2, (XO - XI) / 2
    x = xc + a_ * math.cos(th)
    if th <= math.pi: z = upper_z(x, S); up = True
    else: z = lower_z(x); up = False
    # the fold also hides the inner corner: the upper lid web reaches past the canthus
    return x, z, up, th
def outer_pt(th):
    a_, b_ = 0.032, 0.027
    c, s = math.cos(th), math.sin(th)
    k = 3.2
    rr = 1.0 / ((abs(c) / a_) ** k + (abs(s) / b_) ** k) ** (1.0 / k)
    return 0.001 + rr * c, 0.003 + rr * s
def face_y(x, z):
    y = -0.0112 + 7.0 * (x - 0.003) ** 2 + 4.0 * (z + 0.002) ** 2 * (1.0 if z < 0 else 0.4)
    y -= 0.0022 * max(0.0, min(1.0, (z - 0.012) / 0.010))           # brow ridge forward
    y -= 0.0045 * max(0.0, min(1.0, (-x - 0.018) / 0.012))           # the side of the nose bridge
    return y
def skin_y(x, z, v, up, S, th):
    """skin surface depth at grid point (margin v=0 .. outer v=1)"""
    xm, zm = x, z
    ym = eye_front(xm, zm) - 0.0021                                  # the lid margin rests 2 mm thick on the eye
    yf = face_y(x, z)
    s_ = v / 0.55; s_ = 1.0 if s_ > 1 else s_ * s_ * (3 - 2 * s_)
    y = ym + (yf - ym) * s_
    puff = (0.0018 + 0.0010 * S["fold"] * fold_w(x)) if up else 0.0008
    y -= puff * math.sin(math.pi * min(v / 0.6, 1.0))
    if up:      # the fold flap: a soft roll of skin over the inner lid, strongest just above the margin
        y -= 0.0011 * S["fold"] * fold_w(x) * math.exp(-((v - 0.10) / 0.08) ** 2)
    return min(y, eye_front(x, z) - 0.0021 if (x * x + z * z) < REYE * REYE else y)
def grid_points(S, layer):
    """layer 0 = skin outer surface; returns [(x,y,z)] for (i,j) i around, j from margin to outer; depth offsets per layer"""
    pts = []
    for i in range(NT):
        x0, z0, up, th = ring_pt(i, S); xo, zo_ = outer_pt(th)
        for j in range(NV):
            v = (j / (NV - 1)) ** 1.7
            x = x0 + (xo - x0) * v; z = z0 + (zo_ - z0) * v
            y = skin_y(x, z, v, up, S, th)
            pts.append((x, y, z, v, up))
    return pts
LAYERS = (("MC_Skin", 0.0, 0.0011), ("MC_Muscle", 0.0011, 0.0007), ("MC_Fat", 0.0018, 0.0030))
def layer_depths(p, li):
    x, y, z, v, up = p
    _, d0, th_ = LAYERS[li]
    if li == 2:                       # fat pad: only in the upper lid / brow region, thinning to nothing at the margin
        w = (min(1.0, v / 0.25) if up else 0.0) * (1.0 if z > 0.0 else max(0.0, 1 + z / 0.004))
        th_ = 0.0002 + th_ * w
    yf = y + d0; yb = y + d0 + th_
    lim = eye_front(x, z) - 0.0002 if (x * x + z * z) < REYE * REYE else 9.0
    yf = min(yf, lim - 0.00005); yb = min(yb, lim)
    if yb <= yf: yb = yf + 0.00005
    return yf, yb
def build_layer(li):
    name = LAYERS[li][0]
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); C_MAC.objects.link(ob)
    bm = bmesh.new()
    def coords(S):
        g = grid_points(S, li); front, back = [], []
        for p in g:
            yf, yb = layer_depths(p, li)
            front.append(Vector((p[0], yf, p[2]))); back.append(Vector((p[0], yb, p[2])))
        return front + back
    base = coords(STATES["Basis"])
    vs = [bm.verts.new(c) for c in base]
    N = NT * NV
    def idx(i, j, b): return (b * N) + (i % NT) * NV + j
    for i in range(NT):
        for j in range(NV - 1):
            bm.faces.new((vs[idx(i, j, 0)], vs[idx(i + 1, j, 0)], vs[idx(i + 1, j + 1, 0)], vs[idx(i, j + 1, 0)]))
            bm.faces.new((vs[idx(i, j, 1)], vs[idx(i, j + 1, 1)], vs[idx(i + 1, j + 1, 1)], vs[idx(i + 1, j, 1)]))
        for j in (0, NV - 1):           # close the margin and the outer boundary (watertight solid)
            if j == 0: bm.faces.new((vs[idx(i, j, 0)], vs[idx(i, j, 1)], vs[idx(i + 1, j, 1)], vs[idx(i + 1, j, 0)]))
            else: bm.faces.new((vs[idx(i, j, 0)], vs[idx(i + 1, j, 0)], vs[idx(i + 1, j, 1)], vs[idx(i, j, 1)]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    ob.shape_key_add(name="Basis")
    for sn in ("relax", "closed", "c33", "c66"):
        k = ob.shape_key_add(name=sn); cs = coords(STATES[sn])
        for vi, c in enumerate(cs): k.data[vi].co = c
    ob.location = MX
    return ob
SK = build_layer(0); MU = build_layer(1); FA = build_layer(2)
# tissue materials (clean colour-coded explainer look; skin matches his face)
M_MSKIN = mat("M_MacroSkin", (0.40, 0.20, 0.12), rough=0.42, sss=0.25)
nt = M_MSKIN.node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); vz = nt.nodes.new("ShaderNodeTexVoronoi"); vz.inputs["Scale"].default_value = 2600.0
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0; nz.inputs["Detail"].default_value = 6
nt.links.new(tc.outputs["Object"], vz.inputs["Vector"]); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
mh = nt.nodes.new("ShaderNodeMath"); mh.operation = 'ADD'; nt.links.new(vz.outputs["Distance"], mh.inputs[0]); nt.links.new(nz.outputs["Fac"], mh.inputs[1])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.00005
nt.links.new(mh.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.33, 0.16, 0.09, 1); cr.color_ramp.elements[1].color = (0.46, 0.24, 0.14, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
SK.data.materials.append(M_MSKIN)
MU.data.materials.append(noise_mat("M_MacroMuscle", (0.55, 0.04, 0.05), (0.75, 0.10, 0.10), scale=3000, rough=0.45, bump=0.2))
FA.data.materials.append(noise_mat("M_MacroFat", (0.95, 0.70, 0.08), (1.0, 0.85, 0.25), scale=1500, rough=0.4, bump=0.25))
# the box cutter (keyed in stage B): everything with x < its +X face is cut away, showing the section through the fold
bpy.ops.mesh.primitive_cube_add(size=1); CUT = bpy.context.active_object; CUT.name = "MC_Cutter"; to_col(CUT, C_MAC)
CUT.scale = (0.08, 0.12, 0.12); bpy.ops.object.transform_apply(scale=True)
CUT.location = MX + Vector((-0.12, 0, 0)); CUT.hide_render = True; CUT.display_type = 'WIRE'
for o in (SK, MU, FA):
    bo = o.modifiers.new("cut", 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = CUT; bo.solver = 'EXACT'
# eyeball, iris, pupil, cornea
bpy.ops.mesh.primitive_uv_sphere_add(radius=REYE - 0.0001, segments=96, ring_count=48, location=MX); EB = new_in(C_MAC); EB.name = "MC_Eyeball"
bpy.ops.object.shade_smooth()
msc = noise_mat("M_Sclera", (0.88, 0.80, 0.76), (0.80, 0.55, 0.52), scale=900, rough=0.25, bump=0.05, coat=0.6)
# a round, smooth opening in the sclera in front of the iris (transparent where r < 6 mm on the front), seen through the cornea
nt = msc.node_tree; ps_ = nt.nodes["Principled BSDF"]; out_ = nt.nodes["Material Output"]
tco = nt.nodes.new("ShaderNodeTexCoord"); sxo = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tco.outputs["Object"], sxo.inputs[0])
cxz = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sxo.outputs["X"], cxz.inputs[0]); nt.links.new(sxo.outputs["Z"], cxz.inputs[2])
lnr = nt.nodes.new("ShaderNodeVectorMath"); lnr.operation = 'LENGTH'; nt.links.new(cxz.outputs[0], lnr.inputs[0])
c1_ = nt.nodes.new("ShaderNodeMath"); c1_.operation = 'LESS_THAN'; c1_.inputs[1].default_value = 0.0060; nt.links.new(lnr.outputs["Value"], c1_.inputs[0])
c2_ = nt.nodes.new("ShaderNodeMath"); c2_.operation = 'LESS_THAN'; c2_.inputs[1].default_value = -0.008; nt.links.new(sxo.outputs["Y"], c2_.inputs[0])
c3_ = nt.nodes.new("ShaderNodeMath"); c3_.operation = 'MULTIPLY'; nt.links.new(c1_.outputs[0], c3_.inputs[0]); nt.links.new(c2_.outputs[0], c3_.inputs[1])
trs = nt.nodes.new("ShaderNodeBsdfTransparent"); mxo = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(c3_.outputs[0], mxo.inputs["Fac"]); nt.links.new(ps_.outputs["BSDF"], mxo.inputs[1]); nt.links.new(trs.outputs[0], mxo.inputs[2])
nt.links.new(mxo.outputs[0], out_.inputs["Surface"])
EB.data.materials.append(msc)
# a dark inner lining: rays through the iris opening at an angle see darkness, not the white inside of the sclera
bpy.ops.mesh.primitive_uv_sphere_add(radius=REYE - 0.0006, segments=64, ring_count=32, location=MX); EI = new_in(C_MAC); EI.name = "MC_EyeInner"
EI.data.materials.append(mat("M_EyeInner", (0.03, 0.012, 0.008), rough=0.6))
bm = bmesh.new(); bm.from_mesh(EI.data)              # no front cap: it must never cover the iris
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.0085], context='VERTS'); bm.to_mesh(EI.data); bm.free()
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_circle_add(vertices=128, radius=0.0060, fill_type='TRIFAN', location=MX + Vector((0, -0.01045, 0)), rotation=(R(90), 0, 0))
IR = new_in(C_MAC); IR.name = "MC_Iris"
mi = bpy.data.materials.new("M_Iris"); mi.use_nodes = True; nt = mi.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Roughness"].default_value = 0.35
tc = nt.nodes.new("ShaderNodeTexCoord"); sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp_.inputs[0])
at = nt.nodes.new("ShaderNodeMath"); at.operation = 'ARCTAN2'; nt.links.new(sp_.outputs["Y"], at.inputs[0]); nt.links.new(sp_.outputs["X"], at.inputs[1])
ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], ln.inputs[0])
cmb = nt.nodes.new("ShaderNodeCombineXYZ"); m40 = nt.nodes.new("ShaderNodeMath"); m40.operation = 'MULTIPLY'; m40.inputs[1].default_value = 14.0
nt.links.new(at.outputs[0], m40.inputs[0]); nt.links.new(m40.outputs[0], cmb.inputs[0])
m4k = nt.nodes.new("ShaderNodeMath"); m4k.operation = 'MULTIPLY'; m4k.inputs[1].default_value = 250.0
nt.links.new(ln.outputs["Value"], m4k.inputs[0]); nt.links.new(m4k.outputs[0], cmb.inputs[1])
fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 3.0; fib.inputs["Detail"].default_value = 8
nt.links.new(cmb.outputs[0], fib.inputs["Vector"])
rr = nt.nodes.new("ShaderNodeMath"); rr.operation = 'DIVIDE'; rr.inputs[1].default_value = 0.0060; nt.links.new(ln.outputs["Value"], rr.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cre = cr.color_ramp.elements
cre[0].position = 0.0; cre[0].color = (0.002, 0.002, 0.002, 1); cre[1].position = 1.0; cre[1].color = (0.03, 0.015, 0.008, 1)
for pos, c_ in ((0.36, (0.002, 0.002, 0.002)), (0.38, (0.12, 0.05, 0.012)), (0.62, (0.30, 0.14, 0.04)), (0.88, (0.16, 0.07, 0.02)), (0.97, (0.03, 0.015, 0.008))):
    e_ = cr.color_ramp.elements.new(pos); e_.color = (*c_, 1)
fm = nt.nodes.new("ShaderNodeMath"); fm.operation = 'MULTIPLY_ADD'; fm.inputs[1].default_value = 0.10
nt.links.new(fib.outputs["Fac"], fm.inputs[0]); nt.links.new(rr.outputs[0], fm.inputs[2])
nt.links.new(fm.outputs[0], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
IR.data.materials.append(mi)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0080, segments=96, ring_count=48, location=MX + Vector((0, -0.0055, 0))); CO = new_in(C_MAC); CO.name = "MC_Cornea"
bpy.ops.object.shade_smooth()
bm = bmesh.new(); bm.from_mesh(CO.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.0050], context='VERTS'); bm.to_mesh(CO.data); bm.free()
mco = thin_glass("M_Cornea", tint=(1, 1, 1), refl=0.025); CO.data.materials.append(mco)
# the eye socket lining (pink conjunctiva) behind the eyeball: fills the canthi, no backdrop shows through the corners
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, segments=64, ring_count=32, location=MX + Vector((0.0003, 0.0035, 0.0004)))
SO = new_in(C_MAC); SO.name = "MC_Socket"; SO.scale = (1.33, 1.0, 1.05); bpy.ops.object.shade_smooth()
SO.data.materials.append(mat("M_Conjunctiva", (0.50, 0.17, 0.16), rough=0.35, sss=0.2))
for o_ in (EB, SO):                            # the eyeball and its socket lining are cut with the lid layers
    bo = o_.modifiers.new("cut", 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = CUT; bo.solver = 'EXACT'
# the caruncle at the inner corner (pink), lashes (shape-keyed with the upper lid)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0012, location=MX + Vector((XI + 0.0024, eye_front(XI + 0.0022, ZI) + 0.0006, ZI)))
CA = new_in(C_MAC); CA.name = "MC_Caruncle"; bpy.ops.object.shade_smooth(); CA.scale = (1.0, 0.7, 0.8)
CA.data.materials.append(mat("M_Caruncle", (0.85, 0.30, 0.32), rough=0.25, sss=0.3))
def lash_mesh():
    me = bpy.data.meshes.new("MC_Lashes"); ob = bpy.data.objects.new("MC_Lashes", me); C_MAC.objects.link(ob)
    rl = random.Random(4); specs = []
    for k in range(46):
        x = rl.uniform(-0.0060, XO - 0.0015)
        specs.append(("U", x, rl.uniform(0.0042, 0.0062), rl.uniform(-0.25, 0.25)))
    for k in range(18):
        x = rl.uniform(-0.004, XO - 0.002); specs.append(("L", x, rl.uniform(0.0014, 0.0024), rl.uniform(-0.2, 0.2)))
    def build(S):
        verts = []
        for side, x, L, tw in specs:
            if side == "U":
                z0 = upper_z(x, S); y0 = eye_front(x, z0) - 0.0021 - 0.0002 if x * x + z0 * z0 < REYE * REYE else face_y(x, z0)
                d0 = Vector((tw * 0.15, -0.75, 0.35 - 0.9 * S["closed"])).normalized(); curl = Vector((0, -0.2, 1.0 - 1.6 * S["closed"]))
            else:
                z0 = lower_z(x); y0 = eye_front(x, z0) - 0.0021 - 0.0002 if x * x + z0 * z0 < REYE * REYE else face_y(x, z0)
                d0 = Vector((tw * 0.15, -0.75, -0.45)).normalized(); curl = Vector((0, -0.1, -1.0))
            p0 = Vector((x, y0, z0)); pts = []
            for s in range(4):
                t = s / 3.0; pts.append(p0 + d0 * L * t + curl.normalized() * L * 0.35 * t * t)
            w0 = 0.00011
            for s, pp in enumerate(pts):
                w = w0 * (1 - s / 3.2); verts += [pp + Vector((-w, 0, 0)), pp + Vector((w, 0, 0))]
        return verts
    vs = build(STATES["Basis"]); faces = []
    for k in range(len(specs)):
        b0 = k * 8
        for s in range(3): faces.append((b0 + 2 * s, b0 + 2 * s + 1, b0 + 2 * s + 3, b0 + 2 * s + 2))
    me.from_pydata([tuple(v) for v in vs], [], faces); me.update()
    ob.shape_key_add(name="Basis")
    for sn in ("relax", "closed", "c33", "c66"):
        kk = ob.shape_key_add(name=sn); cs = build(STATES[sn])
        for vi, c in enumerate(cs): kk.data[vi].co = c
    ob.data.materials.append(mat("M_Lash", (0.01, 0.008, 0.006), rough=0.4))
    sol = ob.modifiers.new("solid", 'SOLIDIFY'); sol.thickness = 0.00012
    ob.location = MX; return ob
LA = lash_mesh()
# the AI overlay: an iris-detection ring and four tracking brackets, emissive, colour keyed (OverlayState 0 = green, 1 = red)
mo = bpy.data.materials.new("M_Overlay"); mo.use_nodes = True; nt = mo.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
ov = nt.nodes.new("ShaderNodeValue"); ov.name = "OverlayState"; ov.outputs[0].default_value = 0.0
mx_ = nt.nodes.new("ShaderNodeMix"); mx_.data_type = 'RGBA'; nt.links.new(ov.outputs[0], mx_.inputs["Factor"])
mx_.inputs["A"].default_value = (0.15, 1.0, 0.35, 1); mx_.inputs["B"].default_value = (1.0, 0.06, 0.04, 1)
emo = nt.nodes.new("ShaderNodeEmission"); emo.inputs["Strength"].default_value = 9.0; nt.links.new(mx_.outputs["Result"], emo.inputs["Color"])
ova = nt.nodes.new("ShaderNodeValue"); ova.name = "OverlayAlpha"; ova.outputs[0].default_value = 1.0
trn = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(ova.outputs[0], mxs.inputs["Fac"]); nt.links.new(trn.outputs[0], mxs.inputs[1]); nt.links.new(emo.outputs[0], mxs.inputs[2])
nt.links.new(mxs.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_torus_add(major_radius=0.0069, minor_radius=0.00026, major_segments=128, minor_segments=8, location=MX + Vector((0, -0.0158, 0)), rotation=(R(90), 0, 0))
RING = new_in(C_MAC); RING.name = "MC_IrisRing"; RING.data.materials.append(mo)
brs = []
for sx in (-1, 1):
    for sz in (-1, 1):
        cx_, cz_ = (0.0 + sx * 0.0215, 0.0012 + sz * 0.0125)
        for (w, h, ox, oz) in ((0.005, 0.00045, -sx * 0.0025, 0), (0.00045, 0.005, 0, -sz * 0.0025)):
            o = box("MC_Bracket", (w, 0.0003, h), MX + Vector((cx_ + ox, -0.0175, cz_ + oz)), mo, bevel=0.0); to_col(o, C_MAC); brs.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in brs: o.select_set(True)
bpy.context.view_layer.objects.active = brs[0]; bpy.ops.object.join(); BRK = bpy.context.active_object; BRK.name = "MC_Brackets"
for o in (RING, BRK):
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
# the clean sky-blue gradient backdrop (inside of a sphere around the specimen)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, segments=64, ring_count=32, location=MX); BG = new_in(C_MAC); BG.name = "MC_Backdrop"
bpy.ops.object.shade_smooth()
mb = bpy.data.materials.new("M_Backdrop"); mb.use_nodes = True; nt = mb.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp_.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.25; mr.inputs["From Max"].default_value = 0.25
nt.links.new(sp_.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.85, 0.96, 1.0, 1); cr.color_ramp.elements[1].color = (0.05, 0.50, 0.95, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
eb_ = nt.nodes.new("ShaderNodeEmission"); nt.links.new(cr.outputs["Color"], eb_.inputs["Color"])
lpb = nt.nodes.new("ShaderNodeLightPath"); mrb = nt.nodes.new("ShaderNodeMapRange")       # full strength to the camera, soft as fill
mrb.inputs["To Min"].default_value = 0.22; mrb.inputs["To Max"].default_value = 1.0
nt.links.new(lpb.outputs["Is Camera Ray"], mrb.inputs["Value"]); nt.links.new(mrb.outputs["Result"], eb_.inputs["Strength"])
nt.links.new(eb_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
BG.data.materials.append(mb); BG.visible_shadow = False
# macro lights: soft high-key
light("MC_Key", 'AREA', 1.1, MX + Vector((-0.05, -0.09, 0.07)), rot=(R(55), 0, R(-30)), size=0.025, color=(1.0, 0.95, 0.90), c=C_MAC)
light("MC_Fill", 'AREA', 0.45, MX + Vector((0.08, -0.08, -0.02)), rot=(R(95), 0, R(45)), size=0.03, color=(0.85, 0.93, 1.0), c=C_MAC)
for nm_ in ("MC_Key", "MC_Fill"): bpy.data.objects[nm_].data.shape = 'DISK'
light("MC_Side", 'AREA', 0.35, MX + Vector((-0.09, 0.0, 0.03)), rot=(R(80), 0, R(-90)), size=0.06, color=(1.0, 0.95, 0.9), c=C_MAC)

# ================================================================== look and render settings (fast, zero-error)
sc.render.engine = 'CYCLES'; cy_ = sc.cycles
cy_.samples = 16; cy_.use_adaptive_sampling = True; cy_.adaptive_threshold = 0.06; cy_.adaptive_min_samples = 6
cy_.use_denoising = True; cy_.denoiser = 'OPENIMAGEDENOISE'
cy_.max_bounces = 6; cy_.diffuse_bounces = 2; cy_.glossy_bounces = 2; cy_.transmission_bounces = 4; cy_.transparent_max_bounces = 12
cy_.volume_bounces = 0
cy_.caustics_reflective = False; cy_.caustics_refractive = False
cy_.sample_clamp_indirect = 10.0
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy_.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.world = sc.world or bpy.data.worlds.new("World")
w = sc.world; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp_.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.48; mr.inputs["From Max"].default_value = 0.75; nt.links.new(sp_.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.10, 0.05, 0.16, 1); cr.color_ramp.elements[1].color = (0.004, 0.012, 0.045, 1)
e_ = cr.color_ramp.elements.new(0.12); e_.color = (0.05, 0.035, 0.12, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0; nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_WORLD'][0].inputs["Surface"])
json_ = dict(SCREEN_C=list(SCREEN_C), WHEEL_C=list(WHEEL_C), POD_C=list(POD_C))
print("LAYOUT", json_)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_DONE", OUT)
