"""Deformation + face shape-key check sheets for FILM_004 rigged characters (true 3D look, EEVEE).
    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/check_f004.py -- rowan [elara ...] [--poses|--face]
Out: review/final_checks/<name>_poses.png, <name>_face.png
Pose definitions are FILM_003's (walk, reach, sit, kneel, hug + arms down), aimed in world space (+X forward).
"""
import os, sys, math
os.environ.setdefault("PAINT_VERSION", "1")
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(FILM)
F3 = os.path.join(REPO, "FILM_003_THE_SHADOW_MARKET", "tools")
sys.path.insert(0, F3); sys.path.insert(0, os.path.join(F3, "final"))
import check_character as CK  # noqa: E402
import paint_look_test as PL  # noqa: E402

FINAL = os.path.join(FILM, "02_Characters", "final")
CHECK = os.path.join(FILM, "review", "final_checks")


def lights(sc, H):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.20, 0.21, 0.24, 1); bg.inputs[1].default_value = 0.6
    for nm, rot, e, col in (("key", (55, 0, -40), 3.5, (1, 0.93, 0.84)), ("rim", (65, 0, 160), 2.5, (0.65, 0.78, 1)),
                            ("fill", (80, 0, 60), 0.8, (0.8, 0.85, 1))):
        ld = bpy.data.lights.new(nm, "SUN"); ld.energy = e; ld.color = col; ld.angle = math.radians(6)
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"


def open_char(name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(FINAL, name + ".blend"))
    sc = bpy.context.scene
    ob = bpy.data.objects[name]; rig = bpy.data.objects[name + "_rig"]
    lights(sc, ob["height_m"])
    rig.hide_render = True
    return sc, ob, rig


def shoot(sc, path, res):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def poses(name):
    sc, ob, rig = open_char(name)
    H = ob["height_m"]
    shots = []
    for pn, (dirs, drop) in CK.pose_defs().items():
        CK.apply_pose(rig, dirs, drop)
        for az, tag in ((35, "34"), (90, "side")):
            PL.camera(sc, Vector((0, 0, H * 0.5)), H * 2.4, az, 6, 50)
            shots.append((f"{pn} {tag}", shoot(sc, os.path.join(CHECK, f"_{name}_{pn}_{tag}.png"), (360, 480))))
    CK.sheet(shots, os.path.join(CHECK, f"{name}_poses.png"), f"{name} - deformation check (rig + auto weights)", 6)


def face(name):
    sc, ob, rig = open_char(name)
    eye = Vector(ob["eye_world"]); hr = ob["head_r"]
    pb = rig.pose.bones["face"]
    keys = [k.name for k in ob.data.shape_keys.key_blocks[1:]]
    shots = []
    cam_t = eye + Vector((-hr * 0.3, 0, -hr * 0.3))
    PL.camera(sc, cam_t, hr * 9.0, 15, 2, 85)
    for k in ["neutral"] + keys + ["blink"]:
        for kk in keys:
            pb[kk] = 0.0
        if k == "blink":
            pb["blink_L"] = pb["blink_R"] = 1.0
        elif k != "neutral":
            pb[k] = 1.0
        ob.data.update(); bpy.context.view_layer.update()
        shots.append((k, shoot(sc, os.path.join(CHECK, f"_{name}_face_{k}.png"), (360, 360))))
    CK.sheet(shots, os.path.join(CHECK, f"{name}_face.png"), f"{name} - face shape keys (driven by 'face' bone props)", 6)


if __name__ == "__main__":
    os.makedirs(CHECK, exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in [a for a in args if not a.startswith("-")]:
        if "--face" not in args:
            poses(n)
        if "--poses" not in args:
            face(n)
