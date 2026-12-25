"""SET A: lived-in apartment at night, lit bright with warm practicals (S8-S10). Local frame: room x in [-3, 3],
y in [-2.4, 2.6], ceiling 2.7. Window (with exterior brick face + sill) in the y=-2.4 wall at x in [-1.0, 1.0].
Couch against the window wall facing +Y? No: couch faces the window side wall... Layout: couch at y=1.2 facing -Y,
coffee table at y=0.35 with the laptop facing the couch; window behind the coffee table (camera pushes in through it)."""
import bpy, bmesh, math, os, random
from mathutils import Vector
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A
from set_office import box, glass_mat, img_mat, plane_uv, screen

R = random.Random(41)
ZC = 2.7
def build(O, ui):
    C = coll('SET_APT')
    def L(x, y, z=0.0): return O + Vector((x, y, z))
    floor = pbr('AptFloor', os.path.join(A.PH, 'laminate_floor_02'), scale=0.6, coord='Object', rough_mul=1.1)
    wallm = pbr('AptWall', os.path.join(A.PH, 'painted_plaster_wall'), scale=0.6, coord='Object', tint='#3F6E72', tint_fac=0.75)
    brick_in = pbr('AptBrick', os.path.join(A.PH, 'painted_brick'), scale=0.6, coord='Object', tint='#E7E1D8', tint_fac=0.3)
    brick_out = pbr('AptBrickOut', os.path.join(A.PH, 'brick_wall_02'), scale=0.45, coord='Object')
    box('AptFloor', L(0, 0.1, -0.05), (6.4, 5.4, 0.1), floor, C, 0)
    box('AptCeil', L(0, 0.1, ZC + 0.05), (6.4, 5.4, 0.1), mat_basic('AptCeilM', '#E9E4DC', rough=0.8), C, 0)
    box('AptWallBack', L(0, 2.7, ZC / 2), (6.4, 0.2, ZC), wallm, C, 0)
    box('AptWallL', L(-3.1, 0.1, ZC / 2), (0.2, 5.4, ZC), brick_in, C, 0)
    box('AptWallR', L(3.1, 0.1, ZC / 2), (0.2, 5.4, ZC), wallm, C, 0)
    # window wall y=-2.4 with an opening x[-1,1], z[0.8,2.3]; exterior brick skin 0.25 m thick
    for nm, cx, w in (('a', -2.05, 2.1), ('b', 2.05, 2.1)):
        box(f'AptWin{nm}', L(cx, -2.5, ZC / 2), (w, 0.25, ZC), wallm, C, 0)
        box(f'AptWinOut{nm}', L(cx * 1.0, -2.65, ZC / 2), (w + 0.0, 0.05, ZC + 1.2), brick_out, C, 0)
    box('AptWinLow', L(0, -2.5, 0.4), (2.0, 0.25, 0.8), wallm, C, 0); box('AptWinLowOut', L(0, -2.65, 0.1), (2.0, 0.05, 1.8), brick_out, C, 0)
    box('AptWinTop', L(0, -2.5, 2.5), (2.0, 0.25, 0.4), wallm, C, 0); box('AptWinTopOut', L(0, -2.65, 2.9), (2.0, 0.05, 1.2), brick_out, C, 0)
    frame = mat_basic('WinFrame', '#F1EEE8', rough=0.4)
    for nm, loc, sz in (('L', (-1.0, -2.55, 1.55), (0.06, 0.1, 1.5)), ('R', (1.0, -2.55, 1.55), (0.06, 0.1, 1.5)), ('M', (0, -2.55, 1.55), (0.05, 0.1, 1.5)),
                        ('B', (0, -2.55, 0.82), (2.06, 0.12, 0.06)), ('T', (0, -2.55, 2.28), (2.06, 0.1, 0.06))):
        box(f'WinFrame{nm}', L(*loc), sz, frame, C, 0.004)
    pane = box('AptPane', L(0, -2.55, 1.55), (2.0, 0.01, 1.45), glass_mat('AptGlass', '#EEF5F6', 0.01), C, 0); pane.visible_shadow = False
    box('AptSillOut', L(0, -2.78, 0.78), (2.2, 0.3, 0.05), mat_basic('Stone', '#BDB7AE', rough=0.6), C, 0.01)
    # outside: the evening city backdrop behind the camera's start, and a lit facade across the street
    bd = plane_uv('AptCity', 30, 14, C); bd.location = L(0, 2.65 - 0.01, 5) ; bd.hide_render = True   # (unused: interior wall)
    out = plane_uv('AptCityOut', 34, 16, C); out.location = L(0, -26, 4); out.rotation_euler = (0, 0, math.radians(180))
    out.data.materials.append(img_mat('AptCityOut_m', ui['city_evening'], emit=1.2, rough=1.0)); out.visible_shadow = False
    # ---------------- furniture & props (≥25)
    P = []
    def ph(aid, size, loc, rz=0, axis='max', rx=0):
        try: P.append(A.place(A.ph(aid, size=size, axis=axis), C, L(*loc), (rx, 0, rz), name='Apt_' + aid)); return P[-1]
        except Exception as e: print('apt prop', aid, e)
    ph('sofa_02', 2.1, (0, 1.55, 0), 0)
    ph('throw_pillows_01', 0.5, (-0.6, 1.55, 0.45), 190); ph('throw_pillows_01', 0.5, (0.7, 1.55, 0.45), 160)
    ph('modern_coffee_table_02', 1.1, (0, 0.35, 0), 0)
    ph('wooden_bookshelf_worn', 1.9, (-2.75, 1.8, 0), 90, axis='z')
    for k in range(4): ph('decorative_book_set_01', 0.35, (-2.8, 1.5 + 0.2 * k, 0.35 + 0.42 * k), 90 + R.uniform(-10, 10))
    ph('book_encyclopedia_set_01', 0.4, (-2.8, 2.2, 1.2), 90)
    ph('side_table_01', 0.5, (1.35, 1.6, 0), 0, axis='z')
    ph('desk_lamp_arm_01', 0.5, (1.35, 1.6, 0.52), 200)
    ph('modern_ceiling_lamp_01', 0.6, (0, 0.6, ZC - 0.6), 0)
    ph('television_02', 1.1, (2.95, 0.2, 1.15), -90)
    ph('potted_plant_02', 1.0, (-2.3, -1.9, 0), 0, axis='z'); ph('potted_plant_01', 1.2, (2.5, 2.2, 0), 40, axis='z')
    ph('hanging_picture_frame_01', 0.7, (0.0, 2.58, 1.65), 180, rx=90)   # fancy frame removed: seen edge-on it ran through his head like a rod
    ph('standing_picture_frame_01', 0.2, (-2.8, 1.9, 1.62), 90)
    ph('ceramic_vase_03', 0.3, (-2.8, 1.3, 1.25), 0)
    ph('alarm_clock_01', 0.12, (1.3, 1.5, 0.55), 210)
    ph('wall_clock', 0.35, (3.0, 1.8, 1.9), -90, rx=90)
    ph('tea_set_01', 0.3, (-0.35, 0.3, 0.42), 10)
    ph('vintage_electric_kettle', 0.25, (2.5, -1.6, 0.92), 30)
    ph('round_spectacles', 0.14, (0.35, 0.25, 0.42), 70)
    box('KitchenCounter', L(2.4, -1.6, 0.45), (1.2, 0.6, 0.9), mat_basic('CounterWood', '#6E4B32', rough=0.5), C, 0.01)
    box('CounterTop', L(2.4, -1.6, 0.915), (1.24, 0.64, 0.03), mat_basic('CounterTopM', '#DAD6CF', rough=0.3), C, 0.005)
    rug = pbr('AptRug', os.path.join(A.PH, 'wool_boucle'), scale=2.0, tint='#B0704A', tint_fac=0.6, coord='Object')
    box('AptRugM', L(0, 0.6, 0.006), (2.8, 2.0, 0.012), rug, C, 0.004)
    try: P.append(A.place(A.glb('pothos', size=0.6, axis='z'), C, L(-2.8, 1.0, 1.62), (0, 0, 0), name='Apt_pothos'))
    except Exception as e: print(e)
    # laptop (Sketchfab) on the coffee table, screen toward the couch (+Y); its screen gets an emissive UI plane
    lap = None
    try:
        lap = A.place(A.glb('laptop', size=0.36, axis='max'), C, L(0, 0.32, 0.42), (0, 0, 180), name='Laptop')
    except Exception as e: print('laptop', e)
    lscr = plane_uv('LaptopScreen', 0.30, 0.19, C); lscr.location = L(0, 0.22, 0.56); lscr.rotation_euler = (math.radians(-10), 0, math.radians(180))
    lscr.data.materials.append(img_mat('LaptopScreen_m', ui['laptop0'], emit=2.2, rough=0.1))
    # string lights along the brick wall (warm bulbs)
    bulb = emit_mat('StringBulb', '#FFC27A', 25.0)
    for k in range(26):
        t = k / 25.0; x = -2.95; y = -2.0 + 4.4 * t; z = 2.35 - 0.18 * math.sin(t * math.pi * 3) ** 2
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, segments=10, ring_count=6, location=L(x + 0.04, y, z)); b_ = bpy.context.active_object
        b_.name = f'StringBulb{k}'; link_to(b_, C); b_.data.materials.append(bulb)
    # lights: warm practicals, screen glow, cool window fill
    def area(nm, loc, e, size, col, tgt):
        l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); C.objects.link(l); l.location = L(*loc); l.data.energy = e; l.data.size = size
        l.data.color = srgb(col); l.rotation_euler = (L(*tgt) - L(*loc)).to_track_quat('-Z', 'Y').to_euler(); return l
    area('AptLampWarm', (1.3, 1.5, 1.2), 70, 0.4, '#FFC688', (0.2, 0.8, 0.8))
    area('AptCeiling', (0, 0.6, ZC - 0.1), 180, 1.4, '#FFE2BE', (0, 0.6, 0))
    area('AptKey', (-1.2, -1.0, 1.7), 90, 0.8, '#FFD9AE', (0, 1.2, 1.0))
    area('AptStrings', (-2.6, 0.2, 2.2), 60, 2.0, '#FFB46E', (0, 0.2, 0.8))
    scr = area('LaptopGlow', (0, 0.2, 0.62), 6, 0.25, '#BFE2FF', (0, 1.3, 1.0))
    area('AptWindowFill', (0, -2.2, 1.6), 50, 1.6, '#7FA9E0', (0, 1.0, 1.0))
    return C, dict(laptop=lap, lscreen=lscr, pane=pane, glow=scr)
