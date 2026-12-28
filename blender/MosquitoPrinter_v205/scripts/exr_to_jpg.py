"""Apply the film's view transform/look/exposure to linear EXR frames: blender -b film.blend --python exr_to_jpg.py -- EXRDIR JPGDIR [exposure look gamma]
Overrides (optional) are for grade tests; without them the film's own view settings are used (= what the .blend renders)."""
import bpy, sys, os, glob
a = sys.argv[sys.argv.index('--') + 1:]; src, dst = a[0], a[1]; os.makedirs(dst, exist_ok=True)
sc = bpy.context.scene; vs = sc.view_settings
if len(a) > 2: vs.exposure = float(a[2])
if len(a) > 3: vs.look = a[3]
if len(a) > 4: vs.gamma = float(a[4])
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
n = 0
for p in sorted(glob.glob(src + '/f_*.exr')):
    q = os.path.join(dst, os.path.basename(p)[:-4] + '.jpg')
    if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(p) and len(a) <= 2: continue
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Linear Rec.709'
    im.save_render(q, scene=sc); bpy.data.images.remove(im); n += 1
print('CONVERTED', n, 'look', vs.look, 'exp', vs.exposure, 'gamma', vs.gamma)
