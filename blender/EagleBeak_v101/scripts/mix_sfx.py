"""Preview audio: client VO + CC0 SFX (studio library, visible sources only).  python3 mix_sfx.py SFX_DIR VO.mp3 OUT.wav
Times are in the VO-timed film (seconds)."""
import sys, subprocess
D, VO, OUT = sys.argv[1:4]
END = 28.9
# (file, start s, duration s or None, gain dB, note)
CUES = [("wind_clip_001.mp3", 0.0, 2.82, -24, "sky bed (S1)"),
        ("swish_qubodup-slomo_001.mp3", 0.0, None, -10, "slow-motion bullet passes"),
        ("break_bfh-breaking_001.mp3", 0.46, None, -9, "bullet snaps the beak tip"),
        ("room-tone_ventilation_002.mp3", 2.82, 20.32, -30, "clinic room tone (S2-S8)"),
        ("tools_clink_001.mp3", 4.20, None, -14, "meat drops into the steel bowl"),
        ("tools_clink_001.mp3", 5.78, None, -14, "meat drops again"),
        ("rubber_shoe-squeak_001.mp3", 9.55, 0.5, -22, "nitrile glove on the putty"),
        ("servo_servomotor_001.mp3", 14.45, 1.55, -20, "printer stepper motors (looped)"),
        ("click_button_001.mp3", 17.80, 0.25, -18, "pin seats in the beak"),
        ("plastic_clip_001.mp3", 20.59, None, -16, "printed tip clicks home"),
        ("nature_park-ambience-birds_001.mp3", 23.14, 5.76, -26, "outdoor enclosure bed"),
        ("eating_eat-a-rusk_001.mp3", 26.30, 1.2, -18, "she tears into the fish")]
args = ["ffmpeg", "-v", "error", "-y", "-i", VO]
flt = []
for k, (f, t, dur, g, _) in enumerate(CUES):
    loop = f.startswith("servo")
    if loop: args += ["-stream_loop", "12"]
    args += ["-i", f"{D}/{f}"]
    tr = f"atrim=0:{dur}," if dur else ""
    fade = f"afade=t=out:st={max(0, (dur or 1) - 0.15)}:d=0.15," if dur else ""
    flt.append(f"[{k+1}:a]{tr}{fade}volume={g}dB,adelay={int(t*1000)}|{int(t*1000)},aformat=channel_layouts=stereo[s{k}]")
flt.append("[0:a]aformat=channel_layouts=stereo,volume=0dB[vo]")
flt.append("[vo]" + "".join(f"[s{k}]" for k in range(len(CUES))) + f"amix=inputs={len(CUES)+1}:normalize=0,atrim=0:{END}[out]")
args += ["-filter_complex", ";".join(flt), "-map", "[out]", OUT]
subprocess.run(args, check=True)
print("MIX", OUT)
