"""Print the top-of-shoulder silhouette (real metres) of an s3 blend: for |y| slices, max z of non-head/hair verts, and the arm
centre line (mid y of the sleeve cross-sections) to place the shoulder joint. args: s3.blend PREFIX"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); lo = bpy.data.objects[a[1] + '_Body']; me = lo.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
vl = np.empty(n, np.int32); me.attributes['vpart'].data.foreach_get('value', vl)
body = ~np.isin(vl, [3, 8]); H = co[:, 2].max()
for sg in (1, -1):
    print('side', sg)
    for yy in np.arange(0.08, 0.26, 0.01):
        m = body & (np.abs(co[:, 1] * sg - yy) < 0.005) & (co[:, 2] > 0.70 * H)
        if m.sum(): print('  y %.2f top z %.3f  (x %.3f..%.3f)' % (yy, co[m, 2].max(), co[m, 0].min(), co[m, 0].max()))
    arm = vl == (5 if sg > 0 else 4)
    for zz in np.arange(0.70 * H, 0.84 * H, 0.02):
        m = arm & (np.abs(co[:, 2] - zz) < 0.006)
        if m.sum(): print('  sleeve z %.3f  y %.3f..%.3f  x %.3f..%.3f' % (zz, np.abs(co[m, 1]).min(), np.abs(co[m, 1]).max(), co[m, 0].min(), co[m, 0].max()))
