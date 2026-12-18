"""Scene 01 — animated preview build (blocking-quality animatic with real character animation).

Run from the film folder:
    python3 06_Animation/S01/build_s01.py [--no-save] [--only aldric,kaelen,...]

Builds the throne room (03_Environments/throne_room.py), loads the rigged characters, animates one continuous
performance over frames 1..3618 (07_Shots/S01/timeline.py is the master timing), creates one camera per shot
(timeline markers bind them, so the edit cuts on the shot boundaries), adds the temp VO as sound strips and
saves 06_Animation/S01/S01_anim.blend.

Performance layers per character (s01lib.Track): CMU mocap (retargeted with lib/mocap.py) / hand-keyed poses
(pose-to-pose, eased) / additive breathing, nods and looks. Contacts (feet on floor/steps, hand on cheek,
spear, document) are IK goals keyed in world space or parented to bones/props.
"""
import importlib.util
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FILM, "lib"))
sys.path.insert(0, os.path.join(FILM, "03_Environments"))

import s01lib as S  # noqa: E402
from s01lib import D, Track, keyval, ramp, smooth, window, noise1  # noqa: E402

CLIPS = "/home/user/Muhammed/STUDIO/mocap/clips"
DL = CLIPS
CLIP = dict(
    idle=os.path.join(CLIPS, "111_28-standing-still_skeleton.glb"),
    slow=os.path.join(CLIPS, "07_04-slow-walk_skeleton.glb"),
    wsw=os.path.join(DL, "133_11-walk-stop-walk_skeleton.glb"),
)
OUT_BLEND = os.path.join(HERE, "S01_anim.blend")
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TL = _load(os.path.join(FILM, "07_Shots", "S01", "timeline.py"), "timeline").build()
SHOT = {s["id"]: s for s in TL}
N = TL[-1]["end"]
LINES = {l["line"]: l for l in TL.lines}


def sh(i, at=0.0):
    """Frame inside shot i: at = 0 -> start, 1 -> end."""
    s = SHOT[i]
    return int(round(s["start"] + at * (s["end"] - s["start"])))


# ============================================================================================ set
import throne_room as TR  # noqa: E402

KNEEL_Y = TR.KNEEL[1]
STEP_Y0, STEP_RUN, STEP_RISE, STEP_N = TR.STEP_Y0, TR.STEP_RUN, TR.STEP_RISE, TR.STEP_N
PLAT_Z, PLAT_Y0, THRONE_Y = TR.PLAT_Z, TR.PLAT_Y0, TR.THRONE_Y
DAIS_Z = TR.PLAT_Z + TR.DAIS_H


def floor_z(x, y):
    """Walkable height: hall floor, the seven steps, the platform, the two dais tiers."""
    if abs(x) <= TR.STEP_W / 2 and y >= STEP_Y0:
        i = int((y - STEP_Y0) // STEP_RUN)
        z = min(STEP_N, i + 1) * STEP_RISE
        if abs(x) <= 0.83 and 56.86 <= y <= 58.02:
            return DAIS_Z + 0.22          # throne plinth, upper tier
        if abs(x) <= 0.95 and 56.8 <= y <= 58.1:
            return DAIS_Z + 0.12
        if abs(x) <= 1.9 and 56.15 <= y <= 59.15:
            z = PLAT_Z + TR.DAIS_H / 2
        if abs(x) <= 1.4 and 56.4 <= y <= 58.6:
            z = DAIS_Z
        return z
    return 0.0


def build_set(sc):
    R = TR.build(sc, proxies=False, atmos=True)
    bpy.context.view_layer.update()
    return R


# ============================================================================================ props
def make_spear(name, coll, mesh=None):
    """2.2 m spear: ash shaft, iron ferrule at the butt, steel leaf head. Origin at the butt, +Z to the tip."""
    if mesh is None:
        import bmesh
        bm = bmesh.new()
        def cyl(r1, r2, z0, z1, seg=10, mat=0):
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=z1 - z0)
            for v in res["verts"]:
                v.co.z += (z0 + z1) / 2
            for f in {f for v in res["verts"] for f in v.link_faces}:
                f.material_index = mat
        cyl(0.017, 0.016, 0.0, 1.93, mat=0)
        cyl(0.021, 0.021, 0.0, 0.07, mat=1)
        cyl(0.022, 0.019, 1.88, 1.97, mat=1)
        # leaf blade: flattened double cone
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.045, radius2=0.0, depth=0.23)
        for v in res["verts"]:
            v.co.z += 1.97 + 0.115
            v.co.y *= 0.22
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = 1
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0, radius2=0.045, depth=0.05)
        for v in res["verts"]:
            v.co.z += 1.97 - 0.0
            v.co.y *= 0.22
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = 1
        mesh = bpy.data.meshes.new("Spear")
        bm.to_mesh(mesh)
        bm.free()
        wood = bpy.data.materials.new("Spear_Wood")
        wood.diffuse_color = (0.30, 0.19, 0.11, 1)
        _flat_mat(wood, (0.62, 0.42, 0.24))
        steel = bpy.data.materials.new("Spear_Steel")
        _flat_mat(steel, (0.8, 0.82, 0.86), metal=True)
        mesh.materials.append(wood)
        mesh.materials.append(steel)
        for p in mesh.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    coll.objects.link(o)
    o.rotation_mode = "QUATERNION"
    return o, mesh


