"""Deformation / face check renders for a final character .blend.
    python3 FILM_003_THE_SHADOW_MARKET/tools/final/check_character.py elias [--poses] [--face]
Out: review/final_checks/<name>_poses.png, <name>_face.png
Poses are set by aiming bones at world directions (character faces +X, left = +Y)."""
import os, sys, math
os.environ.setdefault("PAINT_VERSION", "1")
import numpy as np
import bpy
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import paint_look_test as PL  # noqa
FILM = PL.FILM
CHECK = os.path.join(FILM, "review", "final_checks")
FINAL = os.path.join(FILM, "02_Characters", "final")


def arms_down(s):
    return {f"upper_arm.{s}": (0.05, 0.22 * sg(s), -1), f"forearm.{s}": (0.18, 0.12 * sg(s), -1),
            f"hand.{s}": (0.15, 0.08 * sg(s), -1)}


def sg(s):
    return 1 if s == "L" else -1


def legs_stand(s):
    return {f"thigh.{s}": (0, 0.03 * sg(s), -1), f"shin.{s}": (0, 0, -1), f"foot.{s}": (1, 0, -0.6), f"toe.{s}": (1, 0, 0)}


def pose_defs():
    P = {}
    base = {}
    for s in "LR":
        base.update(arms_down(s)); base.update(legs_stand(s))
    P["arms_down"] = (dict(base), 0.0)
    w = dict(base)
    w.update({"thigh.L": (0.5, 0.03, -1), "shin.L": (0.12, 0, -1), "foot.L": (1, 0, -0.35),
              "thigh.R": (-0.35, -0.03, -1), "shin.R": (-0.75, 0, -1), "foot.R": (1, 0, -1.1),
              "upper_arm.R": (0.35, -0.2, -1), "forearm.R": (0.8, -0.1, -0.8),
              "upper_arm.L": (-0.35, 0.2, -1), "forearm.L": (-0.1, 0.12, -1)})
    P["walk"] = (w, 0.03)
    r = dict(base)
    r.update({"chest": ("lean", 12), "upper_arm.R": (1, -0.25, 0.55), "forearm.R": (1, -0.1, 0.45),
              "hand.R": (1, -0.05, 0.3)})
    P["reach"] = (r, 0.0)
    st = {}
    for s in "LR":
        st.update({f"thigh.{s}": (1, 0.12 * sg(s), -0.05), f"shin.{s}": (0.05, 0.02 * sg(s), -1),
                   f"foot.{s}": (1, 0, -0.3), f"toe.{s}": (1, 0, 0),
                   f"upper_arm.{s}": (0.35, 0.2 * sg(s), -1), f"forearm.{s}": (1, 0.05 * sg(s), -0.35),
                   f"hand.{s}": (1, 0, -0.3)})
    P["sit"] = (st, "sit")
    k = dict(base)
    k.update({"thigh.R": (0.05, -0.05, -1), "shin.R": (-1, 0, -0.04), "foot.R": (-1, 0, 0.6), "toe.R": (-0.3, 0, -1),
              "thigh.L": (1, 0.08, -0.08), "shin.L": (0.02, 0, -1), "foot.L": (1, 0, -0.3),
              "upper_arm.L": (0.4, 0.2, -1), "forearm.L": (0.9, 0, -0.6)})
    P["kneel"] = (k, "kneel")
    h = dict(base)
    for s in "LR":
        h.update({f"upper_arm.{s}": (0.85, 0.45 * sg(s), -0.35), f"forearm.{s}": (0.35, -1 * sg(s), 0.05),
                  f"hand.{s}": (0.1, -1 * sg(s), 0)})
    P["hug"] = (h, 0.0)
    return P


