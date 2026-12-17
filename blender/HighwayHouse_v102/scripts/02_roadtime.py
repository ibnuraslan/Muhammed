"""Road build timeline, day/night, cutaway keys.  blender -b set.blend --python 02_roadtime.py -- OUT.blend"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
R = {o.name: o for o in bpy.data.objects if o.name.startswith('RD_')}
CL = {o.name[3:]: o for o in bpy.data.objects if o.name.startswith('CL_')}
LEN = {k: curve_length(o) for k, o in CL.items()}
print('LEN', {k: round(v, 1) for k, v in LEN.items()})

# reversed BR2 centreline for the crew coming down from the north junction
br2 = CL['BR2']; pts = [p.co.copy() for p in br2.data.splines[0].points][::-1]
cu = bpy.data.curves.new('CL_BR2R', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for i, p in enumerate(pts): sp.points[i].co = p
o = bpy.data.objects.new('CL_BR2R', cu); br2.users_collection[0].objects.link(o); o.hide_render = True; CL['BR2R'] = o
LEN['BR2R'] = LEN['BR2']
brg = CL['BRG']; pts = [p.co.copy() for p in brg.data.splines[0].points][::-1]
cu = bpy.data.curves.new('CL_BRGR', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for i, p in enumerate(pts): sp.points[i].co = p
o = bpy.data.objects.new('CL_BRGR', cu); brg.users_collection[0].objects.link(o); o.hide_render = True

def ts_p(y):  # trunk south: y from -460 to -74
    return (y + 460) / 386.0

# key lists (frame, progress)
K = {
    ('TS', 'EMB'):  [(1, ts_p(-80)), (174, ts_p(-76)), (640, ts_p(-76)), (662, 1.0)],
    ('TS', 'DECK'): [(1, ts_p(-100)), (174, ts_p(-92)), (640, ts_p(-92)), (690, 1.0)],
    ('BL', 'EMB'):  [(1, 0.0), (662, 0.0), (700, 0.5), (790, 1.0)],
    ('BL', 'DECK'): [(1, 0.0), (690, 0.0), (725, 0.5), (805, 1.0)],
    ('BR1', 'EMB'): [(1, 0.0), (662, 0.0), (705, 1.0)],
    ('BR1', 'DECK'): [(1, 0.0), (690, 0.0), (735, 1.0)],
    ('TN', 'EMB'):  [(1, 0.0), (905, 0.0), (1200, 1.0)],
    ('TN', 'DECK'): [(1, 0.0), (910, 0.0), (1205, 1.0)],
}
for (k, part), keys in K.items():
    ob = R[f'RD_{k}_{part}']
    for f, p in keys:
        road_key(ob, f, p, 'BEZIER' if 600 < f < 1300 else 'LINEAR')
    # S1 crawl stays linear; time-lapse parts ease
# BR2 and the tunnel gap BRG build backwards from the north junction: Start 1 -> 0 (crew 1 after BL)
for nm, part, keys in (('BR2', 'EMB', [(1, 1.0), (790, 1.0), (850, 0.0)]), ('BR2', 'DECK', [(1, 1.0), (805, 1.0), (866, 0.0)]),
                       ('BRG', 'EMB', [(1, 1.0), (1030, 1.0), (1050, 0.0)]), ('BRG', 'DECK', [(1, 1.0), (1045, 1.0), (1065, 0.0)])):
    ob = R[f'RD_{nm}_{part}']
    for f, s_ in keys:
        gn_key(ob, 'Start', f, s_)

# cutaway: cutter (box size 40 x 70 x 15, centre x=28) front face sweeps from y=-40 to y=-0.75 during f902-932;
# parked far away outside 902-1150
cut = bpy.data.objects['Cutter']
def cut_front(f, yfront, interp='BEZIER'):
    cut.location = (28.0, yfront - 35.0, 4.5); cut.keyframe_insert('location', frame=f)
cut_front(1, -400); cut_front(901, -400)
cut_front(902, -40.0); cut_front(932, -0.75); cut_front(1189, -0.75); cut_front(1190, -400)
for fc in iter_fcurves(cut.animation_data.action):
    for kp in fc.keyframe_points:
        f = int(round(kp.co.x)); kp.interpolation = 'BEZIER' if f == 902 else 'CONSTANT'
for ob in R.values():
    if any(s in ob.name for s in ('BR1', 'BRG')):
        gn_key(ob, 'Cut', 1, False); gn_key(ob, 'Cut', 902, True); gn_key(ob, 'Cut', 1190, False)
        for fc in iter_fcurves(ob.animation_data.action):
            if 'Socket' in fc.data_path:
                pass

# embankment slopes grass over during the S5-S6 time-lapse (landscaping)
em = bpy.data.materials['MAT_embank']; gv = em.node_tree.nodes['GRASS']
for f, v in ((1, 0.0), (790, 0.0), (900, 1.0)):
    gv.outputs[0].default_value = v; gv.outputs[0].keyframe_insert('default_value', frame=f)
# day/night: NIGHT value in world 1578->1630 up, 1890->1935 down
w = sc.world; nv = w.node_tree.nodes['NIGHT']
def nk(f, v):
    nv.outputs[0].default_value = v; nv.outputs[0].keyframe_insert('default_value', frame=f)
for f, v in ((1, 0), (1578, 0), (1630, 1), (1890, 1), (1935, 0)): nk(f, v)
fill = w.node_tree.nodes[w['fill_node']]
def fk(f, v, col):
    fill.inputs['Strength'].default_value = v; fill.inputs['Strength'].keyframe_insert('default_value', frame=f)
    fill.inputs['Color'].default_value = (*srgb(col), 1); fill.inputs['Color'].keyframe_insert('default_value', frame=f)
for f, v, c in ((1, 0.65, 'BFE6FF'), (1578, 0.65, 'BFE6FF'), (1630, 0.4, '5C8FD6'), (1890, 0.4, '5C8FD6'), (1935, 0.65, 'BFE6FF')): fk(f, v, c)
sun = bpy.data.objects['Sun']
def sk(f, e, col):
    sun.data.energy = e; sun.data.keyframe_insert('energy', frame=f)
    sun.data.color = srgb(col); sun.data.keyframe_insert('color', frame=f)
for f, e, c in ((1, 4.0, 'FFF1DC'), (1578, 4.0, 'FFF1DC'), (1630, 0.6, '9FC4FF'), (1890, 0.6, '9FC4FF'), (1935, 4.0, 'FFF1DC')): sk(f, e, c)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('ROADTIME_OK')
