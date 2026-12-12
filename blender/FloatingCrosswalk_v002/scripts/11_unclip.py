"""Final unclip pass (render-check round 3): no body part may cross a roller pole or a steering-wheel rim.

blender -b in.blend --python 11_unclip.py -- out.blend [F0 F1]

Runs after 07_tube_grip / 08_merge_halves. body_prop_cross still found three kinds of crossing:
1. Painters: the pole's top end, beside the gripping right hand, sank ~8 mm into the belly while painting, and
   while carrying, the 07 re-grip pulled the right upper arm back into the pole that 09 had cleared.
   -> the roller AND the IK targets of the hands holding it move together, sideways off the body (the grip is
   untouched); painting poles go straight out from the spine. While carried (overhead shot, painters ~60 px)
   only the pole moves (moving the hand dragged the arm back into it). Offsets are measured on the evaluated
   body + clothes (hands and forearms of holding hands excluded), dilated, smoothed, re-measured twice.
2. Fingertips ~1 mm inside a pole / rim on in-between frames (fists are keyed every few frames).
   -> per frame, a finger whose edges cross the prop surface or whose skin is within MARGIN of it is opened
   (rotation slerped toward the flat rest pose) until it clears; a palm that touches it moves its IK target
   away from the tube's centre line. Results are dilated over neighbouring frames and keyed every frame.
3. MPFB helper geometry (tights/skirt helpers) that each body's Mask modifier removes at render still crossed props
   in the checker (it turns Mask off): the POV driver's thighs. The never-rendered helper vertices are deleted
   from every character body that has the "body" Mask.
4. The painters' right hands hold the pole 6 cm below its top, so thumbs crossed the end cap: the pole mesh is
   extended 7 cm upward at the top.
5. Snap turns in the walk keys (W1 at 555, W2 at 495 and 619: 84-133 deg in two frames) are eased over 24 frames.
6. Wrist rotation limits are off on gripping hands; the red car's wheel mesh turns 60 deg (spokes off the hands);
   carried rollers rest on the right shoulder (step 0b); a palm / thumb / forearm on a pole moves the pole instead.
Every value is solved in memory first; all original values are read before any key is written.
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene; O = bpy.data.objects
F0, F1 = (int(a[1]), int(a[2])) if len(a) > 2 else (sc.frame_start, sc.frame_end)
POLE_END = 1.20; POLE_R = 0.013
CLEAR = 0.008            # pole surface -> skin / cloth
MARGIN = 0.0004          # finger skin -> prop surface (palms: crossing edges only; a palm may rest on a rim)
SMOOTH = 5
HOLD = 0.10              # IK target within this of the tube centre line = that hand holds it
PAINT = [("W1", "Roller1"), ("W2", "Roller2")]
JOBS = [("W1", "pole", "Roller1"), ("W2", "pole", "Roller2"),
        ("Driver1", "rim", "Car1_Steering_wheel_GEN4DR_INTERIOR_0"), ("Driver", "rim", "Car2_Steering_wheel_GEN4DR_INTERIOR_0")]
F = list(range(F0, F1 + 1))
P1_END = 760             # painters hold the rollers only in the first part of the film

# 3. helper geometry ----------------------------------------------------------------------------------
def body_of(rn):
    return [o for o in O[rn].children if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)
            and len(o.data.vertices) > 5000][0]
import time; T0 = time.time()
for rn in ("W1", "W2", "Driver1", "Driver"):
    b = body_of(rn); g = b.vertex_groups.get("body")
    if not any(m.type == 'MASK' and m.vertex_group == "body" and not m.invert_vertex_group for m in b.modifiers): continue
    if g is None: continue
    keep = set(v.index for v in b.data.vertices if any(x.group == g.index and x.weight > 0 for x in v.groups))
    if len(keep) < len(b.data.vertices):
        bm = bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table()
        dead = [v for v in bm.verts if v.index not in keep]; n = len(dead)
        bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(b.data); bm.free(); b.data.update()
        print("UNCLIP helper verts deleted", rn, n, flush=True)

# 4. the painters' right hands grip 6 cm below the pole's top, so thumbs crossed its end cap: the pole's top
#    end is extended upward (the hand now wraps round tube, not the cap) -----------------------------------
TOP_EXT = 0.07
for on in ("Roller1", "Roller2"):
    me = O[on].data
    if O[on].get("top_ext"): continue
    for v in me.vertices:
        if v.co.y < 0.01: v.co.y -= TOP_EXT
    me.update()
    for o2 in O:
        if o2.type == 'MESH' and o2.data == me: o2["top_ext"] = TOP_EXT
    print("UNCLIP pole top extended", on, me.name, flush=True)

# 5. the red driver's left thumb and index lay over a spoke of his wheel (crossings 10-15 cm from the hub; the
#    rim is at 17 cm): the wheel mesh turns 60 deg about its own axis (spokes clear of both hands; tested -90..90)
WHEEL_TURN = 60.0
w_ = O["Car2_Steering_wheel_GEN4DR_INTERIOR_0"]
if not w_.get("spoke_turn"):
    V_ = np.array([v.co[:] for v in w_.data.vertices]); c_ = V_.mean(0); _, _, vt_ = np.linalg.svd(V_ - c_, full_matrices=False)
    Rm = np.array(Matrix.Rotation(math.radians(WHEEL_TURN), 3, Vector(vt_[2].tolist())))
    w_.data.vertices.foreach_set("co", ((V_ - c_) @ Rm.T + c_).ravel()); w_.data.update(); w_["spoke_turn"] = WHEEL_TURN
    print("UNCLIP red car wheel turned", WHEEL_TURN, flush=True)

MODS = []
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK"): MODS.append((m, m.show_viewport)); m.show_viewport = False

def fcurves(obj):
    out = []; ad = obj.animation_data
    if not (ad and ad.action): return out
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def rim_circle(wheel):
    V = np.array([v.co[:] for v in wheel.data.vertices]); c = V.mean(0)
    _, _, vt = np.linalg.svd(V - c, full_matrices=False); n = vt[2]
    r = np.linalg.norm((V - c) - np.outer((V - c) @ n, n), axis=1)
    rim = V[r > r.max() * 0.80]; h = (rim - c) @ n; c = c + n * float(np.median(h))
    rr = np.linalg.norm((rim - c) - np.outer((rim - c) @ n, n), axis=1)
    return c, n / np.linalg.norm(n), float((rr.max() + rr.min()) / 2)
RIM = {on: rim_circle(O[on]) for _, k, on in JOBS if k == "rim"}

def centre(kind, on, p):
    """nearest tube centre-line point (world) to world point p"""
    M = O[on].matrix_world
    if kind == "pole":
        d = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); h = M.translation
        return h + d * max(-O[on].get("top_ext", 0.0), min(POLE_END, (p - h).dot(d)))
    c, n, R = RIM[on]; Mi = M.inverted(); q = np.array((Mi @ p)[:]); v = q - c; v = v - n * (v @ n)
    if np.linalg.norm(v) < 1e-9: return M @ Vector(c.tolist())
    return M @ Vector((c + v / np.linalg.norm(v) * R).tolist())

def world_co(c, dg):
    e = c.evaluated_get(dg); me = e.to_mesh(); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
    mw = np.array(e.matrix_world); e.to_mesh_clear(); co = co.reshape(-1, 3)
    return co @ mw[:3, :3].T + mw[:3, 3]

def labels(c, rig):
    bones = {b.name for b in rig.data.bones}; gi = {g.index: g.name for g in c.vertex_groups}; lab = []
    for v in c.data.vertices:
        gs = [g for g in v.groups if gi.get(g.group) in bones]
        lab.append(gi[max(gs, key=lambda g: g.weight).group] if gs else "")
    return np.array(lab)

def key_ik(rig, s, f, loc):
    pb = rig.pose.bones["IK_hand." + s]; pb.location = loc; pb.keyframe_insert("location", frame=f, group=pb.name)

def smooth_vec(raw, sig=SMOOTH):
    n = len(raw); dil = np.zeros_like(raw)
    for i in range(n):
        seg = raw[max(0, i - 2 * sig):i + 2 * sig + 1]; dil[i] = seg[np.argmax(np.linalg.norm(seg, axis=1))]
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum()
    return np.stack([np.convolve(np.pad(dil[:, j], 3 * sig, mode="edge"), k, mode="valid") for j in range(raw.shape[1])], 1)

SECOND = bool(sc.get("unclip_done"))         # a second run only repeats the body push and hand passes
if SECOND: print("UNCLIP second run: structural steps skipped", flush=True)
if not SECOND:
    # 0c. snap turns in the 03_animate walk keys (painter turns 84-133 deg in 2 frames: a visible twitch, and the pole
    #     swings through the body): root, hand targets and the roller lose their keys within SNAP_HALF frames of the
    #     snap, so the turn eases between the surrounding keys (feet keep their keys).
    SNAP_HALF = 12
    SNAPS = [("W2", 495, "Roller2"), ("W1", 555, "Roller1"), ("W2", 619, "Roller2")]
    for rn, fs_, on in SNAPS:
        n = 0
        for ob_, test in ((O[rn], lambda dp: '"root"' in dp or "IK_hand.L" in dp),):   # (right hand + roller: shoulder carry)
            for fc in fcurves(ob_):
                if not test(fc.data_path): continue
                # pin the values at the window edges first: the snap key also set the hand's new resting target, and
                # dropping it left W1's left-hand target behind while the body turned 108 deg (arm inside the torso)
                for xe in (fs_ - SNAP_HALF, fs_ + SNAP_HALF):
                    fc.keyframe_points.insert(xe, fc.evaluate(xe), options={'FAST'})
                for kp in [k for k in fc.keyframe_points if abs(k.co.x - fs_) < SNAP_HALF][::-1]: fc.keyframe_points.remove(kp); n += 1
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - fs_) < SNAP_HALF + 4: kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
                fc.update()
        print("UNCLIP snap turn eased", rn, fs_, "keys removed", n, flush=True)

# 0a. wrist rotation limits off on every gripping hand: they held the fist 16-33 deg off the tube that
#     07_tube_grip had aligned it to, so poles / rims ran diagonally through palms and thumbs.
for rn in ("W1", "W2", "Driver1", "Driver"):
    for s_ in "LR":
        for c_ in O[rn].pose.bones["wrist." + s_].constraints:
            if c_.type == 'LIMIT_ROTATION': c_.influence = 0.0
print("UNCLIP wrist limits off", flush=True)

SHB = {k: set(v) for k, v in sc.get("unclip_shb", {}).items()} if SECOND else {}
if not SECOND:
    # 0b. Shoulder carry. The animated carries held the pole along the painters' own arms and thighs; pushing, tilting
    #     and copying W1's carry onto W2 all left crossings. While a roller is up (sleeve above 1 m) it now rests on the
    #     painter's right shoulder: fixed to the chest frame, SH_UP above the shoulder joint, rising SH_ANG deg toward the
    #     back, with the right hand gripping it SH_FRONT before the shoulder using that painter's own clean painting
    #     grip (wrist-to-pole relation and fingers from W1's clean frame 200, for both). Probe: >= 30 mm axis clearance on every carry frame
    #     of both painters. Eased in and out over CEASE frames.
    CEASE = 15; SWING = 0.10; SH_UP = 0.12; SH_ANG = 30.0; SH_FRONT = 0.40; REF = {"W1": ("W1", "Roller1", 200), "W2": ("W1", "Roller1", 200)}   # W2's own grips sat off the pole: both use W1's clean one
    FB = ["finger%d-%d.R" % (k, j) for k in range(1, 6) for j in (1, 2, 3)]
    def sh_frame(r):
        PB = r.pose.bones; Mw = r.matrix_world
        right = (Mw @ PB["shoulder01.R"].head) - (Mw @ PB["shoulder01.L"].head); right.z = 0; right.normalize()
        up = Vector((0, 0, 1)); fwd = up.cross(right).normalized()
        a = math.radians(SH_ANG); d = (-fwd * math.cos(a) + up * math.sin(a)).normalized()
        return right, d, (Mw @ PB["shoulder01.R"].tail) + up * SH_UP
    def pole_matrix(right, d, S, roll, yg):
        x0 = (right - d * right.dot(d)).normalized(); x = Matrix.Rotation(roll, 3, d) @ x0; z = x.cross(d).normalized()
        R = Matrix((x, d, z)).transposed(); M = R.to_4x4(); M.translation = S - d * (SH_FRONT + yg); return M
    SHB = {}                                   # frames of the move to the shoulder (hands move with the pole there)
    for rn, on in PAINT:
        r = O[rn]; PB = r.pose.bones; pb = PB["IK_hand.R"]; ML = pb.bone.matrix_local
        car = []
        for f in F:
            sc.frame_set(f)
            if (O[on].matrix_world @ Vector((0, 1.45, 0))).z > 1.0: car.append(f)
        runs = []
        for f in car:
            if runs and f <= runs[-1][1] + 3: runs[-1][1] = f
            else: runs.append([f, f])
        runs = [x for x in runs if x[1] - x[0] >= 10]
        if not runs: continue
        rr, ro, rf = REF[rn]; sc.frame_set(rf); RP = O[rr].pose.bones
        Rel = O[ro].matrix_world.inverted() @ (O[rr].matrix_world @ RP["wrist.R"].matrix); yg = Rel.translation.y
        FI = {b: RP[b].rotation_quaternion.copy() for b in FB}
        for c0, c1 in runs:
            # the move to the shoulder starts once the left hand has let go (a linear blend of the pole swept it
            # through W2's head and her left hand) and is driven by the right hand: the pole rides in the fist
            # the move starts as soon as the roller leaves the road (the animated lift swept the pole up past the
            # thigh in 4 frames); a left hand still on the pole rides along until it lets go, then eases home
            ws = c0 - CEASE; lrel = None
            for f in range(max(F0, c0 - 40), c0 + 1):
                sc.frame_set(f); wl = r.matrix_world @ PB["IK_hand.L"].matrix.translation
                if (O[on].matrix_world @ Vector((0, 1.45, 0))).z < 0.3: ws = f + 1
                if (wl - centre("pole", on, wl)).length < HOLD: lrel = f
            ws = min(ws, c0); BLEND = 30; LBACK = 12
            if lrel is not None and lrel >= ws: lrel = max(lrel, ws + BLEND // 2)   # both hands raise it upright
            pl_ = PB["IK_hand.L"]; MLL = pl_.bone.matrix_local
            LD = {}
            if lrel is not None and lrel >= ws:
                for f in range(ws, lrel + LBACK + 1):
                    sc.frame_set(f); LD[f] = (pl_.location.copy(), pl_.rotation_quaternion.copy())
                sc.frame_set(ws); RelL = O[on].matrix_world.inverted() @ (r.matrix_world @ pl_.matrix)
            win = [f for f in F if ws <= f <= c1 + CEASE]
            def wgt(f):
                d_ = min((f - ws) / float(BLEND), ((c1 + CEASE) - f) / float(CEASE)); d_ = max(0.0, min(1.0, d_)); return d_ * d_ * (3 - 2 * d_)
            D = {}
            for f in win:                                    # read everything first
                sc.frame_set(f)
                PBm = r.pose.bones; Mw_ = r.matrix_world; rt, dd, S_ = sh_frame(r); fw = Vector((0, 0, 1)).cross(rt).normalized()
                mid = (Mw_ @ PBm["shoulder01.R"].head) + fw * 0.30 - Vector((0, 0, 0.12))      # hand before the chest,
                D[f] = dict(mid=(rt, mid), ax=sh_frame(r), wo=r.matrix_world @ PB["wrist.R"].matrix, ikl=pb.location.copy(), ikq=pb.rotation_quaternion.copy(),
                            po=O[on].matrix_world.copy(), fi={b: PB[b].rotation_quaternion.copy() for b in FB},
                            Mw=r.matrix_world.copy(), it=r.matrix_world @ pb.matrix,
                            C=r.matrix_world @ PB["spine01"].matrix)
            m = D[(c0 + c1) // 2] if (c0 + c1) // 2 in D else D[win[len(win) // 2]]
            best = min(range(0, 360, 10), key=lambda g: (pole_matrix(*m["ax"], math.radians(g), yg) @ Rel).to_quaternion()
                       .rotation_difference(m["wo"].to_quaternion()).angle)
            roll = math.radians(best); Ri = Rel.inverted()
            d0 = D[win[0]]; Delta0 = (d0["it"] @ Ri).inverted() @ d0["po"]       # pole vs. the fist-carried pole at the start
            dl0, dq0, _ = Delta0.decompose()
            for f in win:
                d_ = D[f]; w = wgt(f); P = pole_matrix(*d_["ax"], roll, yg); Wt = P @ Rel      # final wrist target (world)
                rt, hm = d_["mid"]; up = Vector((0, 0, 1)); x0 = (rt - up * rt.dot(up)).normalized()  # pole upright
                x = Matrix.Rotation(roll, 3, up) @ x0; Rm = Matrix((x, up, x.cross(up).normalized())).transposed().to_4x4()
                Rm.translation = hm - up * yg; Wm = Rm @ Rel                   # waypoint: pole upright, roller high
                st = d_["C"] @ (D[win[0]]["C"].inverted() @ D[win[0]]["it"])   # lift-off grip, carried by the chest
                ol, oq, _ = st.decompose(); tl, tq, _ = Wt.decompose(); ml, mq, _ = Wm.decompose()     # (the animated hand swung behind her)
                bump = rt * (SWING * math.sin(math.pi * min(1.0, w * 2)))        # hand swings out: the pole rises clear of the thigh
                if w < 0.5: u = w * 2; Wc = Matrix.Translation(ol.lerp(ml, u) + bump) @ oq.slerp(mq, u).to_matrix().to_4x4()
                else: u = w * 2 - 1; Wc = Matrix.Translation(ml.lerp(tl, u)) @ mq.slerp(tq, u).to_matrix().to_4x4()
                wf = min(1.0, w * 4)                                           # grip + fingers settle early
                Dl = dl0.lerp(Vector(), wf); Dq = dq0.slerp(Quaternion(), wf)
                Pc = Wc @ Ri @ (Matrix.Translation(Dl) @ Dq.to_matrix().to_4x4())             # pole rides in the fist
                if w >= 1.0: Pc = P
                B = ML.inverted() @ d_["Mw"].inverted() @ Wc; bl, bq, _ = B.decompose()
                pb.location = bl; pb.rotation_quaternion = bq
                pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
                if f in LD:                                  # left hand rides on the pole, then eases back
                    Lb = MLL.inverted() @ d_["Mw"].inverted() @ (Pc @ RelL); lb, lq, _ = Lb.decompose()
                    k = 1.0 if f <= lrel else max(0.0, 1 - (f - lrel) / float(LBACK)); k = k * k * (3 - 2 * k)
                    pl_.location = LD[f][0].lerp(lb, k); pl_.rotation_quaternion = LD[f][1].slerp(lq, k)
                    pl_.keyframe_insert("location", frame=f, group=pl_.name); pl_.keyframe_insert("rotation_quaternion", frame=f, group=pl_.name)
                pl, pq, _ = Pc.decompose(); ob = O[on]; ob.location = pl; ob.rotation_quaternion = pq
                ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_quaternion", frame=f)
                for b in FB:
                    q = PB[b]; q.rotation_quaternion = d_["fi"][b].slerp(FI[b], min(1.0, w * 4)); q.keyframe_insert("rotation_quaternion", frame=f, group=b)
            SHB.setdefault(rn, set()).update(f for f in win if f < ws + BLEND)
            print("UNCLIP shoulder carry", rn, "blend from", ws, "carry", c0, c1, "roll deg", best, "keyed", len(win), flush=True)

if not SECOND: sc["unclip_shb"] = {k: sorted(v) for k, v in SHB.items()}

# 1. painters: roller + holding hands off the body ----------------------------------------------------
WEAR = {}
for rn, on in PAINT:
    WEAR[rn] = []
    for c in O[rn].children_recursive:
        if c.type != 'MESH' or c.hide_render or not any(m.type == 'ARMATURE' for m in c.modifiers): continue
        WEAR[rn].append((c, labels(c, O[rn])))
HANDISH = ("finger", "metacarpal", "wrist", "lowerarm")
FP = [f for f in F if f <= P1_END]
for it in range(5 if FP else 0):
    RAW = {rn: np.zeros((len(FP), 3)) for rn, _ in PAINT}; ROT = {rn: np.zeros((len(FP), 3)) for rn, _ in PAINT}
    PIV = {rn: np.zeros((len(FP), 3)) for rn, _ in PAINT}; MW = {}; REACH = {}; CARRY = {rn: np.zeros(len(FP)) for rn, _ in PAINT}; HELD = {(rn, s): np.zeros(len(FP)) for rn, _ in PAINT for s in "LR"}
    ORIG = {}
    for i, f in enumerate(FP):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for rn, on in PAINT:
            rig = O[rn]; ob = O[on]; M = ob.matrix_world.copy(); Mw = rig.matrix_world
            ORIG[(on, f)] = ob.location.copy(); MW[(on, f)] = M.copy()
            for s in "LR": ORIG[(rn, s, f)] = rig.pose.bones["IK_hand." + s].location.copy()
            held = {}
            for s in "LR":
                w = Mw @ rig.pose.bones["IK_hand." + s].matrix.translation
                held[s] = (w - centre("pole", on, w)).length < HOLD; HELD[(rn, s)][i] = float(held[s])
                REACH[(rn, s, i)] = (w, Mw @ rig.pose.bones["upperarm01." + s].head)
            P = []
            for c, lab in WEAR[rn]:
                co = world_co(c, dg)
                bad = np.array([l.startswith(HANDISH) and held.get(l[-1], False) for l in lab]) if len(lab) == len(co) else np.zeros(len(co), bool)
                hand = np.array([l.startswith(HANDISH[:3]) for l in lab]) if len(lab) == len(co) else np.zeros(len(co), bool)
                P.append(co[~(bad | hand)])
            P = np.concatenate(P); Mi = np.array(M.inverted()); L = P @ Mi[:3, :3].T + Mi[:3, 3]
            L = L[(L[:, 1] > -TOP_EXT - 0.03) & (L[:, 1] < POLE_END + 0.03)]; Lc = L
            off = np.zeros(2); need = POLE_R + CLEAR
            sz = (M @ Vector((0, 1.45, 0))).z
            ground = sz < 1.0                          # hands move with the pole (painting and lifting)
            paint = sz < 0.3                           # roller on the road: belly push from the spine
            if paint and len(L):                     # painting: the hand rests on the belly -> push straight out
                L = L[L[:, 1] < 0.35]                      # only the belly at the top end (clearing the legs too
                hit = L[np.hypot(L[:, 0], L[:, 2]) < need]   # pushed 18 cm, out of the arms' reach); straight out
                                                             # from the spine (a contact-based push slides along it)
                if len(hit):
                    sp = Mw @ rig.pose.bones["spine03"].head; yc = float(hit[:, 1].mean())
                    pc = M @ Vector((0, yc, 0)); v = pc - sp; v.z = 0
                    ax = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); v = v - ax * v.dot(ax)
                    vl = M.inverted().to_3x3() @ v.normalized(); dv = np.array([vl.x, vl.z]); dv /= max(np.linalg.norm(dv), 1e-9)
                    for t in np.arange(0.005, 0.20, 0.005):
                        xz = L[:, [0, 2]] - dv * t
                        if (np.hypot(xz[:, 0], xz[:, 1]) >= need).all(): break
                    off = dv * t
                L = L[:0]
            for _ in range(8):
                xz = L[:, [0, 2]] - off; r = np.hypot(xz[:, 0], xz[:, 1]); m = r < need
                if not m.any(): break
                dirs = -xz[m] / np.maximum(r[m], 1e-6)[:, None]; w = need - r[m]
                d = (dirs * w[:, None]).sum(0); d /= max(np.linalg.norm(d), 1e-9); off = off + d * w.max()
            if np.linalg.norm(off) > 0:
                RAW[rn][i] = np.array(M.to_3x3() @ Vector((off[0], 0.0, off[1])))
                CARRY[rn][i] = 0.0 if (ground or f in SHB.get(rn, ())) else 1.0     # carried (overhead shot, painters ~60 px): only the pole
                                                          # moves; moving the hand drags the arm back into it
    moved = 0
    for rn, on in PAINT:
        raw = RAW[rn]; npush = int((np.linalg.norm(raw, axis=1) > 0).sum()); nrot = int((np.linalg.norm(ROT[rn], axis=1) > 0).sum())
        print("UNCLIP pass", it, rn, "t", int(time.time() - T0), "frames pushed", npush, "max mm", round(float(np.linalg.norm(raw, axis=1).max()) * 1000, 1),
              "frames tilted", nrot, "max deg", round(math.degrees(float(np.linalg.norm(ROT[rn], axis=1).max())), 1), flush=True)
        if not npush and not nrot: continue
        moved += 1; rig = O[rn]; ob = O[on]
        # painting: a short window (the belly is touched only while the roller is pulled back; the same push
        # smeared into the push-out strokes overstretched the arms), carrying: the long one
        sm = smooth_vec(raw * (1 - CARRY[rn])[:, None], 2) + smooth_vec(raw * CARRY[rn][:, None])
        BL = rig.data.bones; AL = {s: sum(BL[n + s].length for n in ("upperarm01.", "upperarm02.", "lowerarm01.", "lowerarm02."))
                                      * rig.matrix_world.to_scale().x for s in "LR"}
        HW0 = {s: np.convolve(np.pad(HELD[(rn, s)] * (1 - CARRY[rn]), 9, mode="edge"), np.ones(19) / 19, mode="valid") for s in "LR"}
        nclamp = 0
        for i in range(len(FP)):                     # every holding hand keeps 15 mm of reach
            v = Vector(sm[i]); k = 1.0
            for s in "LR":
                if HW0[s][i] < 1e-3 or (rn, s, i) not in REACH: continue
                w, sh = REACH[(rn, s, i)]; lim = AL[s] - 0.015
                if (w + v * HW0[s][i] - sh).length <= lim: continue
                lo_, hi_ = 0.0, k
                for _ in range(20):
                    mid = (lo_ + hi_) / 2
                    if (w + v * (mid * HW0[s][i]) - sh).length <= lim: lo_ = mid
                    else: hi_ = mid
                k = min(k, lo_)
            if k < 1.0: sm[i] *= k; nclamp += 1
        print("UNCLIP", rn, "pushes cut to keep reach", nclamp, flush=True)
        if nrot:
            rs = smooth_vec(ROT[rn]); pv = PIV[rn].copy(); have = np.linalg.norm(ROT[rn], axis=1) > 0
            for i in range(len(FP)):                     # pivot of frames without a tilt: nearest tilted frame's
                if not have[i]:
                    j = np.nonzero(have)[0]; pv[i] = PIV[rn][j[np.argmin(np.abs(j - i))]]
            for i, f in enumerate(FP):
                if np.linalg.norm(rs[i]) < math.radians(0.05): continue
                rv = Vector(rs[i]); R = Quaternion(rv.normalized(), rv.length).to_matrix().to_4x4(); p = Vector(pv[i])
                Mn = Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ MW[(on, f)]
                lo, ro, _ = Mn.decompose(); ob.location = lo; ob.rotation_quaternion = ro
                ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_quaternion", frame=f)
                ORIG[(on, f)] = lo.copy()
        Ai = rig.matrix_world.inverted().to_3x3()
        HW = {}
        for s in "LR":
            HW[s] = np.convolve(np.pad(HELD[(rn, s)] * (1 - CARRY[rn]), 9, mode="edge"), np.ones(19) / 19, mode="valid")
        for i, f in enumerate(FP):
            if np.linalg.norm(sm[i]) < 1e-4: continue
            ob.location = ORIG[(on, f)] + Vector(sm[i]); ob.keyframe_insert("location", frame=f)
            for s in "LR":
                if HW[s][i] < 1e-3: continue
                pb = rig.pose.bones["IK_hand." + s]
                dl = pb.bone.matrix_local.to_3x3().inverted() @ (Ai @ Vector(sm[i] * HW[s][i]))
                key_ik(rig, s, f, ORIG[(rn, s, f)] + dl)
    if not moved: break

# 2. fingers and palms off the props (gently: opening fingers far / pushing palms 12 mm broke the grips) ---
if os.environ.get("UNCLIP_HANDS", "1") != "1":
    for m, v in MODS: m.show_viewport = v
    sc["unclip_done"] = 1; bpy.ops.wm.save_as_mainfile(filepath=OUT); sys.exit(0) if bpy.app.background else None
# 2. fingers and palms off the props --------------------------------------------------------------------
BODY = {rn: body_of(rn) for rn, _, _ in JOBS}   # (children only: scanning every object of the city took minutes)
CH = {}                                   # (rn, s, chain) -> (vertex idx, edge array)
for rn, kind, on in JOBS:
    b = BODY[rn]; lab = labels(b, O[rn]); E = np.array([e.vertices[:] for e in b.data.edges])
    for s in "LR":
        for k in ("1", "2", "3", "4", "5", "palm", "arm"):
            if k == "arm": m = np.array([l.startswith("lowerarm") and l.endswith("." + s) for l in lab])
            elif k == "palm": m = np.array([l.startswith(("metacarpal", "wrist")) and l.endswith("." + s) for l in lab])
            else: m = np.array([l.startswith("finger%s-" % k) and l.endswith("." + s) for l in lab])
            idx = np.nonzero(m)[0]; em = m[E[:, 0]] | m[E[:, 1]]
            CH[(rn, s, k)] = (idx, E[em])

from bpy_extras.object_utils import world_to_camera_view
def in_view(on):
    """only props the camera sees matter (the checker reports crossings in the frame)"""
    o = O[on]; pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; pts.append(sum(pts, Vector()) / 8)
    for p in pts:
        v = world_to_camera_view(sc, sc.camera, p)
        if -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05 and v.z > 0: return True
    return False

def prop_tree(on, dg):
    e = O[on].evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
    return t

def chain_bad(t, co, idx, E, margin=MARGIN):
    for i in (idx if margin > 0 else ()):
        hit = t.find_nearest(Vector(co[i]))
        if hit[0] is not None and hit[3] < margin: return True
    for i, j in E:
        p = Vector(co[i]); d = Vector(co[j]) - p; L = d.length
        if L > 1e-7 and t.ray_cast(p, d / L, L)[0] is not None: return True
    return False

OPEN = (0.08, 0.16, 0.25)
PUSH = (0.002, 0.004, 0.006, 0.008, 0.010, 0.012, 0.014)
FIX = {}            # (rn, s, k) -> {frame: open fraction}; (rn, s, "palm") -> {frame: world push vector}
ORIGR = {}; ORIGL = {}; ORIGO = {}; FIXP = {}
nbad = 0
for f in F:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for rn, kind, on in JOBS:
        rig = O[rn]; Mw = rig.matrix_world; PB = rig.pose.bones
        for s in "LR":
            ORIGL[(rn, s, f)] = PB["IK_hand." + s].location.copy()
            for k in "12345":
                for j in (1, 2, 3):
                    bn = "finger%s-%d.%s" % (k, j, s); ORIGR[(bn, f)] = PB[bn].rotation_quaternion.copy()
        ORIGO[(on, f)] = O[on].location.copy()
    for rn, kind, on in JOBS:
        rig = O[rn]; Mw = rig.matrix_world; PB = rig.pose.bones
        sides = [s for s in "LR" if ((Mw @ PB["IK_hand." + s].matrix.translation)
                                     - centre(kind, on, Mw @ PB["IK_hand." + s].matrix.translation)).length < HOLD]
        if not sides or not in_view(on): continue
        t = prop_tree(on, dg); co = world_co(BODY[rn], dg)
        if len(co) != len(BODY[rn].data.vertices): continue
        for s in sides:
            for k in ("arm", "palm", "1", "2", "3", "4", "5"):
                if k == "arm" and kind != "pole": continue
                idx, E = CH[(rn, s, k)]
                mg = 0.0 if k in ("palm", "arm") else MARGIN
                if not len(idx) or not chain_bad(t, co, idx, E, mg): continue
                nbad += 1; ok = None
                if k in ("arm", "palm", "1") and kind == "pole":   # (an opening thumb swings INTO the pole)     # the arm can't reach further (07 reach residual 24-35 mm):
                    pc = Vector(co[idx].mean(0)); nrm = (pc - centre(kind, on, pc)).normalized()   # pole moves instead,
                    ob = O[on]; l0 = ob.location.copy()   # the other holding hand with it
                    oth = [s2 for s2 in sides if s2 != s]; L0 = {s2: PB["IK_hand." + s2].location.copy() for s2 in oth}
                    Ai = {s2: PB["IK_hand." + s2].bone.matrix_local.to_3x3().inverted() @ Mw.inverted().to_3x3() for s2 in oth}
                    def setp(v):
                        ob.location = l0 + v
                        for s2 in oth: PB["IK_hand." + s2].location = L0[s2] + Ai[s2] @ v
                        bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
                    for d in PUSH + (0.017, 0.020, 0.025, 0.030, 0.035, 0.040):
                        dg = setp(-nrm * d); t2 = prop_tree(on, dg); co2 = world_co(BODY[rn], dg)
                        if not chain_bad(t2, co2, idx, E, 0.0): ok = -nrm * d; break
                    if ok is None: ok = -nrm * 0.040
                    dg = setp(ok); t = prop_tree(on, dg); co = world_co(BODY[rn], dg)
                    FIXP.setdefault(on, {})[f] = np.array(ok[:])
                    for s2 in oth:
                        dd = FIX.setdefault((rn, s2, "palm"), {}); dd[f] = dd.get(f, np.zeros(3)) + np.array(ok[:])
                elif k == "palm":
                    pb = PB["IK_hand." + s]; w0 = Mw @ pb.matrix.translation; pc = Vector(co[idx].mean(0))
                    nrm = (pc - centre(kind, on, pc)).normalized(); l0 = pb.location.copy()
                    Ai = pb.bone.matrix_local.to_3x3().inverted() @ Mw.inverted().to_3x3()
                    for d in PUSH:
                        pb.location = l0 + Ai @ (nrm * d); bpy.context.view_layer.update()
                        dg = bpy.context.evaluated_depsgraph_get(); co2 = world_co(BODY[rn], dg)
                        if not chain_bad(t, co2, idx, E, 0.0): ok = nrm * d; break
                    if ok is None: ok = nrm * PUSH[-1]
                    pb.location = l0 + Ai @ ok; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
                    co = world_co(BODY[rn], dg); FIX.setdefault((rn, s, k), {})[f] = np.array(ok[:])
                else:
                    bns = ["finger%s-%d.%s" % (k, j, s) for j in (1, 2, 3)]; q0 = {bn: PB[bn].rotation_quaternion.copy() for bn in bns}
                    for u in OPEN:
                        for bn in bns: PB[bn].rotation_quaternion = q0[bn].slerp(Quaternion(), u)
                        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co2 = world_co(BODY[rn], dg)
                        if not chain_bad(t, co2, idx, E, MARGIN): ok = u; break
                    if ok is None: ok = OPEN[-1]
                    for bn in bns: PB[bn].rotation_quaternion = q0[bn].slerp(Quaternion(), ok)
                    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = world_co(BODY[rn], dg)
                    FIX.setdefault((rn, s, k), {})[f] = ok
    if f % 25 == 0: print("UNCLIP hands frame", f, "t", int(time.time() - T0), "bad chains so far", nbad, flush=True)

DIL = 3
for (rn, s, k), d in FIX.items():
    rig = O[rn]; PB = rig.pose.bones; fs = sorted(d)
    span = sorted({g for f in fs for g in range(f - DIL - 1, f + DIL + 2) if F0 <= g <= F1})
    for g in span:
        near = [d[h] for h in range(g - DIL, g + DIL + 1) if h in d]
        if k == "palm":
            v = max(near, key=lambda x: np.linalg.norm(x)) if near else np.zeros(3)
            v = v * (1.0 if any(abs(h - g) <= DIL - 1 for h in d) or not near else 0.5)
            pb = PB["IK_hand." + s]; Ai = pb.bone.matrix_local.to_3x3().inverted() @ rig.matrix_world.inverted().to_3x3()
            key_ik(rig, s, g, ORIGL[(rn, s, g)] + Ai @ Vector(v))
        else:
            u = max(near) if near else 0.0
            if near and not any(abs(h - g) <= DIL - 1 for h in d): u *= 0.5
            for j in (1, 2, 3):
                bn = "finger%s-%d.%s" % (k, j, s); pb = PB[bn]
                pb.rotation_quaternion = ORIGR[(bn, g)].slerp(Quaternion(), u); pb.keyframe_insert("rotation_quaternion", frame=g, group=bn)
    print("UNCLIP fixed", rn, s, k, "frames", len(fs), "first/last", fs[0], fs[-1],
          "max", (round(max(np.linalg.norm(x) for x in d.values()) * 1000, 1) if k == "palm" else max(d.values())), flush=True)
for on, d in FIXP.items():
    ob = O[on]; fs = sorted(d)
    for g in sorted({g for f in fs for g in range(f - DIL - 1, f + DIL + 2) if F0 <= g <= F1}):
        near = [d[h] for h in range(g - DIL, g + DIL + 1) if h in d]
        v = max(near, key=lambda x: np.linalg.norm(x)) if near else np.zeros(3)
        v = v * (1.0 if any(abs(h - g) <= DIL - 1 for h in d) or not near else 0.5)
        ob.location = ORIGO[(on, g)] + Vector(v); ob.keyframe_insert("location", frame=g)
    print("UNCLIP pole moved to palm", on, "frames", len(fs), "max mm", round(max(np.linalg.norm(x) for x in d.values()) * 1000, 1), flush=True)
print("UNCLIP bad chain-frames", nbad, flush=True)
for m, v in MODS: m.show_viewport = v
sc["unclip_done"] = 1
bpy.ops.wm.save_as_mainfile(filepath=OUT)
