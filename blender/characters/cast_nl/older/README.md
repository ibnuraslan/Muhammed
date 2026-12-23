# OLDER (Tripo 01a2a2e2-7f30, HD v3.5): rigged, `Older_rig.blend`

Flat cap, glasses, white moustache, patterned cardigan and scarf, mustard trousers, loafers. Real scale 1.72 m (cap included),
faces +X, A-pose rest. Append collection `Older`.

## What is in the rig
Same build as WOMAN (see ../woman/README.md):
- Mixamo skeleton, bone-heat skinning gated by part, 0 unweighted vertices.
- Sleeves un-fused below the armpit, with tube skinning. Hands un-fused from the thighs (Tripo had fused the fingertips to
  the trousers).
- Real eyes (blue-grey iris), a lip slit under the moustache, 22 face keys, and a jaw driver.
- IK targets/poles `Older_IK_L/R`, `Older_Pole_L/R` (influence 0), palm sockets `GripL/GripR`, finger presets plus the
  `cast_nl_rig_tools.py` helpers.
- Cap and white hair: object `Older_Hair`, rigid on the Head. The strand fix applies to the white hair pixels only, so the
  cap fabric is untouched. The moustache and brows get light strand detail. Skin has SSS.

## Glasses (client: "check close up, repair or rebuild if broken")
- The source frame was broken on his **left** side: the rim was smeared and blotchy, and the temple was malformed.
- **Rebuilt:** `Older_Glasses` is a separate rigid object (Head bone). Its broken left half was deleted and replaced with a
  mirror of the clean right half, so the frames are now symmetric (bridge, both rims, both temples to the ears).
- The skin texture inside the left lens and back to the left temple was mirrored from the clean right side. The holes the
  old frame left in the face were closed.
- The face keys never move the frame (rigid region in s_face).
- Eye openings were cut behind the lenses. The eye depth is measured from the skin, not the frame.

## Checks (`checks/`)
`older_pose_sheet.jpg`, `older_face_sheet_front/q34.jpg`, `older_closeups.jpg`, `rig_checks.json` (unweighted 0, flung 0).

## Honest limits
1. **Left side of the face in close-up (his left = camera right in a front shot):**
   - a thin dark sliver on the forehead under the cap brim,
   - flat grey fill patches between the left temple arm and the ear,
   - a faint frame-coloured smear under the left lens.
   All read fine at medium distance. For close-ups, favour his right side or a frontal medium shot.
2. **Blink:** both lids close. The left lid shows a smeared texture when closed (mirrored skin texture). Avoid lingering blinks
   in face close-ups.
3. **Surprised/happy:** thin dark creases appear on the left cheek in 3/4 close-ups.
4. **Arms overhead / T-pose:** a dark, flat under-arm panel shows (un-fused armpit). Keep the hands below the head in close shots.
5. **Deep squat:** the wide trousers stretch at the seat and crotch. Avoid low-angle deep squats.
6. **Fists with a 60° wrist roll:** the hand-to-cuff edge stretches. Keep the wrist roll small in hand close-ups. Fists are
   loose (template fingers).
