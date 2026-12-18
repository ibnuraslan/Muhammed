"""Scene 01 faces: per-shot expressions (eased, breathing holds), lip-sync from the viseme json on the
speaker's `face` control bone, blinks every 3-6 s, eye looks + small darts. Controls only (no shape keys),
so a rebuilt head with the same `face` controls inherits the performance."""
import json
import math
import random

import s01lib as S
from s01lib import noise1, smooth

G = {}
CTRL = ["jaw", "blink_L", "blink_R", "squint", "brow_up", "brow_furrow", "brow_sad", "smile", "frown", "sneer",
        "sneer_L", "sneer_R", "smile_L", "smile_R", "lid_up_L", "lid_up_R", "lid_lo_L", "lid_lo_R", "lid_wide",
        "vis_A", "vis_E", "vis_I", "vis_O", "vis_U", "vis_MBP", "vis_FV"]

PRESET = {
    "neutral": {},
    "contempt": {"sneer_L": 0.7, "smile_L": 0.35, "lid_up_L": 0.35, "lid_up_R": 0.35, "brow_furrow": 0.2},
    "angry": {"brow_furrow": 1.0, "frown": 0.35, "sneer": 0.3, "squint": 0.35},
    "smile": {"smile": 1.0, "brow_up": 0.1, "squint": 0.55, "jaw": 0.04},
    "determined": {"brow_furrow": 0.5, "lid_lo_L": 0.35, "lid_lo_R": 0.35, "frown": 0.12, "squint": 0.1},
    "fear": {"brow_up": 0.55, "brow_sad": 0.6, "lid_wide": 0.8, "jaw": 0.12},
    "closed": {"blink_L": 1.0, "blink_R": 1.0},
}


def mix(*parts):
    """mix(('contempt', .5), ('angry', .3), {'brow_up': .4}) -> control dict."""
    out = {}
    for p in parts:
        if isinstance(p, dict):
            for k, v in p.items():
                out[k] = out.get(k, 0.0) + v
        else:
            nm, w = p
            for k, v in PRESET[nm].items():
                out[k] = out.get(k, 0.0) + v * w
    return out


def timeline(keys, N, ease=10):
    """keys: [(frame, state dict, ease frames or None)] -> {ctrl: [values]} (state reached at frame;
    transition starts `ease` frames before)."""
    vals = {c: [0.0] * N for c in CTRL}
    keys = sorted(keys, key=lambda k: k[0])
    for c in CTRL:
        arr = vals[c]
        pts = []
        for f, st, e in keys:
            e = ease if e is None else e
            pts.append((f - e, f, st.get(c, 0.0)))
        # piecewise: walk through transitions
        v = pts[0][2]
        j = 0
        for i in range(N):
            f = i + 1
            while j < len(pts) and f >= pts[j][1]:
                v = pts[j][2]
                j += 1
            if j < len(pts) and f > pts[j][0]:
                fa, fb, tv = pts[j]
                t = smooth((f - fa) / max(1e-6, fb - fa))
                arr[i] = v + (tv - v) * t
            else:
                arr[i] = v
    return vals


def breathe_holds(vals, seed, amt=0.035):
    for k, arr in vals.items():
        if k.startswith("vis_") or k.startswith("blink") or k == "jaw":
            continue
        for i in range(len(arr)):
            if arr[i] > 0.05:
                arr[i] = max(0.0, arr[i] + amt * noise1(seed + hash(k) % 13, i / 40.0))


def add_visemes(vals, lines, gain=0.95):
    for lid in lines:
        l = G["LINES"][lid]
        vis = json.load(open(l["json"]))["visemes"]
        for i, fr in enumerate(vis):
            f = l["start"] + i
            if f > len(vals["jaw"]):
                break
            for k, v in fr.items():
                if k in vals:
                    vals[k][f - 1] += v * gain


