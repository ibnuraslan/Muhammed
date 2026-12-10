# LincolnAssassination v004 build: v003 package -> animated-CGI restyle with ONE continuous camera.
#   blender -b LincolnAssassination_v003_60fps.blend --python v004_build.py -- OUT.blend
# The client's VO, every beat frame and every character key of v003 stay as they are, except:
#   - S11 (f893-961): horse + rider are shifted (object offset, constant) so the S11 gallop ends where S12 begins
#     (v003 restarted the horse 6.7 m away at the S11/S12 cut, which a continuous camera would show).
#   - the logo crate is unchanged; a DA KRAS FILMS playbill banner is added on the theatre's stage-left wall.
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
V = Vector
exec(open(os.path.join(HERE, "v004_look.py")).read())

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [fc for lay in ad.action.layers for st in lay.strips for cb in st.channelbags for fc in cb.fcurves]
def set_interp(idb, mode, prefix=""):
    for fc in fcurves(idb):
        if fc.data_path.startswith(prefix):
            for k in fc.keyframe_points: k.interpolation = mode

# ------------------------------------------------------------------ S11 offset (horse + rider), constant keys
OFF = V((102.0 - 99.2, (8.0) - (26.0 - 10.5 * (962 - 893) / 60.0), 0.0))
for n in ("Horse", "Gunman"):
    o = bpy.data.objects[n]
    for f, v in ((892, V()), (893, OFF), (962, V())):
        o.location = v; o.keyframe_insert("location", frame=f)
    set_interp(o, 'CONSTANT', "location")
rim = bpy.data.objects["HorseRim"]
rim.location = rim.location + OFF + V((2.0, -4.0, 0.0))
rim.rotation_euler = (V((102.0, 14.0, 1.8)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
print("S11 offset", tuple(round(x, 3) for x in OFF))

# ------------------------------------------------------------------ barn doorway: soldiers come in THROUGH the door (v003: Soldier3 walked through the wall)
for n, dx in (("Soldier3", -1.10), ("Soldier1", 0.15)):
    o = bpy.data.objects[n]
    for f, v in ((1130, V()), (1131, V((dx, 0, 0)))):
        o.location = v; o.keyframe_insert("location", frame=f)
    set_interp(o, 'CONSTANT', "location")

# ------------------------------------------------------------------ playbill banner (logo #1), theatre stage-left wall
def dup(src, name, M):
    o = bpy.data.objects[src].copy(); o.data = o.data.copy(); o.name = name
    o.animation_data_clear(); o.parent = None; o.constraints.clear()
    bpy.data.collections["Theatre"].objects.link(o); o.matrix_world = M; return o
BAN_C = V((-8.96, 3.4, 5.30)); S = 2.3
R = Matrix.Rotation(math.radians(90), 4, 'Z')
src_M = {n: bpy.data.objects[n].matrix_world.copy() for n in ("Poster", "PosterBorder", "PosterLogo")}
c0 = src_M["Poster"].translation.copy(); R0 = src_M["Poster"].to_3x3().normalized().to_4x4().inverted()
for n, dx in (("PosterBorder", 0.012), ("Poster", 0.020), ("PosterLogo", 0.028)):
    rel = R0 @ Matrix.Translation(-c0) @ src_M[n]            # in the poster's own frame
    M = Matrix.Translation(BAN_C + V((dx, 0, 0))) @ R @ Matrix.Diagonal((S, S, S, 1)) @ rel
    M.translation = BAN_C + V((dx, 0, 0)) + (R @ Matrix.Diagonal((S, S, S, 1)) @ rel).translation
    dup(n, "Banner" + n[6:] if n != "Poster" else "BannerPaper", M)

# ------------------------------------------------------------------ remove the 17 shot cameras + markers
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
for o in [o for o in bpy.data.objects if o.name.startswith(("CAM_S", "CAMT_S"))]:
    d = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if d and d.users == 0: bpy.data.cameras.remove(d)

cd = bpy.data.cameras.new("CAM_Film"); cd.lens = 24; cd.clip_start = 0.03; cd.clip_end = 400; cd.sensor_fit = 'AUTO'
cd.dof.use_dof = False
CAM = bpy.data.objects.new("CAM_Film", cd); bpy.data.collections["Cameras"].objects.link(CAM)
CAM.rotation_mode = 'QUATERNION'; sc.camera = CAM
exec(open(os.path.join(HERE, "v004_camera.py")).read())

# ------------------------------------------------------------------ hand contacts (finger scan fixes)
exec(open(os.path.join(HERE, "v004_contacts.py")).read())
OB = bpy.data.objects
SLEEVE = ("lowerarm", "wrist", "hand", "finger", "metacarpal")
def own_suit(rig_name):
    o = OB[rig_name + ".male_elegantsuit01"]; return lambda: target_bvh(o, SLEEVE)
# the pistol: out of the palm, then each finger onto the grip
pis = OB["Pistol"]
# a real pistol hold: index lightly along the trigger, middle/ring/little wrapped round the handle, thumb along the side
GKF = [1, 121, 588]          # 588: hold the grip until he lets go at the ledge (v003 blended toward the f589 key and the fingers drifted into the gun)
pose_curls(OB["Gunman"], "R", {2: (22, 18, 10), 3: (70, 75, 45), 4: (72, 78, 48), 5: (74, 80, 50)}, GKF)
push_prop_out_of_palm(OB["Gunman"], "R", pis, 121, lambda: target_bvh(pis))
grip_fingers(OB["Gunman"], "R", lambda: target_bvh(pis), GKF, [121, 300, 480], tag="pistol-thumb", fingers=(1,))
fix_fingers(OB["Gunman"], "R", lambda: target_bvh(pis), GKF, [121, 300, 480], tag="pistol-wrap")
# the torches (S13 street + barn): out of the palm, fingers onto the handle
for i in (1, 2, 3):
    so, tch = OB["Soldier%d" % i], OB["Torch%d" % i]
    push_prop_out_of_palm(so, "R", tch, 1080, lambda tch=tch: target_bvh(tch))
    grip_fingers(so, "R", lambda tch=tch: target_bvh(tch), [1025, 1130], [1080, 1300], tag="torch")
# barn crouch: right fingers rest on the boards beside his shoe, not in it
push_hand_ik(OB["Gunman"], "R", lambda: target_bvh(OB["Gunman.shoes03"]), 1131, 1263)
# fingers that sank into their own clothes (hanging hands, hand on the thigh, hands in the lap)
for rn, sd, rngs in (("Gunman", "L", [(109, 169), (277, 295), (363, 383), (541, 567), (823, 845), (873, 891), (1283, 1371)]),
                     ("Gunman", "R", [(575, 577), (711, 799), (1321, 1373)]),
                     ("President", "L", [(1, 588)]), ("President", "R", [(1, 588)])):
    for f0, f1 in rngs:
        push_hand_ik(OB[rn], sd, own_suit(rn), f0, f1)
sc["CONTACT_LOG"] = json.dumps(CT_LOG, default=str)

# ------------------------------------------------------------------ render settings (fast, clean)
cy = sc.cycles
sc.render.engine = 'CYCLES'; cy.device = 'CPU'
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 0
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6
cy.transparent_max_bounces = 12; cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
cy.texture_limit_render = '2048'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 60; sc.render.fps_base = 1.0; sc.frame_start = 1; sc.frame_end = 1503
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = "//render/LincolnAssassination_v004_"
sc.render.use_stamp = False
sc["SHOTS_JSON"] = sc.get("SHOTS_JSON", "[]")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("V004_BUILD_DONE", OUT)
