"""Event analysis on track.py + face2.py output. All frame counts are on the 60 fps timeline.
python3 -I analyze.py vNN  (reads data/vNN.json, data/vNN_face.json, vids/vNN.words.json, vids/vNN.wav)"""
import sys, json, numpy as np, subprocess
v = sys.argv[1]
D = "/tmp/claude-0/s/332575555829/scratchpad/"
R = json.load(open(D + f"data/{v}.json"))
F2 = {int(k): x for k, x in json.load(open(D + f"data/{v}_face.json")).items()}
try:
    words = json.load(open(D + f"vids/{v}.words.json"))
except Exception:
    words = []
N = len(R)
src = [r["i"] for r in R if r["new"] or r["i"] == 0]  # 60-fps index of each source frame
FPS = 60.0
out = {"video": v, "frames60": N, "dur": N / FPS}

# ---- main face per source frame (largest face from either pass)
def faces_at(i):
    fl = list(F2.get(i, []))
    for f in R[i].get("faces", []) or []:
        f = dict(f); f["w"] = f["box"][2] - f["box"][0]; fl.append(f)
    return fl
mainf = {}
for i in src:
    fl = faces_at(i)
    if fl:
        mainf[i] = max(fl, key=lambda f: f["w"])
# contiguous tracked segments: consecutive source frames with a face whose centre moves < 0.08
segs = []; cur = []
prev = None
for k, i in enumerate(src):
    f = mainf.get(i)
    ok = f is not None and prev is not None and prev[0] == src[k - 1] and \
        np.hypot(f["c"][0] - prev[1]["c"][0], f["c"][1] - prev[1]["c"][1]) < 0.08 and \
        abs(f["w"] - prev[1]["w"]) / max(prev[1]["w"], 1e-3) < 0.35
    if f is not None and ok:
        cur.append(i)
    else:
        if len(cur) >= 6: segs.append(cur)
        cur = [i] if f is not None else []
    prev = (i, f) if f is not None else None
if len(cur) >= 6: segs.append(cur)
out["face_tracked_s"] = round(sum(len(s) for s in segs) * 2 / FPS, 1)
out["face_segments"] = len(segs)

def series(seg, key):
    return np.array([mainf[i]["bs"].get(key, 0) if key[0].islower() and key in mainf[i]["bs"] else mainf[i].get(key) for i in seg], float)

# ---- blinks
blinks = []; blink_intervals = []; tracked_long = 0
for seg in segs:
    b = (series(seg, "eyeBlinkLeft") + series(seg, "eyeBlinkRight")) / 2
    base = np.median(b)
    thr = max(0.45, base + 0.3)
    ev = []
    k = 0
    while k < len(b):
        if b[k] > thr:
            s = k
            while s > 0 and b[s - 1] > base + 0.1: s -= 1
            e = k
            while e + 1 < len(b) and b[e + 1] > thr: e += 1
            pk = s + int(np.argmax(b[s:e + 1]))
            e2 = e
            while e2 + 1 < len(b) and b[e2 + 1] > base + 0.1: e2 += 1
            dur = (e2 - s + 1) * 2
            if dur <= 40:
                ev.append({"f": seg[pk], "dur60": dur, "close60": (pk - s + 1) * 2, "open60": (e2 - pk + 1) * 2,
                           "closed60": (e - k + 1) * 2, "peak": round(float(b[pk]), 2)})
            k = e2 + 1
        else:
            k += 1
    blinks += ev
    if len(seg) * 2 >= 180:
        tracked_long += len(seg) * 2
        for a, c in zip(ev, ev[1:]):
            blink_intervals.append((c["f"] - a["f"]) / FPS)
out["blinks"] = blinks
out["blink_rate_per_min"] = round(len([b for b in blinks]) / max(1e-6, out["face_tracked_s"]) * 60, 1)
out["blink_intervals_s"] = [round(x, 2) for x in blink_intervals]

# ---- expression change events (brows, eyes wide, mouth)
KEYS = {"brow_up": ["browInnerUp", "browOuterUpLeft", "browOuterUpRight"], "brow_down": ["browDownLeft", "browDownRight"],
        "eye_wide": ["eyeWideLeft", "eyeWideRight"], "squint": ["eyeSquintLeft", "eyeSquintRight"],
        "jaw": ["jawOpen"], "smile": ["mouthSmileLeft", "mouthSmileRight"], "frown": ["mouthFrownLeft", "mouthFrownRight"],
        "pucker": ["mouthPucker", "mouthFunnel"], "stretch": ["mouthStretchLeft", "mouthStretchRight"]}
