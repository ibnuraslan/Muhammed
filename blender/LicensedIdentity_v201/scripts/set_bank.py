"""SET K: CIVIC SAVINGS bank lobby (S9 security footage). Marble floor and walls, teller counter with glass screens,
queue stanchions, chandelier, ATM, plants, CCTV dome. Local frame: counter along X at y=+3, customers' side y<3.
CCTV corner camera mark at (-4.5, -3.5, 3.4)."""
import bpy, math, os, random
from mathutils import Vector
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A
from set_office import box, glass_mat, img_mat, plane_uv, text_obj

R = random.Random(51)
def build(O, font_path):
    C = coll('SET_BANK')
    def L(x, y, z=0.0): return O + Vector((x, y, z))
    mfloor = pbr('BankFloor', os.path.join(A.PH, 'marble_tiles'), scale=0.35, coord='Object', rough_mul=0.35)
    mwall = pbr('BankWall', os.path.join(A.PH, 'marble_01'), scale=0.3, coord='Object', rough_mul=0.5)
    wood = pbr('BankWood', os.path.join(A.PH, 'black_oak_veneer'), scale=1.0, coord='Object')
    brass = mat_basic('Brass', '#B08D57', rough=0.25, metal=1.0)
    box('BankFloorM', L(0, 0, -0.05), (12, 10, 0.1), mfloor, C, 0)
    box('BankCeil', L(0, 0, 4.05), (12, 10, 0.1), mat_basic('BankCeilM', '#EDE8DF', rough=0.7), C, 0)
    for nm, loc, sz in (('N', (0, 5.0, 2), (12, 0.2, 4)), ('S', (0, -5.0, 2), (12, 0.2, 4)), ('E', (6.0, 0, 2), (0.2, 10, 4)), ('W', (-6.0, 0, 2), (0.2, 10, 4))):
        box(f'BankWall{nm}', L(*loc), sz, mwall, C, 0)
    # coffered ceiling beams + pilasters
    for i in range(7): box(f'Beam{i}', L(-5.4 + i * 1.8, 0, 3.85), (0.25, 10, 0.3), mat_basic('Cof', '#E3DCCF', rough=0.6), C, 0.01)
    for i in range(5): box(f'Pilaster{i}', L(-4.8 + i * 2.4, 4.85, 2), (0.45, 0.15, 4), mwall, C, 0.01)
    # teller counter: wood body, marble top, glass screens with brass posts, 4 windows
    box('Counter', L(0, 3.0, 0.55), (9.0, 0.7, 1.1), wood, C, 0.01)
    box('CounterTop', L(0, 3.0, 1.12), (9.1, 0.8, 0.05), mwall, C, 0.01)
    g = glass_mat('BankGlass', '#E9F3F3', 0.02)
    for i in range(5):
        x = -4.5 + i * 2.25
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.025, depth=1.0, location=L(x, 2.75, 1.65)); p_ = bpy.context.active_object
        p_.name = f'BrassPost{i}'; link_to(p_, C); p_.data.materials.append(brass)
    gs = box('CounterGlass', L(0, 2.75, 1.65), (9.0, 0.012, 1.0), g, C, 0); gs.visible_shadow = False
    box('CounterBack', L(0, 4.6, 1.2), (9.0, 0.6, 2.4), wood, C, 0.01)
    # signage
    sg = text_obj('BankSign', 'CIVIC SAVINGS', 0.32, brass, C, font_path, 0.02); sg.location = L(0, 4.88, 3.1); sg.rotation_euler = (math.radians(90), 0, 0)
    # stanchions with ropes (queue)
    rope = mat_basic('Rope', '#7A1E22', rough=0.6)
    posts = [(-3 + 1.2 * i, 0.6) for i in range(6)]
    for k, (x, y) in enumerate(posts):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.03, depth=0.95, location=L(x, y, 0.475)); p_ = bpy.context.active_object
        p_.name = f'Stanchion{k}'; link_to(p_, C); p_.data.materials.append(brass)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.16, depth=0.03, location=L(x, y, 0.015)); b_ = bpy.context.active_object
        b_.name = f'StanchionBase{k}'; link_to(b_, C); b_.data.materials.append(brass)
        if k < len(posts) - 1:
            cu = bpy.data.curves.new(f'RopeC{k}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.014
            sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
            for j, xx in enumerate((x, x + 1.2)):
                bp = sp.bezier_points[j]; bp.co = L(xx, y, 0.9); bp.handle_left_type = bp.handle_right_type = 'AUTO'
            sp.bezier_points[0].handle_right = L(x + 0.4, y, 0.72); sp.bezier_points[1].handle_left = L(x + 0.8, y, 0.72)
            sp.bezier_points[0].handle_right_type = sp.bezier_points[1].handle_left_type = 'FREE'
            ro = bpy.data.objects.new(f'Rope{k}', cu); C.objects.link(ro); cu.materials.append(rope)
    for aid, loc, rz, size in (('Chandelier_02', (0, 0, 3.0), 0, 1.4), ('CashRegister_01', (-1.2, 3.1, 1.15), 180, 0.4), ('CashRegister_01', (2.4, 3.1, 1.15), 180, 0.4),
                               ('WetFloorSign_01', (-4.5, -1.5, 0), 30, 0.65), ('potted_plant_01', (-5.4, 4.3, 0), 0, 1.4), ('potted_plant_01', (5.4, 4.3, 0), 0, 1.4),
                               ('security_camera_01', (-5.8, -4.8, 3.6), 45, 0.35), ('wall_clock', (3.2, 4.88, 3.0), 180, 0.5)):
        try:
            o = A.place(A.ph(aid, size=size, axis='z' if aid != 'wall_clock' else 'max'), C, L(*loc), (90 if aid == 'wall_clock' else 0, 0, rz), name='Bank_' + aid)
        except Exception as e: print('bank prop', aid, e)
    try: A.place(A.glb('atm', size=1.8, axis='z'), C, L(5.6, -2.0, 0), (0, 0, 90), name='BankATM')
    except Exception as e: print('atm', e)
    try: A.place(A.glb('cctv', size=0.3), C, L(-5.75, -4.75, 3.55), (0, 0, 45), name='BankCCTV')
    except Exception as e: print('cctv', e)
    # cash bundles + duffel (in-house): banded notes and a canvas bag
    note = mat_basic('Notes', '#7FA88A', rough=0.7); band = mat_basic('Band', '#E8DFC8', rough=0.6)
    BUNDLES = []
    for k in range(8):
        b = box(f'CashBundle{k}', L(-0.6 + (k % 4) * 0.17, 3.0 + (k // 4) * 0.09, 1.17), (0.156, 0.068, 0.03), note, C, 0.004)
        bd_ = box(f'CashBand{k}', L(-0.6 + (k % 4) * 0.17, 3.0 + (k // 4) * 0.09, 1.17), (0.03, 0.072, 0.034), band, C, 0.002); bd_.parent = b
        bd_.location = (0, 0, 0); BUNDLES.append(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.17, depth=0.6, location=L(0.0, 2.45, 0.2)); duf = bpy.context.active_object
    duf.name = 'Duffel'; duf.rotation_euler = (0, math.radians(90), 0); link_to(duf, C); duf.data.materials.append(mat_basic('Canvas', '#1F2326', rough=0.85))
    bevel_all(duf, 0.05, 4)
    for nm, e, loc in (('BankFill1', 300, (0, -1, 3.8)), ('BankFill2', 220, (-3, 2, 3.8)), ('BankFill3', 220, (3, 2, 3.8))):
        l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); C.objects.link(l); l.location = L(*loc); l.data.size = 2.5; l.data.energy = e
        l.data.color = srgb('#FFF1DE')
    return C, dict(bundles=BUNDLES, duffel=duf, cctv_mark=L(-4.6, -3.6, 3.3))
