# sfx_mix.py SFX_DIR VO.mp3 OUT.wav : VO + on-screen SFX (visible sources only), times in VO seconds (see TIMING.md)
import subprocess, sys
D, VO, OUT = sys.argv[1:4]
def shots():  # enemy rifle cracks (visible muzzle flashes), old frames warped onto the VO timeline
    for f in (1160, 1230, 1300, 1350, 1400, 1450, 1520, 1590):
        t = 15.14 + (f - 1117) / 390 * 4.86
        yield ("explosion_clip_001.mp3", t, 0.35); yield ("thud_bfh-hit_001.mp3", t + 0.13, 0.35)
EV = [("glass_sfx-bottle-pills-shake_001.mp3", 0.2, 0.5), ("glass_sfx-bottle-pills-shake_001.mp3", 1.45, 0.6),
      ("tools_clink_001.mp3", 1.75, 0.5), ("tools_clink_001.mp3", 2.05, 0.4),          # pills drop into the tin
      ("tools_clink_001.mp3", 7.95, 0.45), ("glass_sfx-bottle-pills-shake_001.mp3", 8.2, 0.5),  # glove in the tin
      ("glass_sfx-bottle-pills-shake_001.mp3", 10.65, 0.55)]                              # 30 pills on the palm
t = 15.3
while t < 33.4:                                                                            # ski strides (visible)
    EV.append(("snow_corsica-shoes-corsica-shoes_00%d.mp3" % (1 if int(t * 10) % 2 else 5), t, 0.22)); t += 0.85
EV += list(shots())
EV += [("thud_explosion_002.mp3", 36.52, 1.0), ("bodyfall_body-fall_001.mp3", 37.2, 0.7),  # mine, he lands in the snow
       ("aircraft_passage-of-small-propeller_001.mp3", 43.4, 0.55),                         # plane appears, banks, lands
       ("snow_corsica-shoes-corsica-shoes_005.mp3", 45.4, 0.6)]                             # skis touch down
args = ["ffmpeg", "-v", "error", "-y", "-i", VO]
fl = []
for i, (f, t, v) in enumerate(EV):
    args += ["-i", f"{D}/{f}"]
    fl.append(f"[{i+1}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
fl.append("[0:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=1.0[vo]")
mix = "[vo]" + "".join(f"[s{i}]" for i in range(len(EV)))
fl.append(f"{mix}amix=inputs={len(EV)+1}:normalize=0:duration=longest,alimiter=limit=0.95[out]")
args += ["-filter_complex", ";".join(fl), "-map", "[out]", "-t", "47.5", OUT]
subprocess.run(args, check=True); print("SFX_OK", len(EV), "events ->", OUT)
