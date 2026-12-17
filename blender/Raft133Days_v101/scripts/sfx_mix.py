"""Mix VO + on-screen SFX for the preview (and list the cues).
python3 scripts/sfx_mix.py out.wav   (cue frames are the ORIGINAL build frames, warped onto the VO via anchors.json)"""
import json, subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
cfg = json.load(open(os.path.join(H, "anchors.json"))); FPS = 60
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1]
def sec(f_old): return (warp(f_old) - 1) / FPS
# (old frame, clip, volume)  -- only sounds of things visible on screen
CUES = [
 (40, "accent_squeakyclick_001.mp3", 0.5), (110, "accent_squeakyclick_001.mp3", 0.45), (230, "accent_squeakyclick_001.mp3", 0.35),
 (420, "swish_swosh_001.mp3", 0.35), (445, "splash_arm_001.mp3", 0.6), (470, "rope_clip_005.mp3", 0.5), (505, "rope_clip_005.mp3", 0.5),
 (540, "splash_arm_001.mp3", 0.45), (610, "splash_arm_001.mp3", 0.4), (708, "splash_big_001.mp3", 0.7), (730, "rope_clip_006.mp3", 0.5),
 (770, "rope_clip_006.mp3", 0.5), (830, "thud_hits-hit-mp_003.mp3", 0.6),
 (875, "kitchen_knife_001.mp3", 0.6), (900, "kitchen_knife_002.mp3", 0.6), (925, "kitchen_knife_001.mp3", 0.6), (950, "kitchen_knife_002.mp3", 0.6),
 (1025, "cloth_rustle-rustle_009.mp3", 0.35), (1115, "cloth_rustle-rustle_009.mp3", 0.35),
 (1270, "bird_seagull-ambient_001.mp3", 0.5), (1295, "wings_flight-bird_001.mp3", 0.6), (1360, "wings_flight-bird_003.mp3", 0.7),
 (1495, "swish_qubodup-megaswosh_001.mp3", 0.45), (1712, "swish_swosh_001.mp3", 0.35), (1730, "splash_arm_001.mp3", 0.5),
 (1770, "splash_big_001.mp3", 0.75), (1790, "rope_clip_006.mp3", 0.55), (1835, "rope_clip_006.mp3", 0.55), (1880, "splash_armhit_001.mp3", 0.6),
 (1895, "thud_hits-hit-mp_003.mp3", 0.8), (1935, "splash_armhit_001.mp3", 0.4), (1955, "thud_hits-hit-mp_005.mp3", 0.6),
 (2077, "metal_tin-can_001.mp3", 0.6),
 (2140, "swish_qubodup-megaswosh_001.mp3", 0.5), (2150, "thud_hits-hit-mp_003.mp3", 0.8), (2152, "splash_armhit_001.mp3", 0.4),
 (2182, "swish_qubodup-megaswosh_001.mp3", 0.5), (2190, "thud_hits-hit-mp_005.mp3", 0.8), (2225, "swish_qubodup-megaswosh_001.mp3", 0.5),
 (2233, "thud_hits-hit-mp_003.mp3", 0.8), (2283, "metal_tin-can_001.mp3", 0.35),
 (2378, "swish_swosh_001.mp3", 0.4), (2503, "explosion_far-away_001.mp3", 0.9),
 (3240, "engine_steamboat_001.mp3", 0.35), (3352, "cloth_rustle-rustle_009.mp3", 0.5),
]
def main(out):
    dur = cfg["end"] / FPS
    vo = os.path.join(ROOT, "vo", "Raft133Days_v101_VO.mp3")
    amb = os.path.join(ROOT, "sfx", "water_small-waves-facing-the_001.mp3")
    args = ["ffmpeg", "-v", "error", "-y", "-i", vo, "-i", amb]
    filt = ["[0:a]volume=1.0[vo]", f"[1:a]atrim=0:{dur:.2f},volume=0.12[amb]"]
    labels = ["[vo]", "[amb]"]
    for i, (f, clip, vol) in enumerate(CUES):
        args += ["-i", os.path.join(ROOT, "sfx", clip)]
        ms = int(sec(f) * 1000)
        filt.append(f"[{i + 2}:a]volume={vol},adelay={ms}|{ms}[s{i}]"); labels.append(f"[s{i}]")
        print(f"cue f{f} -> {sec(f):6.2f}s (film frame {warp(f):.0f})  {clip}")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{dur:.2f},alimiter=limit=0.95[out]")
    args += ["-filter_complex", ";".join(filt), "-map", "[out]", "-ac", "2", "-ar", "48000", out]
    subprocess.run(args, check=True); print("MIX", out)
if __name__ == "__main__": main(sys.argv[1])
