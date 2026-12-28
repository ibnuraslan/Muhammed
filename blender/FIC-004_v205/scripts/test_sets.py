"""Build all sets and render layout stills.  blender -b --factory-startup --python test_sets.py -- UI_DIR OUT_DIR [only]"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector as V
from hlib import *
import assets as A, sets as S
a = sys.argv[sys.argv.index('--') + 1:]; UI, OUT = a[0], a[1]; ONLY = a[2].split(',') if len(a) > 2 else None
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'); BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'canary_wharf_2k.hdr')); w.node_tree.links.new(t.outputs[0], N['Background'].inputs[0])
O1, O2, O3, O4, O5 = V((0, 0, 0)), V((100, 0, 0)), V((0, 100, 0)), V((100, 100, 0)), V((200, 0, 0))
views = []
if not ONLY or 'clinic' in ONLY:
    S.clinic(O1, UI, FONT)
    views += [('c_lobby', O1 + V((-5.5, 1.5, 1.7)), O1 + V((-1, -1, 1.5)), 22), ('c_kiosk', O1 + V((-3.4, -0.6, 1.7)), O1 + V((-3.8, -3, 1.4)), 26),
              ('c_proc', O1 + V((-1.2, 0, 1.8)), O1 + V((3, 0, 1.1)), 24), ('c_proc2', O1 + V((5.8, 0.2, 2.0)), O1 + V((2.6, 0, 1.0)), 26)]
if not ONLY or 'hosp' in ONLY:
    S.hospital(O2, UI, FONT)
    views += [('h_wide', O2 + V((-2.6, -2.2, 1.8)), O2 + V((0, 0.4, 0.8)), 20), ('h_chair', O2 + V((0.6, 1.6, 1.4)), O2 + V((-0.6, -1.0, 0.8)), 26),
              ('h_star', O2 + V((-0.6, -1.0, 0.95)), O2 + V((-0.85, -0.42, 0.7)), 45)]
if not ONLY or 'street' in ONLY:
    S.street(O3, UI, FONT)
    views += [('s_cross', O3 + V((-9, -1.9, 1.3)), O3 + V((2, 0, 0.8)), 24), ('s_tower', O3 + V((12, 2, 1.6)), O3 + V((24, 8, 2.5)), 22),
              ('s_low', O3 + V((2.0, -2.6, 0.25)), O3 + V((0.4, -1.4, 0.1)), 30)]
if not ONLY or 'pent' in ONLY:
    S.penthouse(O4, UI, FONT, BRAND)
    views += [('p_door', O4 + V((0.3, 3.3, 1.5)), O4 + V((0.3, -3, 1.6)), 22), ('p_win', O4 + V((-0.5, -3.2, 1.6)), O4 + V((0.4, 2.5, 1.1)), 24)]
if not ONLY or 'dream' in ONLY:
    D = S.dream(O5, UI, FONT)[1]
    for k, n in enumerate(('panel_cash', 'panel_will', 'panel_shop', 'panel_mem')):
        D[n].location = O5 + V((1.8 * math.cos(k * 1.2 - 1.8), 1.8 * math.sin(k * 1.2 - 1.8), 1.5))
        D[n].rotation_euler = (0, 0, k * 1.2 - 1.8 + math.pi / 2)
    views += [('d_wide', O5 + V((-3.5, -3.5, 1.8)), O5 + V((0, 0, 1.3)), 22)]
A.hide_lib()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
r = sc.render; r.resolution_x, r.resolution_y = 270, 480; sc.cycles.samples = 10; sc.cycles.use_denoising = True
for n, loc, tg, lens in views:
    cam.location = loc; cam.rotation_euler = (V(tg) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    r.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
for o in bpy.data.objects:
    if o.name.startswith(('SrcChair', 'RcpChair', 'BedsideChair', 'VictorChair', 'HospBed', 'CroweCar', 'Backpack')) and o.type == 'MESH':
        print('BBOX', o.name, tuple(round(v, 2) for v in o.location), tuple(round(v, 2) for v in o.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'sets.blend'))
