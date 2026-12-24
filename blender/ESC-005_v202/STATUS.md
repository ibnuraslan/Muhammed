# ESC-005_v202 status

v202 = v201 (pack v11) + `scripts/fix_v12.py` after the director review of v201 (FAIL: clouds; near-empty frames).
v201 is kept untouched (`blender/ESC-005_v201/`).

## 12:40 UTC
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

## 12:55 UTC
- First frames of the re-render showed the ceiling light panels mirrored in the glass wall: against the plain aqua sky
  they read as flat white clouds. Window glass now reflects much less (IOR 1.1, specular 0.15); pack v12 rebuilt
  (sha256 e3794063…), the 70 frames already rendered discarded, re-render restarted 12:55 (≈ 3.6 h → ≈ 16:30 UTC).

## 15:05 UTC
- Re-render at 1081 / 1824 preview frames (≈ 9 s/frame), watched f1–1557 as they landed: aqua sky with no clouds or
  panel reflections in every window and outdoors; the holds land on subjects (road, globe, MAIN at the board→hall cut).
  ETA all frames ≈ 17:00 UTC, then assembly, full watch, 2K, push.

## 17:48 UTC: v202 delivered to the branch (nothing sent to the client)
- All 1824 preview frames done (1450 re-rendered from v12, 374 identical globe-stage frames reused); final MP4 (540,
  62.8 s with the 2 s credit end card) and 2K (89 MB) assembled and the MP4 **watched start to finish**.
- Sky: aqua, no clouds, in every window, outdoors and in reflections. Near-empty scan: 0 frames (v201: 6).
- style_check PASS 5/5. Render check PASS on v12 (f1/f1824/f3647 at 1080 × 1920: 362/365/259 s on CPU).
- Audio unchanged from the reviewed v201 fix (peak −6.6 dB, credit only on the end card).
