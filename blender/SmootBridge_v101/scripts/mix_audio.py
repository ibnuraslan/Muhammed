"""VO + synced SFX (visible sources only) -> preview_mix.wav.
python3 mix_audio.py SFX_DIR VO.mp3 OUT.wav   (event frames are the ORIGINAL build frames, warped with vo_anchors.json)"""
import sys, json, os, subprocess
SFX, VO, OUT = sys.argv[1:4]
cfg = json.load(open(os.path.join(os.path.dirname(__file__), "..", "vo_anchors.json"))); FPS = 60
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1]
def sec(f_old): return (warp(f_old) - 1) / FPS
# landing frames of Adam's flops (same arithmetic as anim.py)
lands = [28, 1120]; f = 1134
for L in [44, 34, 26, 20, 16, 13, 11, 10, 9, 8, 8, 8, 8, 8]: lands.append(f + L); f += L + 2
lands.append(1459)
E = []   # (file, old_frame, gain_db, trim_seconds or None)
E.append(("traffic_street-and-roads_001.mp3", 1, -20, 28.4))           # bridge traffic bed while cars are on screen
E.append(("car_cars-passages_001.mp3", 100, -12, 4.0))                   # SUV passes the camera
for i, fl in enumerate(lands):
    E.append(("thud_bfh-hit_001.mp3", fl, -6 if i < 2 else -14, None))  # body lands flat
E.append(("writing_chalk-on-bitumen_001.mp3", 425, -10, 1.0)); E.append(("writing_chalk-on-bitumen_001.mp3", 750, -10, 1.1))
E.append(("pop_blip-ui_001.mp3", 596, -14, None))                       # name tag pops
E.append(("swish_qubodup-megaswosh_001.mp3", 1389, -8, None))           # whoosh along the bridge
E.append(("movement_brush-on-concrete_001.mp3", 1500, -12, 3.0))        # Benny paints SMOOTS
for i in range(7): E.append(("movement_brush-on-concrete_001.mp3", 1849 + i * 62 + 4, -15, 0.6))   # Leo repaints each year
for fr in (2437, 2490, 2527): E.append(("pop_blip-select_001.mp3", fr, -8, None))                 # phone UI taps
E.append(("swish_boomerang-or-stick-passage_001.mp3", 2610, -12, 1.2))   # push into the screen
E.append(("swish_boomerang-or-stick-passage_001.mp3", 2900, -14, 1.2))   # dive to the far pin
for i in range(6): E.append(("thud_bfh-falling_003.mp3", 2975 + i * 26, -12, None))   # first Adams land on the stack
E.append(("thud_bfh-hit_001.mp3", 3445, -6, None))                       # the leg lands on top
inputs = ["-i", VO]; flt = []; labels = ["[0:a]"]
for k, (fn, fo, g, tr) in enumerate(E, start=1):
    inputs += ["-i", os.path.join(SFX, fn)]
    d = int(sec(fo) * 1000); chain = f"[{k}:a]"
    t = f"atrim=0:{tr}," if tr else ""
    flt.append(f"{chain}{t}afade=t=out:st={max(0,(tr or 5)-0.3)}:d=0.3,volume={g}dB,adelay={d}|{d}[s{k}]"); labels.append(f"[s{k}]")
flt.append(f"[0:a]volume=0dB[vo]"); labels[0] = "[vo]"
flt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[out]", "-t", "46.6", OUT], check=True)
print("MIX", OUT, len(E), "sfx events")
for fn, fo, g, tr in E: print(" %6.2fs %s" % (sec(fo), fn))
