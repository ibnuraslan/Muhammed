"""v103 preview audio: client VO + CC0 library SFX (claude/sfx-library), one per VISIBLE action, beds per location.
   python3 mix_sfx_v103.py CLIPS_DIR VO.mp3 OUT.wav      (times = film seconds = (frame-1)/60)"""
import sys, subprocess
D, VO, OUT = sys.argv[1:4]
END = 28.9
def t(f): return (f - 1) / 60.0
# (file, start s, duration s or None, gain dB, loop, what is on screen)
CUES = [("wind_clip_001.mp3", 0.0, t(170), -24, False, "S1 sky bed"),
        ("swish_qubodup-slomo_001.mp3", 0.0, None, -12, False, "bullet passing in bullet-time"),
        ("break_bfh-breaking_001.mp3", t(29), None, -8, False, "the bullet shatters the beak tip"),
        ("wings_flight-bird_003.mp3", t(33), 0.8, -15, False, "wings flinch on the hit"),
        ("room-tone_ventilation_002.mp3", t(170), t(1389) - t(170), -30, False, "clinic room tone"),
        ("plastic_clip_008.mp3", t(212), None, -22, False, "beak snaps on the meat"),
        ("metal_aluminum-pan-edge-cm_001.mp3", t(270), None, -15, False, "meat drops into the steel dish"),
        ("plastic_clip_008.mp3", t(322), None, -22, False, "beak snaps on the meat again"),
        ("metal_aluminum-pan-edge-cm_001.mp3", t(374), None, -15, False, "meat drops again"),
        ("cloth_rustle-rustle_002.mp3", t(372), None, -18, False, "frustrated head shake, feathers"),
        ("thud_squishsplat-impact_001.mp3", t(550), None, -20, False, "putty ball pressed onto the stump"),
        ("rubber_shoe-squeak_001.mp3", t(582), 0.45, -26, False, "nitrile fingertips start smoothing the putty"),
        ("rubber_shoe-squeak_001.mp3", t(606), 0.45, -28, False, "fingertips smooth it back over the stump"),
        ("wind_sub-window-slide_001.mp3", t(838), None, -18, False, "missing section snaps on (CAD)"),
        ("servo_servomotor_003.mp3", t(868), t(951) - t(868), -21, True, "printer stepper motors"),
        ("plastic_clip_005.mp3", t(1076), None, -16, False, "pin seats in the stump"),
        ("plastic_clip_008.mp3", t(1243), None, -14, False, "printed tip clicks home"),
        ("cloth_rustle-rustle_002.mp3", t(1350), None, -18, False, "head shake, feathers"),
        ("plastic_clip_008.mp3", t(1384), None, -22, False, "beak clack test"),
        ("water_park-ambience-river_001.mp3", t(1389), END - t(1389), -23, False, "river bed (S9 by the water)"),
        ("nature_park-ambience-birds_001.mp3", t(1389), END - t(1389), -31, False, "birds over the river"),
        ("wings_flight-bird_003.mp3", t(1458), 0.9, -15, False, "feather shake"),
        ("cloth_rustle-rustle_005.mp3", t(1460), None, -19, False, "feather shake"),
        ("plastic_clip_008.mp3", t(1568), None, -22, False, "beak grips the trout"),
        ("eating_eat-a-rusk_001.mp3", t(1574), 0.55, -15, False, "tears a strip off"),
        ("plastic_clip_008.mp3", t(1652), None, -22, False, "beak grips again"),
        ("eating_eat-a-rusk_001.mp3", t(1658), 0.55, -15, False, "tears a second strip")]
args = ["ffmpeg", "-v", "error", "-y", "-i", VO]
flt = []
for k, (f, st, dur, g, loop, _) in enumerate(CUES):
    if loop: args += ["-stream_loop", "40"]
    args += ["-i", f"{D}/{f}"]
    tr = f"atrim=0:{dur:.3f}," if dur else ""
    fade = f"afade=t=in:st=0:d=0.3,afade=t=out:st={max(0, dur - 0.4):.3f}:d=0.4," if dur and dur > 1.0 else ""
    ms = int(round(st * 1000))
    flt.append(f"[{k+1}:a]aformat=channel_layouts=stereo,{tr}{fade}volume={g}dB,adelay={ms}|{ms}[s{k}]")
flt.append("[0:a]aformat=channel_layouts=stereo[vo]")
flt.append("[vo]" + "".join(f"[s{k}]" for k in range(len(CUES))) + f"amix=inputs={len(CUES)+1}:normalize=0,atrim=0:{END},apad=whole_dur={END}[out]")
args += ["-filter_complex", ";".join(flt), "-map", "[out]", "-ar", "48000", OUT]
subprocess.run(args, check=True)
print("MIX", OUT, len(CUES), "cues")
