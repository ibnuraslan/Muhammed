# ESC-005_v202 status

v202 = v201 (pack v11) + `scripts/fix_v12.py` after the director review of v201 (FAIL: clouds; near-empty frames).
v201 is kept untouched (`blender/ESC-005_v201/`).

## 10:55 UTC
- Sky: every ray that sees the sky (camera, through glass, reflections) now gets the aqua no-cloud gradient
  (#B8D8E0 glow at the horizon → #2CD3D9); diffuse light still comes from the original HDRI, so the light on people and
  sets is unchanged (a first try that lit the scene with the aqua sky gave everything a teal cast; rejected).
  Test renders f1, f781, f1501, f2601, f3501: aqua sky, no clouds, neutral light.
- Near-empty frames: measured edge density on every rendered frame; 7 near-empty runs, all at camera whips into hidden
  cuts (f827–835, f985–997, f1533–1545, f2173–2187, f2451–2455, f2759–2767, f3373–3375, matching the review's list
  within its timing offsets). The camera now holds the nearest good framing on each side of the cut (all holds show a
  subject; checked by test renders).
- Re-rendering the changed frames (f1–838, f985–2769, f3373–3647: 1450 preview frames, ≈ 5 h on this CPU); the
  unchanged globe-stage frames (f839–983, f2771–3371, identical pixels) are reused from v201.
