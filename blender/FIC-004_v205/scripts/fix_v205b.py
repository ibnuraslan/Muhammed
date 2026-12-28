"""FIC-004 v205, director full audit of v204 (run after fix_v205.py, before review/cam_patch14.json):
 - the platform: the ring torus is removed and the pad is a plain brushed-metal platform (no rings);
 - 65 mm medium close-ups for 'then he recognizes one memory' (f1659-1703) and 'the wealthy man who paid for' (f2015-2095);
 - the remaining light pulses at f1540 and f2152 are removed (only the impact flash at the cut to the plate stays);
 - SECOND visible in his extraction chair from f719 (the 'it must be transferred' shot is now on him);
 - the CROWE 1 car drives in along the lane, headlights on, and reaches the girl at the cut (no impact shown).
Prints the frames where the platform pad / ring are in view.  blender -b in.blend --python fix_v205b.py -- OUT.blend"""
import bpy, sys, os, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import iter_fcurves
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; OB = bpy.data.objects; cam = OB['FilmCam']; cd = cam.data

def fcs(idb):
    ad = idb.animation_data
    return list(iter_fcurves(ad.action)) if ad and ad.action else []
def clear_keys(idb, a, b, paths=None):
    for fc in fcs(idb):
        if paths and not any(p in fc.data_path for p in paths): continue
        for k in [k for k in fc.keyframe_points if a - 0.5 <= k.co.x <= b + 0.5][::-1]: fc.keyframe_points.remove(k)
        fc.update()
def const(idb, paths):
    for fc in fcs(idb):
        if any(p in fc.data_path for p in paths):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def set_hidden(o, a, b, hidden=True):
    sc.frame_set(a - 1); before = o.hide_render; sc.frame_set(b + 1); after = o.hide_render
    clear_keys(o, a - 1, b + 1, ('hide_render', 'hide_viewport'))
    for f, h in ((a - 1, before), (a, hidden), (b, hidden), (b + 1, after)):
        o.hide_render = h; o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    const(o, ('hide_render', 'hide_viewport'))
def seen_ranges(objs):
    seen = []
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        for o in objs:
            if o.hide_render: continue
            pts = [w2c(sc, cam, o.matrix_world @ V(c)) for c in o.bound_box]
            if any(p.z > 0 for p in pts) and max(p.x for p in pts) > 0 and min(p.x for p in pts) < 1 and max(p.y for p in pts) > 0 and min(p.y for p in pts) < 1:
                seen.append(f); break
    rng = []
    for f in seen:
        if rng and f - rng[-1][1] <= 2: rng[-1][1] = f
        else: rng.append([f, f])
    return rng

# ---- platform: no ring, plain brushed metal pad
print('PAD_SEEN', seen_ranges([OB['FloorRing'], OB['RingDisc']]))
bpy.data.objects.remove(OB['FloorRing'])
pd = bpy.data.materials['RingDiscM'].node_tree.nodes['Principled BSDF']
pd.inputs['Base Color'].default_value = (0.42, 0.45, 0.47, 1); pd.inputs['Metallic'].default_value = 1.0; pd.inputs['Roughness'].default_value = 0.32
pd.inputs['Emission Strength'].default_value = 0.0
_ad = bpy.data.materials['RingDiscM'].node_tree.animation_data
if _ad and _ad.action:
    for fc in list(iter_fcurves(_ad.action)):            # the pad's only animation was its glow
        for k in fc.keyframe_points: k.co.y = 0.0; k.handle_left.y = 0.0; k.handle_right.y = 0.0
        fc.update()

# ---- 65 mm medium close-ups
MAIN = OB['Main_Rig']; HB = MAIN.pose.bones['mixamorig:Head']; clip0 = cd.clip_start
def mcu(a, b, D, L, drop=0.12):
    rows = []
    for f in range(a, b + 1):
        sc.frame_set(f); fwd = -(cam.matrix_world.to_3x3().col[2]).normalized(); head = MAIN.matrix_world @ HB.head
        rows.append((f, head - V((0, 0, drop)) - fwd * D, cam.rotation_euler.copy(), cd.dof.aperture_fstop))
    clear_keys(cam, a, b); clear_keys(cd, a, b)
    for f, loc, rot, fs in rows:
        cam.location = loc; cam.rotation_euler = rot; cd.lens = L; cd.dof.focus_distance = D; cd.dof.aperture_fstop = fs; cd.clip_start = max(0.1, D - 0.5)
        for idb, p in ((cam, 'location'), (cam, 'rotation_euler'), (cd, 'lens'), (cd.dof, 'focus_distance'), (cd.dof, 'aperture_fstop'), (cd, 'clip_start')):
            idb.keyframe_insert(p, frame=f)
    cd.clip_start = clip0
    for f in (1, a - 1, b + 1): cd.keyframe_insert('clip_start', frame=f)
    const(cd, ('clip_start',)); print('MCU', a, b)
