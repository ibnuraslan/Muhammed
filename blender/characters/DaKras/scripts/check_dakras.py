"""DaKras asset checks on the EXACT delivered file (run with --factory-startup: no add-ons, as on the farm).
    blender --factory-startup -b DaKras_v001.blend --python check_dakras.py -- <out.json>

1. FILE      libraries, missing/unpacked images, fonts, drivers, texts, rig/collection layout, file size
2. SELF      finger scan of his own hands against his OWN body, clothes and the other hand (the studio scan below
             only tests hands against props/sets, which an asset file does not have), in three poses:
             rest (relaxed fingers), idle (arms hanging by the thighs, elbows a little bent), and hands-on-hips-front
             (hands resting in front of the thighs). A finger phalanx counts as a hit when its axis crosses a
             surface more than TOL deep or lies inside a closed surface (same rule as finger_scan.py).
3. TEXTURE   (structural part of the studio texture check) every image packed and non-empty, each object uses its own
             textures (no swapped/merged images: pixel-hash duplicates are listed), alpha kept on the card textures
             (hair, brows, lashes, beard, print: LESSONS 3 black-band bug), no third-party logo textures left.
             The render part (0 % pink pixels, every texture on the right object) is done on the turnaround stills.
Prints CHECK lines and writes the JSON report. Exit summary line: CHECK_SUMMARY ..."""
import bpy, sys, os, json, math, hashlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
TOL = 0.003
rep = {}
D = bpy.data; sc = bpy.context.scene

# ------------------------------------------------------------------ 1. FILE
f = {}
f["libraries"] = [l.filepath for l in D.libraries]
f["images_missing_or_unpacked"] = [i.name for i in D.images if i.source == 'FILE' and not i.packed_file]
f["images_empty"] = [i.name for i in D.images if i.source == 'FILE' and (i.size[0] == 0 or i.size[1] == 0)]
f["fonts_unpacked"] = [x.name for x in D.fonts if x.filepath != "<builtin>" and not x.packed_file]
f["texts"] = [t.name for t in D.texts]
drv = []
for idb in list(D.objects) + list(D.shape_keys):
    ad = getattr(idb, "animation_data", None)
    if ad:
        for fc in ad.drivers:
            drv.append((idb.name, fc.data_path, fc.driver.type, fc.driver.is_valid,
                        [(v.targets[0].id.name if v.targets[0].id else None) for v in fc.driver.variables]))
f["drivers"] = drv
f["drivers_invalid"] = [d for d in drv if not d[3] or d[2] == 'SCRIPTED']
RIG = D.objects.get("DaKras")
f["rig"] = RIG.type if RIG else None
f["rig_has_mpfb_default_bones"] = bool(RIG and all(b in RIG.data.bones for b in ("root", "spine01", "head", "wrist.L", "finger1-1.L", "finger5-3.R", "lowerarm01.L", "foot.R")))
f["rig_action"] = (RIG.animation_data.action.name if RIG and RIG.animation_data and RIG.animation_data.action else None)
f["hand_limits"] = sum(1 for pb in RIG.pose.bones for c in pb.constraints if c.name == "HandLimit") if RIG else 0
col = D.collections.get("DaKras")
f["collection_DaKras"] = sorted(o.name for o in col.objects) if col else None
f["parts_outside_collection"] = [o.name for o in RIG.children if col and o.name not in col.objects] if RIG else None
f["blend_mb"] = round(os.path.getsize(D.filepath) / 1e6, 1)
f["scene"] = dict(camera=sc.camera.name if sc.camera else None, res=(sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage),
                  fps=sc.render.fps, engine=sc.render.engine, samples=sc.cycles.samples, adaptive=sc.cycles.adaptive_threshold,
                  denoise=sc.cycles.denoiser, view=(sc.view_settings.view_transform, sc.view_settings.look))
body = D.objects["DaKras.body"]
f["shape_keys"] = {k.name: round(k.value, 2) for k in body.data.shape_keys.key_blocks} if body.data.shape_keys else {}
rep["file"] = f
for k, v in f.items(): print("CHECK file", k, v)

