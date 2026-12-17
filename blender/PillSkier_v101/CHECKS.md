# C30 PillSkier v101: checks on the delivered timeline (VO-timed, 2850 frames)

Preview: `C30_PillSkier_v101_preview.mp4`. It is 540×960 at 30 fps (every 2nd frame of the 60 fps scene, Cycles 4 spp + OIDN), 47.5 s long, with the client VO and word-timed captions.
I watched it start to end on the contact pages (`watch_pages.sh`, 29 pages).

| Check | Result |
|---|---|
| style_check.py (full preview MP4) | **PASS 5/5**: saturation 0.415, vivid share 0.409, contrast 0.246, highlights 0.060, brightness 0.565, cool sky/teal in 79% of frames |
| clip_scan.py (step 12) | **0 bad ranges** |
| body_prop_cross.py (step 12; crates, tin, skis, poles, helmet; Leo/Adam/Benny) | **0 visible crossings** |
| limb_check.py (step 12, run on a copy with the bones renamed to MPFB names) | ARMBODY hits on all three rigs, including the plain standing pose, where the elbow is reported 9–12 cm "inside" the torso. In the renders the elbow is clearly outside. Its nearest-surface test does not work on these Tripo weightings: the torso region is an open surface. Not a real fault, but it is not a clean pass. |
| scripts/selfcross.py (my stricter test: forearm/hand vertices against a per-slice torso hull in pelvis space, plus hand-to-hand distance) | Leo: 0 hits. Adam: 1 hit, at the arm-swing tear that is now fixed by locking his arms. Benny: a constant rest-pose baseline (vertex classification only, no relative motion). No crossed or clasped hands. |
| Close-up renders of Leo in the stride and tuck | No lumps or flaps, and the arms stay clear of the torso |
| Packed file | Opens with `--factory-startup`, nothing missing, VO packed, one camera, 1080×1920 / 60 fps / 1–2850, PNG output |

## Known faults (not fixed in this preview)
- **Logo:** "DA KRAS FILMS" on the plane fuselage is readable for only about 1 s at the very end (under the 1.5 s rule), and the rescuer's glove partly covers it. The tin decal is too small to read.
- **Enemies:** the enemy soldiers at the tree line are too small to see. The danger reads through the muzzle-flash snow puffs near the skis.
- **Unit arms locked:** Adam's and Benny's arms are locked to their torsos while they ski, because their meshes fuse the arms to the hips. They are only ever seen at mid or far distance.
- **Small Leo:** for about 3 s (crane over the forest, the "alone" wide, and the approach to the mine) Leo is very small in frame.
- **Slow and still beats:**
  - The counter stretch from 60 to 72 MILES moves slowly, because the VO pause there is long.
  - The second eye macro (lying in the snow, "awake") is about 3.5 s of a near-static extreme close-up.
- **Pure-sky frames:** about 0.6 s of pure sky at each of the two sky-match joins.
- **Rescuer's glove:** it is a separate glove model with no arm attached. It reads as reaching toward the lens.
