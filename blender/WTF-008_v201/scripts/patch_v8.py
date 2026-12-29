import bpy, math, sys
from mathutils import Vector as V
sc = bpy.context.scene; OB = bpy.data.objects; H0 = V(sc['H0']); SEAT_Z = 0.382
def fcs(idb):
    a = idb.animation_data.action
    try: return list(a.fcurves)
    except AttributeError:
        out = []
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
def drop(idb, f0, f1, path=None):
    for fc in fcs(idb):
        if path and fc.data_path != path: continue
        for k in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]: fc.keyframe_points.remove(k)
# 1) v8: the hoop lies on the seat cushion in front of her belly, the needle stuck upright in its fabric; she rolls onto it
NR = OB['Needle_Real']; HOOP = OB['Hoop']; HP = V((H0.x - 0.08, H0.y + 0.37, SEAT_Z + 0.008))
drop(HOOP, 713, 881)
HOOP.location = HP; HOOP.rotation_euler = (0, 0, 0)
HOOP.keyframe_insert('location', frame=713); HOOP.keyframe_insert('rotation_euler', frame=713)
for fc in fcs(HOOP):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
NEWN = HP + V((0.03, -0.02, 0.006))
drop(NR, 680, 881)   # v8: the needle no longer drops out of the hoop in S4a; it stays stuck in the fabric
for f in (713, 881):
    NR.location = NEWN; NR.rotation_euler = (math.radians(48), 0, math.radians(20))
    NR.keyframe_insert('location', frame=f); NR.keyframe_insert('rotation_euler', frame=f)
# her side-lying end pose 4 cm further forward so her belly lands right on the hoop (eased along the roll)
WRT = OB['WOMAN_ROOT']
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
for fc in fcs(WRT):
    if fc.data_path == 'location' and fc.array_index == 1:
        for k in fc.keyframe_points:
            if 772 <= k.co.x <= 881:
                d = 0.04 * ease((k.co.x - 770) / 65.0); k.co.y -= d; k.handle_left.y -= d; k.handle_right.y -= d
        fc.update()
# a stronger wince (f845-875): brows hard down, frown, one-sided grimace
WANT = {'brows_down': 0.7, 'brows_sad': 0.6, 'brows_angry': 0.3, 'smile_R': 0.4, 'vis_E': 0.0, 'vis_A': 0.35, 'frown': 0.4, 'eyes_wide': 0.35}
for kd in bpy.data.shape_keys:
    if kd.animation_data and kd.animation_data.action and 'brows_down' in kd.key_blocks and kd.user and 'Wom' in kd.user.name:
        for fc in fcs(kd):
            for nm, v in WANT.items():
                if fc.data_path == f'key_blocks["{nm}"].value':
                    for k in fc.keyframe_points:
                        if 845 <= k.co.x <= 875: k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
                    fc.update(); print('WINCE', kd.user.name, nm)
        # her eyes snap open with the jab (f849), back closed at the cut to the section (f882)
        for fc in fcs(kd):
            if fc.data_path in ('key_blocks["blink_L"].value', 'key_blocks["blink_R"].value'):
                for f, v in ((844, 1.0), (849, 0.0), (870, 0.15), (881, 0.25), (882, 1.0)):
                    k = fc.keyframe_points.insert(f, v); k.interpolation = 'CONSTANT' if f == 881 else 'BEZIER'
                fc.update(); print('EYES', fc.data_path)
# a 1.2 mm embroidery needle in this shot (was hair-thin at preview scale); a cut hides the change
for f, sc_ in ((1, 1.0), (712, 1.0), (713, 2.4), (881, 2.4), (882, 1.0)):
    NR.scale = (sc_, 1.0, sc_); NR.keyframe_insert('scale', frame=f)
for fc in fcs(NR):
    if fc.data_path == 'scale':
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# 2) S4b camera: low, at cushion height, the needle in the foreground; she rolls toward camera onto it; push to her wince
cam = sc.camera; tgt = OB['CamTarget']
for idb in (cam, tgt, cam.data): drop(idb, 713, 881)
SH = [[(713, (0.00, 0.12, 0.47), (-0.06, 0.34, 0.41), 40), (745, (-0.02, 0.08, 0.50), (-0.07, 0.35, 0.42), 36)],   # the needle in the hoop
      [(746, (-0.10, -0.30, 0.66), (-0.25, 0.40, 0.47), 26), (838, (-0.14, -0.38, 0.66), (-0.27, 0.39, 0.48), 27)], # she rolls onto it
      [(839, (-0.28, -0.10, 0.68), (-0.55, 0.28, 0.61), 32), (881, (-0.34, -0.12, 0.69), (-0.56, 0.28, 0.62), 38)]] # the wince
last = set()
for sh in SH:
    last.add(sh[-1][0])
    for f, l, t, lens in sh:
        cam.location = H0 + V(l); tgt.location = H0 + V(t); cam.data.lens = lens
        cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f); cam.data.keyframe_insert('lens', frame=f)
for idb in (cam, tgt, cam.data):
    for fc in fcs(idb):
        for k in fc.keyframe_points:
            if 713 <= k.co.x <= 881:
                k.interpolation = 'CONSTANT' if round(k.co.x) in last else 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
sc['CUTS'] = sorted(set(list(sc['CUTS'])) | last)
if 'save' in sys.argv: bpy.ops.wm.save_mainfile()
else:
    r = sc.render; r.resolution_x, r.resolution_y = 540, 960; sc.cycles.samples = 8; r.image_settings.file_format = 'JPEG'
    for f in (850, 865):
        sc.frame_set(f); r.filepath = f'/tmp/claude-0/s/791086215351/scratchpad/v8/t_{f}.jpg'; bpy.ops.render.render(write_still=True)