def blinks(vals, N, seed, skip=(), never=()):
    rnd = random.Random(seed)
    f = rnd.randint(30, 90)
    shape = [0.35, 0.85, 1.0, 1.0, 0.7, 0.35, 0.12]
    while f < N - 10:
        if not any(a <= f <= b for a, b in skip + tuple(never)):
            for j, v in enumerate(shape):
                if f + j <= N:
                    for s in ("blink_L", "blink_R"):
                        vals[s][f + j - 1] = max(vals[s][f + j - 1], v)
        f += int(rnd.uniform(3.0, 6.0) * 24)


def looks(N, keys, seed, darts=True, ease=6):
    """keys: [(frame, (x, z), ease)] -> list of (x, z) per frame, + small saccades."""
    out = []
    keys = sorted(keys, key=lambda k: k[0])
    rnd = random.Random(seed)
    dart = [(0.0, 0.0)] * N
    if darts:
        f = 20
        while f < N:
            dx, dz = rnd.uniform(-0.07, 0.07), rnd.uniform(-0.04, 0.04)
            ln = rnd.randint(18, 48)
            for i in range(f, min(N, f + ln)):
                t = min(1.0, (i - f) / 2.0)
                dart[i] = (dx * t, dz * t)
            f += ln
    v = keys[0][1]
    j = 0
    for i in range(N):
        f = i + 1
        while j < len(keys) and f >= keys[j][0]:
            v = keys[j][1]
            j += 1
        val = v
        if j < len(keys):
            fb, tv, e = keys[j]
            e = ease if e is None else e
            if f > fb - e:
                t = smooth((f - (fb - e)) / max(1e-6, e))
                val = (v[0] + (tv[0] - v[0]) * t, v[1] + (tv[1] - v[1]) * t)
        out.append((val[0] + dart[i][0], val[1] + dart[i][1]))
    return out


def clamp(vals):
    for k, arr in vals.items():
        for i in range(len(arr)):
            arr[i] = min(1.0, max(0.0, arr[i]))