expr = []
for seg in segs:
    for name, ks in KEYS.items():
        x = np.mean([series(seg, k) for k in ks], axis=0)
        if len(x) < 8: continue
        # rise events: change > 0.2 within <= 20 src frames, measure 10-90%
        k = 0
        while k < len(x) - 3:
            w = x[k:k + 20]
            j = int(np.argmax(np.abs(w - x[k])))
            d = w[j] - x[k]
            if abs(d) > 0.2 and j >= 1:
                a, c = x[k], x[k + j]
                lo = a + 0.1 * (c - a); hi = a + 0.9 * (c - a)
                idx = np.arange(k, k + j + 1)
                t10 = next(t for t in idx if (x[t] - lo) * np.sign(d) >= 0)
                t90 = next(t for t in idx if (x[t] - hi) * np.sign(d) >= 0)
                # hold: frames the new level stays within 0.1
                h = k + j
                while h + 1 < len(x) and abs(x[h + 1] - c) < 0.1: h += 1
                if name != "jaw" or abs(d) > 0.3:
                    expr.append({"f": seg[t10], "what": name, "dir": "up" if d > 0 else "down", "delta": round(float(d), 2),
                                 "trans60": max(2, (t90 - t10) * 2), "hold60": (h - (k + j)) * 2})
                k = k + j + 1
            else:
                k += 1
expr.sort(key=lambda e: e["f"])
# drop blink-coupled eye changes
out["expr_changes"] = [e for e in expr if e["what"] not in ("squint",)]

# ---- gaze shifts (iris x within eye) -- saccades: |dgaze|>0.12 within <=3 src frames
gz = []
for seg in segs:
    g = np.array([mainf[i].get("gaze") or np.nan for i in seg], float)
    for k in range(1, len(g) - 3):
        d = g[k + 2] - g[k - 1]
        if abs(d) > 0.12 and abs(g[k] - g[k - 1]) > 0.04:
            gz.append({"f": seg[k], "d": round(float(d), 2)})
# merge close
gzm = []
for e in gz:
    if not gzm or e["f"] - gzm[-1]["f"] > 10: gzm.append(e)
out["gaze_shifts"] = gzm

# ---- head turns (yaw), and shoulder lead/lag from pose
pose_by = {r["i"]: r["poses"] for r in R if r.get("poses")}
def main_pose(i):
    ps = pose_by.get(i)
    if not ps: return None
    return max(ps, key=lambda p: abs(p[11][0] - p[12][0]))
turns = []
for seg in segs:
    y = series(seg, "yaw")
    if len(y) < 8: continue
    ys = np.convolve(y, np.ones(3) / 3, mode="same")
    k = 1
    while k < len(ys) - 2:
        # find start of motion: velocity > 1.2 deg/src frame
        vel = np.diff(ys)
        if abs(vel[k]) > 1.5:
            s = k
            while s > 0 and abs(vel[s - 1]) > 0.5 and np.sign(vel[s - 1]) == np.sign(vel[k]): s -= 1
            e = k
            while e + 1 < len(vel) and abs(vel[e + 1]) > 0.5 and np.sign(vel[e + 1]) == np.sign(vel[k]): e += 1
            amp = ys[e + 1] - ys[s]
            if abs(amp) > 12:
                # peak velocity position relative to duration -> ease shape
                pv = s + int(np.argmax(np.abs(vel[s:e + 1])))
                rec = {"f": seg[s], "amp_deg": round(float(amp), 1), "dur60": (e + 1 - s) * 2,
                       "peakvel_at": round((pv - s + 0.5) / (e + 1 - s), 2)}
                # shoulder angle proxy from pose z (11 left shoulder, 12 right)
                sh = []
                for i in seg[max(0, s - 15):min(len(seg), e + 16)]:
                    p = main_pose(i)
                    sh.append(np.nan if p is None else np.degrees(np.arctan2(p[11][2] - p[12][2], p[11][0] - p[12][0])))
                sh = np.array(sh, float)
                if np.isfinite(sh).sum() > 10:
                    shs = np.convolve(np.nan_to_num(sh, nan=np.nanmean(sh)), np.ones(3) / 3, mode="same")
                    shv = np.abs(np.diff(shs))
                    onset = np.argmax(shv > 1.0) if (shv > 1.0).any() else None
                    if onset is not None and shv[onset] > 1.0:
                        rec["shoulder_onset_lag60"] = int((onset - min(15, s)) * 2)
                        rec["shoulder_amp_deg"] = round(float(np.nanmax(shs) - np.nanmin(shs)), 1)
                turns.append(rec)
            k = e + 2
        else:
            k += 1
