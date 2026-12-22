"""Camera cadence check (NEG test): no static camera > 1 s, no framing held > 2 s.
blender -b film.blend --python camera_check.py"""
import bpy, math
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera; tg = bpy.data.objects.get('CamTgt')
for o in bpy.data.objects:   # speed: only the camera and its target need evaluating
    if o not in (cam, tg):
        for m in o.modifiers: m.show_viewport = False
        o.hide_viewport = True
P = []; D = []; DI = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    m = cam.matrix_world; p = m.translation.copy(); d = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    P.append(p); D.append(d); DI.append((tg.matrix_world.translation - p).length if tg else 1)
fps = sc.render.fps
static = []; run = 0; worst = 0
for i in range(1, len(P)):
    mv = (P[i] - P[i - 1]).length / max(DI[i], 1e-6)          # relative translation per frame
    ang = math.degrees(D[i].angle(D[i - 1])) if D[i] != D[i - 1] else 0
    moving = mv > 0.0008 or ang > 0.05
    run = 0 if moving else run + 1; worst = max(worst, run)
print('CAMCHECK longest static run: %d frames (%.2f s) -> %s' % (worst, worst / fps, 'PASS' if worst <= fps else 'FAIL'))
# framing held: within any 2 s window the view must change by >= 6 deg or the distance by >= 12 %
held = 0; bad = []
for i in range(0, len(P) - 2 * fps, 6):
    j = i + 2 * fps
    ch = max(max(math.degrees(D[k].angle(D[i])) for k in range(i, j, 3)),
             max(abs(DI[k] / DI[i] - 1) * 50 for k in range(i, j, 3)),
             max((P[k] - P[i]).length / DI[i] * 57 for k in range(i, j, 3)))
    if ch < 6: bad.append((i + 1, round(ch, 2)))
print('CAMCHECK 2 s windows with framing change < 6 deg-equivalent:', len(bad), bad[:10], '->', 'PASS' if not bad else 'FAIL')
