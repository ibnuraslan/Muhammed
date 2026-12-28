"""SET R: rally plaza (S9 phone video). Daytime plaza: paving, stage with banners VOTE 9 / CITY FIRST, flag poles,
crowd marks (filled with baked posed extras by the film script). Local: stage at y=+8 facing -Y, crowd in y 0..6."""
import bpy, math, os, random
from mathutils import Vector
from hlib import coll, srgb, mat_basic, emit_mat, pbr, bevel_all, link_to
import assets as A
from set_office import box, img_mat, plane_uv, text_obj

R = random.Random(61)
def build(O, font_path, ui):
    C = coll('SET_RALLY')
    def L(x, y, z=0.0): return O + Vector((x, y, z))
    pave = pbr('PlazaPave', os.path.join(A.PH, 'concrete_pavement'), scale=0.35, coord='Object')
    box('Plaza', L(0, 4, -0.05), (40, 30, 0.1), pave, C, 0)
    box('Stage', L(0, 9.5, 0.5), (10, 3, 1.0), mat_basic('StageM', '#2A2D33', rough=0.6), C, 0.02)
    box('StageBack', L(0, 11, 2.6), (10, 0.3, 4.2), mat_basic('StageBackM', '#1D3F8A', rough=0.5), C, 0.02)
    ban = plane_uv('StageBanner', 8.0, 1.6, C); ban.location = L(0, 10.83, 3.2); ban.rotation_euler = (0, 0, 0)
    ban.data.materials.append(img_mat('StageBanner_m', ui['banner'], emit=0.3, rough=0.6))
    signm = mat_basic('SignBoard', '#F4F1EA', rough=0.7)
    SIGNS = []
    for k in range(14):
        x = R.uniform(-7, 7); y = R.uniform(1.0, 7.0)
        s = plane_uv(f'Placard{k}', 0.62, 0.42, C); s.location = L(x, y, 2.15 + R.uniform(-0.1, 0.15)); s.rotation_euler = (0, 0, math.radians(180 + R.uniform(-20, 20)))
        s.data.materials.append(img_mat(f'Placard{k}_m', ui['placard'][k % len(ui['placard'])], 0.0, 0.7))
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=0.8, location=s.location - Vector((0, 0, 0.55))); st = bpy.context.active_object
        st.name = f'PlacardStick{k}'; link_to(st, C); st.data.materials.append(mat_basic('Stick', '#9A7B55', rough=0.7))
        SIGNS.append(s)
    for x in (-12, -6, 6, 12):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.05, depth=7, location=L(x, 11.5, 3.5)); p_ = bpy.context.active_object
        p_.name = f'FlagPole{x}'; link_to(p_, C); p_.data.materials.append(mat_basic('Pole', '#C9CCD0', rough=0.3, metal=1.0))
        f_ = plane_uv(f'Flag{x}', 1.4, 0.9, C); f_.location = L(x + 0.72, 11.5, 6.4); f_.data.materials.append(mat_basic('FlagM', '#2B59C3' if x < 0 else '#E8E8E8', rough=0.8))
    try:
        tr = A.ph('tree_small_02', size=7, axis='z')
        for x, y in ((-16, 2), (-15, 9), (16, 3), (15, 10)): A.place(tr, C, L(x, y, 0), (0, 0, R.uniform(0, 360)), name=f'RallyTree{x}')
        lamp = A.ph('street_lamp_02', size=5, axis='z')
        for x in (-10, 10): A.place(lamp, C, L(x, -2, 0), (0, 0, 0), name=f'RallyLamp{x}')
    except Exception as e: print('rally prop', e)
    bd = plane_uv('RallyBackdrop', 60, 22, C); bd.location = L(0, 25, 8); bd.data.materials.append(img_mat('RallyBackdrop_m', ui['city_street'], emit=1.0, rough=1.0))
    bd.visible_shadow = False
    marks = [L(R.uniform(-8, 8), R.uniform(0.0, 7.5)) for _ in range(48)]
    return C, dict(signs=SIGNS, marks=marks)
