# C05 self-QC: preview built to the client VO (frames 1–2357, 39.3 s)

`review/preview.mp4`: every 5th frame (12 fps), 270×480, with the client VO + the synthesised SFX bed (`review/sfx_mix.wav`).
I watched all 10 contact pages (472 frames). Full-res 1080×1920 crops of every flagged moment are in
`review/fullres_checks_1.jpg` (f120, f960, f1225, f1661) and `review/fullres_checks_2.jpg` (f1849, f1990, f2161, f2273).

**Verdict: FAIL**. The items below go into fix round 1. Not packaged; no .blend pushed.

## Fixed earlier, verified in this preview
- Kennel door: the camera passes cleanly through the open door hole (it was a plank wall that her head poked through).
- Wrist lick: replaced by the no-hand fallback (director note 6), a dog's lick of the lips.
- Ghost logo (the logo card's shadow) is gone. The logo on the van door reads clean for f1547–1647 (1.7 s).
- Camera no longer passes through the black dog or a rescuer. In the B2 walk her face is toward the camera with natural arms. The room ends on her face.

## Still to fix (round 1)
1. **Room arms (f2050–2357)**: her elbows are locked nearly straight to the table (mannequin arms). Fix: the chair moves 15 cm in, hands come closer, elbows bend.
2. **Plate sniff (f2273)**: her face comes within 3 cm of the plate (limb_check PROPHEAD). Fix: less lean.
3. **Meat throw (f1847–1900)**: the meat is too small to read in the throw. Fix: a closer framing on Rescuer 2's throw and a bigger meat.
4. **Jacket "ragged" pass** reads as camouflage. Fix: subtler wear, closer in colour.
5. **Time-lapse greens/yellows** are garish. Fix: deeper natural greens, orange-brown autumn.
6. **Kennel crawl-in f521–536**: the camera sees only the crown of her head for 0.4 s. Fix: lower camera.
7. **Growth (director note 4)**: hard to see in the wide time-lapse. Fix: the last time-lapse framing puts her beside the same dog she was beside as a small child, so the size change reads.
8. Her irises render pale grey. Fix: warmer hazel-brown.

## Script checks on this build (see the false-positive notes)
- **limb_check ARMBODY (girl, ~every frame)**: false positive. In the all-fours pose the upper-arm bone axis runs through her shoulder/deltoid region (shoulder-weighted vertices). Full-res crops f120/f960/f1225 show both sleeves clearly outside the torso.
- **ARMBACK f1221–1265 (eating)**: false positive. The torso is pitched ~85° into the bowl, so the shoulder plane is nearly horizontal; the hands are planted beside the bowl, in front of her (crop f1225).
- **Resc1 ARMBODY (walk/kneel)**: the crops f1849/f1990 show the arms outside the body. It will be rechecked after round 1.
- **qa_check**: CAMJUMP 5 (two are the hidden jumps in the white flashes at f369 and f2039; the rest are the whip-pans, to be listed). EMPTY flags on the van-logo hold (no character by design) and the wide time-lapse. PROPMOVE: kibble scatter and the thrown meat (both are physics, no hand needed).
- **body_prop_cross**: crossings in the room (seated against the chair/table). These will be re-measured after the chair moves.
