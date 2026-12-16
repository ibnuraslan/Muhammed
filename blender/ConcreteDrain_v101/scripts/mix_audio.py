"""VO + on-screen-source SFX mix for the preview (CC0 clips in sfx/, see CREDITS.md). Times are VO seconds.
python3 mix_audio.py OUT.wav"""
import subprocess, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + "/../"
out = sys.argv[1]
S = D + "sfx/"
ev = []  # (file, start_s, vol, trim_dur or None, fade)
ev.append(("bubbles_big-broth-in-a_001.mp3", 0.85, 0.40, 2.3, 0.3))          # concrete glugs out of the tray (S1)
ev.append(("swish_boomerang-or-stick-passage_001.mp3", 3.15, 0.30, None, 0))  # camera dives down the shaft
for t in (12.95, 13.3, 13.65):                                               # the street front sinks away (S4)
    ev.append(("stone_bfh-rock-falling_001.mp3", t, 0.35, None, 0))
ev.append(("water_sfx-loop_001.mp3", 13.4, 0.10, 6.3, 0.8))                  # visible flow in the open pipes
ev.append(("water_sfx-loop_001.mp3", 19.6, 0.10, 5.3, 0.8))
ev.append(("rain_on-concrete_001.mp3", 22.1, 0.22, 7.4, 0.8))                # visible rain
t = 25.1
while t < 30.0:                                                              # Adam's wading steps
    ev.append(("splash_clip_018.mp3", t, 0.30, None, 0)); t += 0.345
ev.append(("nature_many-flies_001.mp3", 29.6, 0.35, 4.6, 0.6))              # the swarm
ev.append(("swish_boomerang-or-stick-passage_001.mp3", 33.6, 0.40, None, 0)) # swarm rushes the lens
ev.append(("cloth_paper-rustling_001.mp3", 34.6, 0.40, 1.2, 0.2))            # Leo holds out the order
for t in (37.14, 37.73, 38.23, 38.67, 39.05, 39.36, 39.67):                 # counter digits roll
    ev.append(("click_sfx-switch_001.mp3", t, 0.55, None, 0))
cmd = ["ffmpeg", "-v", "error", "-y", "-i", D + "ConcreteDrain_v101_VO.mp3"]
fl = []
for i, (f, st, v, dur, fade) in enumerate(ev):
    cmd += ["-i", S + f]
    chain = f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo"
    if dur:
        chain += f",atrim=0:{dur}"
        if fade:
            chain += f",afade=t=in:d={fade},afade=t=out:st={max(0, dur - fade)}:d={fade}"
    chain += f",volume={v},adelay={int(st*1000)}|{int(st*1000)}[s{i}]"
    fl.append(chain)
fl.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=pad_dur=1.2[vo]")
fl.append("[vo]" + "".join(f"[s{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+1}:duration=first:normalize=0,alimiter=limit=0.95[m]")
cmd += ["-filter_complex", ";".join(fl), "-map", "[m]", "-t", "41.92", out]
subprocess.run(cmd, check=True)
print("MIX", out, len(ev), "sfx")
