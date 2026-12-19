"""Shorten Merchant v2 arms (telescoping along the arm chain; hand moved rigidly, not squashed).
Run from repo root:  python3 FILM_003_THE_SHADOW_MARKET/tools/fix_merchant_arms.py
In : raw/merchant_v2_fixed_longarms.glb   (output of fix_merchant_legs.py, 1.00 m tall, faces +X, arms along +-Y)
Out: raw/merchant_v2_fixed.glb ; review/merchant_fix_v2.png (sheet incl. hanging-arm check beside Mara 1.65 m)
Joint points (shoulder S, elbow E, wrist W, fingertip T) were measured from slice centroids of the mesh."""
import os, sys, math, tempfile
import bpy
import numpy as np
from mathutils import Vector

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(FILM, "02_Characters", "raw")
TARGET = 0.39           # shoulder->fingertip / height. This character's shoulder joint sits at only ~0.745 of
                        # height (long neck, big head), so the human 0.44 ratio would still put hanging fingertips
                        # near the knee; 0.39 lands them just below mid-thigh, which is the look we want.
HAND_SCALE = 0.85       # gloves were ~12.8% of height (human ~10.8%); uniform scale about the wrist, shape kept
R_ARM = 0.06            # vertices within this distance of the S-E-W-T chain belong to the arm
# per side (y sign): S, E, W, T  in the 1.0 m frame
J = {1: [(-0.065, 0.11, 0.245), (-0.050, 0.21, 0.068), (0.065, 0.325, 0.085), (0.126, 0.443, 0.105)],
     -1: [(-0.065, -0.11, 0.245), (-0.046, -0.21, 0.078), (0.063, -0.325, 0.106), (0.127, -0.443, 0.133)]}


def seg_param(P, A, B):
    d = B - A; t = ((P - A) @ d) / (d @ d)
    return t, np.linalg.norm(P - (A + np.clip(t, 0, 1)[:, None] * d), axis=1)


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def arm_ratio(j):
    S, E, W, T = map(np.array, j)
    return np.linalg.norm(E - S) + np.linalg.norm(W - E) + np.linalg.norm(T - W)


def arm_masks(V, sg):
    S, E, W, T = map(np.array, J[sg])
    side = (V[:, 1] * sg > 0.095) & (V[:, 2] > -0.03)
    u, d1 = seg_param(V, S, E); w, d2 = seg_param(V, E, W); h, d3 = seg_param(V, W, T)
    dist = np.minimum(np.minimum(d1, d2), d3)
    arm = side & ((dist < R_ARM) | (V[:, 1] * sg > W[1] - 0.01))
    return arm, u, w, h, S, E, W, T


def shorten(V):
    V = V.copy()
    for sg in (1, -1):
        arm, u, w, h, S, E, W, T = arm_masks(V, sg)
        hs = 1 + (HAND_SCALE - 1) * smooth((h + 0.15) / 0.25)    # blend in across the glove cuff
        V[arm] = W + (V[arm] - W) * hs[arm, None]
        T = W + (T - W) * HAND_SCALE
        L = arm_ratio([S, E, W, T]); hand = np.linalg.norm(T - W)
        k = (TARGET - hand) / (L - hand)          # scale for upper arm + forearm
        print(f"side {sg:+d}: arm before {L:.3f} -> target {TARGET:.3f} (upper/fore scale {k:.3f})")
        # upper-arm slide ramps in smoothly over the deltoid (first 35% of the upper arm)
        g = np.where(u < 0.35, smooth(u / 0.35) * u, u); g = np.clip(g, 0, 1)
        f = np.clip(w, 0, 1)
        past_elbow = w > 0
        g = np.where(past_elbow, 1.0, g)
        disp = -(1 - k) * (g[:, None] * (E - S) + np.where(past_elbow, f, 0)[:, None] * (W - E))
        V[arm] += disp[arm]
        J[sg] = [tuple(S), tuple(E - (1 - k) * (E - S)),
                 tuple(W - (1 - k) * (W - S)), tuple(T - (1 - k) * (W - S))]
        print(f"side {sg:+d}: arm after {arm_ratio(J[sg]):.3f}")
    return V


def hang(V):
    """Check pose: rotate each arm about the shoulder (around X) so shoulder->fingertip points straight down."""
    V = V.copy()
    for sg in (1, -1):
        arm, *_ , S, E, W, T = arm_masks(V, sg)
        a = (T - S) / np.linalg.norm(T - S); b = np.array([0, 0, -1.0])   # rotate S->T onto straight down
        ax = np.cross(a, b); sn = np.linalg.norm(ax); cs = a @ b; ax /= sn
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + sn * K + (1 - cs) * K @ K
        V[arm] = (V[arm] - S) @ R.T + S
        print(f"side {sg:+d}: hanging fingertip at {S[2] - np.linalg.norm(T - S) + 0.5:.3f} of height above floor")
    return V


