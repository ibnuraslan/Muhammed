# WTF-006_v203: client rule Dec 28 + MASTER_CHECKLIST pass on v202 (v201/v202 kept untouched)
Branch `claude/wtf-006-v201`. Nothing has been sent to the client. No paid renders.

## Dec 28
- **End card removed** (client rule): the film ends on the final action shot (MAIN's face, camera pushing in). The CC-BY credit is one
  small line (Montserrat, 0.008×H, white @ 55 %, soft shadow, ~60 px above the bottom at 1920) over the last 2 s of that shot only
  (25.33–27.33 s). `scripts/captions.py` (credit PNG) + `scripts/assemble_segments.sh` (overlay, no card).
- MASTER_CHECKLIST (claude/beautiful-ptolemy-c5vrcq, Dec 28) checked against v202; fixed:
  - MAIN's hair read brown with grey/silver sheen in the OR close-ups → hair base colour darkened (HSV value 0.30), sheen 0.35 → 0.05 with a
    dark tint, specular 0.10: near-black in every shot (OR + the cross-section head). `scripts/film.py`.
  - The ending close-up was at 32 mm → 55 mm from 0.92 m (checklist: 50–65 mm close-ups). `scripts/camera.py`.
  - Audio: peak −6.4 dBFS; 4 kHz high-pass mean −42.8 dB (< −40). Sky: aqua gradient, no clouds. No logo card / title anywhere.
- Only frames showing MAIN's hair (measured per frame by projection) + the two monitor portal stills re-render: f1–185, f335–481,
  f1111–1290, f1449–1640 (353 preview frames); the rest reuses v202 frames.

## Dec 28 (later): director full audit of the v202 preview — all 8 points in this version
1. X-ray circle → the mass's own outline glows yellow (`xray_glow.png`, edge of the key mass), fading in over 0.3 s (f296–314).
2. Ring round the key pile → each pile key's own silhouette glows (inverted-hull rim, Layer-Weight facing band; keys keep their colours),
   fading in/out over 0.3 s (f572–632). Same for the scope tip, the forceps jaws, the ulcers (red), the tray rows and the magnets.
   **No rings or circles anywhere.** The ulcers now form on "started damaging" (scale up f650–680): nothing before the VO names it.
3. Logos removed from all props (the towel decal and the scanner-foot decal).
4. Green ring on the belly removed; the ending shows the clean, intact belly with his relieved face.
5. End card deleted; the film ends on MAIN (camera pushing in at 55 mm); the one-line credit (0.008×H, white 55 %) over its last 2 s.
6. "a large mass" (f183): the camera now frames the X-ray ON THE MONITOR in the room with OLDER beside it (f196), then OLDER reacts (f240).
7. Ending: MAIN lifts his hand and lays it on his stomach (f1566–1580), breathes in and lets out a long exhale (chest/head, "O" mouth, f1572–1600),
   relieved smile.
8. The monitor fills the frame only in the last ~0.8 s before the portal (from ~f318).
Plus the checklist fixes above (near-black hair, 55 mm close-up). Re-rendering: every room frame (f1–366, f1217–1640), the stage head
frames (f367–491, f1099–1215) and the stage highlight windows; ~630 preview frames, ≈ 95 min.

## 22:12 UTC: v203 done
- All ~630 changed preview frames rendered; assembled: `review/WTF-006_v203_preview_540.mp4` (27.33 s, no end card, credit line over
  25.33–27.33 s) and `review/WTF-006_v203_2K_1440.mp4` (40.5 MB). **Watched the full preview at 4 fps against MASTER_CHECKLIST:**
  moving hook with MAIN; X-ray on the in-room monitor on "a large mass", OLDER reacts after; monitor fills the frame < 1 s; no rings/circles
  (own-outline glows only); no logos on props, no end card, no title; MAIN's hair near-black; ending = MAIN lays his hand on his stomach,
  exhales and smiles as the camera pushes in (55 mm); small one-line credit over the last 2 s only.
- Audio: peak −6.4 dBFS, 4 kHz high-pass mean −42.8 dB. Style gate PASS 4/5. Packed `WTF-006_v203_60fps.blend` 91.9 MB (factory-startup).
