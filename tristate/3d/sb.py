"""Storyboard runner: one Blender process per base shot renders its A still and any second angles (b, c...).
    SCRATCH=<dir> python sb.py P1-05 [P1-06 ...]            -> $OUT/P1-05.png, P1-05b.png ...
Sets are built once and cached as .blend files ($SCRATCH/tri_cache/set_<NAME>.blend); a shot opens its set, adds its
people / props / lights / cameras and renders. Every shot module (sb_p1.py ...) maps a base id to a function that
returns dict(cams=[(loc, target, lens[, fstop]), ...], mood=..., luma=(lo, hi))."""
import os, sys, json, math, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector as V
import tk as T

OUT = os.environ.get("OUT", os.path.join(os.environ.get("SCRATCH", "/tmp"), "sb_raw"))
CACHE = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache")
ROWS = {}
for pn, P in json.load(open(os.path.join(ROOT, "shots", "shots.json"))).items():
    for r in P["rows"]:
        ROWS[r["id"]] = r


def open_set(name, builder, res=(960, 540), spp=12):
    """Open the cached set .blend, building (and caching) it first if needed."""
    path = os.path.join(CACHE, f"set_{name}.blend")
    if not os.path.exists(path) or os.environ.get("REBUILD") == name:
        T.setup(res, spp)
        builder()
        bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    T.ST.update(figs=[], mats={}, tex={}); T.ST.pop("_bvh", None)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res; sc.cycles.samples = spp
    return sc


def alt_cam(cam, k):
    """A second angle for an auto-split shot: orbit the target 35-50 deg and move in ~25 %."""
    loc, tgt, lens = V(cam[0]), V(cam[1]), cam[2]
    d = loc - tgt; ang = math.radians((38 if k % 2 else -46))
    rx = d.x * math.cos(ang) - d.y * math.sin(ang); ry = d.x * math.sin(ang) + d.y * math.cos(ang)
    nd = V((rx, ry, d.z * (0.8 if k % 2 else 1.15))) * 0.78
    return (tuple(tgt + nd), tuple(tgt), lens * 1.15) + tuple(cam[3:])


def cam_inside(loc):
    """Names of solid objects whose world bounding box contains the camera (camera inside furniture / vehicles)."""
    p = V(loc); bad = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render:
            continue
        bb = [o.matrix_world @ V(c) for c in o.bound_box]
        lo = V((min(b.x for b in bb), min(b.y for b in bb), min(b.z for b in bb)))
        hi = V((max(b.x for b in bb), max(b.y for b in bb), max(b.z for b in bb)))
        if (hi - lo).x * (hi - lo).y * (hi - lo).z > 60 or min(hi - lo) < 0.05:
            continue                      # rooms, ground, walls (thin) are not 'solids'
        if all(lo[i] < p[i] < hi[i] for i in range(3)):
            bad.append(o.name)
    return bad


def run(base):
    pn = int(base[1:base.index("-")])
    mod = importlib.import_module(f"sb_p{pn}")
    fn = getattr(mod, base.replace("-", "_"))
    t0 = time.time()
    spec = fn()
    if base[-1].isalpha():               # a second shot with its own scene (own function, e.g. P2_18b)
        ids = [base]
    else:
        ids = [i for i in ROWS if i == base or (i.startswith(base) and len(i) == len(base) + 1
                                                 and not hasattr(mod, i.replace("-", "_")))]
    cams = spec["cams"]
    lo, hi = spec.get("luma", (24.0, 30.0))
    if ROWS[base]["kind"] in ("CIN", "MAC"):
        lo, hi = max(lo, 24.0), max(hi, 30.0)          # hub v2: readable frames, mean luma ~24-30
    else:
        lo, hi = max(lo, 32.0), max(hi, 44.0)          # explainers / maps: blue-grey ground, never black
    c0 = V(spec["cams"][0][0])
    far = c0.z > 12                        # aerials: thinner fog that starts further out
    gk = dict(fog=None if ROWS[base]["kind"] in ("EXP", "MAP") else
              (dict(start=25, depth=90, amount=0.35) if far else dict(start=7, depth=45, amount=0.5)))
    gk.update(spec.get("grade", {}))
    T.grade(**gk)
    for o in bpy.data.objects:                 # lamps never show as glowing balls in frame
        if o.type == 'LIGHT':
            o.visible_camera = False
    for k, sid in enumerate(sorted(ids)):
        c = cams[k] if k < len(cams) else alt_cam(cams[0], k)
        if base[-1].isalpha():
            c = cams[0]
        cam = T.camera(c[0], c[1], lens=c[2], fstop=c[3] if len(c) > 3 else None)
        bad = cam_inside(c[0])
        if bad:
            print("CAM_INSIDE", sid, bad[:5])
        bpy.context.scene.camera = cam
        p = os.path.join(OUT, sid + ".png")
        T.render_to_luma(p, target=(lo + hi) / 2, lo=lo, hi=hi)
    if spec.get("clip", True) and T.ST["figs"]:
        try:
            rep = T.clipcheck(base)
            print("CLIP", base, len(rep))
        except Exception as e:
            print("CLIPCHECK_FAIL", base, e)
    print("SHOT", base, f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for b in sys.argv[1:]:
        run(b)
