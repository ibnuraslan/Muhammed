"""Portal stills: render the Set C camera at the first frame after portal 1 (P_IN+1) and the last frame before portal 2
(P_OUT-1) as scene-linear EXR, and load them into the 'portal_in' / 'portal_out' images shown on the boom monitor, so the
frames on both sides of each switch match.  blender -b film.blend --python portal.py -- OUT_DIR W SPP OUT.blend"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; od, w, spp, outb = a[0], int(a[1]), int(a[2]), a[3]
PIN = int(a[4]) if len(a) > 4 else 1801; POUT = int(a[5]) if len(a) > 5 else 2509
os.makedirs(od, exist_ok=True)
sc = bpy.context.scene
keep = (sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.image_settings.file_format, sc.render.filepath)
sc.render.resolution_x = w; sc.render.resolution_y = int(w * 16 / 9); sc.cycles.samples = spp
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
for nm, f in (('portal_in', PIN), ('portal_out', POUT)):
    sc.frame_set(f); p = os.path.join(od, nm + '.exr'); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images[nm]; im.source = 'FILE'; im.filepath = p; im.reload(); im.colorspace_settings.name = 'Linear Rec.709'
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.render.image_settings.file_format, sc.render.filepath = keep
sc.render.image_settings.color_mode = 'RGB'
bpy.ops.wm.save_as_mainfile(filepath=outb)
print('PORTAL_DONE')