def run(sc, C, ctx_):
    G.update(ctx_)
    sh = G["sh"]
    N = G["N"]

    # ------------------------------------------------------------------ Kaelen
    K = [
        (1, mix(("closed", 1.0)), 1),
        (sh("16", 0.85), mix({"lid_up_L": 0.25, "lid_up_R": 0.25}), 30),
        (sh("18", 0.05), mix(("contempt", 0.45)), 10),
        (sh("20", 0.1), mix(("contempt", 0.85), {"lid_up_L": 0.12, "lid_up_R": 0.12}), 14),
        (sh("23", 0.4), mix(("contempt", 0.3), ("angry", 0.2)), 10),
        (sh("24", 0.1), mix(("angry", 0.5)), 10),
        (sh("30", 0.15), mix(("contempt", 0.6), {"brow_up": 0.5}), 6),
        (sh("31", 0.2), mix(("contempt", 0.7)), 10),
        (sh("35", 0.1), mix(("smile", 0.4), ("contempt", 0.3)), 8),
        (sh("36", 0.1), mix(("contempt", 0.8)), 10),
        (sh("38", 0.05), mix(("contempt", 0.3), {"brow_up": 0.6}), 6),
        (sh("38", 0.45), mix(("contempt", 0.85)), 14),
        (sh("45", 0.5), mix(("contempt", 0.4)), 12),
        (sh("48", 0.3), mix(("smile", 0.5)), 10),
        (sh("48", 0.95), mix(("smile", 1.0), {"brow_up": 0.2}), 30),
        (sh("49", 0.0) + 2, mix(("angry", 0.6)), 2),
        (sh("50", 0.2), mix(("angry", 0.6)), 8),
        (sh("51", 0.3), mix(("angry", 0.7)), 8),
        (sh("52", 0.1), mix(("angry", 0.55), ("contempt", 0.4)), 10),
        (sh("62", 0.2), mix(("angry", 0.3), {"brow_furrow": 0.15}), 12),
        (sh("64", 0.1), mix(("determined", 1.0)), 12),
        (sh("66", 0.1), mix(("contempt", 0.6)), 10),
        (sh("66", 0.7), mix(("angry", 0.3), ("contempt", 0.2)), 24),
        (sh("68", 0.05), mix(("angry", 0.4), ("smile", 0.15)), 10),
        (sh("70", 0.05), mix(("angry", 0.5)), 14),
    ]
    kv = timeline(K, N)
    breathe_holds(kv, 3)
    # laugh: jaw/A pulses (35 faint, 48 builds) - cut dead at 49
    for f in range(sh("35", 0.05), sh("35", 0.45)):
        kv["vis_A"][f - 1] += 0.18 * max(0, math.sin(2 * math.pi * (f - sh("35")) / 5.0))
    for f in range(sh("48"), sh("49")):
        u = (f - sh("48")) / (sh("49") - sh("48"))
        kv["vis_A"][f - 1] += (0.15 + 0.6 * u) * (0.55 + 0.45 * math.sin(2 * math.pi * f / 4.2))
        kv["vis_E"][f - 1] += 0.2 * u
        kv["squint"][f - 1] += 0.3 * u
    add_visemes(kv, [l for l, d in G["LINES"].items() if d["speaker"] == "kaelen"])
    blinks(kv, N, 11, skip=((1, sh("16", 1.0) + 10),), never=((sh("66"), sh("66", 1.0)), (sh("49"), sh("50", 0.1))))
    clamp(kv)
    # looks (x: + = own left, z: + = up)
    kl = looks(N, [
        (1, (0.0, -0.1), 1), (sh("17", 0.0), (0.0, -0.15), 6), (sh("17", 1.0), (0.05, -0.75), 30),
        (sh("18", 0.2), (0.0, -0.2), 8), (sh("26", 0.5), (0.0, -0.35), 12),
        (sh("31", 0.15), (-0.85, -0.05), 5), (sh("33", 0.1), (-0.15, -0.3), 8),
        (sh("36", 0.2), (0.0, -0.55), 8), (sh("38", 0.3), (0.0, -0.35), 8),
        (sh("47", 0.2), (-0.3, -0.25), 4), (sh("48", 0.0), (0.0, -0.3), 4),
        (sh("52", 0.1), (0.0, -0.5), 8), (sh("53", 0.2), (0.0, -0.45), 6),
        (sh("62", 0.4), (0.05, -0.4), 8), (sh("67", 0.5), (0.03, -0.3), 8),
    ], 21)
    kv["_look"] = kl
    S.write_face(C["kaelen"]["rig"], kv, N)

    # ------------------------------------------------------------------ Aldric
    Akeys = [
        (1, mix({"frown": 0.1, "brow_furrow": 0.08}), 1),
        (sh("19", 0.2), mix({"brow_up": 0.42, "frown": 0.05}), 6),
        (sh("20", 0.3), mix({"brow_up": 0.12}), 18),
        (sh("22", 0.5), mix({"frown": 0.25, "brow_furrow": 0.18}), 12),
        (sh("25", 0.4), mix(("angry", 0.3)), 8),
        (sh("26", 0.5), mix(("angry", 0.15), {"lid_up_L": 0.3, "lid_up_R": 0.3}), 16),
        (sh("34", 0.3), mix({"frown": 0.3, "brow_furrow": 0.25, "lid_up_L": 0.3, "lid_up_R": 0.3}), 12),
        (sh("39", 0.2), mix(("angry", 0.4), {"lid_up_L": 0.3, "lid_up_R": 0.3}), 5),
        (sh("42", 0.2), mix(("angry", 0.25), {"lid_up_L": 0.3, "lid_up_R": 0.3, "brow_sad": 0.15}), 20),
        (sh("43", 0.0) + 2, mix(("angry", 0.6), {"lid_wide": 0.3}), 2),
        (sh("44", 0.1), mix(("determined", 1.0)), 6),
        (sh("45", 0.5), mix(("determined", 0.7), {"lid_up_L": 0.2, "lid_up_R": 0.2}), 30),
        (sh("63", 0.2), mix(("determined", 0.4), {"lid_up_L": 0.25, "lid_up_R": 0.25}), 20),
        (sh("69", 0.9), mix(("determined", 1.0)), 30),
    ]
    av = timeline(Akeys, N)
    breathe_holds(av, 5)
    add_visemes(av, [l for l, d in G["LINES"].items() if d["speaker"] == "aldric"])
    blinks(av, N, 12, never=((sh("65"), sh("65", 1.0)), (sh("69"), sh("69", 1.0))))
    clamp(av)
    al = looks(N, [
        (1, (0.0, 0.05), 1), (sh("13", 0.5), (0.0, 0.15), 10),
        (sh("26", 0.4), (0.0, -0.8), 10), (sh("43", 0.0) + 2, (0.0, 0.5), 2), (sh("44", 0.5), (0.0, 0.45), 6),
        (sh("46", 0.0), (0.0, 0.2), 20), (sh("50", 0.6), (0.0, -0.55), 40),
        (sh("63", 0.3), (0.1, -0.45), 10), (sh("69", 0.95), (0.0, 0.3), 30),
    ], 22)
    av["_look"] = al
    S.write_face(C["aldric"]["rig"], av, N)

    # ------------------------------------------------------------------ Adrian
    Dk = [
        (1, mix({"smile_L": 0.08, "lid_up_L": 0.15, "lid_up_R": 0.15}), 1),
        (sh("21", 0.3), mix(("contempt", 0.3)), 14),
        (sh("28", 0.2), mix(("smile", 0.25), ("contempt", 0.3)), 10),
        (sh("32", 0.2), mix(("contempt", 0.15)), 14),
        (sh("33", 0.1), mix(("contempt", 0.5), ("smile", 0.2)), 10),
        (sh("40", 0.5), mix({"brow_up": 0.15, "smile": 0.1}), 10),
        (sh("47", 0.0) + 1, mix({"brow_furrow": 0.2, "lid_lo_L": 0.2, "lid_lo_R": 0.2}), 3),
        (sh("50", 0.2), mix(("contempt", 0.25)), 20),
        (sh("58", 0.1), mix({"brow_up": 0.4, "lid_up_L": 0.1, "lid_up_R": 0.1}), 4),
        (sh("59", 0.1), mix(("contempt", 0.6), ("smile", 0.3)), 8),
        (sh("61", 0.0), mix(("contempt", 0.3), ("smile", 0.1)), 14),
    ]
    dv = timeline(Dk, N)
    breathe_holds(dv, 7)
    add_visemes(dv, [l for l, d in G["LINES"].items() if d["speaker"] == "adrian"])
    blinks(dv, N, 13)
    clamp(dv)
    dl = looks(N, [
        (1, (0.15, -0.35), 1), (sh("28", 0.0), (0.1, -0.45), 8),
        (sh("31", 0.4), (0.5, -0.1), 6), (sh("32", 0.3), (0.35, -0.4), 8), (sh("33", 0.1), (-0.25, -0.4), 8),
        (sh("40", 0.0), (0.0, -0.7), 5), (sh("41", 0.1), (-0.2, -0.45), 6),
        (sh("47", 0.0) + 1, (0.55, -0.2), 2), (sh("50", 0.0), (-0.2, -0.4), 8),
        (sh("58", 0.0) + 2, (0.2, -0.75), 3), (sh("59", 0.3), (0.1, -0.45), 8),
        (sh("62", 0.3), (-0.2, -0.5), 10),
    ], 23)
    dv["_look"] = dl
    S.write_face(C["adrian"]["rig"], dv, N)

    # ------------------------------------------------------------------ guards (helmets: jaw + eye_target only)
    for nm, c in C.items():
        if not nm.startswith("guard"):
            continue
        gv = {k: [0.0] * N for k in ("jaw",)}
        if nm == "guard09":      # swallow (56)
            for f in range(sh("56", 0.4), sh("56", 0.7)):
                gv["jaw"][f - 1] = 0.12 * math.sin(math.pi * (f - sh("56", 0.4)) / max(1, sh("56", 0.7) - sh("56", 0.4)))
        gl = [(0.0, 0.0)] * N
        gv["_look"] = gl
        S.write_face(c["rig"], gv, N, step=4)
    G["log"]("faces done")
