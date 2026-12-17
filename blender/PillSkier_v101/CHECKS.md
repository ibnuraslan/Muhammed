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

## Director review fixes (Dec 17, 01:00–01:40 UTC), re-rendered ranges only
1. Land mine: snow and dirt debris, a flash and a short orange core at his feet on "land mine"; he is then thrown and lands in the snow.
2. Ending: the plane touches down about 11 m from him and holds side-on. "DA KRAS FILMS" on the fuselage is readable and unobstructed for about 2 s (from f2751). The rescuer's glove enters lower-left, clear of the logo.
3. The second eye macro is about 1.4 s with a slow push. The film then returns to him lying in the snow, waiting, before the plane appears.
4. Sky joins: the first is about 0.2 s of plain sky; the second shows sky with trees.
5. SFX: `audio/C30_VO_SFX_mix.wav` = VO + 49 on-screen SFX from the CC0 library (`scripts/sfx_mix.py`): pill rattle and pour, tin clinks, ski crunches, distant rifle cracks with snow-puff thuds, the mine blast, his body hitting the snow, the propeller plane, the landing. No decorative sounds.
6. No frame stamp in the preview: `scripts/prev.py` sets `use_stamp = False`.

## Known faults (still open)
- The rescuers lifting him (asked for in the review) are not in: there was no time to rig and pose a second figure carrying him. The film ends on the plane and the rescuer's glove reaching toward the lens.
- The enemy soldiers at the tree line are too small to see. The danger reads through the bullet snow puffs.
- Adam's and Benny's arms are locked to their torsos while they ski (their meshes fuse the arms to the hips). They are only seen at mid or far distance.
- Leo is very small in frame for about 3 s (the crane over the forest, the "alone" wide, and the approach to the mine).
- The counter stretch from 60 to 72 MILES moves slowly, because the VO pause there is long.
- The whip into the second eye macro passes over about 0.6 s of empty snow.