out["head_turns"] = turns

# ---- walks: ankle alternation from pose (relative to hips)
steps_all = []
walk_bouts = []
cur = []
for i in src:
    p = main_pose(i)
    if p is None or min(p[27][3], p[28][3]) < 0.5:
        if len(cur) > 20: walk_bouts.append(cur)
        cur = []; continue
    hipw = abs(p[23][0] - p[24][0]) + abs(p[11][0] - p[12][0]) + 1e-3
    cur.append((i, (p[27][1] - p[28][1]) / hipw, (p[27][0] - p[28][0]) / hipw, (p[23][0] + p[24][0]) / 2,
                (p[15][1] - p[16][1]) / hipw))
if len(cur) > 20: walk_bouts.append(cur)
walks = []
for b in walk_bouts:
    a = np.array([x[1] for x in b])
    a = a - np.convolve(a, np.ones(15) / 15, mode="same")
    zc = [b[k][0] for k in range(1, len(a)) if np.sign(a[k]) != np.sign(a[k - 1]) and abs(a[k] - a[k - 1]) > 0.05]
    amp = np.percentile(np.abs(a), 90)
    if len(zc) >= 4 and amp > 0.12:
        dt = np.diff(zc) / FPS
        dt = dt[(dt > 0.15) & (dt < 1.2)]
        if len(dt) >= 3:
            arm = np.array([x[4] for x in b]); arm = arm - arm.mean()
            # arm swing phase vs leg: correlation sign (opposition = negative)
            c = np.corrcoef(arm, np.array([x[1] for x in b]))[0, 1]
            walks.append({"f0": b[0][0], "f1": b[-1][0], "steps_per_s": round(1 / float(np.median(dt)), 2),
                          "n_steps": len(dt) + 1, "arm_leg_corr": round(float(c), 2), "amp": round(float(amp), 2)})
out["walks"] = walks

# ---- wrist gestures (speed peaks relative to body) and alignment with VO word onsets/stress
gest = []
sp = []
for k in range(1, len(src)):
    p0, p1 = main_pose(src[k - 1]), main_pose(src[k])
    if p0 is None or p1 is None: sp.append(0); continue
    sw = abs(p1[11][0] - p1[12][0]) + 1e-3
    m = 0
    for w in (15, 16):
        if p1[w][3] > 0.5 and p0[w][3] > 0.5:
            rel0 = np.array(p0[w][:2]) - (np.array(p0[11][:2]) + p0[12][:2]) / 2
            rel1 = np.array(p1[w][:2]) - (np.array(p1[11][:2]) + p1[12][:2]) / 2
            m = max(m, np.linalg.norm(rel1 - rel0) / sw)
    sp.append(m)
sp = np.array(sp)
sps = np.convolve(sp, np.ones(3) / 3, mode="same")
for k in range(2, len(sps) - 2):
    if sps[k] > 0.12 and sps[k] == sps[k - 2:k + 3].max():
        # gesture span: while speed > 30% of peak
        s = k
        while s > 0 and sps[s - 1] > 0.3 * sps[k]: s -= 1
        e = k
        while e + 1 < len(sps) and sps[e + 1] > 0.3 * sps[k]: e += 1
        gest.append({"f_peak": src[k + 1], "f_start": src[s + 1], "dur60": (e - s + 1) * 2, "v": round(float(sps[k]), 2)})
# stress: loudness per word
import wave
wv = wave.open(D + f"vids/{v}.wav"); au = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(float); sr = wv.getframerate()
def rms(a, b):
    seg = au[int(a * sr):int(b * sr)]
    return float(np.sqrt((seg ** 2).mean())) if len(seg) else 0
wl = [(w[0], w[1], w[2], rms(w[0], w[1]) * (w[1] - w[0]) ** 0.3) for w in words]
stressed = []
for k, w in enumerate(wl):
    nb = [x[3] for x in wl[max(0, k - 3):k + 4]]
    if len(w[2]) > 3 and w[3] >= max(nb) * 0.98:
        stressed.append(w)
