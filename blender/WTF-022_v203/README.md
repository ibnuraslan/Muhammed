# WTF-022_v203: "The Ball Spinning 138 Million Times a Minute"

**Status: v203 = v202 + the director's full audit (7 items) + the client rules of Dec 28 (no logo/end card, neon-outline
highlights only, one small credit line, story order = VO). Every preview frame re-rendered; the assembled MP4 was watched
start to finish by the build session. NOT director/client-approved. Nothing has been sent to the client.**

Source `WTF-022_v202` is untouched. All changes are applied by `scripts/v203_fixes.py` on the packed v202 file
(`blender -b --factory-startup ../WTF-022_v202/WTF-022_v202_60fps.blend --python scripts/v203_fixes.py -- credit_line.png WTF-022_v203_60fps.blend`)
plus `scripts/camera_v203.py` (camera rebuild) and `scripts/mix_sfx.py` (SFX retimed).

## Director audit → fix
| # | Audit item | Fix in v203 |
|---|---|---|
| 1 | Logo on the chamber base (4.0–7.0 s) | LogoPlate + LogoFrame deleted. No DA KRAS FILMS title anywhere |
| 2 | Rings (white 1.0–1.75, orange arcs 2.5–3.5 / 8.75–9.25 / 21.0–21.5, porthole 24.75–26.5, ball 30.5–33.0) | All 48 ring/arc/magnifier/sweep/sound-wave/streak objects deleted. Highlights are now the subject's **own outline glowing neon #52F7FF** (facing-rim emission, ~0.3 s fade in/out) only while the VO names it: bead 1.0–2.0 s, ball + hair strand 2.5–3.9 s, chamber 4.7–5.9 s, superconductor 11.1–12.4 s, ball again 14.4–15.4 s and 30.5–31.7 s, microscope 28.5–29.7 s |
| 3 | Floating HUD panels (temperature, RPM, 2,300,000/s, 343 m/s) | Temperature, RPM and per-second numbers are on a **real ceiling-hung lab display** (bezel body, dark-blue emissive screen, two rods to the ceiling, clamps). 343 m/s is a **solid extruded 3D number** (bevelled, white) |
| 4 | Blank white frame at 9.75 s | S4 end camera pulled back: the porthole rim, bolts and steel stay framed through the dive (no blank glass) |
| 5 | Multicoloured orbit rings 12.75–17.5 | 16 cyan **dipole magnetic field lines** that draw in from the ball's poles (f770–815) and sweep round it (rotating parent), fading at the cut |
| 6 | MAIN stands still 21.75–24.0 | MAIN acts: hand to chin, points up at the display, then an open-armed "wow" with a shoulder shrug and body turn (f1324–1470). Limb check 0 hits (`checks/limb_check_act_f1300-1475.json`) |
| 7 | Ending: small credit + keep the camera moving | One line "3D models: Poly Haven (CC0)", Montserrat, ≈0.008×H, white 55 %, soft shadow, baseline 60 px from the bottom, centred, fades in f1980–1998 and holds to f2100 (compositor, packed PNG). Camera keeps drifting on MAIN to the last frame |

Also: S1 camera pushes in on the bead (35 → 55 mm) and the tray stays outside the slot until the cut, so the hook shows the
object the VO names; SFX retimed to the new picture (no sounds left for deleted objects; display beeps at 7.1, 18.3, 22.3 s;
field shimmer at 13.0 s).

Credit note: every asset is CC0 (Poly Haven) or own work, so there is no CC-BY attribution to give; the single line credits
Poly Haven out of courtesy, in the client's Dec 28 format.

## Files
- `WTF-022_v203_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames **1–2100**, nothing external). See `SETTINGS.md`.
- `WTF-022_v203_preview.mp4`: 540×960, 30 fps preview with the VO, SFX and captions (1050 frames, 35.000 s).
- `WTF-022_v203_2K.mp4`: 1440×2560 upscale of that preview, same captions and mix.
- `credit_line.png` (made by `scripts/credit_png.py`), `vo/`, `CREDITS.md`, `STATUS.md`, `RENDER_READY.md`, `checks/`, `scripts/`.

## Checks
| Check | Result |
|---|---|
| Assembled preview watched start to finish (`checks/watch_5fps_p1–5.jpg`, timestamped 5 fps) | done: no logo, no rings, display reads, field lines read, MAIN acts in S9, credit visible at the end, captions in sync |
| ffprobe | preview and 2K: 1050 frames, 35.000 s |
| Audio | peak **-6.0 dBFS**, mean -26.4 dB; 4 kHz high-pass mean -42.1 dB (limit -40) |
| style_check.py | **PASS 5/5** (`checks/style_check.txt`) |
| Limb check, new acting f1300–1475 | 0 hits |
| Blend | all images packed, compositor on CPU, frames 1–2100, 1080×1920 @ 60 |

## Known limits (honest list for the director)
1. **343 m/s** is a solid 3D number, but it still floats above the trap rather than sitting on a physical surface. If the
   physical-logic rule needs it mounted, it can move to the lab display in one more pass.
2. The dives into the porthole (9.6–9.9 s and 17.7–18.0 s) are close-ups of the porthole ring; they are framed (rim, bolts,
   steel), but the glass is pale for about 0.2 s.
3. The display numbers sometimes sit near the screen edge as the camera moves (e.g. 9.0–9.3 s, 21.2–21.6 s), so the last
   digit is briefly cut by the frame edge.
4. SFX are synthesised in code (Freesound refused this session earlier).
5. The director session could not be messaged from here (untrusted-device refusal), so this session rendered every range itself.
