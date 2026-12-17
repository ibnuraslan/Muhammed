"""Mix the client VO with CC0 library SFX (studio branch claude/sfx-library) at the retimed frames of visible actions.
python3 mix_sfx.py CLIP_DIR VO.mp3 retime_anchors.json out.mp3"""
import json, subprocess, sys, random
D, VO, ANC, OUT = sys.argv[1:5]
AN = [(o, n) for o, n, _ in json.load(open(ANC))["anchors"]]
def warp(x):
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
sec = lambda f: (warp(f) - 1) / 60
# (clip, pre-retime film frame of the visible action, volume, max duration)
ev = [("paper_audio-card-slide_001", 30, 0.8, None), ("money_clip_001", 150, 0.9, None), ("car_acceleration_001", 330, 0.5, None),
      ("swish_qubodup-megaswosh_001", 900, 0.8, None), ("swish_swosh_003", 1163, 0.7, None), ("swish_qubodup-slomo_001", 1171, 0.6, None),
      ("thud_bfh-hit_001", 1215, 0.6, None), ("thud_bfh-hit_001", 1223, 0.5, None), ("brakes_car-parking-brake_001", 1558, 0.6, None),
      ("laugh_delirious-laughter_002", 2112, 0.35, None), ("laugh_delirious-laughter_005", 2150, 0.3, None),
      ("paper_audio-card-fan_001", 2426, 0.8, None), ("paper_audio-card-shuffle_001", 2440, 0.5, None),
      ("car_passing-km_001", 2525, 0.6, 3.4), ("brakes_screeching-tires_001", 2622, 0.55, None)]
random.seed(3)
for k in range(9): ev.append((random.choice(["thud_bfh-hit_003", "thud_bfh-hit_005"]), random.randint(950, 1040), 0.35, None))
ins = [f"-i {VO}"]; fl = []
for i, (n, f, v, d) in enumerate(ev, 1):
    ins.append(f"-i {D}/{n}.mp3"); ms = int(sec(f) * 1000)
    tr = f"atrim=0:{d},afade=t=out:st={d-0.6}:d=0.6," if d else ""
    fl.append(f"[{i}]{tr}aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={v}[s{i}]")
mix = "".join(f"[s{i}]" for i in range(1, len(ev) + 1))
fl.append(f"[0]aformat=channel_layouts=stereo[vo];[vo]{mix}amix=inputs={len(ev)+1}:normalize=0:duration=longest,alimiter=limit=0.95,apad=whole_dur=46.6[out]")
subprocess.run(f"ffmpeg -y {' '.join(ins)} -filter_complex \"{';'.join(fl)}\" -map [out] -ar 48000 -c:a libmp3lame -b:a 192k {OUT}", shell=True, check=True, stderr=subprocess.DEVNULL)
json.dump([(n, round(sec(f), 3), v) for n, f, v, d in ev], open(OUT + ".events.json", "w"), indent=0)