def load(fn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, fn))
    o = [o for o in bpy.data.objects if o.type == "MESH"][0]
    V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V)
    return o, V.reshape(-1, 3)


def setv(o, V):
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()


def main():
    o, V = load("merchant_v2_fixed_longarms.glb")
    V2 = shorten(V)
    setv(o, V2)
    bpy.ops.export_scene.gltf(filepath=os.path.join(RAW, "merchant_v2_fixed.glb"), export_format="GLB",
                              export_draco_mesh_compression_enable=False)
    Vh = hang(V2)
    return Vh


def render_sheet(Vh, out):
    from PIL import Image, ImageDraw
    import importlib.util
    spec = importlib.util.spec_from_file_location("fl", os.path.join(FILM, "tools", "fix_merchant_legs.py"))
    H, W = 440, 300; tmp = tempfile.mkdtemp(); panels = []

    def reset():
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16
        sc.render.resolution_y = H
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.35, 0.35, 0.35, 1); bg.inputs[1].default_value = 0.6
        sc.view_settings.view_transform = "Standard"
        for nm, d, e in [("key", (-1, -1.2, 1.0), 4.0), ("fill", (1.3, -1, 0.4), 1.5), ("rim", (0.3, 1.5, 1.2), 3.0)]:
            L = bpy.data.lights.new(nm, "SUN"); L.energy = e; ob = bpy.data.objects.new(nm, L); sc.collection.objects.link(ob)
            ob.rotation_euler = (Vector(d).normalized() * -1).to_track_quat("-Z", "Y").to_euler()

    def shot(name, az, height, width_px, centre_y=0.0, cz=None):
        sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.sensor_fit = "VERTICAL"
        c.ortho_scale = height * 1.06; ob = bpy.data.objects.new("c", c); sc.collection.objects.link(ob)
        a = math.radians(az); t = Vector((0, centre_y, cz if cz is not None else 0))
        ob.location = t + Vector((math.sin(a) * 10, -math.cos(a) * 10, 0))
        ob.rotation_euler = (t - ob.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = ob
        sc.render.resolution_x = width_px; p = os.path.join(tmp, name + ".png")
        sc.render.filepath = p; bpy.ops.render.render(write_still=True); panels.append((name, p))
        bpy.data.objects.remove(ob)

    for fn, lab in [("merchant_v2_fixed_longarms.glb", "before (long arms)"), ("merchant_v2_fixed.glb", "after")]:
        reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, fn))
        for v, az in ([("front", 90)] if "long" in fn else [("front", 90), ("side", 0), ("3-4", 55)]):
            shot(f"{lab} {v}", az, 1.0, W)
    # hanging-arm check beside Mara, same ground line, merchant 1.95 m, Mara 1.65 m
    reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, "merchant_v2_fixed.glb"))
    m = [ob for ob in bpy.data.objects if ob.type == "MESH"][0]
    Vm = np.empty(len(m.data.vertices) * 3, np.float32); m.data.vertices.foreach_get("co", Vm); setv(m, hang(Vm.reshape(-1, 3)))
    m.scale = (1.95,) * 3; m.location = (0, -0.6, 1.95 * 0.5)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, "mara.glb"))
    new = [ob for ob in bpy.data.objects if ob not in before]; bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in new if ob.type == "MESH" for c in ob.bound_box]
    zlo = min(p.z for p in pts); zhi = max(p.z for p in pts); k = 1.65 / (zhi - zlo)
    for r in [ob for ob in new if ob.parent is None]:
        r.scale *= k; r.location = r.location * k + Vector((0, 0.6, -zlo * k))
    # mid-thigh guide line for the merchant (~0.53 of height above floor... fingertip norm ~0.38 of height)
    shot("hanging check 1.95 m vs Mara 1.65 m", 90, 1.95, int(W * 1.6), 0.0, 1.95 / 2)
    xs = [0]
    for _, p in panels: xs.append(xs[-1] + Image.open(p).size[0])
    sheet = Image.new("RGB", (xs[-1], H + 30), (89, 89, 89)); d = ImageDraw.Draw(sheet)
    for i, (lab, p) in enumerate(panels):
        sheet.paste(Image.open(p).convert("RGB"), (xs[i], 30)); d.text((xs[i] + 10, 8), lab, fill=(240, 240, 240))
    sheet.save(out); print("saved", out)


if __name__ == "__main__":
    Vh = main()
    render_sheet(Vh, os.path.join(FILM, "review", "merchant_fix_v2.png"))