ORDER = ["root", "hips", "spine", "chest", "neck", "head"] + \
    [f"{b}.{s}" for s in "LR" for b in ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")]


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def apply_pose(rig, dirs, drop):
    reset_pose(rig)
    pbs = rig.pose.bones
    if drop:
        Hh = pbs["hips"].head.z
        if drop == "sit":
            th = (pbs["thigh.L"].tail - pbs["thigh.L"].head).length
            knee = pbs["shin.L"].length + pbs["foot.L"].head.z
            d = Hh - knee - 0.0
        elif drop == "kneel":
            d = Hh - (pbs["thigh.R"].length + 0.02)
        else:
            d = drop * Hh
        pbs["root"].location = (0, 0, 0)
        m = pbs["root"].matrix.copy(); m.translation.z -= d; pbs["root"].matrix = m
        bpy.context.view_layer.update()
    for nm in ORDER:
        if nm not in dirs:
            continue
        pb = pbs[nm]
        if dirs[nm][0] == "lean":   # relative forward lean about world Y
            from mathutils import Quaternion
            q = Quaternion((0, 1, 0), math.radians(dirs[nm][1]))
        else:
            cur = (pb.tail - pb.head).normalized()
            q = cur.rotation_difference(Vector(dirs[nm]).normalized())
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()


def open_char(name, ink=True):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(FINAL, name + ".blend"))
    sc = bpy.context.scene
    ob = bpy.data.objects[name]; rig = bpy.data.objects[name + "_rig"]
    PL.setup_world(sc)
    PL.setup_lights(Vector((0, 0, 1)), 2)
    PL.setup_render(sc, kuwahara=3, ink=ink)
    sc.eevee.taa_render_samples = 8
    rig.hide_render = True
    return sc, ob, rig


def shoot(sc, path, res, line):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.line_thickness = line
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def poses(name):
    sc, ob, rig = open_char(name, ink=False)
    H = ob["height_m"]
    shots = []
    for pn, (dirs, drop) in pose_defs().items():
        apply_pose(rig, dirs, drop)
        for az, tag in ((35, "34"), (90, "side")):
            PL.camera(sc, Vector((0, 0, H * 0.5)), H * 2.4, az, 6, 50)
            shots.append((f"{pn} {tag}", shoot(sc, os.path.join(CHECK, f"_{name}_{pn}_{tag}.png"), (360, 480), 0.5)))
    sheet(shots, os.path.join(CHECK, f"{name}_poses.png"), f"{name} - deformation check (rig + auto weights)", 6)


def face(name):
    sc, ob, rig = open_char(name)
    eye = Vector(ob["eye_world"]); H = ob["height_m"]
    hr = H * {"elias": 0.11}.get(name, 0.07)
    pb = rig.pose.bones["face"]
    keys = [k.name for k in ob.data.shape_keys.key_blocks[1:]]
    shots = []
    cam_t = eye + Vector((-hr * 0.3, 0, -hr * 0.3))
    for k in ["neutral"] + keys + ["blink"]:
        for kk in keys:
            pb[kk] = 0.0
        if k == "blink":
            pb["blink_L"] = pb["blink_R"] = 1.0
        elif k != "neutral":
            pb[k] = 1.0
        ob.data.update(); bpy.context.view_layer.update()
        PL.camera(sc, cam_t, hr * 9.0, 15, 2, 85)
        shots.append((k, shoot(sc, os.path.join(CHECK, f"_{name}_face_{k}.png"), (360, 360), 1.0)))
    sheet(shots, os.path.join(CHECK, f"{name}_face.png"), f"{name} - face shape keys (driven by 'face' bone props)", 6)


def sheet(shots, out, title, cols):
    from PIL import Image, ImageDraw
    ims = [(t, Image.open(p).convert("RGB")) for t, p in shots]
    w, h = ims[0][1].size
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cols * w, rows * (h + 22) + 34), (22, 24, 28))
    d = ImageDraw.Draw(S); d.text((8, 8), title, fill=(240, 220, 180))
    for i, (t, im) in enumerate(ims):
        x, y = (i % cols) * w, 34 + (i // cols) * (h + 22)
        d.text((x + 6, y + 4), t, fill=(240, 220, 180)); S.paste(im, (x, y + 22))
    S.save(out)
    for _, p in shots:
        os.remove(p)
    print("SHEET", out)


if __name__ == "__main__":
    os.makedirs(CHECK, exist_ok=True)
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    for n in names:
        if "--face" not in sys.argv:
            poses(n)
        if "--poses" not in sys.argv:
            face(n)
