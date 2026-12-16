"""Build HighwayHouse from scratch.  blender -b --factory-startup --python build.py -- OUT.blend"""
import bpy, sys, os, math, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import hh_common, hh_env, hh_house, hh_vehicles, hh_anim, hh_story, hh_hen, hh_shots, hh_events, hh_look
for m in (hh_common, hh_env, hh_house, hh_vehicles, hh_anim, hh_story, hh_hen, hh_shots, hh_events, hh_look):
    importlib.reload(m)
from hh_common import *
import hh_env as E, hh_house as HH, hh_vehicles as VH, hh_anim as A, hh_story as ST, hh_hen as HN, hh_shots as SH, hh_events as EV

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = args[0] if args else "/tmp/hh.blend"
t0 = time.time()
def lap(msg):
    print("BUILD %-28s %6.1fs" % (msg, time.time() - t0), flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, ST.FEND
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = "CYCLES"

C_ENV = coll("ENV"); C_HWY = coll("HIGHWAY"); C_HOUSE = coll("HOUSE"); C_INT = coll("INTERIOR")
C_TRAFFIC = coll("TRAFFIC"); C_CHARS = coll("CHARACTERS"); C_PROPS = coll("PROPS"); C_FX = coll("FX")

world = E.build_world(sc)
G = E.build_ground(C_ENV)
HWY = E.build_highway(C_HWY)
TUN = E.build_tunnel(C_HWY)
lamps, lamp_src = E.build_lamps(C_HWY)
for o in [lamp_src] + list(lamp_src.children_recursive):
    bpy.data.objects.remove(o)
H = HH.build_house(C_HOUSE, C_INT)
HH.fix_stretched_uvs(bpy.data.objects["House"])   # stretched-texel stripe on the facade
hh_look.brighten_facade(bpy.data.objects["House"])
STR = HH.build_outside_stair(C_HOUSE, H)
HH.build_roof(C_HOUSE)
HH.build_dressing(C_HOUSE, C_INT)
P = HH.build_interior_props(C_INT, H)
lap("env+house")
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.0; sun.angle = math.radians(1.5)
so = bpy.data.objects.new("Sun", sun); C_ENV.objects.link(so)
LMP = VH.lights_material()
car_root, car_mesh = VH.build_hero_car(C_PROPS, LMP)
truck = VH.build_truck(C_PROPS, LMP)
exc_root, exc_slew = VH.build_excavator(C_PROPS)
rng = random.Random(32)
cars = VH.build_traffic(C_TRAFFIC, LMP, rng)
lap("vehicles")
nf = ST.build_time(sc, so, LMP, lamps, P)
ST.build_construction(HWY, TUN, lamps)
lap("time+construction")

# traffic clock: normal speed; rewinds fast at the S2 rewind, then gone until the road opens
def tau(f):
    if f < 176:
        return f / 60.0
    if f < 206:
        return 176 / 60.0 - (f - 176) / 60.0 * 3.0
    return f / 60.0
def density(f):
    if f < 200:
        return 1.0
    if f < 640:
        return 0.0
    if f < 901:
        return 0.3
    if f < 1371:
        return 0.18
    if f < 1485:
        return 0.18 + 0.82 * (f - 1371) / 114.0
    return 1.0
VH.bake_traffic(cars, tau, density, 1, ST.FEND + 3, 3)
EV.truck_passes(truck)
EV.excavator_anim(exc_root, exc_slew)
lap("traffic")

pr = ST.make_props(C_PROPS, H, P)
EV.neighbours(C_ENV, H["house"])
EV.interior_shake(P, pr)
EV.headlight_sweeps(C_FX)
for f, d in ((1, 0), (199, 0), (212, 172)):
    HH.door_state(H, f, d)
phone = box("Phone", (0.075, 0.008, 0.15), (0, 0, -30), C_PROPS, simple_mat("PhoneBlack", (0.02, 0.02, 0.025), 0.2), bevel=0.006)
lap("props")

# characters
om_rig, om_body = ST.load_rig(os.path.join(ST.RIGS, "oldman_rig.blend"), "OldMan_Rig", "OldMan_Body", C_CHARS)
of_rig, of_body = ST.load_rig(os.path.join(ST.RIGS, "official_rig.blend"), "Official_Rig", "Official_Body", C_CHARS)
ls_rig, ls_body = ST.load_rig(os.path.join(ST.RIGS, "official_rig.blend"), "Official_Rig", "Official_Body", C_CHARS, suffix="_LS")
hen_rig, hen_body = ST.load_rig(os.path.join(ST.RIGS, "hen_rig.blend"), "Hen_Rig", "Hen_Body", C_CHARS)
for _b in (om_body, of_body, ls_body, hen_body):
    hh_common.fix_unweighted(_b)
ls_body.modifiers["Armature"].object = ls_rig
for b_ in (om_body, of_body, ls_body):
    for k_ in (b_.data.shape_keys.key_blocks if b_.data.shape_keys else []):
        k_.value = 0.0
hh_look.recolor_cardigan(om_body)
hh_look.warm_skin(om_body); hh_look.warm_skin(of_body)
OM = SH.Act(A.Actor(om_rig, om_body)); OF = SH.Act(A.Actor(of_rig, of_body)); LS = SH.Act(A.Actor(ls_rig, ls_body))
OF.a.arm_w = 0.33; OM.a.arm_w = 0.29   # bulky vest / jacket: hands hang further out (self-intersection check)
HEN = HN.Hen(hen_rig)
lap("rigs")
SH.animate_official(OF, pr)
info = SH.animate_oldman(OM, pr, P, H)
SH.animate_livestreamer(LS, phone)
for ac in (OM, OF, LS):
    ac.a.finalize()
box_top, car_boxes = EV.props_timeline(pr, OM, OF, P, H)
SH.animate_hen(HEN, pr, box_top)
A.quat_continuity(hen_rig)
EV.hero_car(car_root, car_boxes, info["car"])
lap("animation")
ST.bake_holds(sc)
lap("holds")
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); C_ENV.objects.link(cam); sc.camera = cam
cam.data.clip_start = 0.03; cam.data.clip_end = 2000; cam.data.sensor_fit = "AUTO"
K = SH.camera_route()
SH.bake_camera(cam, K)
lap("camera")

# render settings (fast + clean)
cy = sc.cycles
cy.samples = 48; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
try:
    cy.texture_limit_render = "2048"
except Exception:
    pass
hh_look.grade(sc)
hh_look.rim_lights(sc, [(om_rig, om_body), (of_rig, of_body), (ls_rig, ls_body)], C_FX)
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = "//render/HighwayHouse_"
# VO strip
vo = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "blender", "briefs", "batch3", "vo", "C32_VO.mp3")
vo = os.path.normpath(os.path.join(ROOT, "..", "briefs", "batch3", "vo", "C32_VO.mp3"))
if not sc.sequence_editor:
    sc.sequence_editor_create()
try:
    sc.sequence_editor.strips.new_sound("VO", vo, 1, 1)
except Exception as e:
    print("VO strip failed", e)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
lap("saved " + OUT)