mcu(1659, 1703, 1.6, 65)
mcu(2015, 2095, 1.6, 65)
# soften the caricature brows/eyes on those two shots too
sk = OB['Main_Body'].data.shape_keys; CAPS = {'surprised': 0.25, 'brows_up': 0.25, 'eyes_wide': 0.25, 'brows_angry': 0.25, 'horror': 0.3, 'panic': 0.3}
for a, b in ((1659, 1703), (2015, 2095)):
    vals = {}
    for f in range(a - 1, b + 2):
        sc.frame_set(f); vals[f] = {n: sk.key_blocks[n].value for n in CAPS if n in sk.key_blocks}
    for f, vv in vals.items():
        for n, v in vv.items():
            kb = sk.key_blocks[n]; kb.value = v if f in (a - 1, b + 1) else min(v, CAPS[n]); kb.keyframe_insert('value', frame=f)

# ---- light pulses: only the impact flash stays
ng = sc.compositing_node_group
fl = next(n for n in ng.nodes if n.bl_idname == 'ShaderNodeMix' and n.data_type == 'RGBA' and n.blend_type == 'MIX')
fcf = next(fc for fc in iter_fcurves(ng.animation_data.action) if fl.name in fc.data_path and 'inputs[0]' in fc.data_path)
for k in fcf.keyframe_points:
    if not (1895 <= k.co.x <= 1915): k.co.y = 0.0; k.handle_left.y = 0.0; k.handle_right.y = 0.0
fcf.update(); print('FLASH', [(round(k.co.x), round(k.co.y, 2)) for k in fcf.keyframe_points])

# ---- SECOND visible in his chair from f719
sc.frame_set(300); vis = [o for o in bpy.data.collections['Rich'].all_objects if o.type == 'MESH' and not o.hide_render]
for o in vis: set_hidden(o, 719, 830, hidden=False)

# ---- the car drives in along the lane to the girl (headlights carry the light; cut on impact)
car = OB['CroweCar']; plate = OB['PlateCar']; HLs = [OB['Headlight-1'], OB['Headlight1']]
for hl in HLs:
    clear_keys(hl, 1812, 1906, ('location',))
    for f, x in ((1812, -34.0), (1850, -19.0), (1880, -8.0), (1903, -0.6)):
        hl.location.x = x; hl.keyframe_insert('location', frame=f)
for o in (car, plate):
    set_hidden(o, 1812, 1906, hidden=False)
    if o.rotation_mode != 'XYZ': o.rotation_mode = 'XYZ'     # (the car was quaternion with identity rotation)
sc.frame_set(1930); home_car = car.location.copy(); home_crot = car.rotation_euler.copy(); home_pl = plate.location.copy(); home_prot = plate.rotation_euler.copy()
for f in range(1812, 1907):
    sc.frame_set(f); xl = HLs[0].matrix_world.translation.x
    car.location = (xl - 2.15, 98.1, 0.0); car.rotation_euler = (0, 0, -math.pi / 2)
    bpy.context.view_layer.update(); bb = [car.matrix_world @ V(c) for c in car.bound_box]
    cy = (min(p.y for p in bb) + max(p.y for p in bb)) / 2; fx = max(p.x for p in bb)
    plate.location = (fx + 0.02, cy, 0.42); plate.rotation_euler = (0, 0, math.pi / 2)   # centred on the real car front
    for o in (car, plate): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
car.location = home_car; car.rotation_euler = home_crot; plate.location = home_pl; plate.rotation_euler = home_prot
for o in (car, plate):
    o.keyframe_insert('location', frame=1907); o.keyframe_insert('rotation_euler', frame=1907)
    for fc in fcs(o):
        if fc.data_path in ('location', 'rotation_euler'):
            for k in fc.keyframe_points:
                if 1811 <= k.co.x <= 1907: k.interpolation = 'LINEAR' if k.co.x < 1906 else 'CONSTANT'
print('CAR_DRIVE', tuple(round(c, 2) for c in home_car))
# MAIN's rim glow (from fix_v205): tighter to the silhouette edge so his hair stays dark
for m in bpy.data.materials:
    if not m.use_nodes: continue
    rim = m.node_tree.nodes.get('RIM')
    if not rim: continue
    for n in m.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'POWER': n.inputs[1].default_value = 3.2
    ad_ = m.node_tree.animation_data
    if ad_ and ad_.action:
        for fc in iter_fcurves(ad_.action):
            if 'RIM' in fc.data_path:
                for k in fc.keyframe_points:
                    if k.co.y > 1:
                        v = 0.0 if 'Hair' in m.name else 6.0         # hair stays dark (checklist: MAIN's hair reads near-black)
                        k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
                fc.update()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED')