def _flat_mat(m, col, metal=False):
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.35 if metal else 0.7
    b.inputs["Metallic"].default_value = 0.9 if metal else 0.0
    m.diffuse_color = (*col, 1)


def make_document(coll):
    """Folded document: two leaves hinged on the fold (local X axis). Origin at the fold centre.
    Leaf_B rotates about X from folded (180 deg, lying on leaf A) to open (0)."""
    import bmesh
    mat = bpy.data.materials.new("Paper")
    _flat_mat(mat, (0.86, 0.80, 0.66))
    seal = bpy.data.materials.new("Seal")
    _flat_mat(seal, (0.45, 0.05, 0.06))
    objs = []
    for nm in ("Doc_LeafA", "Doc_LeafB"):
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        w, h = 0.21, 0.15
        vs = [bm.verts.new(v) for v in ((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0))]
        bm.faces.new(vs)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0015)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        o = bpy.data.objects.new(nm, me)
        coll.objects.link(o)
        objs.append(o)
    a, b = objs
    a.rotation_euler = (0, 0, 0)
    b.parent = a
    b.rotation_mode = "XYZ"
    b.rotation_euler = (math.radians(178), 0, 0)
    # wax seal on leaf B (outside when folded)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.004, vertices=12)
    s = bpy.context.active_object
    s.name = "Doc_Seal"
    for c in s.users_collection:
        c.objects.unlink(s)
    coll.objects.link(s)
    s.data.materials.append(seal)
    s.parent = b
    s.location = (0, 0.08, -0.003)
    return a, b


# ============================================================================================ characters
C = {}           # name -> dict(rig, body, track, ...)


def setup_characters(sc, coll):
    for n in ("aldric", "kaelen", "adrian", "guard"):
        C[n] = S.load_character(n, coll)
        log("loaded", n)
    g0 = C.pop("guard")
    g0["rig"].name = "guard01_rig"
    g0["body"].name = "guard01"
    C["guard01"] = g0
    for i in range(2, 11):
        C[f"guard{i:02d}"] = S.clone_character(g0, f"guard{i:02d}", coll)
    for k, c in C.items():
        c["rig"].rotation_mode = "XYZ"


def place(rig, loc, rot_z_deg):
    rig.location = loc
    rig.rotation_euler = (0, 0, math.radians(rot_z_deg))


def rig_world(rig, f, track_obj=None):
    """Rig object world matrix at frame f (from its keyed anchor, if any)."""
    a = rig.get("_anchor")
    if a is None:
        return rig.matrix_basis.copy()
    return a[f - 1]


# ============================================================================================ main
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--cams-only" in args:          # re-frame the cameras on the saved performance
        bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
        sc = bpy.context.scene
        for o in list(bpy.data.collections["S01_Cameras"].objects):
            bpy.data.objects.remove(o, do_unlink=True)
        import s01_cams as K
        K.run(sc, None, None, dict(TL=TL, SHOT=SHOT, N=N, LINES=LINES, sh=sh, log=log))
        sc.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=False)
        log("saved cams", OUT_BLEND)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, N
    R = build_set(sc)
    log("set built")
    chars = S.collection("S01_Characters")
    props = S.collection("S01_Props")
    ctrl = S.collection("S01_Controls")
    setup_characters(sc, chars)
    import s01_perf as P
    P.run(sc, R, C, props, ctrl, dict(TL=TL, SHOT=SHOT, N=N, LINES=LINES, sh=sh, floor_z=floor_z,
                                      make_spear=make_spear, make_document=make_document, log=log, CLIP=CLIP,
                                      KNEEL_Y=KNEEL_Y, TR=TR))
    import s01_face as F
    F.run(sc, C, dict(TL=TL, SHOT=SHOT, N=N, LINES=LINES, sh=sh, log=log))
    import s01_cams as K
    cams = K.run(sc, R, C, dict(TL=TL, SHOT=SHOT, N=N, LINES=LINES, sh=sh, log=log))
    sound_strips(sc)
    preview_render_settings(sc)
    sc.frame_set(1)
    if "--no-save" not in args:
        bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=False)
        log("saved", OUT_BLEND)


def sound_strips(sc):
    se = sc.sequence_editor or sc.sequence_editor_create()
    strips = se.strips
    for i, l in enumerate(TL.lines):
        s = strips.new_sound(l["line"], l["wav"], channel=1 + (i % 2), frame_start=l["start"])
        s.volume = 1.0
    sc.render.ffmpeg.audio_codec = "AAC"


def preview_render_settings(sc):
    """Preview look: EEVEE, 960x540, no ink, no sun shadows (CPU-only budget); see README in report."""
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 540, 100
    r.use_freestyle = False
    ee = sc.eevee
    ee.taa_render_samples = 2
    ee.use_raytracing = False
    ee.use_shadows = False
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name == "Sun_Daylight":
            o.hide_render = True
    r.use_compositing = False


if __name__ == "__main__":
    main()
