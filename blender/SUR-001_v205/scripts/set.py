"""SUR-001 v201 stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
ASSETS_DIR holds sf/*.glb (Sketchfab CC-BY via Objaverse), ph/<id>/ (Poly Haven CC0), tex/ (our CT/ECG graphics).
Set A  hybrid OR, table centre at the origin, head toward +Y, his right side = -X (camera side).
Set B  ward = the scanned hospital room (CC-BY), offset to x+20, with a window, blinds and the ward monitor.
Set C  cross-section stage at y+40 (cyan cyclorama); the anatomy itself is built in film.py (section.py)."""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
SF, PH, TX = os.path.join(AS, 'sf'), os.path.join(AS, 'ph'), os.path.join(AS, 'tex')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_A = coll('SET_A'); C_B = coll('SET_B'); C_C = coll('SET_C'); C_LIB = coll('LIB')
OB = bpy.data.objects
V = Vector

def box(name, size, loc, mat, c, bev=0.006, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev: bevel_all(o, bev, 3)
    o.data.materials.append(mat); link_to(o, c); return o

def cyl(name, r, d, loc, mat, c, rot=(0, 0, 0), verts=32, bev=0.003):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name
    if bev: bevel_all(o, bev, 2)
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); link_to(o, c); return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def append_ph(asset, coll_, loc, rot_z=0.0, scale=1.0, name=None):
    p = os.path.join(PH, asset, f'{asset}_1k.blend')
    with bpy.data.libraries.load(p, link=False) as (src, dst): dst.objects = list(src.objects)
    root = OB.new(name or asset, None); coll_.objects.link(root)
    for o in dst.objects:
        if o is None: continue
        coll_.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z)); root.scale = (scale,) * 3
    return root

# ------------------------------------------------------------------ materials
M = {}
M['tile'] = pbr('OR_Tile', os.path.join(PH, 'interior_tiles'), scale=2.2, tint='#7CC7BE', tint_fac=0.85, bump=0.35, coord='Object', bright=1.25)
M['floor'] = pbr('OR_Floor', os.path.join(PH, 'terrazzo_tiles'), scale=0.6, tint='#D9E4E6', tint_fac=0.5, bump=0.3, coord='Object', bright=1.1)
M['ceil'] = mat_basic('Ceil', '#F2F5F5', 0.7)
M['steel'] = mat_basic('Steel', '#C9CED3', 0.22, 1.0)
M['steel_dark'] = mat_basic('SteelDark', '#7C858D', 0.35, 1.0)
M['white'] = mat_basic('WhitePlastic', '#EEF1F2', 0.35, coat=0.3)
M['grey'] = mat_basic('GreyPlastic', '#9AA4AB', 0.45)
M['dark'] = mat_basic('DarkPlastic', '#2A3035', 0.4)
M['pad'] = mat_basic('TablePad', '#2F4F6A', 0.55, coat=0.15)        # navy table pad
M['sheet'] = mat_basic('Sheet', '#F4F7F8', 0.8)
M['ring'] = mat_basic('GantryShell', '#F1F4F6', 0.3, coat=0.5)
M['ring_light'] = emit_mat('GantryLight', '#5FD3FF', 6.0)
M['led'] = emit_mat('LampLED', '#FFFFFF', 40.0)
M['laser'] = emit_mat('Laser', '#FF2A2A', 12.0)
M['button'] = mat_basic('Button', '#22B05A', 0.3, emit=1.5, emit_col='#22B05A')
M['drape'] = mat_basic('Drape', '#3B7FC4', 0.85)
M['scrub'] = mat_basic('ScrubBlue', '#2C5FB3', 0.8)

