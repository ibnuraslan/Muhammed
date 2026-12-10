"""No stretch longer than 0.7 s without a person: blender -b film.blend --python person_check.py -- [max_frames=42]
A person is on screen in a frame when at least 2 of their sample points (head, neck, chest, pelvis, shoulders, elbows,
hands, knees, feet) project inside the frame and a ray from the camera reaches them (or their clothes) unblocked.
Frames where the white flash card is 80 % or more opaque count as having no person."""
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MAXF = int(a[0]) if a else 42
sc = bpy.context.scene; cam = sc.camera
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and "finger1-3.L" in o.data.bones]
BONES = ["head", "neck01", "spine03", "spine05", "root", "upperarm01.L", "upperarm01.R", "lowerarm01.L", "lowerarm01.R",
         "wrist.L", "wrist.R", "lowerleg01.L", "lowerleg01.R", "foot.L", "foot.R"]
card = bpy.data.objects.get("FlashCard")
fm = bpy.data.materials.get("FlashWhite")
fac = next((n.inputs["Fac"] for n in fm.node_tree.nodes if n.type == 'MIX_SHADER'), None) if fm else None
none_frames = []; who = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    if card and not card.hide_render and fac is not None and fac.default_value >= 0.8:
        none_frames.append(f); continue
    origin = cam.matrix_world.translation; seen = []
    for r in rigs:
        kids = {c.name for c in r.children}
        if not any(not bpy.data.objects[n].hide_render for n in kids): continue
        n_ok = 0
        for bn in BONES:
            pb = r.pose.bones.get(bn)
            if pb is None: continue
            p = r.matrix_world @ ((pb.head + pb.tail) / 2)
            v = world_to_camera_view(sc, cam, p)
            if not (0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0 and v.z > cam.data.clip_start): continue
            d = p - origin; L = d.length
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, origin, d.normalized(), distance=L + 0.05)
            if not hit or ob.name in kids or (loc - origin).length > L - 0.06:
                n_ok += 1
                if n_ok >= 2: break
        if n_ok >= 2: seen.append(r.name)
    if not seen: none_frames.append(f)
    who[f] = seen
runs = []
for f in none_frames:
    if runs and f == runs[-1][1] + 1: runs[-1][1] = f
    else: runs.append([f, f])
longest = max((b - a + 1 for a, b in runs), default=0)
for a_, b_ in runs: print("NOPERSON", a_, b_, b_ - a_ + 1)
print("PERSON_CHECK longest_no_person_frames", longest, "PASS" if longest <= MAXF else "FAIL", "limit", MAXF)
