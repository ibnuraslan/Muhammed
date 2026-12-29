# WTF-013_v204: director final review on v203 (v201–v203 kept untouched)

## Director final review (v203 FAIL) → fixes
1. **MAIN cutaways: lit face, four different actions.** A soft key light on his face from the camera side (a little below eye
   level, so his eyes read while he looks down at the web), a cool fill and a warm hair rim. All three light MAIN only (light
   linking), so the web, critters and set keep the v203 look. Each cutaway now has its own action:
   - 7.4–8.4 s "next meal": leaning at the lens, he jolts back, head up, brows raised (startled).
   - 13.3–15.3 s "...of dead insects to it": near profile, he leans right in to the magnifier, then looks impressed.
   - 18.1–19.4 s "it can remain inside the web": stands up and points at the web with his right hand, knowing look.
   - 26.0–28.3 s "eat that one, too": disgusted grimace, recoils, then leans back in to the magnifier.
2. **Ending.** The last shot is from behind the web: the two caterpillars in the foreground, MAIN behind the magnifier. Focus
   pulls from the caterpillars to his face on "too", and the camera keeps pushing in to the last frame. The silk is not thickened
   in this shot (the camera is at the web).
3. **Moth.** Rebuilt: real forewing/hindwing outlines, patterned scaled wings (mottled tan, wavy cross-lines, kidney spot, dark
   margin), furry thorax/head/abdomen (hair particles), feathered antennae, six legs. Procedural (no paid model credits used).
4. **Hair.** Dark brown (texture floor lifted to #2E1E14) with a rim light, no black silhouette.
- SFX: cloth cues moved to the new actions (jolt 453, lean-in 816, arm 1098, recoil 1566, lean back in 1630).

## Render
- Re-rendered only the frames that changed: MAIN shots f1–58, 446–506, 800–915, 1088–1161, 1562–1700 and every macro frame
  with the moth in it (f1162–1561). The other frames are the v203 frames; a test re-render of f201 and f1001 from the v204 file
  differs from v203 by render noise only (mean 1/255, 0.02 % of pixels over 40/255).
- Package `WTF-013_v204_60fps.blend` (35.1 MB, packed, display curve 0.25→0.10 / 0.75→0.95 as v203).
- Limb check: 0 hits at every 4th frame, arms vs body and vs magnifier/gooseneck/clamp (checks/limb_main.json).
- md5 f85caad64f5c36295ac798297effa156.
- Style gate on `WTF-013_v204_preview.mp4`: **PASS 4/5** (saturation 0.581, contrast 0.200, brightness 0.520, cool sky 93 %;
  highlights 0.003 on the reference line). Audio: peak −6.9 dBFS, 4 kHz high-pass mean −42.4 dB.
- Watched start to finish at 4 fps (contact pages, all 850 preview frames' worth): four different MAIN actions with his face lit,
  the new moth, the ending push-in with the caterpillars in the foreground, credit line only in the last 2 s, no end card.

## State
**ON HOLD pending director review.** Nothing sent to the client.
Known: in the ending the web's silk crosses his face in the foreground (intentional, the camera is behind the web).
