"""Kitchen interior at KX (S8) + truck backdrop. blender -b set2.blend --python 02c_kitchen.py -- ASSETS OUT.blend"""
import bpy, math, sys, os
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]; AS, OUT = a[0], a[1]
sc = bpy.context.scene; R_ = math.radians
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib_mat.py')).read())
KX = 600.0
C = bpy.data.collections['KITCHEN']
def box(name, c, s, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(KX+c[0], c[1], c[2])); o = bpy.context.object; o.name = name; o.scale = s
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    for u in list(o.users_collection): u.objects.unlink(o)
    C.objects.link(o); return o
M_WALL = pbr('k_wall', 'plaster', 0.6, tint='#38B6C6', coords='Object', sat=0.2)
M_FLOOR = pbr('k_floor', 'woodfloor', 0.6, coords='Object')
for l in list(M_FLOOR.node_tree.links):
    if l.to_socket.name in ('Normal', 'Roughness'): M_FLOOR.node_tree.links.remove(l)
M_FLOOR.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.35
M_WHITE = flat('k_trim', 'F4F1EA', 0.4)
M_CEIL = flat('k_ceil', 'F2F4F2', 0.7)
X0, X1, Y0, Y1, ZT = -2.6, 2.6, -3.0, 2.0, 2.7
box('K_floor', (0, (Y0+Y1)/2, -0.05), (X1-X0+0.4, Y1-Y0+0.4, 0.1), M_FLOOR)
box('K_ceil', (0, (Y0+Y1)/2, ZT+0.05), (X1-X0+0.4, Y1-Y0+0.4, 0.1), M_CEIL)
box('K_wallL', (X0-0.1, (Y0+Y1)/2, ZT/2), (0.2, Y1-Y0, ZT), M_WALL)
box('K_wallR', (X1+0.1, (Y0+Y1)/2, ZT/2), (0.2, Y1-Y0, ZT), M_WALL)
# back wall with a window opening (x -2.1..-0.5, z 0.8..2.3)
WX0, WX1, WZ0, WZ1 = -2.05, -0.75, 0.80, 2.30
box('K_back_a', ((X0+WX0)/2, Y1+0.1, ZT/2), (WX0-X0, 0.2, ZT), M_WALL)
box('K_back_b', ((WX1+X1)/2, Y1+0.1, ZT/2), (X1-WX1, 0.2, ZT), M_WALL)
box('K_back_c', ((WX0+WX1)/2, Y1+0.1, WZ0/2), (WX1-WX0, 0.2, WZ0), M_WALL)
box('K_back_d', ((WX0+WX1)/2, Y1+0.1, (WZ1+ZT)/2), (WX1-WX0, 0.2, ZT-WZ1), M_WALL)
for nm, c, s in (('K_wf_l', (WX0, Y1+0.02, (WZ0+WZ1)/2), (0.07, 0.24, WZ1-WZ0+0.1)), ('K_wf_r', (WX1, Y1+0.02, (WZ0+WZ1)/2), (0.07, 0.24, WZ1-WZ0+0.1)),
                 ('K_wf_b', ((WX0+WX1)/2, Y1-0.02, WZ0), (WX1-WX0+0.1, 0.32, 0.06)), ('K_wf_t', ((WX0+WX1)/2, Y1+0.02, WZ1), (WX1-WX0+0.1, 0.24, 0.07)),
                 ('K_wf_m', ((WX0+WX1)/2, Y1+0.05, (WZ0+WZ1)/2), (0.04, 0.05, WZ1-WZ0))):
    box(nm, c, s, M_WHITE)
box('K_skirting', (0, Y1-0.01, 0.05), (X1-X0, 0.03, 0.1), M_WHITE)
# outside: lawn, embankment wall + road deck + low parapet (the truck passes at y=+16)
M_G = bpy.data.materials['grass']; M_C = bpy.data.materials['concrete']; M_A = bpy.data.materials['asphalt_s']
box('K_out_lawn', (0, 13, -0.02), (80, 21, 0.04), M_G)
box('K_out_wall', (0, 12.5, 0.6), (80, 0.5, 1.2), M_C)
box('K_out_deck', (0, 18, 1.15), (80, 11, 0.1), M_A)
box('K_out_parapet', (0, 12.9, 1.4), (80, 0.3, 0.5), M_C)
# lights: warm pendant-style practical + soft fill (key on the face)
bpy.ops.object.light_add(type='AREA', location=(KX+0.6, -0.6, 2.55)); L1 = bpy.context.object; L1.name = 'K_key'
L1.data.energy = 220; L1.data.size = 1.6; L1.data.color = srgb('FFE3C2')
bpy.ops.object.light_add(type='AREA', location=(KX-1.2, -2.5, 1.8)); L2 = bpy.context.object; L2.name = 'K_fill'
L2.data.energy = 140; L2.data.size = 2.0; L2.data.color = srgb('FFF4E8'); L2.rotation_euler = (R_(70), 0, R_(-30))
for L in (L1, L2):
    for u in list(L.users_collection): u.objects.unlink(L)
    C.objects.link(L)
def inst(key, name, loc, rz=0, s=1.0):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections['P_'+key]
    e.location = (KX+loc[0], loc[1], loc[2]); e.rotation_euler = (0, 0, R_(rz)); e.scale = (s,)*3; C.objects.link(e); return e
TBL = (-1.40, 0.45)
t = inst('kitchen_table', 'K_table', (TBL[0], TBL[1], 0), 0, 0.76/0.85)
inst('chair', 'K_chair', (TBL[0]+0.15, TBL[1]+0.80, 0), 0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('KITCHEN_OK')
