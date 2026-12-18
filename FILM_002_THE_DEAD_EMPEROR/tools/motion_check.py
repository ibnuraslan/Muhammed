"""Body-motion check: low-res clips of a rigged character acting (walk / idle / talk / look / sit / pick-up),
front + side views side by side, Workbench (textured) or low-sample EEVEE, mp4 via ffmpeg.

Usage (run from the film folder):
  python3 tools/motion_check.py CHAR SHOT[,SHOT...] [--mode before|after] [--out DIR] [--eevee] [--res 640x360]
SHOT: walk, idle, talk, look, sit, pickup (see SHOTS below).  --mode before = raw mocap.retarget defaults
(the old pipeline), after = lib/acting.py.  Output: OUT/CHAR_SHOT_MODE.mp4 (+ a contact sheet png).
The character .blend is opened read-only (never saved)."""
import os, sys, math, subprocess, shutil, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "02_Characters"))
import bpy
from mathutils import Vector

CLIPS = "/home/user/Muhammed/STUDIO/mocap/clips/"
OUT = "/tmp/claude-0/s/815176734357/scratchpad/motion"


def open_char(name, cloth=False):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "02_Characters", "rigged", name + ".blend"))
    rig = bpy.data.objects[name + "_rig"]
    if not cloth:
        for o in bpy.data.objects:
            for m in getattr(o, "modifiers", []):
                if m.type == "CLOTH":
                    m.show_viewport = m.show_render = False
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.render.fps_base = 1
    return sc, rig


def stage(sc, eevee=False, res=(640, 360)):
    """Floor with a 0.5 m grid (foot sliding is visible), sun lights, neutral world."""
    me = bpy.data.meshes.new("floor")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=80, y_segments=80, size=20)
    bm.to_mesh(me); bm.free()
    floor = bpy.data.objects.new("floor", me); sc.collection.objects.link(floor)
    mat = bpy.data.materials.new("floor_grid")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ck.inputs[0])
    ck.inputs["Color1"].default_value = (0.42, 0.40, 0.37, 1); ck.inputs["Color2"].default_value = (0.30, 0.29, 0.27, 1)
    nt.links.new(ck.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    mat.diffuse_color = (0.36, 0.35, 0.32, 1)
    floor.data.materials.append(mat)
    floor.scale = (1, 1, 1)
    # checker scale: object coords in metres, 1.0 => 0.5 m squares
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    if eevee:
        sc.render.engine = "BLENDER_EEVEE"
        try:
            sc.eevee.taa_render_samples = 4
        except Exception:
            pass
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.085, 0.095, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
        for rot, e, col in (((50, 0, 35), 3.2, (1, 0.86, 0.7)), ((65, 0, -145), 2.0, (0.55, 0.72, 1.0))):
            ld = bpy.data.lights.new("sun", "SUN"); ld.energy = e; ld.color = col
            lo = bpy.data.objects.new("sun", ld); sc.collection.objects.link(lo)
            lo.rotation_euler = [math.radians(a) for a in rot]
        sc.render.use_freestyle = False
    else:
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_shadows = True; sh.show_cavity = False
        sh.show_object_outline = False
        sc.render.use_freestyle = False
        w = bpy.data.worlds.new("w"); sc.world = w; w.color = (0.5, 0.53, 0.56)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    return cam


def hips(rig):
    return rig.matrix_world @ rig.pose.bones["root"].tail


def render_views(sc, cam, rig, f0, f1, path, views=("front", "side"), height=1.8, follow=True, label=""):
    """Render f0..f1 from each view (camera follows the hips horizontally, smoothed), hstack -> mp4."""
    tmp = path + "_frames"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    track = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        track.append(hips(rig).copy())
    # smooth the follow (a real camera operator lags; avoids hips bob in camera)
    R = 8
    sm = []
    for i in range(len(track)):
        a = track[max(0, i - R):i + R + 1]
        sm.append(sum(a, Vector()) / len(a))
    k = height / 1.8
    W, H = sc.render.resolution_x, sc.render.resolution_y
    sc.render.resolution_x = W // len(views)
    offs = {"front": Vector((-0.9, -4.6, 0.25)), "side": Vector((4.8, -0.6, 0.25)), "34": Vector((-2.6, -3.9, 0.3)),
            "back": Vector((0.8, 4.6, 0.25))}
    cam.data.lens = 35
    for v in views:
        for i, f in enumerate(range(f0, f1 + 1)):
            sc.frame_set(f)
            c = sm[i] if follow else sm[0]
            look = Vector((c.x, c.y, 0.92 * k))
            cam.location = look + offs[v] * k
            cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(tmp, f"{v}_{i:04d}.png")
            bpy.ops.render.render(write_still=True)
    sc.render.resolution_x = W
    ins = []
    for v in views:
        ins += ["-framerate", "24", "-i", os.path.join(tmp, f"{v}_%04d.png")]
    fc = "".join(f"[{i}:v]" for i in range(len(views))) + f"hstack=inputs={len(views)}" if len(views) > 1 else "null"
    if label:
        fc += f",drawtext=text='{label}':x=8:y=8:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.5"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", fc, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                                          "-crf", "26", path]
    subprocess.run(cmd, check=True)
    return path


# ----------------------------------------------------------------------------------- shots
# name: (clip, (t0, t1) seconds, in_place)
SHOTS_BEFORE = {
    "walk": ("07_04-slow-walk", (0.0, 3.8), False),
    "idle": ("111_28-standing-still", (0.0, 5.0), False),
    "talk": ("18_08-conversation-explain-with-hand-gestures-2-subjec", (2.0, 7.0), False),
    "look": ("139_03-looking-around", (0.0, 5.0), False),
    "sit": ("13_01-sit-on-high-stool-stand-up", (2.0, 9.0), False),
    "pickup": ("111_17-pick-up", (0.0, 5.0), False),
}


def before(rig, shot):
    import mocap
    clip, rng, inp = SHOTS_BEFORE[shot]
    src, _ = mocap.load_clip(CLIPS + clip + "_skeleton.glb")
    a = mocap.retarget(src, rig, start_frame=1, fps=24, src_range=rng, in_place=inp)
    rig.animation_data.action = a
    return mocap.clip_range(a)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("char"); ap.add_argument("shots")
    ap.add_argument("--mode", default="before"); ap.add_argument("--out", default=OUT)
    ap.add_argument("--eevee", action="store_true"); ap.add_argument("--res", default="640x360")
    ap.add_argument("--views", default="front,side"); ap.add_argument("--cloth", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    os.makedirs(a.out, exist_ok=True)
    for shot in a.shots.split(","):
        sc, rig = open_char(a.char, cloth=a.cloth)
        H = max((rig.matrix_world @ v.co).z for v in bpy.data.objects[a.char].data.vertices)
        cam = stage(sc, a.eevee, tuple(map(int, a.res.split("x"))))
        if a.mode == "before":
            f0, f1 = before(rig, shot)
        else:
            import acting
            f0, f1 = acting.demo(rig, shot, sc)
        sc.frame_start, sc.frame_end = f0, f1
        p = os.path.join(a.out, f"{a.char}_{shot}_{a.mode}.mp4")
        render_views(sc, cam, rig, f0, f1, p, a.views.split(","), height=H, label=f"{a.char} {shot} {a.mode}")
        print("CLIP", p, f0, f1)
