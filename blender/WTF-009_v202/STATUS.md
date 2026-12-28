# WTF-009_v202: build status log (director full audit, Dec 28 2026)
Branch `claude/wtf-009-v201` (the film's branch), folder `blender/WTF-009_v202` (v201 untouched). Nothing sent to the client. No paid renders.

## 19:55 UTC Dec 28
Audit items and what v202 does:
1. 11.5 s in the vessel without a character → cutaways: M1 MAIN at the microscope, worried (f337–386); P1 OLDER lying on a treatment
   couch clutching his chest on "blood clot blocks an artery" (f387–493); P2 OLDER again on "because the blood" (f701–776).
   Artery stretches are now 3.0 / 3.4 / 1.5 s.
2. Hero robot: slides out of the needle first and floats beside a red cell (same size), its own silhouette glows neon cyan (original
   colours kept) f168–232, then the needle pours in the rest on "injected".
3. "Magnets outside your body": clinic set (a copy of the lab room), OLDER lying, a ring magnet on floor rails slides up the couch AROUND
   his body and its coil lights and spins; MAIN works the dial on the console (f867–1018).
4. All logos removed (control-box sticker gone; no logo anywhere).
5. Bench rings removed: the lab experiment's rotating field is a spinning bar magnet under tube A; "6×" and "1×" are solid 3D signs
   standing on the bench (no glow).
6. S7 acting: MAIN checks the tubes, straightens and turns to the camera on "six", points at the robot tube, laughs, points at the slow tube
   on "medication alone", then grins and nods to the camera.
7. No logo card / end card: the film ends on MAIN with the camera moving; ONE small CC-BY line (0.008×H, white 55 %, soft shadow, ~60 px
   from the bottom at 1920) over the last 2 s.
8. MAIN's hair near-black (base colour multiply #1a1410, low specular, no sheen).
9. Lab/clinic exposure −0.45 (artery unchanged).
Checks so far: limb check MAIN 0 hits, OLDER 0 hits (after fixing fingers into the console and the head into the pillow);
audio peak −6.4 dBFS, 4 kHz highpass mean −42.5 dB; SFX re-cued to the new shots (visible sources only).
Render: package md5 2fd3f508…; only the changed ranges are re-rendered; A2/A3/S6 reuse v201 frames (identical, mean diff ≈ 2/255).
This container renders ~2× slower than on Dec 24 (v201 itself now 33 s/frame at 540×960), so: one helper (337–493 + 701–776) running,
two helpers refused by the session limit (messages stored), the build session renders 1–336, 867–1018, 1511–2014 in a chain
(skipping any range a helper pushes first). ETA ≈ 00:30 UTC Dec 29.

## 22:55 UTC Dec 28: preview + 2K done
- All 1007 preview frames assembled (new v202 renders from the helpers and this session; A2/A3/S6 reused from v201, identical).
  Fixes found by watching the renders and re-rendered: OLDER's hand on his throat (now on the chest, P1/P2 reframed on his right side),
  6× sign labelling the wrong tube (tube roles swapped: robot tube at the back, 6× right above it; 1× above the medicine-only tube),
  S5 framing (MAIN at the edge, ring past the lens → higher, wider camera), S7 opening torso-only for 0.4 s (camera keeps his head).
- **Watched start to finish at 4 fps** on the final preview (and every frame of each range as it came in) against MASTER_CHECKLIST.
- Checks: limb check MAIN 0 / OLDER 0; style gate PASS 4/5 (contrast 0.167 the only low metric); audio peak −6.4 dBFS, 4 kHz highpass
  mean −42.5 dB; no logos, no rings/circles, no end card; one small CC-BY line over the last 2 s; ending on MAIN with the camera moving;
  story order matches the VO (patient appears on "blood clot", ring on "magnets", 6× on "six", 1× on "medication alone").
- Known, for review: the 6× is half-covered by MAIN's pointing hand for ~0.3 s (~f1871); the six robots overlap at the needle tip for
  ~0.4 s (small, unchanged from v201); OLDER's shirt hem shows a jagged edge at the bottom of P2.
- Package md5 088da521…; render check: factory-startup load OK, everything packed.
