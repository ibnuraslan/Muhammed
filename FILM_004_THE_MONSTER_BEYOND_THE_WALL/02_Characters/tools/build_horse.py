"""FILM_004 horses: Tripo auto-rigged (quadruped) GLB -> true withers height, feet z=0, facing +X -> .blend + check render.
    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/build_horse.py -- horse_black [horse_mare]
Rig = Tripo 'quadruped' skeleton (our in-house rig is biped-only). Check sheet: rest + a few bent bones (neck, a leg).
"""
import os, sys, json, math
import numpy as np
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(FILM, "02_Characters", "raw")
FINAL = os.path.join(FILM, "02_Characters", "final")
CHECK = os.path.join(FILM, "review", "final_checks")
SPEC = json.load(open(os.path.join(FILM, "02_Characters", "prompts_secondary.json")))["_animals"]


def world_pts(meshes):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh()
        a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
        M = np.array(o.matrix_world); out.append(a @ M[:3, :3].T + M[:3, 3])
        e.to_mesh_clear()
    return np.concatenate(out)


def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, f"{name}_rigged.glb"))
    objs = list(sc.objects)
    arm = next((o for o in objs if o.type == "ARMATURE"), None)
    # keep only skinned meshes (the Tripo rig export carries a stray placeholder 'Icosphere')
    meshes = [o for o in objs if o.type == "MESH" and (o.parent == arm or any(m.type == "ARMATURE" for m in o.modifiers))]
    for o in [o for o in objs if o.type == "MESH" and o not in meshes]:
        print("[horse] removing stray mesh", o.name); bpy.data.objects.remove(o)
    objs = [o for o in sc.objects]
    root = bpy.data.objects.new(name + "_root", None); sc.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    P = world_pts(meshes)
    ext = P.max(0) - P.min(0)
    # long axis of the body (x or y) -> rotate so the body runs along X; head direction decided below
    if ext[1] > ext[0]:
        root.rotation_euler.z = math.radians(90)
        bpy.context.view_layer.update(); P = world_pts(meshes)
    lo, hi = P.min(0), P.max(0)
    L = hi[0] - lo[0]
    # head end = the end whose top is highest (neck/head up)
    endA = P[P[:, 0] > hi[0] - 0.15 * L, 2].max(); endB = P[P[:, 0] < lo[0] + 0.15 * L, 2].max()
    if endB > endA:
        root.rotation_euler.z += math.pi
        bpy.context.view_layer.update(); P = world_pts(meshes); lo, hi = P.min(0), P.max(0)
    # withers ~ back top in the 35-55% band from the head end
    mid = P[(P[:, 0] < hi[0] - 0.25 * L) & (P[:, 0] > hi[0] - 0.45 * L)]
    withers_now = np.percentile(mid[:, 2], 99) - lo[2]
    k = SPEC[name]["withers"] / withers_now
    root.scale = (k, k, k)
    bpy.context.view_layer.update(); P = world_pts(meshes); lo, hi = P.min(0), P.max(0)
    root.location = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    bpy.context.view_layer.update()
    print("[horse]", name, "scale", round(k, 4), "bones", len(arm.data.bones) if arm else 0)
    for o in meshes:
        o["height_withers_m"] = SPEC[name]["withers"]; o["facing"] = "+X"
    os.makedirs(FINAL, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(FINAL, name + ".blend"), compress=True)
    check(name, arm)


def check(name, arm):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.21, 0.24, 1)
    ld = bpy.data.lights.new("key", "SUN"); ld.energy = 3.5; lo_ = bpy.data.objects.new("key", ld)
    sc.collection.objects.link(lo_); lo_.rotation_euler = (math.radians(55), 0, math.radians(-40))
    cd = bpy.data.cameras.new("cam"); cd.lens = 40; co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co)
    co.location = (2.5, -6.5, 1.4); co.rotation_euler = (Vector((0, 0, 1.0)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 800, 520
    arm.hide_render = True
    shots = []
    for tag in ("rest", "posed"):
        if tag == "posed":
            # bend: every 3rd bone 25 deg about local X - crude but shows the weights follow the skeleton
            for i, pb in enumerate(arm.pose.bones):
                if i % 3 == 1:
                    pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(25), 0, 0)
            bpy.context.view_layer.update()
        p = os.path.join(CHECK, f"_{name}_{tag}.png"); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); shots.append(p)
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in shots]
    S = Image.new("RGB", (1600, 520)); S.paste(ims[0], (0, 0)); S.paste(ims[1], (800, 0))
    S.save(os.path.join(CHECK, f"{name}_rig.png"))
    for p in shots:
        os.remove(p)
    print("SHEET", os.path.join(CHECK, f"{name}_rig.png"))


if __name__ == "__main__":
    for n in sys.argv[sys.argv.index("--") + 1:]:
        build(n)