# ------------------------------------------------------------------ 2. SELF finger scan
PB = RIG.pose.bones
FING = [(i, j) for i in range(1, 6) for j in range(1, 4)]
PAD = 0.006
dg = bpy.context.evaluated_depsgraph_get()
bones = set(RIG.data.bones.keys())
gname = {g.index: g.name for g in body.vertex_groups}
helper_ids = {g.index for g in body.vertex_groups if g.name in ("HelperGeometry", "JointCubes")}
OWN = ("finger", "metacarpal", "wrist", "lowerarm")       # a hand's own skin: its own finger axes lie inside it
dom = []
for v in body.data.vertices:
    if any(g.group in helper_ids and g.weight > 0.5 for g in v.groups): dom.append(None); continue
    gg = [g for g in v.groups if gname.get(g.group, "") in bones]
    dom.append(gname[max(gg, key=lambda g: g.weight).group] if gg else None)

def bvh_mesh(o, keep=None):
    for m in o.modifiers:
        if m.type in ('SUBSURF', 'MULTIRES', 'MASK'): m.show_viewport = False   # keep vertex order = original (labels)
    dg.update(); ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
    if keep is None:
        V = [M @ v.co for v in me.vertices]; P = [tuple(p.vertices) for p in me.polygons]
    else:
        V = [M @ v.co for v in me.vertices]
        P = [tuple(p.vertices) for p in me.polygons if all(keep(i) for i in p.vertices)]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(V, P) if P else None

RAYS = [Vector((0.267, 0.535, 0.802)).normalized(), Vector((-0.71, 0.12, 0.69)).normalized(), Vector((0.31, -0.88, -0.36)).normalized()]
def scan_pose(label):
    bpy.context.view_layer.update(); dg.update()
    M = RIG.matrix_world; hits = {}
    # body without the mask modifiers' hidden parts is still a valid collider; the body index order is kept (no subsurf)
    for s in "LR":
        segs = []
        for i, j in FING:
            b = PB["finger%d-%d.%s" % (i, j, s)]; h = M @ b.head; t = M @ b.tail
            if j == 3: t = t + (t - h).normalized() * PAD
            segs.append(("f%d-%d" % (i, j), h, t))
        targets = {"body(-own hand/forearm)": bvh_mesh(body, keep=lambda vi, s=s: not (dom[vi] is None or (dom[vi].startswith(OWN) and dom[vi].endswith("." + s))))}
        for o in RIG.children:
            if o.type == 'MESH' and o is not body and not o.hide_render:
                targets[o.name] = bvh_mesh(o)
        for tn, t in targets.items():
            if t is None: continue
            hh = []
            for nm, h, t_ in segs:
                d = t_ - h; L = d.length
                hit = t.ray_cast(h, d / L, L)
                if hit[0] is not None and (t_ - hit[0]).length > TOL:
                    hh.append((nm, round((t_ - hit[0]).length * 1000, 1))); continue
                for q in (h.lerp(t_, 0.5), t_):
                    nl = t.find_nearest(q, 0.06)
                    if nl[0] is None or nl[3] <= TOL: continue
                    odd = 0
                    for dv in RAYS:
                        c_ = 0; o_ = q.copy()
                        for _ in range(30):
                            r_ = t.ray_cast(o_, dv)
                            if r_[0] is None: break
                            c_ += 1; o_ = r_[0] + dv * 1e-4
                        odd += c_ % 2
                    if odd >= 3: hh.append((nm + "*", round(nl[3] * 1000, 1))); break
            if hh: hits["%s|%s" % (s, tn)] = hh
        # clearance of the fingertips to the torso/thighs (informative)
    print("CHECK self", label, "hits", sum(len(v) for v in hits.values()), hits if hits else "")
    return hits

def rot_about(pbname, axis, deg):
    pb = PB[pbname]; hd = pb.head.copy()
    R = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-hd)
    pb.matrix = R @ pb.matrix; bpy.context.view_layer.update()

saved = {pb.name: (pb.rotation_mode, tuple(pb.rotation_quaternion), tuple(pb.rotation_euler), tuple(pb.location)) for pb in PB}
def restore():
    for pb in PB:
        m, q, e, l = saved[pb.name]; pb.rotation_mode = m; pb.rotation_quaternion = q; pb.rotation_euler = e; pb.location = l
    bpy.context.view_layer.update()

self_rep = {}
self_rep["rest"] = scan_pose("rest")
# idle: the arms drop from the MPFB rest A-pose to hang beside the thighs, elbows ~15 deg bent forward
for s, sg in (("L", 1), ("R", -1)):
    rot_about("upperarm01." + s, (0, 1, 0), 40 * sg)
    rot_about("lowerarm01." + s, (1, 0, 0), -15)
