"""SET O: ECHOSELF office (S2, S11-S20). Local frame (origin O): EMP desk centre at (0,0), desk long axis X,
EMP sits on +Y facing -Y, LEAD stands on -Y facing +Y. Screen wall (12 panels) at y=-4.3 behind LEAD.
Window wall with the city at y=+6.4 behind EMP. Elevator + wall thumb pad on the x=+6.8 wall. Glass entrance door
at x=-6.8 (sliding). Open-plan desk rows, glass meeting room with ECHOSELF on frosted glass, lounge, plants."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A

R = random.Random(23)
X0, X1, Y0, Y1, ZC = -7.0, 7.0, -2.9, 6.4, 3.2
EX, PADX = -1.9, -0.75      # elevator centre x and thumb-pad x on the back wall (y = Y0)
DESK_Z = 0.74

def box(name, loc, size, mat, coll_, bev=0.006, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.active_object; b.name = name
    b.scale = size; b.rotation_euler = (0, 0, math.radians(rot)); bpy.ops.object.transform_apply(scale=True)
    link_to(b, coll_); b.data.materials.append(mat)
    if bev: bevel_all(b, bev, 2)
    return b

def glass_mat(name, tint='#E9F3F5', rough=0.02, frosted=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (*srgb(tint), 1); P.inputs['Roughness'].default_value = 0.35 if frosted else rough
    P.inputs['Transmission Weight'].default_value = 1.0; P.inputs['IOR'].default_value = 1.45
    return m

def text_obj(name, body, size, mat, coll_, font_path, extrude=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align
    cu.font = bpy.data.fonts.load(font_path, check_existing=True)
    o = bpy.data.objects.new(name, cu); coll_.objects.link(o); cu.materials.append(mat); return o

def img_mat(name, path, emit=0.0, rough=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.name = 'IMG'; t.image = bpy.data.images.load(path, check_existing=True)
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m

def plane_uv(name, w, h, coll_):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new((x * w / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for l, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, vv)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def screen(name, loc, rot_z, w, h, img_path, coll_, emit=2.2, bezel=0.012):
    """a thin-bezel wall display: black frame + emissive image plane (front = -Y local before rot)."""
    frame = box(name + '_frame', (0, 0, 0), (w + 2 * bezel, 0.035, h + 2 * bezel), mat_basic('ScreenBezel', '#0D0E10', rough=0.25, metal=0.3), coll_, 0.004)
    pl = plane_uv(name, w, h, coll_); pl.data.materials.append(img_mat(name + '_m', img_path, emit))
    pl.parent = frame; pl.location = (0, -0.0185, 0)
    frame.location = loc; frame.rotation_euler = (0, 0, math.radians(rot_z))
    return frame, pl

def build(O, ui, font_path, brand_dir=None):
    """ui: dict of image paths: 'wall' (list of 12), 'emp_monitor', 'pad_idle', 'tablet', 'city' backdrop."""
    C = coll('SET_OFFICE')
    def L(x, y, z=0.0): return O + Vector((x, y, z))
    # ---------------- shell
    floor = pbr('OfficeFloor', os.path.join(A.PH, 'herringbone_parquet'), scale=0.45, rough_mul=1.15, coord='Object', bright=0.95, tint='#C8B9A6', tint_fac=0.35)
    wall = pbr('OfficeWall', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.4, tint='#E8ECEA', tint_fac=0.6, coord='Object')
    slat = pbr('OakSlat', os.path.join(A.PH, 'black_oak_veneer'), scale=1.0, coord='Object', rough_mul=0.8)
    white = mat_basic('DeskWhite', '#EDEEEC', rough=0.32)
    steel = mat_basic('BrushedSteel', '#AEB3B8', rough=0.22, metal=1.0)
    blk = mat_basic('BlackAlu', '#17181A', rough=0.35, metal=0.6)
    box('OfficeFloor', L(0, 0.9, -0.05), (X1 - X0 + 0.4, Y1 - Y0 + 0.4, 0.1), floor, C, 0)
    box('OfficeCeiling', L(0, 0.9, ZC + 0.05), (X1 - X0 + 0.4, Y1 - Y0 + 0.4, 0.1), mat_basic('Ceil', '#E6E7E5', rough=0.8), C, 0)
    xa, xb = EX - 0.62, EX + 0.62                                                                     # elevator opening
    box('WallBackA', L((X0 - 0.2 + xa) / 2, Y0 - 0.1, ZC / 2), (xa - X0 + 0.2, 0.2, ZC), wall, C, 0)
    box('WallBackB', L((xb + X1 + 0.2) / 2, Y0 - 0.1, ZC / 2), (X1 + 0.2 - xb, 0.2, ZC), wall, C, 0)
    box('WallBackT', L(EX, Y0 - 0.1, 2.5 + (ZC - 2.5) / 2), (1.24, 0.2, ZC - 2.5), wall, C, 0)
    box('WallE', L(X1 + 0.1, 0.9, ZC / 2), (0.2, Y1 - Y0 + 0.4, ZC), wall, C, 0)                  # elevator side
    # entrance wall (x=X0) with an opening for the glass door at y in [-1.2, 0.6]
    box('WallW_a', L(X0 - 0.1, (Y0 - 1.2) / 2, ZC / 2), (0.2, -1.2 - Y0, ZC), wall, C, 0)
    box('WallW_b', L(X0 - 0.1, (0.6 + Y1) / 2, ZC / 2), (0.2, Y1 - 0.6, ZC), wall, C, 0)
    box('WallW_top', L(X0 - 0.1, -0.3, 2.65 + (ZC - 2.65) / 2), (0.2, 1.8, ZC - 2.65), wall, C, 0)
    # window wall y = Y1: mullions + glass + city backdrop
    gl = glass_mat('WindowGlass', '#EAF4F6', 0.01)
    for i in range(15):
        x = X0 + i * (X1 - X0) / 14
        box(f'Mullion{i}', L(x, Y1, ZC / 2), (0.06, 0.12, ZC), blk, C, 0.004)
    box('WindowSill', L(0, Y1, 0.05), (X1 - X0, 0.14, 0.1), blk, C, 0.004)
    box('WindowHead', L(0, Y1, ZC - 0.08), (X1 - X0, 0.14, 0.16), blk, C, 0.004)
    gp = box('WindowPane', L(0, Y1 + 0.02, ZC / 2), (X1 - X0, 0.012, ZC), gl, C, 0)
    gp.visible_shadow = False
    city = plane_uv('CityBackdrop', 60, 22, C); city.location = L(0, Y1 + 18, 8.5)
    cm = img_mat('CityBackdrop_m', ui['city'], emit=0.9, rough=1.0); city.data.materials.append(cm); city.visible_shadow = False
    # feature wall: oak slats behind the screen wall
    for i in range(int((X1 - X0 - 0.6) / 0.19)):
        x = X0 + 0.3 + i * 0.19
        if EX - 0.95 < x < EX + 0.95: continue
        box(f'Slat{i}', L(x, Y0 + 0.03, ZC / 2), (0.07, 0.05, ZC), slat, C, 0.003)
    # ---------------- screen wall (12 panels, 4 x 3) behind LEAD
    WALL = []
    for r in range(3):
        for c in range(3):
            x = -6.2 + c * 1.6; z = 0.95 + r * 0.82
            WALL.append(screen(f'Wall{r}{c}', L(x, Y0 + 0.12, z), 180, 1.48, 0.74 * 1.0, ui['wall'][(r * 3 + c) % len(ui['wall'])], C, emit=2.0))
    # ---------------- EMP desk (hero)
    dk = A.glb('bench_desk', size=1.8, axis='max'); A.place(dk, C, L(0, 0, 0), (0, 0, 0), name='EmpDesk')
    hero_top = box('EmpDeskTop', L(0, 0, DESK_Z - 0.015), (1.8, 0.85, 0.03), white, C, 0.006)
    mon = A.glb('monitor', size=0.62, axis='max')
    m1 = A.place(mon, C, L(0.35, 0.28, DESK_Z), (0, 0, 180), name='EmpMonitor')
    emp_scr = plane_uv('EmpMonitorScreen', 0.54, 0.31, C); emp_scr.location = L(0.35, 0.235, DESK_Z + 0.33); emp_scr.rotation_euler = (0, 0, math.radians(0))
    emp_scr.data.materials.append(img_mat('EmpMonitorScreen_m', ui['emp_monitor'], emit=2.5))
    props = []
    for aid, size, loc, rz in (('office_notepads', 0.22, (-0.55, 0.12, DESK_Z), 12), ('stationery_supplies', 0.16, (-0.75, 0.25, DESK_Z), -20),
                               ('binder_notebook', 0.3, (0.75, 0.15, DESK_Z), 80), ('desk_lamp_arm_01', 0.55, (-0.78, 0.32, DESK_Z), 150),
                               ('potted_plant_04', 0.35, (0.82, 0.32, DESK_Z), 0), ('digital_wrist_watch', 0.04, (-0.2, 0.3, DESK_Z), 40)):
        try: props.append(A.place(A.ph(aid, size=size), C, L(*loc), (0, 0, rz), name='Desk_' + aid))
        except Exception as e: print('office prop missing', aid, e)
    # mug (in-house, bevelled, ceramic)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.042, depth=0.1, location=L(-0.35, 0.3, DESK_Z + 0.05))
    mug = bpy.context.active_object; mug.name = 'EmpMug'; link_to(mug, C); mug.data.materials.append(mat_basic('MugCeramic', '#2C6F7C', rough=0.2, coat=0.5))
    sol = mug.modifiers.new('S', 'SOLIDIFY'); sol.thickness = 0.004; bevel_all(mug, 0.003)
    try: A.place(A.glb('officechair', size=1.05, axis='z'), C, L(0.1, 0.85, 0), (0, 0, 180), name='EmpChair')
    except Exception as e: print('chair', e)
    # ---------------- open plan: 3 rows of bench desks with monitors, chairs, plants (behind EMP and to the sides)
    chair2 = A.glb('officechair2', size=1.0, axis='z')
    curved = A.glb('curvedmon', size=0.7, axis='max')
    plants = []
    for nm, sz in (('monstera', 1.3), ('plant2', 0.9), ('pothos', 0.8), ('plant7', 1.1)):
        try: plants.append(A.glb(nm, size=sz, axis='z'))
        except Exception as e: print('plant', nm, e)
    for nm, sz in (('potted_plant_01', 1.1), ('potted_plant_02', 0.9), ('calathea_orbifolia_01', 0.8)):
        try: plants.append(A.ph(nm, size=sz, axis='z'))
        except Exception as e: print('plant', nm, e)
    rows = [(x, y) for y in (2.3, 3.55, 5.2) for x in (-4.6, -2.6, 0.6, 2.6, 4.6) if not (x < -1 and y > 4)] + [(4.6, -1.4), (3.0, -1.6)]
    for k, (x, y) in enumerate(rows):
        rz = 0 if y > 0 else 180
        A.place(dk, C, L(x, y, 0), (0, 0, rz), name=f'Desk{k}')
        box(f'DeskTop{k}', L(x, y, DESK_Z - 0.015), (1.8, 0.85, 0.03), white, C, 0.006)
        A.place(curved, C, L(x - 0.35, y + (0.25 if y > 0 else -0.25), DESK_Z), (0, 0, 180 + rz), name=f'Mon{k}a')
        A.place(mon, C, L(x + 0.4, y + (0.25 if y > 0 else -0.25), DESK_Z), (0, 0, 180 + rz + R.uniform(-8, 8)), name=f'Mon{k}b')
        A.place(chair2, C, L(x + R.uniform(-0.3, 0.3), y + (-0.75 if y > 0 else 0.75), 0), (0, 0, rz + R.uniform(-25, 25)), name=f'Chair{k}')
        if plants: A.place(plants[k % len(plants)], C, L(x + 0.95, y + 0.1, 0), (0, 0, R.uniform(0, 360)), name=f'Plant{k}')
        for j, (aid, size) in enumerate((('office_notepads', 0.2), ('binder_notebook', 0.28))):
            try: A.place(A.ph(aid, size=size), C, L(x - 0.7 + 0.3 * j, y + R.uniform(-0.1, 0.1), DESK_Z), (0, 0, R.uniform(0, 360)), name=f'DeskProp{k}{j}')
            except Exception: pass
    # ceiling: oak acoustic baffles across the room + round concrete pillars + rugs + whiteboard + framed prints
    for i in range(36):
        y = Y0 + 0.3 + i * (Y1 - Y0 - 0.6) / 35
        box(f'Baffle{i}', L(0, y, ZC - 0.16), (X1 - X0 - 0.4, 0.04, 0.26), slat, C, 0.004)
    conc = pbr('Pillar', os.path.join(A.PH, 'concrete_floor_02'), scale=0.6, tint='#C9C6C0', tint_fac=0.5, coord='Object', bright=1.2)
    for k, (x, y) in enumerate(((-3.6, 1.2), (3.6, 1.2), (-3.6, 4.6), (3.6, 4.6))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.24, depth=ZC, location=L(x, y, ZC / 2)); pl_ = bpy.context.active_object
        pl_.name = f'Pillar{k}'; link_to(pl_, C); pl_.data.materials.append(conc)
    rug = pbr('Rug', os.path.join(A.PH, 'wool_boucle'), scale=2.0, tint='#5B6E73', tint_fac=0.6, coord='Object')
    box('LoungeRug', L(-5.1, 1.5, 0.006), (2.4, 2.2, 0.012), rug, C, 0.003)
    box('WhiteboardFrame', L(X1 - 0.03, 2.2, 1.5), (0.03, 1.8, 1.0), steel, C, 0.004)
    wb = plane_uv('Whiteboard', 1.72, 0.92, C); wb.location = L(X1 - 0.05, 2.2, 1.5); wb.rotation_euler = (0, 0, math.radians(90))
    if ui.get('whiteboard'): wb.data.materials.append(img_mat('Whiteboard_m', ui['whiteboard'], 0.0, 0.25))
    try:
        fr = A.ph('hanging_picture_frame_02', size=0.7)
        for k, y in enumerate((-2.2, 4.9)): A.place(fr, C, L(X0 + 0.03, y, 1.6), (90, 0, -90), name=f'Print{k}')
    except Exception as e: print('frames', e)
    # big plants along the window and the walls
    for k, (x, y) in enumerate(((-6.3, 5.8), (-1.0, 5.9), (1.6, 5.9), (6.2, 5.7), (-6.4, -2.4), (6.3, -2.4), (2.6, -2.45), (0.6, -2.5))):
        if plants: A.place(plants[(k + 2) % len(plants)], C, L(x, y, 0), (0, 0, R.uniform(0, 360)), 1.25, name=f'BigPlant{k}')
    # shelves with binders/books on the elevator wall
    try:
        sh = A.ph('steel_frame_shelves_01', size=2.0, axis='z')
        for k, y in enumerate((3.6, 5.0)): A.place(sh, C, L(X1 - 0.35, y, 0), (0, 0, 90), name=f'Shelf{k}')
        bk = A.ph('decorative_book_set_01', size=0.35)
        for k in range(6): A.place(bk, C, L(X1 - 0.35, 3.2 + 0.45 * k, 0.4 + 0.42 * (k % 4)), (0, 0, 90 + R.uniform(-10, 10)), name=f'Books{k}')
    except Exception as e: print('shelves', e)
    # lounge
    try:
        A.place(A.ph('mid_century_lounge_chair', size=0.9, axis='z'), C, L(-5.6, 0.9, 0), (0, 0, -60), name='Lounge1')
        A.place(A.ph('modern_arm_chair_01', size=0.85, axis='z'), C, L(-5.7, 2.0, 0), (0, 0, -110), name='Lounge2')
        A.place(A.ph('modern_coffee_table_01', size=0.9), C, L(-4.9, 1.5, 0), (0, 0, 10), name='LoungeTable')
    except Exception as e: print('lounge', e)
    # ---------------- glass meeting room (x -4.5..-1.2, y 4.2..6.4) with ECHOSELF frosted band
    gpart = glass_mat('PartitionGlass', '#EEF6F7', 0.02)
    frost = glass_mat('Frost', '#F4F7F7', frosted=True)
    for k, (p, s) in enumerate((((-2.85, 4.2, 1.5), (3.3, 0.02, 3.0)), ((-1.2, 5.3, 1.5), (0.02, 2.2, 3.0)))):
        g = box(f'Partition{k}', L(*p), s, gpart, C, 0); g.visible_shadow = False
        box(f'PartitionFrameTop{k}', L(p[0], p[1], ZC - 0.03), (max(s[0], 0.05), max(s[1], 0.05), 0.05), blk, C, 0.003)
        box(f'PartitionFrameBot{k}', L(p[0], p[1], 0.03), (max(s[0], 0.05), max(s[1], 0.05), 0.05), blk, C, 0.003)
    fb = box('FrostBand', L(-2.85, 4.19, 1.45), (3.3, 0.022, 0.42), frost, C, 0)
    wm = text_obj('Wordmark_Glass', 'ECHOSELF', 0.22, mat_basic('WordmarkInk', '#0E2E35', rough=0.3), C, font_path, 0.002)
    wm.location = L(-2.85, 4.17, 1.37); wm.rotation_euler = (math.radians(90), 0, 0)
    try:
        A.place(A.ph('metal_office_desk', size=1.6), C, L(-2.9, 5.3, 0), (0, 0, 0), name='MeetingTable')
        for k in range(4): A.place(chair2, C, L(-3.6 + 0.5 * k, 4.8 + (k % 2) * 1.0, 0), (0, 0, 180 * (k % 2) + R.uniform(-15, 15)), name=f'MeetChair{k}')
    except Exception as e: print('meeting', e)
    # big ECHOSELF wall sign over the entrance side (backlit letters)
    sign = text_obj('Wordmark_Wall', 'ECHOSELF', 0.42, emit_mat('SignGlow', '#BFF6FF', 4.0), C, font_path, 0.03)
    sign.location = L(X0 + 0.03, 3.6, 2.35); sign.rotation_euler = (math.radians(90), 0, math.radians(90))
    # ---------------- elevator in the back wall at x = EX (doors face +Y); thumb pad at x = PADX
    EY = Y0
    try:
        ev = A.glb('elevator', size=2.6, axis='z')
        cab = A.place(ev, C, L(EX, Y0 - 1.05, 0), (0, 0, 0), name='ElevatorCab')
    except Exception as e: print('elevator', e); cab = None
    box('ElevatorPortal_L', L(EX - 0.78, Y0 + 0.02, 1.25), (0.3, 0.08, 2.5), steel, C, 0.004)
    box('ElevatorPortal_R', L(EX + 0.78, Y0 + 0.02, 1.25), (0.3, 0.08, 2.5), steel, C, 0.004)
    box('ElevatorPortal_T', L(EX, Y0 + 0.02, 2.6), (1.86, 0.08, 0.2), steel, C, 0.004)
    doorL = box('ElevatorDoorL', L(EX - 0.31, Y0 + 0.03, 1.15), (0.62, 0.03, 2.3), steel, C, 0.003)
    doorR = box('ElevatorDoorR', L(EX + 0.31, Y0 + 0.03, 1.15), (0.62, 0.03, 2.3), steel, C, 0.003)
    ind = plane_uv('ElevatorIndicator', 0.36, 0.12, C); ind.location = L(EX, Y0 + 0.075, 2.6); ind.rotation_euler = (0, 0, 0)
    ind.hide_render = True
    cablight = bpy.data.objects.new('CabLight', bpy.data.lights.new('CabLight', 'AREA')); C.objects.link(cablight)
    cablight.location = L(EX, Y0 - 1.0, 2.45); cablight.data.size = 1.0; cablight.data.energy = 0.0; cablight.data.color = srgb('#FFF3E2')
    box('CabBack', L(EX, Y0 - 2.05, 1.3), (1.9, 0.1, 2.6), steel, C, 0.004)
    box('CabSideL', L(EX - 0.95, Y0 - 1.05, 1.3), (0.1, 2.1, 2.6), steel, C, 0.004); box('CabSideR', L(EX + 0.95, Y0 - 1.05, 1.3), (0.1, 2.1, 2.6), steel, C, 0.004)
    box('CabCeil', L(EX, Y0 - 1.05, 2.62), (1.9, 2.1, 0.06), emit_mat('CabCeilGlow', '#FFF4E4', 3.0), C, 0)
    box('CabFloor', L(EX, Y0 - 1.05, 0.0), (1.9, 2.1, 0.04), mat_basic('CabFloorM', '#3A3B3E', rough=0.4), C, 0)
    pad_mount = box('PadMount', L(PADX, Y0 + 0.03, 1.25), (0.16, 0.04, 0.24), blk, C, 0.004)
    pad = plane_uv('PadScreen', 0.12, 0.2, C); pad.location = L(PADX, Y0 + 0.052, 1.25); pad.hide_render = True
    # corridor / lobby outside the glass door (x < X0)
    box('LobbyFloor', L(X0 - 2.2, -0.3, -0.05), (4.4, 6.0, 0.1), floor, C, 0)
    box('LobbyWall', L(X0 - 4.3, -0.3, ZC / 2), (0.2, 6.0, ZC), slat, C, 0)
    box('LobbyCeil', L(X0 - 2.2, -0.3, ZC + 0.05), (4.4, 6.0, 0.1), mat_basic('LobbyCeilM', '#E6E7E5', rough=0.8), C, 0)
    for yy in (-3.25, 2.65): box(f'LobbySide{yy}', L(X0 - 2.2, yy, ZC / 2), (4.4, 0.2, ZC), wall, C, 0)
    ll = bpy.data.objects.new('LobbyLight', bpy.data.lights.new('LobbyLight', 'AREA')); C.objects.link(ll); ll.location = L(X0 - 2.2, -0.3, ZC - 0.1)
    ll.data.size = 2.5; ll.data.energy = 220; ll.data.color = srgb('#FFF1E0')
    if plants: A.place(plants[0], C, L(X0 - 3.6, 1.8, 0), (0, 0, 40), 1.2, name='LobbyPlant')
    # CCTV dome + fire extinguisher + clock (office detail)
    for aid, loc, rot, size in (('security_camera_02', (X1 - 0.1, Y0 + 0.2, 2.9), (0, 0, 135), 0.3), ('korean_fire_extinguisher_01', (X1 - 0.2, 0.9, 0.0), (0, 0, 0), 0.55),
                                ('wall_clock', (X0 + 0.05, -2.2, 2.3), (90, 0, -90), 0.35), ('fire_alarm', (X1 - 0.05, 1.3, 1.4), (0, 0, 90), 0.1)):
        try: A.place(A.ph(aid, size=size), C, L(*loc), rot, name='Detail_' + aid)
        except Exception as e: print('detail', aid, e)
    # ---------------- glass entrance door (sliding along y) at x = X0
    door = box('GlassDoor', L(X0 - 0.05, -0.3, 1.32), (0.03, 1.75, 2.62), gpart, C, 0); door.visible_shadow = False
    box('DoorHandle', L(X0 + 0.0, 0.35, 1.05), (0.03, 0.03, 0.6), steel, C, 0.004).parent = door
    bpy.context.view_layer.update()
    # ---------------- lights: linear LED pendants + window daylight + soft fills
    led = emit_mat('LinearLED', '#FFF6EA', 6.0)
    for i, x in enumerate((-4.6, -2.4, 0.0, 2.6, 4.6)):
        for j, y in enumerate((-1.6, 0.6, 3.1)):
            p = box(f'Pendant{i}{j}', L(x, y, ZC - 0.55), (1.6, 0.06, 0.04), blk, C, 0.004)
            box(f'PendantLED{i}{j}', L(x, y, ZC - 0.575), (1.56, 0.04, 0.008), led, C, 0)
            for s_ in (-0.7, 0.7):
                bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0015, depth=0.53, location=L(x + s_, y, ZC - 0.265))
                w_ = bpy.context.active_object; w_.name = f'PendantWire{i}{j}{s_}'; link_to(w_, C); w_.data.materials.append(blk)
    win = bpy.data.objects.new('WindowLight', bpy.data.lights.new('WindowLight', 'AREA')); C.objects.link(win)
    win.data.shape = 'RECTANGLE'; win.data.size = X1 - X0; win.data.size_y = ZC; win.data.energy = 1800; win.data.color = srgb('#E4F1FF')
    win.location = L(0, Y1 - 0.15, ZC / 2); win.rotation_euler = (math.radians(90), 0, 0)
    for k, (x, y) in enumerate(((-3.5, -0.8), (3.5, -0.8), (0, 2.6))):
        l = bpy.data.objects.new(f'OfficeFill{k}', bpy.data.lights.new(f'OfficeFill{k}', 'AREA')); C.objects.link(l)
        l.data.size = 2.0; l.data.energy = 260; l.data.color = srgb('#FFF4E6'); l.location = L(x, y, ZC - 0.1)
    return C, dict(WALL=WALL, emp_screen=emp_scr, doorL=doorL, doorR=doorR, cablight=cablight, pad=pad, door=door, sign=sign, ind=ind, EX=EX, PADX=PADX, Y0=Y0)
