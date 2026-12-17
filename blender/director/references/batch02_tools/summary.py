import sys, json, numpy as np
D = "/tmp/claude-0/s/332575555829/scratchpad/data/"
def med(x): return round(float(np.median(x)), 1) if len(x) else None
def pct(x, q): return round(float(np.percentile(x, q)), 1) if len(x) else None
for v in sys.argv[1:]:
    a = json.load(open(D + v + "_an.json"))
    b = a["blinks"]
    print(f"== {v} dur {a['dur']:.1f}s  face-tracked {a['face_tracked_s']}s in {a['face_segments']} segs  words {a['n_words']} ({a['speech_rate_wps']} w/s)")
    print(f" blinks n={len(b)} rate/min={a['blink_rate_per_min']} dur60 med={med([x['dur60'] for x in b])} p25-75={pct([x['dur60'] for x in b],25)}-{pct([x['dur60'] for x in b],75)} close={med([x['close60'] for x in b])} open={med([x['open60'] for x in b])} at f:{[x['f'] for x in b][:14]}")
    e = [x for x in a["expr_changes"] if abs(x["delta"]) >= 0.25]
    kinds = {}
    for x in e: kinds.setdefault(x["what"] + x["dir"], []).append(x)
    print(f" expr changes n={len(e)} ({len(e)/max(1e-6,a['face_tracked_s']):.2f}/tracked s) trans60 med={med([x['trans60'] for x in e])} p25-75={pct([x['trans60'] for x in e],25)}-{pct([x['trans60'] for x in e],75)} hold60 med={med([x['hold60'] for x in e])}")
    print("   by kind:", {k: (len(vv), med([x['trans60'] for x in vv])) for k, vv in sorted(kinds.items())})
    t = a["head_turns"]
    print(f" head turns n={len(t)} dur60 med={med([x['dur60'] for x in t])} amp med={med([abs(x['amp_deg']) for x in t])} peakvel_at med={med([x['peakvel_at'] for x in t])} at f:{[(x['f'],x['amp_deg'],x['dur60']) for x in t][:10]}")
    print(f" gaze shifts n={len(a['gaze_shifts'])} at f:{[x['f'] for x in a['gaze_shifts']][:12]}")
    print(f" walks: {a['walks']}")
    g = a["gestures"]; off = np.array(a["gesture_start_minus_nearest_stress_s"])
    print(f" gestures n={len(g)} ({len(g)/a['dur']:.2f}/s) dur60 med={med([x['dur60'] for x in g])}; start-stress offset: within±0.25s {np.mean(np.abs(off)<=0.25) if len(off) else 0:.2f}, med {med(off)}")
    print(f" camera: static frac {a['cam_static_frac']}, longest static {a['longest_static_s']}s, pan p50/p90 {a['cam_pan_widths_per_s_p50_p90']} widths/s")
    print(f" stressed: {a['stressed'][:12]}")
    print(f" VO beats (captions) every {a.get('caption_interval_s')}s; expr change within -12..+18f of beat: {a.get('beat_expr_within_-12_+18')}; gesture: {a.get('beat_gest_within_-12_+18')}; expr offs med {med(a.get('beat_expr_offsets',[]))}, gest offs med {med(a.get('beat_gest_offsets',[]))}")
