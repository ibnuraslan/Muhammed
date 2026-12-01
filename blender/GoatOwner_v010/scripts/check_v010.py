"""GoatOwner v010 audits on the evaluated (rendered) meshes.
blender -b B.blend --python check_v010.py -- <out.json> [step=2]
- PROP: the stick against the owner's body/head/hair (away from his fist) and against the goat
- GOAT-PERSON: the goat against the owner / the rescuer (triangle overlap)
- HAND: finger/wrist skin inside the own clothes or the other hand; the rescuer's hand inside the goat
- ROPE: rope points inside the goat (away from the collar) or inside the rescuer (away from her fist)
- GROUND: any body vertex under the walkable surface (yard, treads, deck) by more than 1.5 cm"""
import bpy, sys, json, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "layout.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 2
sc = bpy.context.scene; O = bpy.data.objects
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [p.vertices[:] for p in me.polygons]
    e.to_mesh_clear(); return vs, fs
def bvh(o):
    vs, fs = ev(o); return BVHTree.FromPolygons(vs, fs), vs, fs
def visible(o): return not o.hide_render
def bone_w(r, b): return r.matrix_world @ r.pose.bones[b].head
OW, RS, GR = O["Owner"], O["Rescuer"], O["Goat_rig"]
own = {"body": O["Owner.body"], "clothes": O["Owner.clothes"]}
hair_o = [c for c in OW.children if "short02" in c.name][0]
res = {"body": O["Rescuer.body"], "clothes": O["Rescuer.clothes"]}
GB, ST, RO = O["Goat_body"], O["Stick"], O["Rope"]
# hand-dominated vertex sets on the base meshes (for HAND)
def hand_verts(body, rig, s):
    names = {b.name for b in rig.data.bones if b.name.startswith(("finger", "wrist", "metacarpal")) and b.name.endswith("." + s)}
    idx = {g.index for g in body.vertex_groups if g.name in names}
    out = set()
    for v in body.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        if best is not None and best.group in idx and best.weight > 0.5: out.add(v.index)
    return out
HV = {(n, s): hand_verts(b, r, s) for n, b, r in (("owner", own["body"], OW), ("rescuer", res["body"], RS)) for s in "LR"}
from bpy_extras.object_utils import world_to_camera_view as w2c
def in_view(p, m=0.0):
    c = w2c(sc, sc.camera, p); return c.z > 0 and -m <= c.x <= 1 + m and -m <= c.y <= 1 + m
issues = []
prev_g = None
def flag(kind, f, msg):
    issues.append({"kind": kind, "frame": f, "msg": msg}); print("FLAG", kind, f, msg)