out["n_words"] = len(words)
out["speech_rate_wps"] = round(len(words) / max(1e-6, (words[-1][1] - words[0][0])), 2) if words else None
out["stressed"] = [(round(w[0], 2), w[2]) for w in stressed]
offs = []
for g in gest:
    t = g["f_start"] / FPS
    if not stressed: break
    d = min((t - w[0] for w in stressed), key=abs)
    offs.append(round(d, 2))
out["gestures"] = gest
out["gesture_start_minus_nearest_stress_s"] = offs
# phrase starts (gap > 0.25 s before word)
phr = [words[0][0]] + [w[0] for a, w in zip(words, words[1:]) if w[0] - a[1] > 0.25] if words else []
out["phrase_starts"] = [round(x, 2) for x in phr]

# ---- camera: per source frame translation px (at 180 px width) -> fraction of frame width per second
cam = np.array([[r["cam"][0], r["cam"][1]] if "cam" in r else [0, 0] for r in R if r.get("new")])
camspeed = np.linalg.norm(cam, axis=1) / 180 * 29.97  # frame widths per second
flow = np.array([r.get("flowmag", 0) for r in R if r.get("new")])
out["cam_static_frac"] = round(float((flow < 0.15).mean()), 3)
out["flow_median"] = round(float(np.median(flow)), 3)
out["cam_pan_widths_per_s_p50_p90"] = [round(float(np.percentile(camspeed, 50)), 3), round(float(np.percentile(camspeed, 90)), 3)]
# longest stretch of near-zero image change (static hold)
st = (flow < 0.15).astype(int)
best = cur = 0
for x in st:
    cur = cur + 1 if x else 0; best = max(best, cur)
out["longest_static_s"] = round(best / 29.97, 2)
# subject (pose centre) motion vs camera pan: cross-correlation lag
subj = []
for k, i in enumerate([r["i"] for r in R if r.get("new")]):
    p = main_pose(i)
    subj.append(np.nan if p is None else (p[23][0] + p[24][0]) / 2)
subj = np.array(subj)
out["note"] = "frames60 = source frames x2 (source 29.97 fps)"
json.dump(out, open(D + f"data/{v}_an.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps({k: (val if not isinstance(val, list) or len(val) < 12 else f"[{len(val)} items]") for k, val in out.items()}, indent=1, default=lambda o: o.item()))

# ---- VO beat (caption card) alignment
caps = json.load(open(D + f"data/{v}_caps.json"))
fr_face = set(i for s in segs for i in s)
ex = [e for e in out["expr_changes"] if abs(e["delta"]) >= 0.25 and e["what"] != "jaw"]
pose_ok = set(i for i in src if main_pose(i) is not None)
def nearest(b, evs):
    return min((e - b for e in evs), key=abs) if evs else None
rows = []
for b in caps:
    has_face = any(abs(i - b) <= 6 for i in fr_face)
    has_pose = any(abs(i - b) <= 6 for i in pose_ok)
    ne = nearest(b, [e["f"] for e in ex]) if has_face else None
    ng = nearest(b, [g["f_start"] for g in gest]) if has_pose else None
    nt = nearest(b, [t["f"] for t in turns]) if has_face else None
    rows.append({"beat": b, "expr_off": ne, "gest_off": ng, "turn_off": nt})
out["beats"] = rows
def frac(key, lo, hi):
    xs = [r[key] for r in rows if r[key] is not None]
    return (round(float(np.mean([lo <= x <= hi for x in xs])), 2), len(xs)) if xs else (None, 0)
out["beat_expr_within_-12_+18"] = frac("expr_off", -12, 18)
out["beat_gest_within_-12_+18"] = frac("gest_off", -12, 18)
out["beat_expr_offsets"] = [r["expr_off"] for r in rows if r["expr_off"] is not None]
out["beat_gest_offsets"] = [r["gest_off"] for r in rows if r["gest_off"] is not None]
out["caption_interval_s"] = round(float(np.mean(np.diff(caps))) / FPS, 2) if len(caps) > 1 else None
json.dump(out, open(D + f"data/{v}_an.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("beats", out["beat_expr_within_-12_+18"], out["beat_gest_within_-12_+18"])
