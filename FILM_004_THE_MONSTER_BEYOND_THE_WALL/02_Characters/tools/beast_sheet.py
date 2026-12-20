"""Hollow Beast v4 review sheet + pose check.
    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/beast_sheet.py -- [views] [poses]
Out: review/beast_v4.png (front, 3/4, side, face close-up, 1.5 m Rowan for scale), review/final_checks/beast_poses.png
"""
import os, sys, math
import numpy as np
import bpy
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(os.path.dirname(HERE))
FINAL = os.path.join(FILM, "02_Characters", "final")
RAW = os.path.join(FILM, "02_Characters", "raw")
REV = os.path.join(FILM, "review")
TMP = os.environ.get("SHEET_TMP", "/tmp/beast_sheet")
os.makedirs(TMP, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["views", "poses"]


def setup(dark=False):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(FINAL, "beast.blend"))
    sc = bpy.context.scene
    rig = bpy.data.objects["beast_rig"]; rig.hide_render = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.12, 0.13, 0.16, 1) if dark else (0.62, 0.63, 0.66, 1)
    bg.inputs[1].default_value = 0.5 if dark else 0.9
    for nm, rot, e, col in (("key", (52, 0, -35), 2.0 if dark else 3.5, (1, 0.93, 0.84)),
                            ("rim", (65, 0, 160), 3.0, (0.6, 0.75, 1.0))):
        ld = bpy.data.lights.new(nm, "SUN"); ld.energy = e; ld.color = col; ld.angle = math.radians(5)
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    g = bpy.context.object
    m = bpy.data.materials.new("ground"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.24, 0.22, 1) if dark else (0.45, 0.44, 0.41, 1)
    g.data.materials.append(m)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = "Standard"
    return sc, rig


def add_rowan(loc, rotz):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, "rowan_v2c_4k.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("rowan_root", None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = np.array([o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box])
    lo, hi = pts.min(0), pts.max(0); k = 1.5 / (hi[2] - lo[2])
    for o in new:
        if o.parent is root:
            o.location -= Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    root.scale = (k, k, k); root.rotation_euler.z = math.radians(rotz); root.location = Vector(loc)


def cam(sc, loc, target, lens=50, ortho=None):
    c = bpy.data.cameras.new("c"); c.clip_end = 1000
    if ortho:
        c.type = "ORTHO"; c.ortho_scale = ortho
    else:
        c.lens = lens
    o = bpy.data.objects.new("c", c); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o


def shoot(sc, name, res):
    sc.render.resolution_x, sc.render.resolution_y = res
    p = os.path.join(TMP, name + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    return p


def views():
    from PIL import Image, ImageDraw, ImageFont
    shots = []
    W, Hh = 700, 760
    for name, loc, tgt, lens, ortho, dark in (
            ("front", (80, 0, 11), (0, 0, 11), 50, 27, False),
            ("three_quarter", (20, -17, 2.0), (0, 0, 9.0), 26, None, False),
            ("side", (0, -80, 11), (0, 0, 11), 50, 27, False),
            ("face", None, None, 70, None, True),
            ("details", None, None, 60, None, False)):
        sc, rig = setup(dark)
        add_rowan((12.0, -4.0, 0), 0 if name != "side" else 0)
        if name == "details":
            sh = bpy.data.objects["beast_shackle.R"]
            pts = [sh.matrix_world @ v.co for v in sh.data.vertices]
            c = sum(pts, Vector()) / len(pts)
            cam(sc, c + Vector((5.5, -6.5, 1.0)), c, lens)
        elif name == "face":
            eye = (bpy.data.objects["beast_eye.R"].matrix_world.translation + bpy.data.objects["beast_eye.L"].matrix_world.translation) / 2
            cam(sc, eye + Vector((11, -7, -1.2)), eye + Vector((0, 0, -0.8)), lens)
        else:
            cam(sc, loc, tgt, lens, ortho)
        shots.append((name, shoot(sc, "v_" + name, (W, Hh))))
    try:
        F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except OSError:
        F = f = ImageFont.load_default()
    S = Image.new("RGB", (W * 5 + 40, Hh + 130), (236, 233, 226)); d = ImageDraw.Draw(S)
    d.text((20, 16), "FILM_004  HOLLOW BEAST v9 (locked beast_v3img + story details, both eyes at the user marks, new eye shader)  -  crouched 23 m (~30 m standing); boy = Rowan 1.5 m",
           fill=(20, 20, 20), font=F)
    for i, (n, p) in enumerate(shots):
        S.paste(Image.open(p).convert("RGB"), (20 + i * W, 60))
        d.text((24 + i * W, 60 + Hh + 10), {"front": "front (ortho)", "three_quarter": "3/4 low (Rowan at its hand)",
                                           "side": "side (ortho)", "face": "face close-up, eyes at full glow", "details": "right wrist: crest shackle (bandage: claw of this hand, see 3/4)"}[n], fill=(20, 20, 20), font=f)
    out = os.path.join(REV, os.environ.get("BEAST_SHEET", "beast_v9.png")); S.save(out); print("SHEET", out)


# ----------------------------------------------------------------------------- poses
def aim(rig, name, direction):
    pb = rig.pose.bones[name]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(direction).normalized())
    h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


