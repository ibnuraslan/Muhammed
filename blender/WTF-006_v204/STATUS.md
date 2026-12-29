# WTF-006_v204: director final review of v203 (v201–v203 kept untouched)
Branch `claude/wtf-006-v201`. Nothing has been sent to the client. No paid renders.

## Dec 29: fixes
1. Rings: the scanner's glowing light-blue light rings (Gantry_LightRing/2) are removed: no rings or circles anywhere in the film.
2. Blank eye on the cross-section close-up: the eye material's iris is procedural in the eye's own texture space; the stage copy baked the
   transform (iris lost) → the stage eyes keep their own transform and material, glancing ~38° toward the camera so iris + pupil read.
3. The two long stomach-only stretches are broken by 1 s cutaways to OLDER watching the endoscope view on the monitor
   (f602–656 and f944–998); OLDER now stays at the monitor through the procedure (he moves to the tray off camera at f1217).
4. The red dashed "incision" marks on the belly (f820–895) are removed.
Everything from v203 stays (no logos, no end card, one small credit line over the last 2 s, near-black hair, own-outline glows).
Re-render: only the affected preview frames (482): f1–261 and f1229–1327/f1441–1499 (scanner rings in view), f335–491 and f1099–1215
(stage head/eye + portal stills), f599–691 and f939–1019 (cutaways), f819–895 (dashes).

## Dec 29: v204 done
- All changed frames rendered; preview `review/WTF-006_v204_preview_540.mp4` and 2K `review/WTF-006_v204_2K_1440.mp4`.
- Watched the full preview at 4 fps against MASTER_CHECKLIST: no rings or circles anywhere (scanner light rings gone), iris + pupil on
  the cross-section close-up, cutaways to OLDER watching the scope view at 10.0 s and 15.75 s, no dash marks, no logos, no end card,
  one small credit line over the last 2 s. Also fixed while watching: the "instead of cutting him open" wide showed the cut torso
  without his head for ~1.5 s → it now frames the whole cross-section figure with MAIN's face (f753–904 re-rendered); the longest stretch
  without a face is now ~2 s.
- Audio peak −6.4 dBFS. Style gate: the ungraded preview scored 3/5 (mean saturation 0.286 < 0.3: the cutaways and the whole-figure wide
  add greyer frames) → `scripts/assemble_segments.sh` now applies a light grade (eq saturation 1.15, contrast 1.08) before the captions:
  **PASS 4/5** (saturation 0.343). Apply the same grade when assembling the farm render (the script does it). Packed `WTF-006_v204_60fps.blend` 91.3 MB.
