# WTF-004_v207: status log

## Dec 29: director FINAL REVIEW of v206 (FAIL, 3 points) -> v207
1. Flat ruler: removed entirely (no ruler, ticks, label or bracket anywhere).
2. Cartoon eyeball inserts (0:04.5–5.75, 19.25–20.5, 22.5–23.75, 25–25.25, 27–28, 29.25–30.5) rebuilt as close-ups of MAIN's own face:
   his real eye material, brow, nose bridge and moustache in frame, 85 mm, the camera moving in on every shot (scripts/camera_grade.py
   ckeye()/eyecam(), driven by MAIN's LeftEye/Head bones). The bark, rinse drops, seed, root/sprout and needle now sit on his real
   left eye (an EyeAnchor empty, Child Of his head bone). The seed is a pale husk (reads against the brown iris), placed low on the
   sclera so the drooping upper lid never hides it (ray test ~75% of the seed visible in every close-up); its own rim glows lime
   only while the VO says "seed" (0.3 s fades). The river close-up (274–363) uses the river set + HDRI.
3. Hook branch: a real leafy branch (thicker bark, ~110 leaves) swings back and hits his left eye on "struck" (f42); he flinches.
- Limitation: the Tripo face model has no eyelash geometry, so lashes are not visible in the close-ups (brow, lids, nose bridge are).
- Re-rendered only the changed preview frames: 422 (f1–473 branch/leaves + river close-up; f1150–1239, 1354–1443, 1501–1530,
  1621–1690, 1761–1850 close-ups). Found by an object-transform/visibility diff of every preview frame, v206 blend vs v207 blend;
  every other frame is identical and reused from v206.
- Watched the full assembled preview at 4 fps against MASTER_CHECKLIST: hook moving with the branch hitting his eye at 0.7 s; no flat
  graphics, no ruler, no rings; close-ups show MAIN's face (brow, eye, nose bridge, moustache) with the camera moving; story order kept
  (seed glows only on "seed"); one small credit line over the last 2 s; ending push-in on MAIN.
- Frame scan: no black frames. Audio peak -6.3 dB, 4 kHz highpass mean -43.1 dB. Style: checks/style_check.txt.
- Open: the 3 mm root is small on screen at 29.2-30.5 s (seed on the needle tip reads, root thin); river sky is still the forest HDRI.
- Delivered: WTF-004_v207_preview.mp4, WTF-004_v207_2K.mp4, WTF-004_v207_60fps.blend (93.5 MB, matches the preview), segments/.

## Dec 28: director FULL AUDIT (7 points) + client rules (highlights, story order, no logo, small credit) -> v206
1. MAIN's hair: real near-black strand hair (scripts/strand_main.py, adapted from LoadedGloves v204 strandhair.py): Geometry-Nodes
   strands grown on a copy of the hair shell, the shell smoothed underneath; in every clinic shot of MAIN (f727 on).
2. Hook: the leafy branch hangs visibly above/beside MAIN in a moving wide shot, then whips down into his left eye on "struck" (f42),
   then his hand comes up; it springs back behind him.
3. Highlights: no rings or circles anywhere (seed ring + headache throb rings removed). The subject's own outline glows only while the
   VO names it (0.3 s fades): bark, seed (twice), needle, root.
4. No flat "3 mm" text or bracket: the 3D ruler alone.
5. No duplicate women / no doctor before "a doctor" (16.9 s): she is first on screen at f1018.
6. Eye-only macros <= 1.5 s, intercut with faces: rinse macro f274-363; seed macro f1150-1239 -> MAIN shock; f1354-1443 -> MAIN worried
   (f1444-1500, new) -> sprout macro f1501-1530; needle macro f1621-1690 -> MAIN wince; ruler macro f1761-1850 -> the doctor (f1851-1899, new).
7. Ending: MAIN in a clear push-in (32 -> 58 mm, camera moving in), head turned toward camera, mouth closed; ONE small 55 % credit line
   over the last 2 s. No logo or end card.
- Story order: no seed shown before the VO names it (the early glint is removed).
- 627 preview frames re-rendered (f1-88, 263-363, 643-691, 727-957, 1018-1149, 1181-1353, 1444-1530, 1621-2009); the rest reused from v203.
- Open: the river shots' forest HDRI sky (checklist: aqua, no clouds); an aqua-sky test made the river shots look empty, so it is kept.
- Watched the full assembled preview (every 2nd frame, 15 fps) against MASTER_CHECKLIST: found the flat "3 mm" label + bracket still
  visible (the ruler's visibility keys re-showed them) -> fixed, f1761-1849 re-rendered and checked: the 3D ruler alone.
- Frame scan: no flat/black frames. Audio peak -6.3 dB, 4 kHz highpass mean -43 dB. Style: checks/style_check.txt.
- Delivered: WTF-004_v206_preview.mp4, WTF-004_v206_2K.mp4, WTF-004_v206_60fps.blend (93.4 MB, matches the preview), segments/.