wr = {s: (RIG.matrix_world @ PB["wrist." + s].head) for s in "LR"}
print("CHECK idle wrists", {s: [round(x, 3) for x in v] for s, v in wr.items()})
self_rep["idle"] = scan_pose("idle")
restore()
# hands in front of the thighs (a common "listening" stance): arms down further, forearms forward
for s, sg in (("L", 1), ("R", -1)):
    rot_about("upperarm01." + s, (0, 1, 0), 44 * sg)
    rot_about("upperarm01." + s, (1, 0, 0), -10)
    rot_about("lowerarm01." + s, (1, 0, 0), -35)
self_rep["hands_front"] = scan_pose("hands_front")
restore()
rep["self_finger_scan"] = self_rep

# ------------------------------------------------------------------ 3. TEXTURE (structural)
t = {}
EXPECT = {   # object part -> substrings its image names must contain
    "body": ("young_lightskinned_male", "DaKras_beard", "young_caucasian_male", "sss.png"),
    "beard": ("DaKras_beard",), "male_casualsuit06": ("DaKras_suit", "DaKras_print", "male_casualsuit06_ao"),
    "shoes05": ("DaKras_shoes", "shoes05_normal"), "short02": ("short02",), "eyebrow001": ("eyebrow001",),
    "eyelashes01": ("eyelashes01",), "teeth_base": ("teeth",), "tongue01": ("tongue01",), "high-poly": ("",)}
def imgs_of(m):
    out = []; seen = set()
    def walk(nt):
        if nt is None or nt.name in seen: return
        seen.add(nt.name)
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE':
                out.append(n.image.name if n.image else None)
            if n.type == 'GROUP': walk(n.node_tree)
    if m and m.use_nodes: walk(m.node_tree)
    return out
wrong = []; none_img = []; per_obj = {}
for o in RIG.children:
    if o.type != 'MESH': continue
    part = o.name.split(".", 1)[1]
    names = [n for m in o.data.materials for n in imgs_of(m)]
    per_obj[part] = sorted(set(str(n) for n in names))
    for n in names:
        if n is None: none_img.append(o.name); continue
        if part in EXPECT and not any(k in n for k in EXPECT[part]): wrong.append((o.name, n))
t["images_per_object"] = per_obj
t["image_on_wrong_object"] = wrong
t["empty_image_nodes"] = none_img
# pixel-hash duplicates (the old packager bug merged different textures by base name)
hashes = {}
for im in D.images:
    if im.size[0] == 0: continue
    px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px)
    hashes.setdefault(hashlib.md5(px.tobytes()).hexdigest(), []).append(im.name)
t["identical_pixel_groups"] = [v for v in hashes.values() if len(v) > 1]
# alpha kept on card textures
alpha = {}
for im in D.images:
    if any(k in im.name for k in ("short02", "eyebrow", "eyelashes", "DaKras_beard", "DaKras_print")):
        px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px)
        a = px.reshape(-1, im.channels)[:, 3] if im.channels == 4 else None
        alpha[im.name] = dict(channels=im.channels, transparent_frac=(round(float((a < 0.5).mean()), 3) if a is not None else None))
t["card_alpha"] = alpha
t["card_alpha_lost"] = [k for k, v in alpha.items() if v["channels"] != 4 or not v["transparent_frac"]]
t["thirdparty_logo_textures"] = [im.name for im in D.images if im.name.startswith(("male_casualsuit06_diffuse", "male_casualsuit06_normal", "shoes05_diffuse"))]
rep["texture"] = t
for k, v in t.items(): print("CHECK tex", k, v)

self_hits = sum(len(h) for p in self_rep.values() for h in p.values())
ok_file = not (f["libraries"] or f["images_missing_or_unpacked"] or f["images_empty"] or f["fonts_unpacked"] or f["drivers_invalid"]
               or not f["rig_has_mpfb_default_bones"] or f["rig_action"] or f["parts_outside_collection"])
ok_tex = not (wrong or none_img or t["card_alpha_lost"] or t["thirdparty_logo_textures"])
rep["summary"] = dict(file="PASS" if ok_file else "FAIL", self_finger_hits=self_hits, texture_structural="CLEAN" if ok_tex else "FAIL")
json.dump(rep, open(OUT, "w"), indent=1, default=str)
print("CHECK_SUMMARY", rep["summary"])
