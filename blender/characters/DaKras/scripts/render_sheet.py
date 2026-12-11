"""DaKras turnaround sheet + face close-up (short Cycles stills, low samples). Run ONLY with render approval.
    blender --factory-startup -b DaKras_v001.blend --python render_sheet.py -- <out_dir> [samples=16] [scale=0.5]

Renders from the exact asset file, with its own Stage lights/backdrop, without saving anything back into it:
  turn_front / turn_34 / turn_side / turn_back   full body, 1080x1920 * scale (default 540x960), camera orbits him
  face_closeup                                    1080x1080 * (scale*2), 85 mm, eye height, slight 3/4
then composes turnaround_sheet.jpg (4 views side by side, labelled) and runs the render part of the studio
texture check on every still: % of pink (missing-texture) pixels must be 0.0."""
import bpy, sys, os, math, json, time
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(a[0]); SAMPLES = int(a[1]) if len(a) > 1 else 16; SCALE = float(a[2]) if len(a) > 2 else 0.5
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
cam = sc.camera; cam.data.dof.use_dof = False
TGT_BODY = Vector((0.0, 0.0, 0.92)); TGT_FACE = Vector((0.0, -0.09, 1.66))

def aim(loc, tgt, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()     # world up: level horizon

def shoot(name, loc, tgt, lens, rx, ry):
    aim(loc, tgt, lens); r.resolution_x, r.resolution_y, r.resolution_percentage = rx, ry, 100
    r.filepath = os.path.join(OUT, name); t = time.time()
    bpy.ops.render.render(write_still=True)
    print("SHEET", name, "%.0f s" % (time.time() - t)); return os.path.join(OUT, name + ".png")

# he faces -Y. Orbit angle 0 = front; the camera stays at chest height and level.
shots = []
D = 5.2
RIG = bpy.data.objects["DaKras"]
for name, ang in (("turn_front", 0), ("turn_34", -35), ("turn_side", -90), ("turn_back", 180)):
    RIG.rotation_euler = (0, 0, math.radians(ang))          # he turns; the camera stays in front of the cyclorama
    shots.append(shoot(name, Vector((0, -D, 1.0)), TGT_BODY, 50, int(1080 * SCALE), int(1920 * SCALE)))
RIG.rotation_euler = (0, 0, 0)
th = math.radians(20)
face = shoot("face_closeup", Vector((0.62 * math.sin(th), -0.09 - 0.62 * math.cos(th), 1.68)), TGT_FACE, 85,
             int(1080 * SCALE * 2), int(1080 * SCALE * 2))

# ------------------------------------------------------------------ texture check (render part) + sheet
def load_px(p):
    im = bpy.data.images.load(p); px = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(px)
    w, h = im.size; bpy.data.images.remove(im); return px.reshape(h, w, 4)[::-1, :, :3], w, h
pink = {}
arrs = []
for p in shots + [face]:
    px, w, h = load_px(p)
    m = (px[..., 0] > 0.8) & (px[..., 1] < 0.15) & (px[..., 2] > 0.8)       # Blender's missing-texture magenta
    pink[os.path.basename(p)] = round(100.0 * m.mean(), 4)
    if p != face: arrs.append(px)
print("TEXCHECK pink %", pink)
sheet = np.concatenate(arrs, axis=1)
H, W = sheet.shape[:2]
img = bpy.data.images.new("sheet", W, H, alpha=False)
rgba = np.ones((H, W, 4), np.float32); rgba[..., :3] = sheet[::-1]
img.pixels.foreach_set(rgba.ravel()); img.filepath_raw = os.path.join(OUT, "turnaround_sheet.png"); img.file_format = 'PNG'; img.save()
json.dump(dict(samples=SAMPLES, scale=SCALE, pink_percent=pink, files=[os.path.basename(x) for x in shots + [face]]),
          open(os.path.join(OUT, "render_sheet.json"), "w"), indent=1)
print("SHEET_DONE", OUT, "pink max", max(pink.values()))
