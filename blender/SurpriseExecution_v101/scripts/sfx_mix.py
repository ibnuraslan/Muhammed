"""Preview audio: client VO + CC0 SFX for on-screen actions only. Event times are script seconds mapped through anim.TMAP.
python3 sfx_mix.py VO.mp3 SFX_DIR out.wav"""
import sys, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
src = open(os.path.join(os.path.dirname(__file__), "anim.py")).read()
ns = {"FPS": 60}; exec("TMAP = [" + src.split("TMAP = [", 1)[1].split("def F(t)")[0], ns)
vt = ns["vo_time"]
vo, sd, out = sys.argv[1:4]
EV = [  # (script time, clip, gain, trim seconds or None)
    (0.40, "tools_wood-hammer_001.mp3", 1.0, None),          # gavel strikes the block
    (5.8, "tools_wood-hammer_001.mp3", 0.6, None),           # gavel tap
    (0.85, "swish_qubodup-megaswosh_001.mp3", 0.35, None),   # whip pan
    (10.8, "swish_qubodup-megaswosh_001.mp3", 0.45, None),   # cards fly to the cell
    (22.85, "thud_bfh-hit_001.mp3", 0.45, None),             # red X stamped on FRI
    (23.3, "fire_ignition_001.mp3", 0.5, None),              # FRI burns
    (32.75, "thud_bfh-hit_001.mp3", 0.45, None),             # X on THU
    (33.2, "fire_ignition_001.mp3", 0.5, None),              # THU burns
    (36.55, "thud_bfh-hit_001.mp3", 0.35, None),
    (37.0, "fire_ignition_001.mp3", 0.45, None),             # WED
    (38.55, "thud_bfh-hit_001.mp3", 0.35, None),
    (39.0, "fire_ignition_001.mp3", 0.45, None),             # TUE
    (40.15, "thud_bfh-hit_001.mp3", 0.35, None),
    (40.6, "fire_ignition_001.mp3", 0.45, None),             # MON
    (21.1, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 1.0),
    (26.2, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 0.7),
    (34.1, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 0.8),
    (42.0, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 0.9),
    (47.4, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 1.0),   # guard in the corridor
    (49.0, "gate_metal-barrier-closure_001.mp3", 0.9, 0.9),         # barred door bangs open
    (49.3, "step_footsteps-shoe-on-concrete_001.mp3", 0.4, 1.2),    # guard walks in
    (52.6, "step_footsteps-shoe-on-concrete_001.mp3", 0.35, 1.4),   # second guard walks in
    (57.0, "step_footsteps-shoe-on-concrete_001.mp3", 0.45, 3.0),   # led out
    (61.6, "swish_qubodup-megaswosh_001.mp3", 0.35, None),          # camera turns to the wall
    (64.9, "thud_bfh-hit_001.mp3", 0.9, None),                      # SURPRISE stamp
]
inputs = ["-i", vo]; filt = []
for k, (t, clip, g, trim) in enumerate(EV, start=1):
    inputs += ["-i", os.path.join(sd, clip)]
    ms = int(vt(t) * 1000)
    tr = f"atrim=0:{trim}," if trim else ""
    filt.append(f"[{k}:a]{tr}afade=t=out:st={max(0,(trim or 10)-0.15)}:d=0.15,volume={g},adelay={ms}|{ms}[s{k}]")
mix = "".join(f"[s{k}]" for k in range(1, len(EV) + 1))
filt.append(f"[0:a]volume=1.0[v];[v]{mix}amix=inputs={len(EV)+1}:normalize=0,apad=whole_dur=55.6,atrim=0:55.6[out]")
cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", out]
subprocess.run(cmd, check=True); print("MIX", out)