ORDER = ["root", "hips", "spine", "chest", "neck", "head", "jaw"] + \
    [f"{b}.{s}" for s in "RL" for b in ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot")]


def pose(rig, dirs, raise_root=0.0, glow=1.0, lids=0.0, jaw=0.0):
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    if raise_root:
        pb = rig.pose.bones["root"]; m = pb.matrix.copy(); m.translation.z += raise_root; pb.matrix = m
        bpy.context.view_layer.update()
    for nm in ORDER:
        if nm in dirs:
            aim(rig, nm, dirs[nm])
    if jaw:
        pb = rig.pose.bones["jaw"]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(jaw), 0, 0)
    for s in "RL":
        pb = rig.pose.bones["lid." + s]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(-95 * lids), 0, 0)
    rig.pose.bones["head"]["eye_glow"] = glow
    rig.data.update_tag(); bpy.context.view_layer.update()


def pose_defs(rig):
    pbs = rig.pose.bones
    leg = (pbs["thigh.R"].length + pbs["shin.R"].length) * 0.97 + pbs["foot.R"].head.z
    stand_raise = leg - pbs["thigh.R"].head.z
    stand = {"hips": (0.25, 0, 1), "spine": (0.35, 0, 1), "chest": (0.8, 0, 0.6), "neck": (1, 0, 0.1), "head": (1, 0, -0.45)}
    for s, sg in (("R", -1), ("L", 1)):
        stand.update({f"thigh.{s}": (0.05, sg * 0.12, -1), f"shin.{s}": (-0.05, 0, -1), f"foot.{s}": (1, 0, -0.3),
                      f"upper_arm.{s}": (0.15, sg * 0.35, -1), f"forearm.{s}": (0.3, sg * 0.1, -1), f"hand.{s}": (0.4, 0, -1)})
    reach = {"upper_arm.R": (1, -0.25, 0.35), "forearm.R": (1, -0.1, 0.25), "hand.R": (1, 0, 0.1), "chest": (1, 0, 0.35)}
    carry = {"upper_arm.L": (0.55, 0.35, -0.55), "forearm.L": (0.5, -0.55, 0.45), "hand.L": (0.3, -0.7, 0.1)}
    lower = {"chest": (1, 0, 0.1), "neck": (1, 0, -0.4), "upper_arm.R": (0.8, -0.15, -0.55), "forearm.R": (0.9, 0, -0.55),
             "hand.R": (1, 0, -0.15)}
    return [("crouch (rest)", {}, 0, 1.0, 0, 0), ("stand", stand, stand_raise, 1.0, 0, 0), ("reach", reach, 0, 1.0, 0, 0),
            ("carry (cupped hand)", carry, 0, 1.0, 0, 0), ("lower hand to ground", lower, 0, 1.0, 0, 0),
            ("gentle: glow 0.25, lids half, jaw", {}, 0, 0.25, 0.5, 14)]


def poses():
    from PIL import Image, ImageDraw
    sc, rig = setup(False)
    shots = []
    for nm, dirs, rr, glow, lids, jaw in pose_defs(rig):
        pose(rig, dirs, rr, glow, lids, jaw)
        top = 32 if nm == "stand" else 25
        cam(sc, (48, -42, 12), (0, 0, top * 0.45), 35)
        shots.append((nm, shoot(sc, "p_" + nm.split()[0], (560, 560))))
    S = Image.new("RGB", (560 * 3, 2 * 582 + 34), (22, 24, 28)); d = ImageDraw.Draw(S)
    d.text((8, 8), "beast - rig check (crouch / stand / reach / carry / lower hand / gentle eyes)", fill=(240, 220, 180))
    for i, (t, p) in enumerate(shots):
        x, y = (i % 3) * 560, 34 + (i // 3) * 582
        d.text((x + 6, y + 4), t, fill=(240, 220, 180)); S.paste(Image.open(p).convert("RGB"), (x, y + 22))
    out = os.path.join(REV, "final_checks", "beast_poses.png"); S.save(out); print("SHEET", out)


if __name__ == "__main__":
    if "views" in ARGS:
        views()
    if "poses" in ARGS:
        poses()
