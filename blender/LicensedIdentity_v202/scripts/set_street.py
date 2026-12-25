"""SET S: one busy city block (S3-S7). Local frame: street along X; road y in [-4, 4]; north sidewalk y in [4, 7.5]
(LEAD walks along it, +X), building line at y = 7.5. South side mirrored (facades at y = -7.5).
Billboard on the north roofline above x = 0. Arcade window at x = 10 (north), cafe terrace at x = 18..22 (north)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A
from set_office import box, glass_mat, img_mat, plane_uv, screen

R = random.Random(31)
def build(O, ui):
    C = coll('SET_STREET')
    def L(x, y, z=0.0): return O + Vector((x, y, z))
    asph = pbr('Asphalt', os.path.join(A.PH, 'clean_asphalt'), scale=0.25, coord='Object', rough_mul=1.0)
    pave = pbr('Pavement', os.path.join(A.PH, 'concrete_pavement'), scale=0.5, coord='Object')
    curb = pbr('Curb', os.path.join(A.PH, 'granite_tile'), scale=1.0, coord='Object', tint='#B9B6B0', tint_fac=0.4)
    box('Road', L(10, 0, -0.05), (120, 8, 0.1), asph, C, 0)
    for sg in (1, -1):
        box(f'Sidewalk{sg}', L(10, sg * 5.75, 0.06), (120, 3.5, 0.12), pave, C, 0)
        box(f'Curb{sg}', L(10, sg * 4.05, 0.06), (120, 0.15, 0.14), curb, C, 0.01)
    # lane paint
    paint = mat_basic('LanePaint', '#E9E6DA', rough=0.6)
    for i in range(30): box(f'Dash{i}', L(-48 + i * 4, 0, 0.003), (2.0, 0.14, 0.006), paint, C, 0)
    for i in range(10): box(f'Zebra{i}', L(28, -3.4 + i * 0.76, 0.003), (3.0, 0.42, 0.006), paint, C, 0)
    # ---------------- facades (north = building line y=7.5 facing -Y; south y=-7.5 facing +Y)
    fac = []
    for nm, h in (('facade_brno', 16), ('facade_berlin', 14), ('facade_scan', 13)):
        try: fac.append(A.glb(nm, size=h, axis='z', decimate=90000))
        except Exception as e: print('facade', nm, e)
    try: fac.append(A.ph('modular_urban_apartments_facade', size=15, axis='z'))
    except Exception as e: print('ph facade', e)
    wall = pbr('Brick', os.path.join(A.PH, 'brick_wall_02'), scale=0.5, coord='Object')
    plaster = pbr('Plaster', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.5, coord='Object', tint='#D7C9B0', tint_fac=0.5)
    def facade_row(side, x0, x1):
        x = x0; k = 0
        while x < x1:
            src = fac[k % len(fac)] if fac else None
            if src:
                rz = (180 if side > 0 else 0) + (90 if src.dimensions.y > src.dimensions.x else 0)
                o = A.place(src, C, L(0, 0, 0), (0, 0, rz), name=f'Facade{side}_{k}')
                bpy.context.view_layer.update()
                pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
                mnx = min(p.x for p in pts); mxx = max(p.x for p in pts); w = mxx - mnx
                mny = min(p.y for p in pts); mxy = max(p.y for p in pts)
                o.location.x += (O.x + x) - mnx
                o.location.y += ((O.y + 7.6) - mny) if side > 0 else ((O.y - 7.6) - mxy)
                x += w + 0.05
            else:
                x += 10
            k += 1
        box(f'Backing{side}_{x0}', L((x0 + x) / 2, side * 14.0, 9), (x - x0 + 2, 3.5, 18), wall, C, 0)
    facade_row(1, -40, 6.0); facade_row(1, 14.0, 60); facade_row(-1, -40, 60)
    # in-house brick building around the arcade (x 6..14): front wall with the shop opening x 8..12, z 0..3.4
    bw = brick_m = wall
    box('ArcadeBldgL', L(7.0, 7.7, 7.0), (2.0, 0.3, 14.0), bw, C, 0); box('ArcadeBldgR', L(13.0, 7.7, 7.0), (2.0, 0.3, 14.0), bw, C, 0)
    box('ArcadeBldgTop', L(10.0, 7.7, 8.7), (4.0, 0.3, 10.6), bw, C, 0)
    for k_, zz in enumerate((5.2, 8.4, 11.6)):
        for xx in (8.2, 10.0, 11.8):
            box(f'ArcadeBldgWin{k_}{xx}', L(xx, 7.54, zz), (1.0, 0.04, 1.5), glass_mat('UpperWin', '#9FB6C2', 0.05), C, 0)
            box(f'ArcadeBldgSill{k_}{xx}', L(xx, 7.5, zz - 0.8), (1.15, 0.12, 0.08), mat_basic('Sill', '#CFC8BC', rough=0.6), C, 0.005)
    box('ArcadeSideL', L(8.0, 9.2, 1.7), (0.15, 3.2, 3.4), mat_basic('ArcadeWallS', '#1B1030', rough=0.7), C, 0)
    box('ArcadeSideR', L(12.0, 9.2, 1.7), (0.15, 3.2, 3.4), mat_basic('ArcadeWallS2', '#1B1030', rough=0.7), C, 0)
    # ---------------- storefronts at ground level (north side), x = -8, 0, 10 (arcade), 18 (cafe)
    sf = []
    for nm in ('storefront', 'storefront_haight'):
        try: sf.append(A.glb(nm, size=4.2, axis='z', decimate=80000))
        except Exception as e: print('storefront', nm, e)
    for k, x in enumerate((-14, -6, 26, 34)):
        if sf:
            o = A.place(sf[k % len(sf)], C, L(x, 0, 0.12), (0, 0, 180), name=f'Shop{k}'); bpy.context.view_layer.update()
            mny = min((o.matrix_world @ Vector(c)).y for c in o.bound_box); o.location.y += (O.y + 7.45) - mny
    # arcade window (in-house shopfront: black frame, big glass, cabinets inside, neon)
    blk = mat_basic('ShopFrame', '#141516', rough=0.35, metal=0.5)
    box('ArcadeFrameL', L(8.0, 7.3, 1.7), (0.18, 0.3, 3.4), blk, C, 0.01); box('ArcadeFrameR', L(12.0, 7.3, 1.7), (0.18, 0.3, 3.4), blk, C, 0.01)
    box('ArcadeFrameT', L(10.0, 7.3, 3.3), (4.2, 0.3, 0.4), blk, C, 0.01); box('ArcadeSill', L(10.0, 7.3, 0.35), (4.2, 0.35, 0.5), blk, C, 0.01)
    ag = box('ArcadeGlass', L(10.0, 7.25, 1.8), (3.8, 0.015, 2.5), glass_mat('ShopGlass', '#E8F2F4', 0.01), C, 0); ag.visible_shadow = False; ag.visible_camera = False   # seen from inside at a steep angle it mirrored the dark arcade as a black arc
    box('ArcadeInterior', L(10.0, 10.5, 1.7), (4.2, 0.2, 3.4), mat_basic('ArcadeWall', '#1B1030', rough=0.7), C, 0)
    box('ArcadeFloor', L(10.0, 8.9, 0.1), (4.2, 3.2, 0.05), mat_basic('ArcadeCarpet', '#24123A', rough=0.95), C, 0)
    box('ArcadeCeil', L(10.0, 8.9, 3.4), (4.2, 3.2, 0.05), blk, C, 0)
    try:
        ac = A.glb('arcade', size=1.85, axis='z')
        for k, x in enumerate((8.7, 10.0, 11.3)): A.place(ac, C, L(x, 9.9, 0.12), (0, 0, 180 + R.uniform(-6, 6)), name=f'Cabinet{k}')
    except Exception as e: print('arcade', e)
    game = screen('GameScreen', L(10.0, 8.1, 1.65), 0, 1.3, 0.73, ui['game'], C, emit=3.5)
    neon = emit_mat('ArcadeNeon', '#FF3AC8', 12.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.02, location=L(9.0, 7.6, 2.75)); n_ = bpy.context.active_object; n_.name = 'ArcadeNeonRing'
    n_.rotation_euler = (math.radians(90), 0, 0); link_to(n_, C); n_.data.materials.append(neon)
    al = bpy.data.objects.new('ArcadeLight', bpy.data.lights.new('ArcadeLight', 'AREA')); C.objects.link(al); al.location = L(10, 9.0, 3.2)
    al.data.size = 2.5; al.data.energy = 140; al.data.color = srgb('#B98CFF'); al.rotation_euler = (0, 0, 0)
    # cafe terrace x 17..23 (tables, chairs, parasols, planters)
    try:
        tset = A.ph('outdoor_table_chair_set_01', size=1.6)
        for k, x in enumerate((17.5, 22.5)): A.place(tset, C, L(x, 5.9, 0.12), (0, 0, R.uniform(-20, 20)), name=f'CafeSet{k}')
        parts = A.ph('outdoor_table_chair_set_01', join=False)
        for p_ in parts:
            o_ = p_.copy(); o_.data = p_.data; C.objects.link(o_); o_.hide_render = False; o_.hide_viewport = False
            o_.matrix_world = Matrix.Translation(L(20.0, 5.9, 0.12)) @ Matrix.Scale(0.94, 4) @ p_.matrix_world
            o_.name = 'Cafe_' + p_.name.split('_')[-2] + p_.name.split('_')[-1]
    except Exception as e: print('cafe', e)
    can = mat_basic('Parasol', '#E7E1D3', rough=0.8); pole = mat_basic('ParasolPole', '#2A2A2A', rough=0.4, metal=0.6)
    for k, x in enumerate((17.5, 22.5)):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.4, radius2=0.05, depth=0.45, location=L(x, 5.9, 2.45)); pc = bpy.context.active_object
        pc.name = f'ParasolCanopy{k}'; link_to(pc, C); pc.data.materials.append(can); bevel_all(pc, 0.01)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.025, depth=2.3, location=L(x, 5.9, 1.27)); pp = bpy.context.active_object
        pp.name = f'ParasolPole{k}'; link_to(pp, C); pp.data.materials.append(pole)
    try:
        cups = A.ph('tea_set_01', size=0.35)
        A.place(cups, C, L(20.0, 5.9, 0.12 + 0.74), (0, 0, 30), name='CafeCups')
    except Exception as e: print('cups', e)
    # ---------------- billboard on the north roofline above x = 0..9 (faces -Y)
    steel_ = mat_basic('BillboardSteel', '#3A3D42', rough=0.45, metal=0.8)
    box('BillboardFrame', L(4.0, 7.0, 19.0), (9.4, 0.25, 4.9), steel_, C, 0.02)
    for xx in (1.2, 6.8):
        box(f'BillboardStrut{xx}', L(xx, 7.3, 16.0), (0.22, 0.22, 3.2), steel_, C, 0.01)
    box('BillboardWalk', L(4.0, 6.7, 16.45), (9.2, 0.7, 0.08), steel_, C, 0.01)
    bb_face = plane_uv('BillboardFace', 9.0, 4.5, C); bb_face.location = L(4.0, 6.86, 19.0); bb_face.rotation_euler = (0, 0, 0)
    bb_face.data.materials.append(img_mat('BillboardFace_m', ui['billboard'], emit=0.35, rough=0.75))
    # ---------------- street furniture
    for aid, xs, y, size, rz in (('street_lamp_01', (-16, -2, 12, 30, 44), 4.45, 5.5, 90), ('fire_hydrant', (6, 24), 4.5, 0.75, 0),
                                ('metal_trash_can', (-9, 15, 31), 4.6, 0.95, 0), ('utility_box_01', (-20, 40), 7.0, 1.3, 180),
                                ('planter_box_01', (-4, 14.5, 25), 7.0, 0.8, 0), ('modular_street_seating', (36,), 6.6, 0.9, 180),
                                ('water_manhole_cover', (3, 21), -1.5, 0.8, 0), ('exterior_aircon_unit', (-12, 9, 30), 7.3, 0.8, 180)):
        try:
            src = A.ph(aid, size=size, axis='z' if aid not in ('water_manhole_cover',) else 'max')
            for x in xs:
                z = 0.12 if y > 4 else 0.0
                if aid == 'exterior_aircon_unit': z = 4.2
                A.place(src, C, L(x, y, z), (0, 0, rz), name=f'Street_{aid}_{x}')
                A.place(src, C, L(x + 7, -y, z), (0, 0, rz + 180), name=f'StreetS_{aid}_{x}')
        except Exception as e: print('street prop', aid, e)
    try:
        tr = A.ph('tree_small_02', size=6.5, axis='z')
        for x in (-11, 5.5, 16, 38): A.place(tr, C, L(x, 4.9, 0.12), (0, 0, R.uniform(0, 360)), name=f'Tree{x}')
        for x in (-3, 13, 29): A.place(tr, C, L(x, -4.9, 0.12), (0, 0, R.uniform(0, 360)), name=f'TreeS{x}')
    except Exception as e: print('tree', e)
    # ---------------- parked cars (south curb + north curb gaps)
    cars = []
    for nm, ln in (('volvo', 4.8), ('oldsmobile', 5.3), ('vaz', 4.2)):
        try: cars.append(A.glb(nm, size=ln, axis='max', decimate=70000))
        except Exception as e: print('car', nm, e)
    parked = []
    for k, x in enumerate((-22, -15, -8.5, 7, 14, 33, 40)):
        if cars: parked.append(A.place(cars[k % len(cars)], C, L(x, -2.9, 0), (0, 0, 0 if k % 2 else 180), name=f'Parked{k}'))
    for k, x in enumerate((-19, 30)):
        if cars: parked.append(A.place(cars[(k + 1) % len(cars)], C, L(x, 2.9, 0), (0, 0, 180), name=f'ParkedN{k}'))
    mover = A.place(cars[0], C, L(-40, -1.2, 0), (0, 0, 0), name='MovingCar') if cars else None
    # ---------------- sky + far backdrops
    for k, (x, rz) in enumerate(((75, -90), (-55, 90))):
        bd = plane_uv(f'StreetBackdrop{k}', 30, 16, C); bd.location = L(x, 0, 7.5); bd.rotation_euler = (0, 0, math.radians(rz))
        bd.data.materials.append(img_mat(f'StreetBackdrop{k}_m', ui['city_street'], emit=1.0, rough=1.0)); bd.visible_shadow = False
    sun = bpy.data.objects.new('StreetSun', bpy.data.lights.new('StreetSun', 'SUN')); C.objects.link(sun)
    sun.data.energy = 4.0; sun.data.angle = math.radians(1.5); sun.data.color = srgb('#FFF0DA')
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))
    return C, dict(sun=sun, mover=mover, game=game, billboard=bb_face, parked=parked)
