"""C07 PlaneDoorHandle v001, stage A (the set).
Starts from our own NoPilotPlane_v012 package (cabin, cockpit, sky/ground world and the MPFB cast with real MakeHuman
garments), strips its animation and rebuilds what this film needs:
  * the forward LEFT passenger door (plug door, big red lever handle, frame stops, warning lamp, porthole)
  * the cutaway split (everything above z=1.90 can be hidden; a coral cap marks the clean cut)
  * the myth debris (cups, napkins, magazines, pillows, a blanket), the decompression fog cards, the masks
  * the glowing pressure arrows (cabin air pushing the door into its frame)
  * the dusk sky, the runway with approach lights, and the exterior airliner (Sketchfab "737 Max-8 (Free)" by AMPG, CC BY)
  * a galley cart with the DA KRAS FILMS logo; the logo panel over the cockpit doorway stays
  * the compositor grade (imagination / rewind / reality), keyed in 02_animate
blender -b NoPilotPlane_v012_60fps.blend --python 01_set.py -- <b737.glb> <out.blend>
Axes as in NoPilotPlane: nose +Y, floor z=0, x+ = right side. The door is in the LEFT wall (x=-1.8) at y 0.64..1.50."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
B737, OUT = a[0], a[1]
random.seed(7)
sc = bpy.context.scene
O = bpy.data.objects
sc.frame_start, sc.frame_end = 1, 2861

def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or sc.collection
    if c.name not in p.children: p.children.link(c)
    return c
C_CHAR, C_CABIN, C_COCK, C_WORLD = col("CHARACTERS"), col("CABIN"), col("COCKPIT"), col("WORLD")
C_DOOR, C_FX, C_CUT, C_EXT, C_RWY = col("DOOR"), col("FX"), col("CUTAWAY_TOP"), col("EXTERIOR"), col("RUNWAY")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
def mesh_obj(name, verts, faces, material, c):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if material: me.materials.append(material)
    return o
def emit_mat(name, colr, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*colr, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

# ================================================================== 1. strip the old film's animation, constraints and helper bones
for o in list(bpy.data.objects):
    if o.animation_data: o.animation_data_clear()
    if o.type != 'ARMATURE':
        for c in list(o.constraints):
            if o.name not in ("CAM_Film",): o.constraints.remove(c)
for d in list(bpy.data.materials) + list(bpy.data.node_groups) + list(bpy.data.worlds) + list(bpy.data.lights) + list(bpy.data.cameras):
    if d.animation_data: d.animation_data_clear()
    nt = getattr(d, "node_tree", None)
    if nt and nt.animation_data: nt.animation_data_clear()
for a_ in list(bpy.data.actions): bpy.data.actions.remove(a_)
for o in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.objects.active = o
    for oo in bpy.context.selected_objects: oo.select_set(False)
    o.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    for pb in o.pose.bones:
        for c in list(pb.constraints): pb.constraints.remove(c)
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.object.mode_set(mode='EDIT')
    for eb in list(o.data.edit_bones):
        if eb.name.startswith(("IK_", "Pole_")): o.data.edit_bones.remove(eb)
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):     # hidden-state leftovers of the old film
    o.hide_render = False; o.hide_viewport = False
# yokes, throttles, mic: back to rest
for o in bpy.data.objects:
    if o.name.startswith(("YOKE", "THR_piv")):
        o.rotation_euler = (math.radians(-12), 0, 0) if o.name.startswith("THR") else (0, 0, 0)
print("STRIP done")

# ================================================================== 2. wardrobe: the hero's plain deep-red top (no print); PAX4 becomes the flight attendant
def flat_fabric(m, colr, lum=0.62):
    """replace the diffuse luminance chain with a flat fabric value (keeps the normal map folds) -> no tee print"""
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and ("diffuse" in nd.image.name.lower() or "tee" in nd.image.name.lower()):
            for lk in list(nd.outputs['Color'].links):
                tgt = lk.to_socket; nt.links.remove(lk)
                nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 300.0
                cr = nt.nodes.new("ShaderNodeValToRGB")
                cr.color_ramp.elements[0].color = (colr[0] * 0.85, colr[1] * 0.85, colr[2] * 0.85, 1); cr.color_ramp.elements[1].color = (*colr, 1)
                nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], tgt)
def recolor(m, colr):
    nt = m.node_tree
    for nd in nt.nodes:
        if nd.type == 'MIX' and nd.blend_type == 'MULTIPLY' and nd.data_type == 'RGBA' and not nd.inputs['B'].is_linked:
            nd.inputs['B'].default_value = (*colr, 1)
HERO_RED = (0.62, 0.025, 0.02)
for mn in ("HERO_top", "HERO_sleeves"):
    m = bpy.data.materials.get(mn)
    if m: flat_fabric(m, HERO_RED)
FA_TOP, FA_BOT = (0.0, 0.34, 0.42), (0.02, 0.03, 0.14)
if bpy.data.materials.get("PAX4_top"): recolor(bpy.data.materials["PAX4_top"], FA_TOP)
if bpy.data.materials.get("PAX4_bottom"): recolor(bpy.data.materials["PAX4_bottom"], FA_BOT)
print("WARDROBE", [m.name for m in bpy.data.materials if m.name.startswith(("HERO_", "PAX4_"))])

# ================================================================== 3. the forward left door
PROF = [(1.70, 0.0), (1.78, 0.45), (1.80, 0.85), (1.76, 1.25), (1.66, 1.55), (1.50, 1.80), (1.20, 2.02), (0.70, 2.15), (0.0, 2.18)]
def prof_x(z):
    for (x0, z0), (x1, z1) in zip(PROF[:-1], PROF[1:]):
        if z0 <= z <= z1: return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return PROF[-1][0]
DY0, DY1, DZ0, DZ1 = 0.64, 1.50, 0.06, 1.84         # the door opening (left wall)
DYC = (DY0 + DY1) / 2
def cut_region(o, inside):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    kill = [f for f in bm.faces if inside(o.matrix_world @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free(); return len(kill)
n = cut_region(O["CAB_SideL"], lambda c: DY0 < c.y < DY1 and DZ0 < c.z < DZ1)
print("door hole faces", n)
for nm in ("CAB_GalleyL", "CAB_GalleyTopL"):
    if nm in O: bpy.data.objects.remove(O[nm], do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("CAB_Bezel") and o.location.x < 0 and abs(o.location.y - 1.2) < 0.1]:
    bpy.data.objects.remove(o, do_unlink=True)
# the outer skin strip + livery stripe stop at the cockpit bulkhead (they poked 16 m ahead of the nose); open the doorway
for nm in ("FUSE_skinL", "FUSE_stripeL", "FUSE_skinR", "FUSE_stripeR"):
    o = O[nm]; o.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        w = o.matrix_world @ v.co
        if w.y > 2.0: v.co = o.matrix_world.inverted() @ Vector((w.x, 2.0, w.z))
    bm.to_mesh(o.data); bm.free()
cutter = box("TMP_cut", (0.5, DY1 - DY0, DZ1 - DZ0), (-1.92, DYC, (DZ0 + DZ1) / 2), None, bevel=0.0)
for nm in ("FUSE_skinL", "FUSE_stripeL"):
    o = O[nm]; bpy.context.view_layer.objects.active = o
    for oo in bpy.context.selected_objects: oo.select_set(False)
    o.select_set(True)
    if o.data.users > 1: o.data = o.data.copy()
    md = o.modifiers.new("cut", 'BOOLEAN'); md.object = cutter; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier="cut")
bpy.data.objects.remove(cutter, do_unlink=True)

M_DOORP = mat("M_DoorPanel", (0.80, 0.83, 0.88), rough=0.35, coat=0.3)
M_DOORF = mat("M_DoorFrame", (0.94, 0.95, 0.97), rough=0.3, coat=0.4)
M_DOORSEAL = mat("M_DoorSeal", (0.06, 0.06, 0.07), rough=0.6)
M_HANDLE = mat("M_Handle", (0.85, 0.02, 0.02), rough=0.25, coat=0.6)
M_HCOVER = mat("M_HandleCover", (1.0, 0.62, 0.0), rough=0.3, coat=0.4)
M_STEEL = mat("M_Steel", (0.70, 0.72, 0.76), rough=0.2, metal=1.0)
M_EXTDOOR = mat("M_DoorOuter", (0.92, 0.93, 0.96), rough=0.3, coat=0.4)
def door_skin(name, y0, y1, z0, z1, inset, mats, thick, c, nz=24, ny=12, x_off=0.0):
    """a curved panel following the wall profile (left side), thickness outward (-x)"""
    V = []; Fc = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz; x = -(prof_x(z) - inset) + x_off
        for i in range(ny + 1):
            V.append((x, y0 + (y1 - y0) * i / ny, z))
    for j in range(nz):
        for i in range(ny):
            a_ = j * (ny + 1) + i; Fc.append((a_, a_ + ny + 1, a_ + ny + 2, a_ + 1))
    o = mesh_obj(name, V, Fc, mats[0], c)
    for m_ in mats[1:]: o.data.materials.append(m_)
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_rim = True
    if len(mats) > 1: so.material_offset_rim = 1
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.008; bv.segments = 2; bv.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    return o
# the plug door: a little LARGER than the opening on the outside face (the stops), inner skin panel
DOOR_ROOT = bpy.data.objects.new("DOOR_ROOT", None); C_DOOR.objects.link(DOOR_ROOT)
DOOR_ROOT.location = (-prof_x(0.95), DYC, 0.95)       # pivot for the myth blow-out (the whole door leaves)
DOOR = door_skin("DOOR_Panel", DY0 + 0.015, DY1 - 0.015, DZ0 + 0.015, DZ1 - 0.02, 0.0, [M_DOORP, M_DOORSEAL], -0.10, C_DOOR)
# the grid normals point outward (-x): offset +1 grows the 10 cm door OUTWARD, so its inner face is flush with the wall line
DOOR.modifiers["solid"].thickness = 0.10; DOOR.modifiers["solid"].offset = 1.0
for p in DOOR.data.polygons: p.use_smooth = True
# outer stops: the outer skin of the door overlaps the frame by 4 cm all round (this is what the pressure pushes INTO)
OUTER = door_skin("DOOR_OuterSkin", DY0 - 0.04, DY1 + 0.04, DZ0 - 0.02, DZ1 + 0.04, -0.10, [M_EXTDOOR], 0.02, C_DOOR)
OUTER.modifiers["solid"].offset = 1.0
# frame trim inside the cabin (white, with dark seal), left/right/top
def frame_bar(name, y, z0, z1, w=0.07, depth=0.13):
    V = []; Fc = []; nz = 16
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz; x = -prof_x(z)
        for (dx, dy) in ((0.0, -w / 2), (0.0, w / 2), (-depth, w / 2), (-depth, -w / 2)):
            V.append((x + 0.012 + dx * 0.0 + (dx), y + dy, z)) if False else V.append((x + 0.012 + dx, y + dy, z))
    for j in range(nz):
        for k in range(4):
            a_ = j * 4 + k; b_ = j * 4 + (k + 1) % 4
            Fc.append((a_, b_, b_ + 4, a_ + 4))
    Fc.append((0, 1, 2, 3)[::-1]); Fc.append(tuple(nz * 4 + k for k in range(4)))
    o = mesh_obj(name, V, Fc, M_DOORF, C_DOOR)
    for p in o.data.polygons: p.use_smooth = False
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.01; bv.segments = 2
    return o
frame_bar("DOOR_FrameAft", DY0 - 0.035, 0.0, DZ1 + 0.03)
frame_bar("DOOR_FrameFwd", DY1 + 0.035, 0.0, DZ1 + 0.03)
zt = DZ1 + 0.03
to_col(box("DOOR_FrameTop", (0.13, DY1 - DY0 + 0.14, 0.07), (-prof_x(zt) - 0.05, DYC, zt), M_DOORF, bevel=0.01), C_DOOR)
O["DOOR_FrameTop"].rotation_euler = (0, math.radians(-20), 0)
to_col(box("DOOR_Sill", (0.16, DY1 - DY0 + 0.14, 0.04), (-prof_x(0.02) + 0.06, DYC, 0.02), M_STEEL, bevel=0.005), C_DOOR)
# the handle: pivot on the door face at z=1.20; the lever arm (0.30 m) hangs DOWN in the door plane at rest; the grip
# bar sticks out toward the cabin (along x) at the arm's end, so it stays level however far the lever swings.
# Pulling = rotating the pivot about X (positive swings the end forward/up, toward +y). Rest grip at z ~0.90.
HZ = 1.20; HX = -prof_x(HZ) + 0.035
HPIV = bpy.data.objects.new("DOOR_HandlePivot", None); C_DOOR.objects.link(HPIV)
HPIV.location = (HX + 0.02, DYC - 0.08, HZ); HPIV.rotation_mode = 'XYZ'
hub = cyl("DOOR_HandleHub", 0.045, 0.05, (0, 0, 0), M_STEEL, rot=(0, math.radians(90), 0)); hub.parent = HPIV; hub.location = (0, 0, 0)
to_col(hub, C_DOOR)
arm = box("DOOR_HandleArm", (0.035, 0.05, 0.32), (0, 0, 0), M_HANDLE, bevel=0.012)
arm.parent = HPIV; arm.location = (0.02, 0.0, -0.15); to_col(arm, C_DOOR)
grip = cyl("DOOR_HandleGrip", 0.020, 0.17, (0, 0, 0), M_HANDLE, rot=(0, math.radians(90), 0), bevel=0.004)
grip.parent = HPIV; grip.location = (0.115, 0.0, -0.29); to_col(grip, C_DOOR)
HPIV.rotation_euler = (0, 0, 0)
# hazard-striped cover plate behind the handle (yellow) and the red lamp + green lamp above the door (no text)
plate = box("DOOR_HandlePlate", (0.012, 0.34, 0.40), (-prof_x(HZ) + 0.008, DYC - 0.02, HZ - 0.12), M_HCOVER, bevel=0.01)
to_col(plate, C_DOOR); plate.parent = DOOR_ROOT; plate.matrix_parent_inverse = DOOR_ROOT.matrix_world.inverted()
M_LAMP_RED = emit_mat("M_DoorLampRed", (1.0, 0.04, 0.02), 0.3)
M_LAMP_GRN = emit_mat("M_DoorLampGreen", (0.1, 1.0, 0.25), 3.0)
lr = box("DOOR_LampRed", (0.02, 0.12, 0.05), (-prof_x(1.95) + 0.03, DYC - 0.09, 1.95), M_LAMP_RED, bevel=0.005); to_col(lr, C_DOOR)
lg = box("DOOR_LampGreen", (0.02, 0.12, 0.05), (-prof_x(1.95) + 0.03, DYC + 0.09, 1.95), M_LAMP_GRN, bevel=0.005); to_col(lg, C_DOOR)
for o in (lr, lg): o.rotation_euler = (0, math.radians(-35), 0)
# porthole in the door (a real hole would need a shell; this is the sky seen through it: a soft emissive disc + bezel)
pz = 1.40; px = -prof_x(pz) + 0.006
bpy.ops.mesh.primitive_torus_add(major_radius=0.10, minor_radius=0.018, location=(px + 0.005, DYC, pz), rotation=(0, math.radians(90), 0), major_segments=32, minor_segments=8)
pt = bpy.context.active_object; pt.name = "DOOR_PortBezel"; pt.data.materials.append(M_DOORF); to_col(pt, C_DOOR)
bpy.ops.mesh.primitive_circle_add(radius=0.095, fill_type='NGON', location=(px - 0.002, DYC, pz), rotation=(0, math.radians(90), 0), vertices=32)
pg = bpy.context.active_object; pg.name = "DOOR_PortSky"; pg.data.materials.append(emit_mat("M_PortSky", (1.0, 0.55, 0.35), 1.6)); to_col(pg, C_DOOR)
# assist grab bar on the forward frame (cabin side)
gb = cyl("DOOR_AssistBar", 0.016, 0.40, (-prof_x(1.25) + 0.10, DY0 - 0.12, 1.25), M_STEEL); to_col(gb, C_DOOR)
for dz_ in (-0.19, 0.19):
    to_col(box("DOOR_AssistBracket", (0.10, 0.03, 0.03), (-prof_x(1.25 + dz_) + 0.05, DY0 - 0.12, 1.25 + dz_), M_STEEL, bevel=0.005), C_DOOR)
for o in (DOOR, OUTER, pt, pg, HPIV):
    o.parent = DOOR_ROOT; o.matrix_parent_inverse = DOOR_ROOT.matrix_world.inverted()
print("DOOR built", DOOR_ROOT.location)

# ================================================================== 4. galley cart with the logo (right galley, facing the aisle) + the bulkhead logo stays
logo_w = bpy.data.images.get("logo_white") or bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png")
def logo_mat(name, img, base, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1); p.inputs["Roughness"].default_value = 0.35
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.extension = 'CLIP'
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(t.outputs["Alpha"], mx.inputs["Factor"]); mx.inputs["A"].default_value = (*base, 1)
    nt.links.new(t.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    if emit:
        nt.links.new(mx.outputs["Result"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m
M_CART = mat("M_Cart", (0.03, 0.10, 0.42), rough=0.3, coat=0.5)
cart = box("GALLEY_Cart", (0.40, 0.80, 1.00), (0.85, 1.48, 0.53), M_CART, bevel=0.015); to_col(cart, C_CABIN)
for k, yy in enumerate((1.18, 1.78)):
    to_col(cyl("GALLEY_Wheel%d" % k, 0.035, 0.03, (0.85, yy, 0.035), mat("M_Rubber", (0.02, 0.02, 0.02), rough=0.7), rot=(0, math.radians(90), 0)), C_CABIN)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.645, 1.48, 0.62), rotation=(math.radians(90), 0, math.radians(-90)))
lp = bpy.context.active_object; lp.name = "GALLEY_CartLogo"; lp.scale = (0.62, 0.62 * 414 / 967, 1)
lp.data.materials.append(logo_mat("M_CartLogo", logo_w, (0.03, 0.10, 0.42), emit=0.4)); to_col(lp, C_CABIN)
to_col(box("GALLEY_CartHandle", (0.03, 0.70, 0.03), (0.63, 1.48, 1.0), M_STEEL, bevel=0.008), C_CABIN)

# ================================================================== 5. myth debris (rest on the galley top, the seats, the floor; 02 throws them out)
M_CUP = mat("M_Cup", (0.95, 0.95, 0.96), rough=0.4)
M_CUPBAND = mat("M_CupBand", (0.0, 0.35, 0.85), rough=0.4)
M_NAPKIN = mat("M_Napkin", (1.0, 0.98, 0.94), rough=0.8, sheen=0.3)
M_MAGS = [mat("M_Mag%d" % i, c_, rough=0.3, coat=0.5) for i, c_ in enumerate([(0.9, 0.15, 0.05), (0.05, 0.6, 0.85), (1.0, 0.75, 0.0), (0.45, 0.05, 0.6)])]
M_PILLOW = [mat("M_Pillow%d" % i, c_, rough=0.8, sheen=0.4) for i, c_ in enumerate([(0.95, 0.95, 0.97), (0.0, 0.4, 0.55)])]
M_BLANKET = fabric("M_Blanket", (0.55, 0.05, 0.22))
def cup(name):
    bm = bmesh.new()
    rings = [(0.032, 0.0), (0.040, 0.095)]
    V = []
    for r, z in rings:
        V.append([bm.verts.new((r * math.cos(2 * math.pi * i / 20), r * math.sin(2 * math.pi * i / 20), z)) for i in range(20)])
    for i in range(20):
        bm.faces.new((V[0][i], V[0][(i + 1) % 20], V[1][(i + 1) % 20], V[1][i]))
    bm.faces.new(list(reversed(V[0])))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); me.materials.append(M_CUP); me.materials.append(M_CUPBAND)
    for p in me.polygons:
        p.use_smooth = True
        if 0.03 < p.center.z < 0.06: p.material_index = 1
    so = o.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.002
    return o
def napkin(name):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=6, size=0.20)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(M_NAPKIN); to_col(o, C_FX)
    for v in o.data.vertices: v.co.z = 0.012 * math.sin(v.co.x * 25) * math.cos(v.co.y * 19)
    so = o.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.002
    for p in o.data.polygons: p.use_smooth = True
    return o
def magazine(name, m_):
    o = box(name, (0.21, 0.28, 0.008), (0, 0, 0), m_, bevel=0.002); to_col(o, C_FX); return o
def pillow(name, m_):
    o = box(name, (0.38, 0.28, 0.11), (0, 0, 0), m_, bevel=0.0)
    sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 2; sd.render_levels = 2; to_col(o, C_FX)
    for v in o.data.vertices: v.co.z *= 0.6 + 0.4 * (1 - min(1, (abs(v.co.x) / 0.19) ** 2))
    return o
DEBRIS = []
spots = []
for i in range(6): spots.append(("cup", (0.75 + 0.07 * (i % 3), 1.30 + 0.09 * (i // 3), 1.083)))     # on the cart top
for i in range(4): spots.append(("napkin", (0.95, 1.65 + 0.03 * i, 1.083 + 0.004 * i)))
for r_, sx_ in ((6, -1.12), (6, -0.62), (5, -1.12), (5, -0.62), (4, -0.62), (6, 0.62)):
    spots.append(("mag", (sx_, -4.55 + 0.95 * (r_ - 1) + 0.22, 0.475)))
spots += [("pillow", (-1.05, 0.12, 0.60)), ("pillow", (0.70, -0.80, 0.60)), ("blanket", (-0.62, -0.75, 0.62))]
for i in range(8): spots.append(("cup", (-1.0 + 0.3 * (i % 4), -2.4 + 0.95 * (i // 4), 0.0)))
for k, (kind, p) in enumerate(spots):
    nm = "DEB_%s%02d" % (kind, k)
    if kind == "cup": o = cup(nm)
    elif kind == "napkin": o = napkin(nm)
    elif kind == "mag": o = magazine(nm, M_MAGS[k % 4])
    elif kind == "pillow": o = pillow(nm, M_PILLOW[k % 2])
    else:
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=10, y_subdivisions=10, size=0.9)
        o = bpy.context.active_object; o.name = nm; o.data.materials.append(M_BLANKET); to_col(o, C_FX)
        for v in o.data.vertices: v.co.z = 0.03 * math.sin(v.co.x * 9) * math.cos(v.co.y * 7)
        so = o.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.006
        for pp in o.data.polygons: pp.use_smooth = True
    o.location = p; o.rotation_mode = 'XYZ'; o["rest"] = list(p)
    DEBRIS.append(o)
print("DEBRIS", len(DEBRIS))
# oxygen masks (yellow cups on clear tubes) in the panel above each left seat row near the door: drop in the myth
M_MASK = mat("M_Mask", (1.0, 0.72, 0.0), rough=0.35, coat=0.3)
M_TUBE = mat("M_Tube", (0.85, 0.9, 0.95), rough=0.15)
for r_ in (5, 6):
    for sx_ in (-1.12, -0.62):
        y_ = -4.55 + 0.95 * (r_ - 1)
        root = bpy.data.objects.new("MASK_root_%d_%d" % (r_, int(abs(sx_) * 100)), None); C_FX.objects.link(root)
        root.location = (sx_, y_ + 0.15, 1.56)
        m1 = cyl(root.name.replace("root", "cup"), 0.045, 0.06, (0, 0, 0), M_MASK); m1.parent = root; m1.location = (0, 0, -0.02); to_col(m1, C_FX)
        t1 = cyl(root.name.replace("root", "tube"), 0.004, 0.02, (0, 0, 0), M_TUBE); t1.parent = root; t1.location = (0, 0, 0.0); to_col(t1, C_FX)
        root["tube"] = t1.name; root["cup"] = m1.name

# ================================================================== 6. decompression fog (soft emissive/alpha cards) and the sky glare in the doorway
def fog_mat(name, colr=(1, 1, 1), alpha=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL': nt.nodes.remove(nd)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (1, 1, 1)
    nt.links.new(mp.outputs[0], sub.inputs[0]); nt.links.new(sub.outputs[0], gr.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'; nt.links.new(gr.outputs["Fac"], ml.inputs[0]); nt.links.new(nz.outputs["Fac"], ml.inputs[1])
    am = nt.nodes.new("ShaderNodeMath"); am.operation = 'MULTIPLY'; am.inputs[1].default_value = alpha * 2.2; am.name = "FOG_ALPHA"
    nt.links.new(ml.outputs[0], am.inputs[0])
    cl = nt.nodes.new("ShaderNodeClamp"); nt.links.new(am.outputs[0], cl.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*colr, 1); em.inputs["Strength"].default_value = 1.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cl.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m
M_FOG = fog_mat("M_Fog", (0.95, 0.97, 1.0), 0.45)
for i in range(10):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-1.66 + 0.05 * (i % 3), DYC + (DY1 - DY0) * 0.55 * (1 if i % 2 else -1), 0.2 + 0.17 * i))
    f_ = bpy.context.active_object; f_.name = "FOG_%02d" % i; f_.data.materials.append(M_FOG); to_col(f_, C_FX)
    f_.rotation_euler = (math.radians(90), 0, random.uniform(0, 6.28)); f_.scale = (0.01, 0.01, 0.01)
    f_.visible_shadow = False

# ================================================================== 7. pressure arrows (glowing, cabin side, pointing OUT at the walls and the door) + thin outside-air arrows
def arrow_mesh(name, L=0.30, r=0.025, head=0.09, hr=0.06):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=L - head, matrix=Matrix.Translation((0, 0, (L - head) / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=hr, radius2=0.0, depth=head, matrix=Matrix.Translation((0, 0, L - head / 2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me
def arrow_mat(name, colr, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*colr, 1); p.inputs["Emission Color"].default_value = (*colr, 1)
    p.inputs["Emission Strength"].default_value = strength; p.inputs["Roughness"].default_value = 0.3
    return m
M_ARROW = arrow_mat("M_ArrowHot", (1.0, 0.30, 0.0), 1.6)
M_ARROW_DOOR = arrow_mat("M_ArrowDoor", (1.0, 0.06, 0.0), 2.2)
M_ARROW_OUT = arrow_mat("M_ArrowThin", (0.0, 0.55, 1.0), 1.6)
ME_A = arrow_mesh("ARROW_me"); ME_AB = arrow_mesh("ARROW_big", L=0.42, r=0.04, head=0.13, hr=0.09); ME_AS = arrow_mesh("ARROW_small", L=0.18, r=0.012, head=0.06, hr=0.03)
ARROWS = []
def add_arrow(me, m_, p, d, tag):
    o = bpy.data.objects.new("ARW_%s_%03d" % (tag, len(ARROWS)), me); C_FX.objects.link(o)
    if not me.materials: me.materials.append(m_)
    o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d))
    o["base"] = list(p); o["dir"] = list(Vector(d).normalized()); o["kind"] = tag
    ARROWS.append(o); return o
ME_A.materials.append(M_ARROW); ME_AB.materials.append(M_ARROW_DOOR); ME_AS.materials.append(M_ARROW_OUT)
for yy in [-1.6 + 0.45 * i for i in range(9)]:            # both walls, three heights
    for zz in (0.55, 1.05, 1.55):
        for sx_ in (-1, 1):
            if sx_ < 0 and 0.25 < yy < 1.75: continue
            x_ = sx_ * (prof_x(zz) - 0.42)
            add_arrow(ME_A, M_ARROW, (x_, yy, zz), (sx_, 0, 0), "wall")
for (yy, zz) in ((DY1 - 0.12, 0.40), (DY1 - 0.12, 0.85), (DY1 - 0.12, 1.30), (DY1 - 0.14, 1.70), (DYC + 0.10, 1.74),
                 (DY0 + 0.20, 1.76), (DYC + 0.10, 0.32), (DY0 + 0.20, 0.30)):    # the door: big red-hot arrows round its edges
    add_arrow(ME_AB, M_ARROW_DOOR, (-(prof_x(zz) - 0.46), yy, zz), (-1, 0, 0), "door")
for yy in [DY0 - 0.3 + 0.35 * i for i in range(5)]:         # outside: thin blue arrows pushing IN (weak)
    for zz in (0.5, 1.1, 1.6):
        add_arrow(ME_AS, M_ARROW_OUT, (-(prof_x(zz) + 0.40), yy, zz), (1, 0, 0), "out")
for o in ARROWS: o.scale = (0.001, 0.001, 0.001)
print("ARROWS", len(ARROWS))

# no overhead bin over the door: the left bin and its mood strip end 15 cm aft of the opening
for nm in ("CAB_BinsL", "CAB_MoodL"):
    o = O[nm]; o.data = o.data.copy(); me = o.data
    for v in me.vertices:
        w = o.matrix_world @ v.co
        if w.y > DY0 - 0.15: v.co = o.matrix_world.inverted() @ Vector((w.x, DY0 - 0.15, w.z))
# ================================================================== 8. the cutaway split: everything above z=1.90 can be hidden; coral cap on the cut
ZCUT = 1.55
M_CUTCAP = mat("M_CutCap", (1.0, 0.30, 0.22), rough=0.4, coat=0.3)
def split_above(o, z):
    up = o.copy(); up.data = o.data.copy(); up.name = o.name + "_UP"; C_CUT.objects.link(up)
    for oo, keep_up in ((o, False), (up, True)):
        me = oo.data; bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((0, 0, z)), plane_no=Vector((0, 0, 1)), dist=1e-5)
        kill = [f for f in bm.faces if (f.calc_center_median().z > z) != keep_up]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
    return up
for nm in ("CAB_SideL", "CAB_SideR"): split_above(O[nm], ZCUT)
for nm in ("DOOR_FrameAft", "DOOR_FrameFwd"): split_above(O[nm], ZCUT)
for nm in ("DOOR_Panel", "DOOR_OuterSkin"):          # parented to DOOR_ROOT: cut in its local frame
    o = O[nm]; zl = (o.matrix_world.inverted() @ Vector((0, 0, ZCUT))).z
    up = o.copy(); up.data = o.data.copy(); up.name = nm + "_UP"; C_CUT.objects.link(up)
    for oo, keep_up in ((o, False), (up, True)):
        bm = bmesh.new(); bm.from_mesh(oo.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((0, 0, zl)), plane_no=Vector((0, 0, 1)), dist=1e-5)
        kill = [f for f in bm.faces if (f.calc_center_median().z > zl) != keep_up]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(oo.data); bm.free()
for nm in ("CAB_Ceil", "CAB_BinsL", "CAB_BinsR", "CAB_MoodCL", "CAB_MoodCR"):
    if nm in O: to_col(O[nm], C_CUT)
for o in [o for o in bpy.data.objects if o.name.startswith("CAB_Bulkhead")]: o.data = o.data.copy()
# coral caps on the cut (both walls), a thin strip following the wall line at z=ZCUT
for sx_ in (-1, 1):
    x_ = sx_ * prof_x(ZCUT)
    cap = box("CUT_Cap" + ("L" if sx_ < 0 else "R"), (0.085, 7.4, 0.012), (x_ + sx_ * 0.03, -1.7, ZCUT + 0.004), M_CUTCAP, bevel=0.0)
    to_col(cap, C_DOOR)

for nm in ("WING_L", "WING_R"):
    if nm in O: O[nm].location.y -= 6.0
# ================================================================== 9. dusk sky + low warm sun
wd = sc.world; nt = wd.node_tree
cr = [n for n in nt.nodes if n.type == 'VALTORGB'][0].color_ramp
while len(cr.elements) > 2: cr.elements.remove(cr.elements[-1])
cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.42, 0.10, 1)            # horizon: hot orange
cr.elements[1].position = 0.55; cr.elements[1].color = (0.05, 0.05, 0.42, 1)           # zenith: deep indigo
e = cr.elements.new(0.06); e.color = (1.0, 0.30, 0.30, 1)                               # coral
e = cr.elements.new(0.16); e.color = (0.62, 0.20, 0.62, 1)                              # magenta-violet
e = cr.elements.new(0.30); e.color = (0.20, 0.14, 0.65, 1)
SUN = O["SUN"]; SUN.data.color = (1.0, 0.62, 0.35); SUN.data.energy = 3.2; SUN.rotation_euler = (math.radians(80), 0, math.radians(235))
print("SKY dusk")

# ================================================================== 10. runway (in the WORLD_POS frame, ahead on +Y), approach lights, PAPI, grass
W_POS = O["WORLD_POS"]
RWY_Y0, RWY_L, RWY_W = 6000.0, 2600.0, 45.0
M_ASPH = noise_mat_ = None
def noise_mat(name, c1, c2, scale=30.0, rough=0.6, coat=0.0, bump=0.1, metal=0.0):
    m = mat(name, c1, rough=rough, coat=coat, metal=metal)
    nt_ = m.node_tree; p = nt_.nodes["Principled BSDF"]
    tc = nt_.nodes.new("ShaderNodeTexCoord"); nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    cr_ = nt_.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].color = (*c1, 1); cr_.color_ramp.elements[1].color = (*c2, 1)
    nt_.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt_.links.new(nz.outputs["Fac"], cr_.inputs["Fac"])
    nt_.links.new(cr_.outputs["Color"], p.inputs["Base Color"])
    return m
M_ASPH = noise_mat("M_Asphalt", (0.045, 0.045, 0.055), (0.07, 0.07, 0.08), scale=0.4, rough=0.85)
M_MARK = mat("M_RwyMark", (0.95, 0.95, 0.95), rough=0.6)
M_GRASS = noise_mat("M_AirfieldGrass", (0.12, 0.40, 0.05), (0.22, 0.52, 0.08), scale=0.05, rough=0.9)
M_EDGE = emit_mat("M_EdgeLight", (1.0, 0.85, 0.55), 18.0)
M_APPR = emit_mat("M_ApproachLight", (1.0, 0.95, 0.85), 30.0)
M_THR = emit_mat("M_ThresholdLight", (0.2, 1.0, 0.35), 25.0)
M_PAPIR = emit_mat("M_PapiRed", (1.0, 0.05, 0.02), 25.0)
def wbox(name, size, loc, m_, c=C_RWY, bevel=0.0):
    o = box(name, size, loc, m_, bevel=bevel); to_col(o, c)
    cen = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    if (cen - Vector(loc)).length < 1e-3 * max(1.0, Vector(loc).length): o.data.transform(Matrix.Translation(-cen))   # Blender 5.2 bakes the add-location into the mesh
    o.parent = W_POS; o.location = loc; return o
wbox("RWY_Grass", (700, RWY_L + 2400, 0.05), (0, RWY_Y0 + RWY_L / 2 - 600, 0.03), M_GRASS)
wbox("RWY_Asphalt", (RWY_W, RWY_L, 0.06), (0, RWY_Y0 + RWY_L / 2, 0.07), M_ASPH)
for i in range(int(RWY_L / 60)):                         # centre-line dashes
    wbox("RWY_Dash", (0.9, 30, 0.02), (0, RWY_Y0 + 40 + i * 60, 0.11), M_MARK)
for k in range(8):                                        # threshold piano keys
    for sgn in (-1, 1):
        wbox("RWY_Key", (1.8, 45, 0.02), (sgn * (3.0 + k * 2.6), RWY_Y0 + 30, 0.11), M_MARK)
for sgn in (-1, 1):
    wbox("RWY_Edge", (0.9, RWY_L, 0.02), (sgn * (RWY_W / 2 - 1.0), RWY_Y0 + RWY_L / 2, 0.11), M_MARK)
    wbox("RWY_Aim", (6, 50, 0.02), (sgn * 8.0, RWY_Y0 + 320, 0.11), M_MARK)
# lights: edge lights every 60 m (instanced spheres), threshold green bar, approach light rows before the runway, PAPI
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, segments=12, ring_count=6)
LS = bpy.context.active_object; LS.name = "RWY_LightProto"; LS.data.materials.append(M_EDGE); to_col(LS, C_RWY)
LS.hide_render = True; LS.hide_viewport = True
def light(p, m_):
    o = bpy.data.objects.new("RWY_L", LS.data.copy() if m_ is not M_EDGE else LS.data); C_RWY.objects.link(o)
    if m_ is not M_EDGE: o.data.materials[0] = m_
    o.parent = W_POS; o.location = p; return o
for i in range(int(RWY_L / 60) + 1):
    for sgn in (-1, 1): light((sgn * (RWY_W / 2 + 1.5), RWY_Y0 + i * 60, 0.45), M_EDGE)
GRN = LS.data.copy(); GRN.materials[0] = M_THR
for k in range(-12, 13):
    o = bpy.data.objects.new("RWY_Thr", GRN); C_RWY.objects.link(o); o.parent = W_POS; o.location = (k * 1.9, RWY_Y0 - 1.0, 0.45)
APP = LS.data.copy(); APP.materials[0] = M_APPR
for j in range(1, 16):                                     # approach light bars every 60 m before the threshold
    for k in range(-2, 3):
        o = bpy.data.objects.new("RWY_App", APP); C_RWY.objects.link(o); o.parent = W_POS; o.location = (k * 1.6, RWY_Y0 - j * 60, 1.2)
    if j % 5 == 0:
        for k in range(-7, 8):
            o = bpy.data.objects.new("RWY_App", APP); C_RWY.objects.link(o); o.parent = W_POS; o.location = (k * 1.6, RWY_Y0 - j * 60, 1.2)
PR = LS.data.copy(); PR.materials[0] = M_PAPIR
for k in range(4):
    o = bpy.data.objects.new("RWY_Papi", PR if k < 2 else APP); C_RWY.objects.link(o); o.parent = W_POS; o.location = (-RWY_W / 2 - 15 - k * 9, RWY_Y0 + 300, 0.9)
# a hangar row and a control tower-ish block far to the side (bevelled, windows lit) for scale
M_HANG = mat("M_Hangar", (0.70, 0.72, 0.78), rough=0.4, coat=0.2)
M_HWIN = emit_mat("M_HangarWin", (1.0, 0.75, 0.40), 6.0)
for k in range(5):
    h = wbox("RWY_Hangar%d" % k, (60, 45, 22), (-260, RWY_Y0 + 500 + k * 80, 11), M_HANG, bevel=1.0)
    wbox("RWY_HangarWin%d" % k, (0.5, 40, 3), (-229.6, RWY_Y0 + 500 + k * 80, 15), M_HWIN)
print("RUNWAY built at local y", RWY_Y0)

# ================================================================== 11. exterior airliner (only rendered when the camera is outside; 02 keys its visibility)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=B737)
new = [o for o in bpy.data.objects if o not in before]
meshes_ = [o for o in new if o.type == 'MESH']
for o in meshes_:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o not in meshes_: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes_: o.select_set(True)
bpy.context.view_layer.objects.active = meshes_[0]
bpy.ops.object.join(); EXT = bpy.context.active_object; EXT.name = "EXT_Airliner"; to_col(EXT, C_EXT)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
S = 3.75 / 10.42        # fuselage diameter 3.75 m (the model is slim): 54 m long
# model: nose +X (x 219..369), span along Y, up Z.  ours: nose +Y.  Fuselage axis found by the nose-tip region below.
vs = [v.co for v in EXT.data.vertices]
xmax = max(v.x for v in vs)
nose = [v for v in vs if v.x > xmax - 30 and abs(v.y - 140) < 12]
yc = (min(v.y for v in nose) + max(v.y for v in nose)) / 2
zmid_pts = [v for v in vs if abs(v.x - (xmax - 60)) < 1.0 and abs(v.y - yc) < 9]
zlo = min(v.z for v in zmid_pts); zhi = max(v.z for v in zmid_pts)
print("EXT fuselage section at x-60:", round(zlo, 2), round(zhi, 2), "dia_units", round(zhi - zlo, 2), "=> m", round((zhi - zlo) * S, 2))
# ours: fuselage floor z=0 sits 1.25 m above the belly; the nose tip 2.0 m ahead of the windscreen base (y=5.30)
T = Matrix.Translation((0, 0, 0))
EXT.data.transform(Matrix.Translation(-Vector((xmax, yc, zlo))))
EXT.data.transform(Matrix.Scale(S, 4))
EXT.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))        # +X -> +Y
EXT_ROOT = bpy.data.objects.new("EXT_ROOT", None); C_EXT.objects.link(EXT_ROOT)
EXT.parent = EXT_ROOT
EXT.location = (0, 8.6, -1.25)
# livery: white top, deep-blue belly, an orange cheat line, a dark window row (procedural, object space), dark cockpit glass
m = bpy.data.materials.new("M_ExtLivery"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Roughness"].default_value = 0.25; p.inputs["Coat Weight"].default_value = 0.5
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
def ramp_z(z0, z1):
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = z0; mr.inputs["From Max"].default_value = z1
    mr.clamp = True; nt.links.new(sp.outputs["Z"], mr.inputs["Value"]); return mr
belly = ramp_z(1.15, 1.20)      # below z~1.0 (object space, metres above the belly) -> blue
white = (0.93, 0.94, 0.97, 1); blue = (0.0, 0.36, 0.40, 1); orange = (0.93, 0.94, 0.97, 1)   # fictional livery: teal belly, white top, no stripe
mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = 'RGBA'; mx1.inputs["A"].default_value = blue; mx1.inputs["B"].default_value = white
nt.links.new(belly.outputs["Result"], mx1.inputs["Factor"])
# cheat line band z 1.05..1.20
b_lo = ramp_z(1.25, 1.27); b_hi = ramp_z(1.40, 1.42)
band = nt.nodes.new("ShaderNodeMath"); band.operation = 'SUBTRACT'; nt.links.new(b_lo.outputs["Result"], band.inputs[0]); nt.links.new(b_hi.outputs["Result"], band.inputs[1])
mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.inputs["B"].default_value = orange
nt.links.new(mx1.outputs["Result"], mx2.inputs["A"]); nt.links.new(band.outputs[0], mx2.inputs["Factor"])
# window row: z 2.05..2.35 above the belly, one window every 0.52 m along the length (object y), between y -28 .. -3
wz_lo = ramp_z(2.22, 2.24); wz_hi = ramp_z(2.54, 2.56)
wz = nt.nodes.new("ShaderNodeMath"); wz.operation = 'SUBTRACT'; nt.links.new(wz_lo.outputs["Result"], wz.inputs[0]); nt.links.new(wz_hi.outputs["Result"], wz.inputs[1])
md = nt.nodes.new("ShaderNodeMath"); md.operation = 'PINGPONG'; md.inputs[1].default_value = 0.26; nt.links.new(sp.outputs["Y"], md.inputs[0])
wy = nt.nodes.new("ShaderNodeMath"); wy.operation = 'LESS_THAN'; wy.inputs[1].default_value = 0.11; nt.links.new(md.outputs[0], wy.inputs[0])
yr0 = nt.nodes.new("ShaderNodeMath"); yr0.operation = 'GREATER_THAN'; yr0.inputs[1].default_value = -46.0; nt.links.new(sp.outputs["Y"], yr0.inputs[0])
yr1 = nt.nodes.new("ShaderNodeMath"); yr1.operation = 'LESS_THAN'; yr1.inputs[1].default_value = -9.0; nt.links.new(sp.outputs["Y"], yr1.inputs[0])
w1 = nt.nodes.new("ShaderNodeMath"); w1.operation = 'MULTIPLY'; nt.links.new(wz.outputs[0], w1.inputs[0]); nt.links.new(wy.outputs[0], w1.inputs[1])
w2 = nt.nodes.new("ShaderNodeMath"); w2.operation = 'MULTIPLY'; nt.links.new(w1.outputs[0], w2.inputs[0]); nt.links.new(yr0.outputs[0], w2.inputs[1])
w3 = nt.nodes.new("ShaderNodeMath"); w3.operation = 'MULTIPLY'; nt.links.new(w2.outputs[0], w3.inputs[0]); nt.links.new(yr1.outputs[0], w3.inputs[1])
# the side mask: only on the fuselage sides (|x| > 1.0) so wings/engines stay clean
ax = nt.nodes.new("ShaderNodeMath"); ax.operation = 'ABSOLUTE'; nt.links.new(sp.outputs["X"], ax.inputs[0])
axm = nt.nodes.new("ShaderNodeMath"); axm.operation = 'LESS_THAN'; axm.inputs[1].default_value = 2.3; nt.links.new(ax.outputs[0], axm.inputs[0])
w4 = nt.nodes.new("ShaderNodeMath"); w4.operation = 'MULTIPLY'; nt.links.new(w3.outputs[0], w4.inputs[0]); nt.links.new(axm.outputs[0], w4.inputs[1])
mx3 = nt.nodes.new("ShaderNodeMix"); mx3.data_type = 'RGBA'; mx3.inputs["B"].default_value = (1.0, 0.70, 0.35, 1)
nt.links.new(mx2.outputs["Result"], mx3.inputs["A"]); nt.links.new(w4.outputs[0], mx3.inputs["Factor"])
nt.links.new(mx3.outputs["Result"], p.inputs["Base Color"])
em = nt.nodes.new("ShaderNodeMath"); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 4.0; nt.links.new(w4.outputs[0], em.inputs[0])
p.inputs["Emission Color"].default_value = (1.0, 0.70, 0.35, 1); nt.links.new(em.outputs[0], p.inputs["Emission Strength"])
keep_names = {"Partwipers1Mtl": None, "Blades1Mtl": mat("M_ExtBlades", (0.25, 0.25, 0.28), rough=0.3, metal=0.8),
              "Engine1Mtl": mat("M_ExtEngine", (0.0, 0.36, 0.40), rough=0.25, coat=0.5),
              "Gear1Mtl": mat("M_ExtGear", (0.35, 0.36, 0.40), rough=0.4, metal=0.6), "Gear2Mtl": mat("M_ExtGear2", (0.05, 0.05, 0.05), rough=0.7),
              "LeftTail1Mtl": mat("M_ExtTail", (0.0, 0.36, 0.40), rough=0.25, coat=0.5), "RightTail1Mtl": None,
              "Winglets1Mtl": mat("M_ExtWinglet", (0.0, 0.36, 0.40), rough=0.25, coat=0.5),
              "WingbodyLights1Mtl": mat("M_ExtCockpitGlass", (0.01, 0.015, 0.03), rough=0.05, coat=1.0),
              "Strobe1Mtl": emit_mat("M_NavRed", (1.0, 0.03, 0.02), 4.0), "Strobe3Mtl": emit_mat("M_NavGreen", (0.1, 1.0, 0.2), 3.0),
              "Strobe5Mtl": emit_mat("M_Strobe", (1, 1, 1), 5.0), "Strobe8Mtl": emit_mat("M_Strobe2", (1, 1, 1), 5.0),
              "Light1Mtl": emit_mat("M_Landing", (1, 0.95, 0.85), 12.0)}
keep_names["RightTail1Mtl"] = keep_names["LeftTail1Mtl"]
for i, ms in enumerate(EXT.material_slots):
    nm = ms.material.name.split(".")[0] if ms.material else ""
    if nm in keep_names:
        if keep_names[nm] is not None: ms.material = keep_names[nm]
    else:
        ms.material = m
for p_ in EXT.data.polygons: p_.use_smooth = True
wn = EXT.modifiers.new("wn", 'WEIGHTED_NORMAL') if False else None
print("EXT airliner placed", [round(x, 2) for x in EXT.dimensions])

# the logo on both sides of the tail (white on teal): the only marking on the airliner
upd_ = bpy.context.view_layer.update(); dgt = bpy.context.evaluated_depsgraph_get(); et = EXT.evaluated_get(dgt); met = et.to_mesh()
TV = [EXT.matrix_world @ v.co for v in met.vertices]; et.to_mesh_clear()
ztop = max(v.z for v in TV); tail = [v for v in TV if v.z > ztop - 4.0 and abs(v.x) < 1.0]
tc_ = sum(tail, Vector()) / len(tail)
BVt = BVHTree.FromPolygons(TV, [p_.vertices[:] for p_ in EXT.data.polygons]) if False else None
from mathutils.bvhtree import BVHTree as _BVH
dgt = bpy.context.evaluated_depsgraph_get(); et = EXT.evaluated_get(dgt); met = et.to_mesh()
BVt = _BVH.FromPolygons([EXT.matrix_world @ v.co for v in met.vertices], [p_.vertices[:] for p_ in met.polygons]); et.to_mesh_clear()
M_TAILLOGO = logo_mat("M_TailLogo", logo_w, (0.0, 0.36, 0.40))
for sx_ in (-1, 1):
    h_ = BVt.ray_cast(Vector((sx_ * 8.0, tc_.y, tc_.z - 0.6)), Vector((-sx_, 0, 0)), 9.0)
    if h_[0] is None: continue
    bpy.ops.mesh.primitive_plane_add(size=1, location=h_[0] + Vector((sx_ * 0.03, 0, 0)), rotation=(math.radians(90), 0, math.radians(90 * sx_)))
    tl = bpy.context.active_object; tl.name = "EXT_TailLogo%s" % ("R" if sx_ > 0 else "L"); tl.scale = (3.4, 3.4 * 414 / 967, 1)
    tl.data.materials.append(M_TAILLOGO); to_col(tl, C_EXT); tl.parent = EXT_ROOT; tl.matrix_parent_inverse = EXT_ROOT.matrix_world.inverted()
print("TAIL logo at", tc_)
# stylized farmland: rectangular fields (Chebychev cells), crop rows, light roads between fields, dusk haze
mg = bpy.data.materials.get("M_Ground")
if mg:
    for nd in mg.node_tree.nodes:
        if nd.type == 'TEX_VORONOI': nd.distance = 'CHEBYCHEV'; nd.inputs["Scale"].default_value = 0.006
        if nd.type == 'MIX' and not nd.inputs["B"].is_linked and tuple(round(c, 2) for c in nd.inputs["B"].default_value)[:3] == (0.02, 0.12, 0.02):
            nd.inputs["B"].default_value = (0.62, 0.56, 0.45, 1)          # roads/tracks
        if nd.type == 'MIX' and not nd.inputs["B"].is_linked and tuple(round(c, 2) for c in nd.inputs["B"].default_value)[:3] == (0.25, 0.62, 1.0):
            nd.inputs["B"].default_value = (0.80, 0.50, 0.62, 1)          # dusk haze
        if nd.type == 'MATH' and nd.operation == 'LESS_THAN' and abs(nd.inputs[1].default_value - 0.012) < 1e-4: nd.inputs[1].default_value = 0.008
        if nd.type == 'TEX_WAVE': nd.inputs["Scale"].default_value = 1.2
    cr_ = [nd for nd in mg.node_tree.nodes if nd.type == 'VALTORGB'][0].color_ramp
    pal = [(0.18, 0.55, 0.10), (0.55, 0.68, 0.12), (0.88, 0.70, 0.22), (0.25, 0.48, 0.12), (0.70, 0.45, 0.18), (0.12, 0.60, 0.22), (0.92, 0.82, 0.35), (0.40, 0.62, 0.10)]
    for e_, c_ in zip(cr_.elements, pal): e_.color = (*c_, 1)
    print("GROUND restyled")
# ================================================================== 12. compositor grade: imagination (warm/magenta) / rewind (cyan, desaturated) / reality
# Values keyed in 02_animate on the node inputs: IMAG (Factor of the colour balance + hue/sat), REW (Factor of the rewind hue/sat).
sc.render.compositor_device = "CPU"
ng = bpy.data.node_groups.new("C07_Grade", 'CompositorNodeTree')
ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
gi = ng.nodes.new("CompositorNodeRLayers"); go = ng.nodes.new("NodeGroupOutput")
cb = ng.nodes.new("CompositorNodeColorBalance"); cb.name = "IMAG_CB"
cb.inputs["Factor"].default_value = 0.0
for nm_, val in (("Lift", (1.03, 0.98, 1.03, 1)), ("Gamma", (1.03, 0.98, 0.99, 1)), ("Gain", (1.06, 0.97, 0.90, 1))):
    for s_ in cb.inputs:
        if s_.name == nm_ and s_.type == 'RGBA': s_.default_value = val
hs = ng.nodes.new("CompositorNodeHueSat"); hs.name = "IMAG_HS"; hs.inputs["Saturation"].default_value = 1.25; hs.inputs["Value"].default_value = 0.98
hs.inputs["Factor"].default_value = 0.0
rw = ng.nodes.new("CompositorNodeHueSat"); rw.name = "REW_HS"; rw.inputs["Hue"].default_value = 0.56; rw.inputs["Saturation"].default_value = 0.35
rw.inputs["Value"].default_value = 1.12; rw.inputs["Factor"].default_value = 0.0
ng.links.new(gi.outputs["Image"], cb.inputs["Image"]); ng.links.new(cb.outputs[0], hs.inputs["Image"])
ng.links.new(hs.outputs[0], rw.inputs["Image"]); ng.links.new(rw.outputs[0], go.inputs[0])
sc.compositing_node_group = ng
print("COMP grade nodes", [n.name for n in ng.nodes])

# ================================================================== 13. the exterior door outline (a thin dark seam ring on the skin) at the cabin door
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); e_ = EXT.evaluated_get(dg); me_ = e_.to_mesh()
Mw = EXT.matrix_world; BV = BVHTree.FromPolygons([Mw @ v.co for v in me_.vertices], [p_.vertices[:] for p_ in me_.polygons]); e_.to_mesh_clear()
M_SEAM = mat("M_DoorSeam", (0.10, 0.11, 0.14), rough=0.5)
seam_pts = []
EDGES = [lambda u: (DY0 - 0.04 + u * (DY1 - DY0 + 0.08), DZ0 - 0.02), lambda u: (DY1 + 0.04, DZ0 - 0.02 + u * (DZ1 - DZ0 + 0.06)),
         lambda u: (DY1 + 0.04 - u * (DY1 - DY0 + 0.08), DZ1 + 0.04), lambda u: (DY0 - 0.04, DZ1 + 0.04 - u * (DZ1 - DZ0 + 0.06))]
for ed in EDGES:
    for t in range(0, 30):
        y_, z_ = ed(t / 30.0)
        h = BV.ray_cast(Vector((-6.0, y_, z_)), Vector((1, 0, 0)), 6.0)
        if h[0] is not None: seam_pts.append(h[0] + h[1] * 0.004)
cu = bpy.data.curves.new("EXT_Seam", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.010; cu.bevel_resolution = 2
spl = cu.splines.new('POLY'); spl.points.add(len(seam_pts) - 1); spl.use_cyclic_u = True
for i, p_ in enumerate(seam_pts): spl.points[i].co = (*p_, 1)
so_ = bpy.data.objects.new("EXT_Seam", cu); C_EXT.objects.link(so_); cu.materials.append(M_SEAM)
so_.parent = EXT_ROOT; so_.matrix_parent_inverse = EXT_ROOT.matrix_world.inverted()
print("EXT door seam points", len(seam_pts))

bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
sc.render.filepath = "//render/PlaneDoorHandle_v001_####.png"
if "CAB_LogoPanel" in O:      # moved off the doorway header (the ceiling edge cut its top) onto the bulkhead right of the doorway
    LPn = O["CAB_LogoPanel"]; LPn.rotation_euler = (math.radians(90), 0, 0); LPn.location = (1.05, 1.944, 1.50); LPn.scale = (0.72, 0.72 * 414 / 967, 1)
# clouds: drop every cloud cluster inside a 5 km corridor along the flight path (close up they read as plain spheres)
CL = O.get("CLOUDS")
if CL:
    import bmesh as _bm
    bmc = _bm.new(); bmc.from_mesh(CL.data); seen = set(); kill = []; ncomp = 0
    for v in bmc.verts:
        if v in seen: continue
        st = [v]; comp = []; seen.add(v)
        while st:
            x_ = st.pop(); comp.append(x_)
            for e_ in x_.link_edges:
                y_ = e_.other_vert(x_)
                if y_ not in seen: seen.add(y_); st.append(y_)
        ncomp += 1
        c_ = CL.matrix_world @ (sum((q.co for q in comp), Vector()) / len(comp))
        if abs(c_.x) < 2500: kill += comp
    _bm.ops.delete(bmc, geom=kill, context='VERTS'); bmc.to_mesh(CL.data); bmc.free()
    print("CLOUDS clusters", ncomp, "verts removed", len(kill))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SET_DONE", OUT)