def screen_mat(name, img_path, strength=1.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    t = N.new('ShaderNodeTexImage'); t.name = 'IMG'; t.image = bpy.data.images.load(img_path, check_existing=True)
    mp = N.new('ShaderNodeMapping'); mp.name = 'MAP'; tc = N.new('ShaderNodeTexCoord')
    L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector'])
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Strength'].default_value = strength
    L.new(t.outputs['Color'], e.inputs['Color'])
    # glass: a thin glossy layer on top of the image
    g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.08
    ad = N.new('ShaderNodeAddShader'); fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = N.new('ShaderNodeMixShader'); L.new(fr.outputs[0], mx.inputs[0]); L.new(e.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m

def monitor(name, w, h, loc, rot, img, c, depth=0.05):
    root = OB.new(name, None); c.objects.link(root); root.location = loc; root.rotation_euler = rot
    bez = box(name + '_Bezel', (w + 0.04, depth, h + 0.04), (0, 0, 0), M['dark'], c, 0.01)
    bez.parent = root
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -depth / 2 - 0.002, 0), rotation=(math.radians(90), 0, 0))
    s = bpy.context.active_object; s.name = name + '_Screen'; s.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    s.data.materials.append(screen_mat(name + '_ScreenMat', img)); link_to(s, c); s.parent = root
    return root, s, bez

# ================================================================== SET A: hybrid OR
RW, RD, RH = 7.0, 7.4, 3.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.2, 0)); fl = bpy.context.active_object; fl.name = 'OR_Floor'
fl.scale = (RW, RD, 1); bpy.ops.object.transform_apply(scale=True); fl.data.materials.append(M['floor']); link_to(fl, C_A)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.2, RH)); ce = bpy.context.active_object; ce.name = 'OR_Ceiling'
ce.scale = (RW, RD, 1); bpy.ops.object.transform_apply(scale=True); ce.data.materials.append(M['ceil']); link_to(ce, C_A)
for nm, size, loc in (('OR_WallN', (RW, 0.12, RH), (0, 0.2 + RD / 2, RH / 2)), ('OR_WallS', (RW, 0.12, RH), (0, 0.2 - RD / 2, RH / 2)),
                      ('OR_WallE', (0.12, RD, RH), (RW / 2, 0.2, RH / 2)), ('OR_WallW', (0.12, RD, RH), (-RW / 2, 0.2, RH / 2))):
    box(nm, size, loc, M['tile'], C_A, 0)
# skirting + a steel crash rail round the walls (detail at camera height)
for nm, size, loc in (('Rail_E', (0.04, RD - 0.3, 0.12), (RW / 2 - 0.08, 0.2, 0.95)), ('Rail_W', (0.04, RD - 0.3, 0.12), (-RW / 2 + 0.08, 0.2, 0.95)),
                      ('Rail_N', (RW - 0.3, 0.04, 0.12), (0, 0.2 + RD / 2 - 0.08, 0.95))):
    box(nm, size, loc, M['steel'], C_A, 0.01)
# ceiling light panels (Poly Haven fluorescent lights) + emissive diffusers
for i, (x, y) in enumerate(((-1.8, -1.6), (1.8, -1.6), (-1.8, 1.9), (1.8, 1.9), (0, -2.8))):
    r = append_ph('mounted_fluorescent_lights', C_A, (x, y, RH - 0.005), 0, 1.0, f'CeilLight{i}')
    r.rotation_euler = (math.radians(180), 0, 0)
    pl = box(f'CeilDiffuser{i}', (0.9, 0.62, 0.01), (x, y, RH - 0.03), emit_mat(f'Diff{i}', '#F4FBFF', 3.0), C_A, 0)

# --- OR table: column base, navy pads, a back section on a hinge at y=0.15 (TableBack pivot), headrest, side rails
TOP = 0.92
box('Table_Base', (0.62, 0.42, 0.06), (0, -0.25, 0.03), M['steel_dark'], C_A, 0.01)
cyl('Table_Column', 0.13, TOP - 0.16, (0, -0.25, (TOP - 0.16) / 2 + 0.05), M['white'], C_A)
box('Table_Frame', (0.52, 1.9, 0.06), (0, -0.1, TOP - 0.10), M['steel'], C_A, 0.008)
box('Table_PadLeg', (0.55, 1.15, 0.075), (0, -0.425, TOP - 0.035), M['pad'], C_A, 0.025)
for sx in (-1, 1):
    box(f'Table_SideRail{sx}', (0.012, 1.7, 0.035), (sx * 0.29, -0.15, TOP - 0.08), M['steel'], C_A, 0.004)
