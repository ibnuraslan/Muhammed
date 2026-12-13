"""One continuous camera (PCHIP through framings, Track To with world up), sun/rim lights, render settings.
blender -b anim.blend --python 05_camera_light.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector as V
sys.path.insert(0, "/home/user/Muhammed/blender/pipeline"); from anim_lib import pchip
OB = bpy.data.objects
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; OB = bpy.data.objects
# (frame, cam, target, lens, fstop)
FR = [
 (1, (2.3, 8.4, 0.55), (0, 11.4, 0.85), 26, 5.6), (60, (2.0, 5.0, 0.5), (0, 7.1, 0.8), 26, 5.6),
 (100, (1.6, 3.5, 0.55), (0, 5.2, 0.95), 26, 4.0), (112, (1.5, 3.3, 0.6), (0, 5.0, 1.0), 28, 4.0),
 (135, (-2.6, -1.2, 1.05), (-5.3, -2.0, 0.85), 35, 4.0),
 (175, (-4.95, -2.95, 0.72), (-5.41, -2.42, 0.62), 50, 2.8), (255, (-4.85, -2.85, 0.98), (-5.45, -2.3, 0.82), 45, 2.8), (292, (-3.9, -4.6, 1.6), (-5.0, -2.6, 0.8), 32, 5.6),
 (330, (-1.95, -4.35, 1.15), (-4.45, -3.05, 0.55), 26, 8.0), (420, (-2.4, -3.5, 1.4), (-4.55, -2.8, 0.62), 33, 8.0),   # slow arc in (r2: was a 2 s static hold)
 (445, (-2.0, -3.0, 1.45), (-4.6, -2.5, 0.65), 30, 8.0), (458, (-1.6, -1.2, 1.5), (1.5, -3.0, 1.2), 28, 8.0), (470, (0.6, 0.6, 1.5), (-1.2, 2.4, 1.2), 30, 5.6), (520, (1.6, 1.4, 1.5), (-0.2, 3.2, 1.2), 32, 5.6),
 (560, (3.5, 2.4, 1.5), (1.6, 4.3, 1.2), 35, 5.6), (600, (4.9, 3.4, 1.45), (3.0, 5.4, 1.2), 35, 5.6),
 (640, (6.3, 4.6, 1.35), (4.4, 6.4, 1.15), 35, 5.6), (700, (6.2, 8.3, 0.7), (4.6, 6.6, 0.8), 32, 5.6),
 (760, (6.6, 9.1, 0.75), (5.0, 6.9, 0.8), 32, 5.6), (782, (6.3, 5.5, 1.4), (5.8, 8.4, 0.6), 30, 8.0),
 (806, (3.6, 4.3, 1.65), (5.9, 8.6, 0.8), 30, 8.0), (850, (3.2, 4.0, 1.62), (4.6, 6.6, 1.25), 34, 8.0),
 (866, (3.0, 3.4, 1.8), (3.5, 5.4, 3.0), 30, 8.0), (884, (2.75, 1.9, 1.85), (2.6, 4.2, 3.1), 30, 8.0),
 (900, (2.55, 1.15, 1.75), (1.8, 3.4, 1.25), 32, 5.6), (918, (2.5, 1.0, 1.75), (1.8, 3.4, 1.2), 32, 5.6),   # r3: whip keeps treetops in frame (no empty sky); r2: sky is only a fast whip (young->old swap at 872-880) (1000, (1.9, -0.9, 1.65), (0.8, 1.4, 1.3), 34, 5.6),
 (1078, (1.6, -1.7, 1.6), (0.05, 0.2, 1.4), 35, 5.6), (1112, (1.7, 0.5, 1.65), (0.0, 0.0, 1.5), 35, 5.6),
 (1150, (0.35, 0.9, 1.68), (0.0, 0.09, 1.665), 50, 2.8), (1219, (0.5, 0.8, 1.65), (0.0, 0.09, 1.66), 50, 2.8),
 (1240, (0.95, 0.15, 1.72), (0.5, 3.0, 1.5), 40, 5.6),
 (1262, (0.35, -1.05, 1.74), (-0.4, 8.0, 1.2), 35, 5.6), (1300, (0.75, -0.75, 1.62), (0.0, 10.6, 0.9), 75, 5.6),
 (1340, (1.2, 3.5, 0.6), (0.0, 9.0, 0.8), 28, 5.6), (1380, (0.5, 3.6, 0.4), (0.0, 5.7, 0.8), 24, 4.0), (1392, (0.9, 2.9, 0.8), (0.3, 1.0, 0.9), 26, 5.6), (1405, (1.3, 2.1, 1.3), (0.0, 0.0, 1.3), 30, 5.6), (1440, (0.6, 1.2, 1.6), (0.0, 0.0, 1.6), 45, 4.0),
 (1469, (0.3, 0.75, 1.66), (0.0, 0.03, 1.665), 60, 2.8), (1560, (0.42, 0.82, 1.62), (0.0, 0.0, 1.66), 60, 2.8), (1582, (1.35, 1.7, 1.0), (0.6, 2.9, 0.5), 35, 4.0),
 (1600, (1.35, 2.15, 0.32), (0.3, 3.4, 0.15), 40, 2.8), (1650, (0.5, 1.2, 1.15), (0.0, 2.45, 1.1), 50, 2.8), (1740, (0.45, 1.05, 1.15), (0.0, 2.2, 1.12), 55, 2.8),
 (1800, (3.1, 0.9, 1.35), (0.0, 1.1, 1.0), 30, 5.6), (1900, (2.9, 0.6, 1.4), (0.0, 0.6, 1.15), 30, 5.6),
 (1990, (2.0, 0.3, 1.5), (0.0, 0.35, 1.35), 40, 4.0), (2045, (1.3, 1.5, 1.6), (0.0, 0.05, 1.5), 36, 4.0), (2100, (-1.6, 1.4, 1.6), (0.0, 0.1, 1.5), 36, 4.0),   # r2: over its shoulder onto his face (fists on his back stay hidden)
 (2200, (-1.85, 1.05, 1.42), (0.0, 0.1, 1.5), 42, 4.0), (2300, (-1.5, 1.45, 1.85), (0.0, 0.15, 1.6), 50, 4.0),
 (2394, (-1.6, 1.6, 1.5), (0.0, 0.3, 1.4), 40, 4.0), (2440, (-4.2, -2.9, 2.1), (0.5, 2.4, 0.8), 24, 8.0),   # r3: truck + push-in (was a 2.4 s static wide)
 (2540, (-3.3, -2.9, 1.85), (0.4, 1.8, 0.8), 26, 8.0), (2620, (-2.6, -2.6, 1.72), (0.3, 1.2, 0.85), 28, 5.6), (2690, (-2.35, -1.95, 1.66), (0.2, 0.8, 0.95), 30, 5.6),
 (2735, (-0.6, -2.6, 1.6), (0.0, 0.0, 1.1), 32, 5.6),
 (2780, (2.4, -2.9, 1.5), (0.0, -0.7, 1.1), 35, 5.6), (2880, (2.3, -0.7, 1.6), (0.1, -1.3, 1.3), 34, 5.6), (2935, (2.2, -0.8, 1.6), (0.1, -1.3, 1.35), 36, 5.6),
 (2960, (1.9, -0.4, 1.6), (0.0, -1.3, 1.4), 36, 4.0), (3060, (1.5, -0.2, 1.62), (0.0, -1.4, 1.5), 34, 4.0),
 (3180, (1.1, 0.0, 1.6), (0.0, -1.4, 1.5), 38, 4.0)]
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tg = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tg)
tt = cam.constraints.new('TRACK_TO'); tt.target = tg; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cd.dof.use_dof = True; cd.dof.focus_object = tg; cd.sensor_width = 36
fs = [f[0] for f in FR]
cp = [pchip([(f[0], f[1][i]) for f in FR]) for i in range(3)]
# aim: interpolate yaw/pitch/distance of the look direction (not the target point), so a whip turns at a bounded
# rate and the target never passes through the camera (that flipped the view 50-120 deg in one frame)
_yaw, _pit, _dst, _prev = [], [], [], None
for f in FR:
    dv = V(f[2]) - V(f[1]); y = math.atan2(dv.y, dv.x)
    if _prev is not None:
        while y - _prev > math.pi: y -= 2 * math.pi
        while y - _prev < -math.pi: y += 2 * math.pi
    _prev = y; _yaw.append((f[0], y)); _pit.append((f[0], math.asin(dv.z / dv.length))); _dst.append((f[0], dv.length))
yp, pp, dp = pchip(_yaw), pchip(_pit), pchip(_dst)
def _tgt(f):
    c = V([q(f) for q in cp]); y, pi_, d = yp(f), pp(f), dp(f)
    return c + d * V((math.cos(pi_) * math.cos(y), math.cos(pi_) * math.sin(y), math.sin(pi_)))
tp = [lambda f, i=i: _tgt(f)[i] for i in range(3)]
lp = pchip([(f[0], f[3]) for f in FR]); ap = pchip([(f[0], f[4]) for f in FR])
for f in range(sc.frame_start, sc.frame_end + 1):
    cam.location = [c(f) for c in cp]; tg.location = [t(f) for t in tp]; cd.lens = lp(f); cd.dof.aperture_fstop = ap(f)
    cam.keyframe_insert("location", frame=f); tg.keyframe_insert("location", frame=f)
    cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
def _face(f):
    sc.frame_set(f); R_ = OB["Old"]; return (R_.matrix_world @ R_.pose.bones["eye.R"].head + R_.matrix_world @ R_.pose.bones["eye.L"].head) * 0.5 + V((0, 0, -0.03))
for a_, b_ in ((1128, 1232), (1452, 1574)):
    for f in range(a_ - 12, b_ + 13):
        w = min(1.0, (f - (a_ - 12)) / 12.0, ((b_ + 12) - f) / 12.0); w = w * w * (3 - 2 * w)
        tg.location = V([t(f) for t in tp]).lerp(_face(f), w); tg.keyframe_insert("location", frame=f)
cd.dof.focus_object = None
def eye(rig, bone):
    return lambda: rig.matrix_world @ rig.pose.bones[bone].head
EYES = [(150, 275, eye(OB["Baby"], "head"), V((0.06, 0, 0.03))), (1120, 1235, eye(OB["Old"], "eye.R"), V()), (1440, 1585, eye(OB["Old"], "eye.R"), V()),
        (1630, 1790, eye(OB["Silverback"], "head"), V((0, -0.14, 0.04)))]
for f in range(sc.frame_start, sc.frame_end + 1):
    c = V([p(f) for p in cp]); t = V([p(f) for p in tp]); d = (t - c).length
    for a_, b_, fn, off in EYES:
        if a_ <= f <= b_:
            sc.frame_set(f); d = (fn() + off - c).length
    cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=f)
# ---------------- keep the lens clear: remove background plant instances that come within reach of the camera path
camp = [V([c(f) for c in cp]) for f in range(1, sc.frame_end + 1, 3)]
gone = 0
for o in list(bpy.data.objects):
    if o.instance_type != 'COLLECTION' or not o.name.startswith("I_"): continue
    tree = "tree" in o.instance_collection.name
    rad = 2.8 if tree else 1.0 + 0.9 * o.scale.x
    lo = o.location
    if any((V((p.x, p.y)) - V((lo.x, lo.y))).length < rad and p.z < lo.z + 2.2 * o.scale.x + (12 if tree else 0) for p in camp):
        bpy.data.objects.remove(o); gone += 1
print("LENS_CLEAR removed", gone)
# ---------------- lights: warm sun key, cool sky fill from the HDRI, rim area light following the camera's back side
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.5; sun.data.color = (1.0, 0.88, 0.7); sun.data.angle = math.radians(2.5)
def sunkey(f, z):
    sun.rotation_euler = (math.radians(48), 0, math.radians(z)); sun.keyframe_insert("rotation_euler", frame=f)
# key light from +X / -Y (side-front for both faces in the clearing); time-lapse of five years at 470-560 and 880-1000
for f, z in ((1, 60), (468, 60), (562, 420), (563, 60), (862, 60), (888, 600), (889, 60), (3180, 60)):
    sunkey(f, z)
rim = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", 'AREA')); sc.collection.objects.link(rim)
rim.data.energy = 260; rim.data.size = 2.0; rim.data.color = (1.0, 0.92, 0.8)
rc = rim.constraints.new('TRACK_TO'); rc.target = tg; rc.track_axis = 'TRACK_NEGATIVE_Z'; rc.up_axis = 'UP_Y'
for f in range(1, sc.frame_end + 1, 4):
    c = V([p(f) for p in cp]); t = V([p(f) for p in tp]); d = (t - c); d.z = 0
    if d.length < 1e-3: d = V((0, 1, 0))
    d.normalize(); rim.location = t + d * 2.2 + V((-d.y, d.x, 0)) * 0.8 + V((0, 0, 1.0)); rim.keyframe_insert("location", frame=f)
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", 'AREA')); sc.collection.objects.link(fill)
fill.data.energy = 70; fill.data.size = 3.0; fill.data.color = (0.55, 0.75, 1.0)
fc = fill.constraints.new('TRACK_TO'); fc.target = tg; fc.track_axis = 'TRACK_NEGATIVE_Z'; fc.up_axis = 'UP_Y'
fill.parent = cam; fill.location = (-1.2, 0.4, 0.3)
# small catchlight beside the lens so every eye (human and gorilla) gets a specular highlight
catch = bpy.data.objects.new("Catchlight", bpy.data.lights.new("Catchlight", 'AREA')); sc.collection.objects.link(catch)
catch.data.energy = 2; catch.data.size = 0.25; catch.parent = cam; catch.location = (0.12, 0.1, 0.05)
catch.visible_diffuse = False
# gorilla fill (r2: fur read as black silhouettes when backlit): soft area light beside the lens, light-linked so it lights
# ONLY the gorillas (and their fur); the humans and set keep the existing exposure
apef = bpy.data.objects.new("ApeFill", bpy.data.lights.new("ApeFill", 'AREA')); sc.collection.objects.link(apef)
apef.data.energy = 110; apef.data.size = 1.6; apef.data.color = (1.0, 0.93, 0.85)
apef.parent = cam; apef.location = (0.55, 0.35, 0.15); apef.visible_glossy = True
apef.data.use_shadow = False
rc_ = bpy.data.collections.new("ApeFill_receivers")
for n in ("Silverback.mesh", "SilverbackOpen.mesh", "Juvenile.mesh", "Female.mesh", "Kid.mesh"):
    if n in OB: rc_.objects.link(OB[n])
apef.light_linking.receiver_collection = rc_
porch = bpy.data.objects.new("PorchKey", bpy.data.lights.new("PorchKey", 'AREA')); sc.collection.objects.link(porch)
porch.data.size = 1.2; porch.data.color = (1.0, 0.82, 0.62); porch.location = (-4.2, -3.2, 1.6)
pc_ = porch.constraints.new('TRACK_TO'); pc_.target = tg; pc_.track_axis = 'TRACK_NEGATIVE_Z'; pc_.up_axis = 'UP_Y'
for f, e in ((1, 0), (118, 0), (125, 140), (468, 140), (475, 0)):
    porch.data.energy = e; porch.data.keyframe_insert("energy", frame=f)
# ---------------- render settings (farm: adaptive 64 max, OIDN, motion blur on per the batch-3 quality bar)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100; r.fps = 60
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16; cy.caustics_reflective = cy.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = 0.35
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
r.image_settings.file_format = 'PNG'; r.filepath = "//render/GorillaReunion_"
# ---------------- render budget (<=120 s/frame on a 4-core CPU, timed on the heaviest frames: 1, 120, 1235):
# 12 adaptive samples (thr 0.1) + OIDN, bounces capped at 4, fur as ribbons, scene-wide god-ray volume off (it cost ~2x)
cy = sc.cycles; cy.samples = 12; cy.adaptive_threshold = 0.1; cy.adaptive_min_samples = 0
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 4, 2, 2, 4, 0, 8
sc.cycles_curves.shape = 'RIBBONS'
if "GodRayVolume" in bpy.data.objects: bpy.data.objects["GodRayVolume"].hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=out)
print("CAM_SAVED", out)
