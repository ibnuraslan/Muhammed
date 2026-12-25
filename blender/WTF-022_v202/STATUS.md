# WTF-022_v202 build status

Source: WTF-022_v201 (kept untouched). Director review of v201 (Dec 24, ~21:15 UTC): FAIL (small). Hook, audio and ending passed.

## Fixes (21:15–21:25 UTC)
1. 0:06.5–8.75 (f391–526) empty porthole close-up -> S4 camera re-planned: frost and vapour at the chamber base (the logo plate
   reads big), then a medium on MAIN shivering under the -269°C counter with the frosted dome in frame (f392–560).
2. MAIN's hair rendered silver-grey -> Main_Hair darkened and warmed (colour range 0.30–0.42, 82 % mix toward #1C120C, roughness
   0.45–0.72, specular 0.3). Checked in close stills at f1700 and f2071: dark hair, on model.
3. 0:27–29 over-the-head microscope close-up -> S10 camera lowered to eye level (face in profile at the eyepiece).

## Re-render
- Only the affected preview frames: every odd frame where MAIN is in frame (frustum test on the body + hair, 568 frames) plus
  the re-planned S4 range: f1–45, f237–593, f1091–1475, f1521–1823, f1991–2100 (~600 preview frames), 2 workers x 2 threads,
  from the packed v202 file. All other frames are reused from v201 (identical scene, MAIN off screen, same camera).

## Second hair pass (23:20 UTC – 01:35 UTC Dec 25)
- Full-size check of the first re-render showed the hair still mid-grey in close-up. Cause: Principled sheen 0.35 (white
  sheen under the bright aqua light). Sheen set to 0, specular 0.25 (build.py + packed blend). Test still f1781: dark, matches
  moustache and brows. First-pass frames kept locally in frames_v202_sheen/ (gitignored); all 602 MAIN frames re-rendered.

## Final checks (01:35 UTC Dec 25)
- Preview + 2K assembled (final_preview.sh): 1050 frames, 35.000 s each; audio peak -6.0 dB, mean -26.3 dB.
- Assembled preview watched start to finish (5 fps timestamped pages): hair dark in every MAIN shot, S4 holds MAIN + counter,
  S10 eye-level profile, captions in sync, ending still moving.
- style_check PASS 5/5 (checks/style_check.txt).
- Status: ON HOLD pending director re-review. Nothing sent to the client.