hinge = OB.new('TableBack', None); C_A.objects.link(hinge); hinge.location = (0, 0.15, TOP - 0.07)
bk = box('Table_PadBack', (0.55, 0.80, 0.075), (0, 0.55, TOP - 0.035), M['pad'], C_A, 0.025)
bkf = box('Table_FrameBack', (0.52, 0.8, 0.05), (0, 0.55, TOP - 0.10), M['steel'], C_A, 0.008)
hr = box('Table_Headrest', (0.30, 0.26, 0.07), (0, 1.07, TOP - 0.04), M['pad'], C_A, 0.03)
for o in (bk, bkf, hr):
    mw = o.matrix_world.copy(); o.parent = hinge; o.matrix_world = mw

# --- mobile CT gantry on floor rails (parks behind the head at y=2.55, rolls to y=0.62)
GC = OB.new('Gantry', None); C_A.objects.link(GC); GC.location = (0, 2.55, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.70, minor_radius=0.30, major_segments=96, minor_segments=32, location=(0, 0, 1.12),
                                 rotation=(math.radians(90), 0, 0))
ring = bpy.context.active_object; ring.name = 'Gantry_Ring'; ring.scale = (1, 1, 1.15); bpy.ops.object.transform_apply(scale=True)
smooth(ring); ring.data.materials.append(M['ring']); link_to(ring, C_A); ring.parent = GC
bpy.ops.mesh.primitive_torus_add(major_radius=0.41, minor_radius=0.012, major_segments=96, minor_segments=8, location=(0, -0.33, 1.12),
                                 rotation=(math.radians(90), 0, 0))
rl = bpy.context.active_object; rl.name = 'Gantry_LightRing'; rl.data.materials.append(M['ring_light']); link_to(rl, C_A); rl.parent = GC
bpy.ops.mesh.primitive_torus_add(major_radius=0.41, minor_radius=0.012, major_segments=96, minor_segments=8, location=(0, 0.33, 1.12),
                                 rotation=(math.radians(90), 0, 0))
rl2 = bpy.context.active_object; rl2.name = 'Gantry_LightRing2'; rl2.data.materials.append(M['ring_light']); link_to(rl2, C_A); rl2.parent = GC
gb = box('Gantry_Foot', (1.55, 0.75, 0.32), (0, 0, 0.16), M['ring'], C_A, 0.05); gb.parent = GC
gp = box('Gantry_Panel', (0.05, 0.30, 0.22), (0.98, -0.1, 1.05), M['grey'], C_A, 0.01, rot=(0, math.radians(-12), 0)); gp.parent = GC
gbtn = cyl('Gantry_Button', 0.035, 0.02, (0.955, -0.1, 1.05), M['button'], C_A, rot=(0, math.radians(90 - 12), 0)); gbtn.parent = GC
# laser line emitter slit and the projected line (shown on his forehead only during the scan, in film.py)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); las = bpy.context.active_object; las.name = 'Gantry_LaserLine'
las.scale = (0.16, 0.0035, 1); bpy.ops.object.transform_apply(scale=True); las.data.materials.append(M['laser']); link_to(las, C_A)
for sx in (-1, 1):
    box(f'Gantry_Rail{sx}', (0.10, 4.2, 0.025), (sx * 0.62, 1.45, 0.0125), M['steel'], C_A, 0.006)

# --- ceiling boom + portrait monitor at the head-left (+X), facing the camera side (-X)
cyl('Boom_Pole', 0.05, 0.76, (1.12, 0.80, RH - 0.38), M['white'], C_A)
box('Boom_Arm', (0.07, 0.07, 0.10), (1.09, 0.79, 2.27), M['white'], C_A, 0.015)     # above + behind the screen (never in front)
MON, MON_S, MON_B = monitor('BoomMon', 0.48, 0.853, (1.02, 0.78, 1.78), (math.radians(-6), 0, math.radians(-74)), os.path.join(TX, 'ct_full.png'), C_A)
# vitals monitor on a cart at the head-left
VIT, VIT_S, _ = monitor('VitalsMon', 0.42, 0.245, (1.15, 1.55, 1.38), (math.radians(-8), 0, math.radians(-120)), os.path.join(TX, 'ecg.png'), C_A)
cyl('Vitals_Pole', 0.025, 1.2, (1.25, 1.65, 0.62), M['steel'], C_A)
box('Vitals_Base', (0.5, 0.5, 0.05), (1.25, 1.65, 0.05), M['steel_dark'], C_A, 0.01)