STORY = {"goat": ("Goat_body",), "stick": ("Stick",), "rope": ("Rope",), "owner": ("Owner.body",), "rescuer": ("Rescuer.body",)}
for f in range(1, sc.frame_end + 1, STEP):
    sc.frame_set(f)
    # VIS: exactly one instance of each story object (no duplicates left on screen)
    for k, names in STORY.items():
        n = sum(1 for o in O if o.type in ('MESH', 'CURVE') and not o.hide_render and (o.name.split(".")[0] + ("." + o.name.split(".")[1] if "." in o.name and o.name.split(".")[1] in ("body",) else "")) in names)
        if n > 1: flag("VIS", f, "%d visible copies of the %s" % (n, k))
    gb, gv, gf = bvh(GB)
    # FRAME: a readable subject (a head) in every frame; POP: the goat may only jump where it is out of view
    heads = [("owner", (bone_w(OW, "eye.L") + bone_w(OW, "eye.R")) / 2, True), ("goat", bone_w(GR, "head"), True),
             ("rescuer", (bone_w(RS, "eye.L") + bone_w(RS, "eye.R")) / 2, visible(RS))]
    if not any(v and in_view(p, -0.03) for n, p, v in heads): flag("FRAME", f, "no head in view")
    gp = bone_w(GR, "torso")
    if prev_g is not None and (gp - prev_g).length > 0.12 * STEP and (in_view(gp, 0.1) or in_view(prev_g, 0.1)):
        flag("POP", f, "goat jumps %.2f m in view" % (gp - prev_g).length)
    prev_g = gp
    ob = {k: bvh(v) for k, v in own.items()}
    # PROP: stick
    if visible(ST):
        sb, sv, sf = bvh(ST)
        wr = bone_w(OW, "wrist.R"); held = f < 792
        for k, (b, vs, fs) in list(ob.items()) + [("hair", bvh(hair_o))]:
            pairs = sb.overlap(b)
            bad = [p for p in pairs if not held or min((sv[i] - wr).length for i in sf[p[0]]) > 0.16]
            if bad: flag("PROP", f, "stick through owner %s (%d tris)" % (k, len(bad)))
        if sb.overlap(gb): flag("PROP", f, "stick through the goat")
    # GOAT vs people
    for k, (b, vs, fs) in ob.items():
        n = len(gb.overlap(b))
        if n: flag("GOAT-PERSON", f, "goat into owner %s (%d)" % (k, n))
    if visible(RS):
        rb = {k: bvh(v) for k, v in res.items()}
        for k, (b, vs, fs) in rb.items():
            n = len(gb.overlap(b))
            if n:
                # the resting hand on the goat's back: only count if it is not her hand
                flag("GOAT-PERSON", f, "goat into rescuer %s (%d)" % (k, n))
    # HAND: skin near the hand bones (evaluated mesh, by distance) inside the own clothes / the other hand / the goat
    for who, d, rig in (("owner", own, OW), ("rescuer", res, RS)):
        if not visible(rig): continue
        bv, bf = ev(d["body"]); cb = BVHTree.FromPolygons(*ev(d["clothes"]))
        hands = {}
        for s_ in "LR":
            pts = [bone_w(rig, b.name) for b in rig.data.bones if b.name.endswith("." + s_) and b.name.startswith("finger") and not b.name.startswith("finger1-1")]
            sel = {i for i, v in enumerate(bv) if min((v - p).length for p in pts) < 0.035}
            hf = [p for p in bf if all(i in sel for i in p)]
            if not hf: continue
            hb = BVHTree.FromPolygons(bv, hf); hands[s_] = hb
            n = len(hb.overlap(cb))
            if n > 4: flag("HAND", f, "%s %s hand into own clothes (%d)" % (who, s_, n))
            n = len(hb.overlap(gb))
            if n > 2: flag("HAND", f, "%s %s hand into the goat (%d)" % (who, s_, n))
        if len(hands) == 2 and hands["L"].overlap(hands["R"]): flag("HAND", f, "%s hands into each other" % who)
    # ROPE
    if visible(RO):
        dg = bpy.context.evaluated_depsgraph_get(); e = RO.evaluated_get(dg); me = e.to_mesh()
        rp = [RO.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
        col = O["Goat_collar"]; cc = col.matrix_world.translation
        fist = bone_w(RS, "finger3-1.L")
        inside = 0
        for p in rp[::4]:
            if (p - cc).length < 0.22 or (p - fist).length < 0.10: continue
            h = gb.find_nearest(p)
            if h[0] is not None and (p - h[0]).dot(h[1]) < -0.002: inside += 1
        if inside > 3: flag("ROPE", f, "rope inside the goat (%d pts)" % inside)
        if min(p.z for p in rp) < -0.005: flag("ROPE", f, "rope under the ground")
    # GROUND
    for nm, obj in (("owner", own["clothes"]), ("owner body", own["body"]), ("goat", GB), ("rescuer", res["clothes"]), ("rescuer body", res["body"])):
        if not visible(obj): continue
        vs = ob["clothes" if nm == "owner" else "body"][1] if nm.startswith("owner") else (gv if nm == "goat" else ev(obj)[0])
        worst = min(v.z - ground_z(v.x, v.y) for v in vs[::3])
        if worst < -0.015: flag("GROUND", f, "%s %.3f m under the surface" % (nm, worst))
json.dump(issues, open(OUT, "w"), indent=1)
kinds = {}
for i in issues: kinds.setdefault(i["kind"], []).append(i["frame"])
for k, fr in kinds.items(): print("SUMMARY", k, len(fr), "frames", fr[:12], "..." if len(fr) > 12 else "")
print("CHECK_DONE", len(issues))
