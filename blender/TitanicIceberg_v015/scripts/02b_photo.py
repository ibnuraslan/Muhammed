"""TitanicIceberg v015 stage B2: the photograph. Renders the photographer's view (CAM_Photo, frame 40) and puts it on every print.
blender -b b.blend --python 02b_photo.py -- <photo.png> <out.blend>"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; PNG, OUT = a[0], a[1]
sc = bpy.context.scene; O = bpy.data.objects
cam0 = sc.camera; sc.camera = O["CAM_Photo"]; sc.frame_set(40)
r = sc.render; rx, ry = r.resolution_x, r.resolution_y; smp = sc.cycles.samples
r.resolution_x, r.resolution_y = 900, 1200; sc.cycles.samples = 48
r.image_settings.file_format = 'PNG'; r.filepath = PNG
bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y = rx, ry; sc.cycles.samples = smp; sc.camera = cam0
# a 1912 print: warm paper tone, slightly lifted blacks, a soft vignette; the red streak keeps its colour (numpy, no PIL)
import numpy as np
img = bpy.data.images.load(PNG); img.name = "PhotoPrint_src"
w, h = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
rgb = px[..., :3]; lum = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
rgb = lum[..., None] + (rgb - lum[..., None]) * 0.93
rgb = rgb * np.array([1.02, 1.0, 0.96], dtype=np.float32) + np.array([0.012, 0.01, 0.008], dtype=np.float32)
yy, xx = np.mgrid[0:h, 0:w]; rr = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2)
vig = np.clip(1.0 - 0.18 * np.clip(rr - 0.55, 0, 1) / 0.45, 0.6, 1.0)
px[..., :3] = np.clip(rgb * vig[..., None], 0, 1)
pr = bpy.data.images["PhotoPrint"]; pr.scale(w, h); pr.source = 'GENERATED'
pr.pixels.foreach_set(px.ravel()); pr.filepath_raw = PNG; pr.file_format = 'PNG'; pr.save(); pr.source = 'FILE'; pr.filepath = PNG; pr.reload(); pr.pack()
bpy.data.images.remove(img)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("PHOTO_DONE", OUT)