# --- surgical lights: two domes on ceiling arms
def surg_light(name, hub, head, c):
    cyl(name + '_Hub', 0.09, 0.12, (hub[0], hub[1], RH - 0.06), M['white'], c)
    a = V(head) - V((hub[0], hub[1], RH - 0.18)); mid = (V(head) + V((hub[0], hub[1], RH - 0.18))) / 2
    arm = cyl(name + '_Arm', 0.035, a.length, mid, M['white'], c)
    arm.rotation_euler = a.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.34, location=head, segments=48, ring_count=24)
    d = bpy.context.active_object; d.name = name + '_Dome'; d.scale = (1, 1, 0.38); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(d.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context='VERTS'); bm.to_mesh(d.data); bm.free()
    sol = d.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.02; smooth(d); d.data.materials.append(M['white']); link_to(d, c)
    for k in range(7):
        a2 = k / 7 * 2 * math.pi; r = 0.0 if k == 0 else 0.17
        p = V(head) + V((math.cos(a2) * r, math.sin(a2) * r, -0.01))
        cyl(f'{name}_LED{k}', 0.06, 0.01, p, M['led'], c, verts=24, bev=0)
    cyl(name + '_Handle', 0.03, 0.16, V(head) + V((0, 0, -0.09)), M['grey'], c)
surg_light('SurgL1', (-0.4, 0.6), (-0.25, 0.55, 2.15), C_A)
surg_light('SurgL2', (0.7, -0.6), (0.45, -0.55, 2.2), C_A)

# --- Mayo stand + steel tray at the foot-right (-X side, behind the camera path), instrument cart, cabinet, IV, stool
MAYO = V((-0.95, -0.55, 0.0))
box('Mayo_Base', (0.5, 0.5, 0.04), MAYO + V((0, 0, 0.04)), M['steel_dark'], C_A, 0.01)
cyl('Mayo_Pole', 0.02, 1.0, MAYO + V((0.18, 0, 0.55)), M['steel'], C_A)
TRAY_TOP = 1.06
box('Mayo_Tray', (0.48, 0.34, 0.02), MAYO + V((0, 0, TRAY_TOP - 0.01)), M['steel'], C_A, 0.008)
for sx in (-1, 1):
    box(f'Mayo_TrayLip{sx}', (0.48, 0.008, 0.025), MAYO + V((0, sx * 0.17, TRAY_TOP + 0.005)), M['steel'], C_A, 0.003)
    box(f'Mayo_TrayLipX{sx}', (0.008, 0.34, 0.025), MAYO + V((sx * 0.24, 0, TRAY_TOP + 0.005)), M['steel'], C_A, 0.003)
box('Mayo_Towel', (0.40, 0.26, 0.006), MAYO + V((0, 0, TRAY_TOP + 0.003)), M['drape'], C_A, 0.002)
append_ph('tool_cart', C_A, (2.6, 2.4, 0), 90, 1.0, 'ToolCart')
append_ph('medical_box', C_A, (2.6, 2.4, 0.965), 90, 0.8, 'MedBox')
append_ph('metal_stool_01', C_A, (-1.3, 1.6, 0), 20, 1.0, 'Stool')
iv, _ = import_glb(os.path.join(SF, 'ivstand.glb'), C_A, 'IVStand', 1.9, 'z'); iv.location = (-0.85, 1.55, 0)
cab, _ = import_glb(os.path.join(SF, 'cabinet.glb'), C_A, 'Cabinet', 1.85, 'z'); cab.location = (3.2, -1.0, 0); cab.rotation_euler = (0, 0, math.radians(90))
cab2, _ = import_glb(os.path.join(SF, 'cabinet.glb'), C_A, 'Cabinet2', 1.85, 'z'); cab2.location = (3.2, -2.1, 0); cab2.rotation_euler = (0, 0, math.radians(90))
# anaesthesia drape screen frame (an arch over the chest), drape itself added in film.py (shown only in prepped state)
bpy.ops.curve.primitive_bezier_circle_add(radius=0.42, location=(0, 0.22, TOP + 0.1)); arc = bpy.context.active_object
arc.name = 'DrapeArch'; arc.data.bevel_depth = 0.008; arc.rotation_euler = (math.radians(90), 0, 0); arc.scale = (1, 0.75, 1)
arc.data.materials.append(M['steel']); link_to(arc, C_A)

