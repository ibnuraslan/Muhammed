"""SFX bed (visible sources only), timed in the build's script timeline and warped onto the VO like the keyframes.
python3 sfx_mix.py SFX_DIR OUT_sfx.wav [VO.mp3 OUT_mix.wav]
Clips: studio CC0 library (branch claude/sfx-library, sfx_library/...). Levels sit ~12 dB under the VO."""
import sys, subprocess, os
ANCH = [(1, 0.0), (343, 5.68), (589, 9.86), (955, 13.70), (1585, 20.52), (2071, 26.16), (2437, 31.20), (2928, 37.30)]
def warp_s(f):
    for (a0, t0), (a1, t1) in zip(ANCH, ANCH[1:]):
        if f <= a1:
            return t0 + (f - a0) * (t1 - t0) / (a1 - a0)
    return ANCH[-1][1]
# (old frame, clip, dB, trim seconds or None, what is on screen)
EV = [
    (1, "wings_solitary-bees-or-flies_001.mp3", -20, 2.0, "mosquito wings, landed and feeding"),
    (96, "wings_solitary-bees-or-flies_001.mp3", -14, 0.8, "mosquito takes off"),
    (124, "designed_camera-move_001.mp3", -14, None, "camera whip to the lab"),
    (203, "designed_camera-move_012.mp3", -18, None, "camera glides down to the stage"),
    (250, "metal_bfh-hit_001.mp3", -16, None, "tweezer tips close on the tube"),
    (362, "designed_camera-move_004.mp3", -16, None, "push into the cut end"),
    (492, "designed_camera-move_012.mp3", -18, None, "camera exits the bore and turns"),
    (698, "accent_squeakyclick_001.mp3", -18, None, "probe touches the tube"),
    (812, "accent_metal-spring_001.mp3", -18, None, "tube springs back"),
    (975, "bubbles_bubble_001.mp3", -18, None, "resin wave starts to flow"),
    (1132, "electric_flashing-light-bulb_002.mp3", -16, None, "UV cure flash"),
    (1284, "door_lightclunk_001.mp3", -16, None, "needle seats on the tube"),
    (1312, "electric_flashing-light-bulb_002.mp3", -16, None, "UV joint-cure flash"),
    (1330, "designed_camera-move_008.mp3", -18, None, "pull up the needle"),
    (1590, "camera_autofocus-canon_001.mp3", -20, 1.8, "plunger stepper pushes ink"),
    (1700, "camera_autofocus-canon_001.mp3", -22, 4.2, "print head draws the line"),
    (2060, "camera_autofocus-canon_001.mp3", -22, 5.0, "print head zig-zags the honeycomb"),
    (2500, "designed_camera-move_004.mp3", -16, None, "long pull-out to the lab"),
]
src, out = sys.argv[1], sys.argv[2]
inputs, flt = [], []
for i, (f, clip, db, trim, _) in enumerate(EV):
    inputs += ["-i", os.path.join(src, clip)]
    d = int(round(warp_s(f) * 1000))
    ch = f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo"
    if trim:
        ch += f",atrim=0:{trim},afade=t=out:st={max(trim - 0.4, 0)}:d=0.4"
    ch += f",volume={db}dB,adelay={d}|{d}[s{i}]"
    flt.append(ch)
flt.append("".join(f"[s{i}]" for i in range(len(EV))) + f"amix=inputs={len(EV)}:normalize=0,apad=whole_dur=37.3,atrim=0:37.3[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[out]", "-ar", "48000", out], check=True)
print("SFX", out, len(EV), "events")
if len(sys.argv) > 4:
    vo, mix = sys.argv[3], sys.argv[4]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-i", out, "-filter_complex",
                    "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=37.3[v];[v][1:a]amix=inputs=2:normalize=0,atrim=0:37.3[m]",
                    "-map", "[m]", mix], check=True)
    print("MIX", mix)