# ================================================================== SET B: ward (scanned room, CC-BY), offset to x+20
WARD = V((20.0, 0.0, 0.0))
wr, _ = import_glb(os.path.join(SF, 'room.glb'), C_B, 'WardRoom', None, ground=False)
wr.location = WARD; wr.scale = (0.175,) * 3
for n in list(wr.children_recursive):
    if n.name.startswith('Cube.') is False and n.name in ('Cube', 'Icosphere'):
        n.hide_render = True; n.hide_viewport = True
# the scan's wall TV sits where our ward monitor hangs: hidden (our monitor replaces it)
for n in list(wr.children_recursive):
    if n.name.startswith('Cube.004_tv'): n.hide_render = True; n.hide_viewport = True
# mint walls: tint the scanned wall material
for m in bpy.data.materials:
    if m.name == 'wall2' and m.use_nodes:
        P = m.node_tree.nodes.get('Principled BSDF')
        if P: P.inputs['Base Color'].default_value = (*srgb('#BFE5DC'), 1)
        for l in list(m.node_tree.links):
            if l.to_node == P and l.to_socket.name == 'Base Color':
                mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.8
                mx.inputs[7].default_value = (*srgb('#A9E0D2'), 1); m.node_tree.links.new(l.from_socket, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], P.inputs['Base Color'])
# window with blinds on the long wall opposite the door side (y = 4.07 wall, inside face), sky pane behind
WY = WARD.y + 4.10
win = OB.new('WardWindow', None); C_B.objects.link(win); win.location = (WARD.x + 1.55, WY, 1.55)
sky = box('Win_Sky', (1.6, 0.01, 1.2), (0, 0.02, 0), emit_mat('WinSky', '#CFEFFF', 4.0), C_B, 0); sky.parent = win
for nm, size, loc in (('Win_FrameT', (1.72, 0.07, 0.06), (0, -0.01, 0.63)), ('Win_FrameB', (1.72, 0.14, 0.06), (0, -0.04, -0.63)),
                      ('Win_FrameL', (0.06, 0.07, 1.32), (-0.83, -0.01, 0)), ('Win_FrameR', (0.06, 0.07, 1.32), (0.83, -0.01, 0)),
                      ('Win_Mullion', (0.035, 0.05, 1.2), (0, -0.01, 0))):
    o = box(nm, size, loc, M['white'], C_B, 0.006); o.parent = win
for k in range(20):
    o = box(f'Win_Blind{k}', (1.62, 0.025, 0.004), (0, -0.07, 0.57 - k * 0.06), M['white'], C_B, 0, rot=(math.radians(-35), 0, 0)); o.parent = win
# ward monitor on a wall arm at the head-right of the bed, screen faces the room
WMON, WMON_S, _ = monitor('WardMon', 0.48, 0.853, (WARD.x - 0.25, WARD.y + 5.05, 1.72), (math.radians(-4), 0, math.radians(80)), os.path.join(TX, 'ct_full.png'), C_B)
# (no wall arm: it blocked the portal-2 exit frame)
iv2, _ = import_glb(os.path.join(SF, 'ivstand.glb'), C_B, 'WardIV', 1.9, 'z'); iv2.location = (WARD.x - 0.25, WARD.y + 7.0, 0)
append_ph('potted_plant_02', C_B, (WARD.x + 2.85, WARD.y + 4.45, 0), 0, 1.2, 'WardPlant')
append_ph('metal_stool_01', C_B, (WARD.x + 2.2, WARD.y + 5.0, 0), 0, 1.0, 'WardStool')
# bedside table on the far side (y+) with a paper cup carrying the DA KRAS FILMS logo
box('Bedside_Table', (0.45, 0.42, 0.72), (WARD.x + 0.25, WARD.y + 7.05, 0.36), M['white'], C_B, 0.02)

# ================================================================== SET C: cross-section stage (y+40)
SC0 = V((0.0, 40.0, 0.0))
bpy.ops.mesh.primitive_plane_add(size=1); cy = bpy.context.active_object; cy.name = 'Cyc'
cy.scale = (16, 16, 1); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(cy.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=40, use_grid_fill=True); bm.to_mesh(cy.data); bm.free()
for v in cy.data.vertices:                       # curve the back half up into a wall (cyclorama)
    if v.co.y > 0: v.co.z = (v.co.y ** 2) * 0.12 if v.co.y < 4 else 1.92 + (v.co.y - 4) * 3.0
smooth(cy); cy.location = SC0 + V((0, 2.0, -1.2))
cm = bpy.data.materials.new('CycGrad'); cm.use_nodes = True; N = cm.node_tree.nodes; L = cm.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -6; mr.inputs['From Max'].default_value = 8; L.new(sp.outputs['Z'], mr.inputs['Value'])
mr2 = N.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = -8; mr2.inputs['From Max'].default_value = 8; L.new(sp.outputs['Y'], mr2.inputs['Value'])
ad = N.new('ShaderNodeMath'); ad.operation = 'MAXIMUM'; L.new(mr.outputs[0], ad.inputs[0]); L.new(mr2.outputs[0], ad.inputs[1])
cr = N.new('ShaderNodeValToRGB'); L.new(ad.outputs[0], cr.inputs[0])
cr.color_ramp.elements[0].color = (*srgb('#E8F7FF'), 1); cr.color_ramp.elements[1].color = (*srgb('#4FC3F7'), 1)
e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.0; L.new(cr.outputs[0], e.inputs['Color'])
df = N.new('ShaderNodeBsdfDiffuse'); L.new(cr.outputs[0], df.inputs['Color'])
mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.55; L.new(df.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N['Material Output'].inputs[0]); cy.data.materials.append(cm); link_to(cy, C_C)
for nm, loc, en, sz in (('SC_Key', SC0 + V((-2.2, -1.8, 2.6)), 260, 2.0), ('SC_Fill', SC0 + V((2.4, -1.2, 1.2)), 120, 2.5), ('SC_Rim', SC0 + V((0.5, 2.5, 2.4)), 160, 1.5)):
    l = OB.new(nm, bpy.data.lights.new(nm, 'AREA')); l.data.energy = en; l.data.size = sz; C_C.objects.link(l); l.location = loc
    l.rotation_euler = (SC0 + V((0, 0, 0.35)) - loc).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ OR lights + world
for nm, loc, en, sz, col in (('OR_Key', (-1.6, -0.6, 2.85), 520, 2.4, '#FFF6EA'), ('OR_Fill', (1.6, 0.8, 2.85), 300, 2.4, '#EAF6FF'),
                             ('OR_Back', (0, 3.0, 2.8), 200, 3.0, '#DFF5FF'), ('OR_Front', (0, -2.6, 2.8), 260, 3.0, '#FFFFFF')):
    l = OB.new(nm, bpy.data.lights.new(nm, 'AREA')); l.data.energy = en; l.data.size = sz; l.data.color = srgb(col); C_A.objects.link(l)
    l.location = loc; l.rotation_euler = (0, 0, 0)
# surgical light pools (spots from the domes)
for nm, loc in (('SurgSpot1', (-0.25, 0.55, 2.1)), ('SurgSpot2', (0.45, -0.55, 2.15))):
    l = OB.new(nm, bpy.data.lights.new(nm, 'SPOT')); l.data.energy = 220; l.data.spot_size = math.radians(55); l.data.spot_blend = 0.8
    l.data.shadow_soft_size = 0.25; C_A.objects.link(l); l.location = loc
    l.rotation_euler = (V((0, 0.3, TOP)) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(PH, 'hdri', 'childrens_hospital_2k.hdr'))
L.new(env.outputs['Color'], N['Background'].inputs['Color']); N['Background'].inputs['Strength'].default_value = 0.6

sc['TOP'] = TOP; sc['WARD'] = tuple(WARD); sc['SC0'] = tuple(SC0); sc['MAYO'] = tuple(MAYO); sc['TRAY_TOP'] = TRAY_TOP
sc.render.engine = 'CYCLES'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
