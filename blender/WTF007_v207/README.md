# WTF007_v207: WTF-007 "A Live Worm Was Crawling Under Her Eye" (director final review of v206)

**v207 changes** (everything else is v206):
1. The extraction is no longer ~4 s of isolated eye macro. It is now short beats, each 1.33 s or less, intercut with the characters:
   macro needle + incision f520–600 (1.33 s) → the doctor at work, his face over her shoulder f601–655 → macro forceps extraction,
   worm held up f656–735 (1.33 s) → her reaction (surprise) f736–757 → the dish.
2. The cutaway is no longer ~6 s without a character. It is now beats of 2 s or less with reactions between them:
   the parasite inside the skin's fat layer f906–995 (1.5 s) → the doctor explaining at the desk f996–1035 → the fly arrives,
   bites, larvae enter f1036–1135 (1.65 s) → her worried reaction in the armchair f1136–1170 → the worm travels under the
   skin and the whip-pan f1171–1253 (1.4 s).
   SFX re-timed to the new beats (sleeve rustle as the doctor works, chair creak on her reactions, buzz only while the fly is on screen).
   Re-rendered only f601–757 and f951–1253 from the v207 file.


**Director full audit (on v203), all items, in this same version:**
1. Hook: a real push-in from head and shoulders to the close-up. She flinches, and on "something wriggling" her RIGHT hand rises to
   the outer corner of her right eye (fingertips on the cheekbone, never on the eye), then lowers before she leans to the mirror.
2. No more disembodied eyeball for "see it moving" or the ending: the camera follows her reflection into an extreme close-up of
   HER face in the mirror (brow, nose bridge, hair edge, the eye) with a real-scale worm moving on her real right eye
   (`EyeWormR`, riding the head bone). The macro eye model is used only for the incision and extraction (S5, not flagged).
3. 7.5–8.0 s: no longer the doctor sitting still. It is her close-up until "Doctors" (story order), then the doctor leaning in.
4. Nigeria: no dot or disc. Nigeria's OWN border glows neon green only while the VO says "Nigeria" (f1289–1354, 0.3 s fades).
5. No orbit or year rings around the globe.
6. The "DA KRAS FILMS" poster and the wall screen are now a neutral medical eye poster (no text, `scripts/poster_tex.py`).
7. No end card. The film ends on ONE final shot (f1672–1800, 2.15 s): the extreme close-up of her reflected eye with the worm
   ("before she finally saw it in the mirror") pulls back to her face in the mirror as she flinches, the camera moving to the
   last frame. The small credit line sits over that shot's last 2 s (28.0–30.0 s).
8. MAIN's hair is near-black (since v204; re-checked in every MAIN shot).
9. The cutaway no longer starts with the worm floating on an empty backdrop: "the parasite" is shown inside the fat layer of the
   skin cross-section, then the camera rises to the whole block.

**v206 changes (client rules Dec 28)** (`blender/briefs/MASTER_CHECKLIST.md`, Dec 28, on claude/beautiful-ptolemy-c5vrcq), on top of v205:
- **No circles or rings:** the green disc on Nigeria, the travelling dot and the four "year" rings around the globe are removed.
  The travel arc Nigeria→UK (a path line, not a highlight ring) stays. No outline highlights are used anywhere (they are optional
  under the rule; the director failed the earlier eye/worm outlines as stray at v202).
- **Story order:** every shot now follows the VO.
  - The doctor (MAIN) is first seen on "Doctors" (8.12 s, f488), not at 7.58 s. Her close-up holds until then. The macro, needle and
    incision move 20 frames later: the needle touches on "incision" and the slit is drawn on "in the membrane" (f534–560).
  - The fly now arrives on "through the bite" (≈17.1 s) and lands on "infected fly" (f1075), not at 16.5 s. Larvae enter f1086–1150
    and the worm glides from f1136 on "can travel beneath the skin".
  - Checked all other beats against the VO word times (worm on "see it moving", mirror on "in the mirror", dish after "living worm",
    skin on "enters the human body", globe on "left Nigeria", gesture on "meaning the worm", flashback on "before she finally").
- **SFX:** cues re-timed to the moved actions; cues whose source no longer exists (outline pops, rings, disc) are removed. 43 cues,
  all on visible actions; no bed.
- Rebuilt from the scripts (`film.py` / `camera.py`); unchanged shots match the watched v205 frames (RMSE 0.6–1.8 / 255). Only the
  changed stretches were re-rendered: f413–599, f961–1253, f1263–1431.
- Kept: no end card, small credit line over 28–30 s, no outlines, MAIN's dark hair, audio peak ≤ −6 dB.


**v205 changes (client rule Dec 28, `blender/briefs/MASTER_CHECKLIST.md` on claude/beautiful-ptolemy-c5vrcq):**
- **No end card.** The film ends on the final action shot (her flinch in the bathroom, camera moving) at 30.0 s.
  Preview and 2K are 30.0 s again.
- **CC-BY credit** = one small line (font 0.008×H: 8 px at 540, 20 px at 2K; white at 55 % opacity; soft shadow; ~60 px above the
  bottom at 1920 scale) over the last 2 s only (28.0–30.0 s). `scripts/credit_v205.py`, assembled by `scripts/assemble_v205.sh`.
  Note: the final shot itself is only 0.57 s long (f1766–1800, VO-timed), so the 2 s credit also covers the end of the
  flashback eye close-up before it (28.0–29.43 s).
- **All highlight outlines off** (checklist: no stray glowing/coloured outlines): mirror, dish worm, cutaway worm, fly, skin
  (the eye and two worm outlines were already off since v202). `scripts/outlines_off_v205.py` on the package, `camera.py` for
  rebuilds. Only those frames were re-rendered (f247–287, f777–817, f925–967, f1079–1119, f1197–1237). The plan's content devices
  stay: Nigeria glow, travel arc and year rings on the globe, and the 3 cm ruler glow.
- **Audio:** no looping room-tone bed (checklist). Peak −6.8 dB; 4 kHz high-pass mean −45 dB (limit −40); SFX well under the VO.
- **Checked against the checklist at 4 fps** (all 120 frames): moving hook with a character, no info screen held >1 s,
  MAIN's hair near-black in every shot, no outlines, no empty frames, the ending on a character with the camera moving.
  style_check PASS 5/5.
- Kept from v204: MAIN's dark hair, and the outline fixes from v202.


**v204 change (director review round 3):** MAIN's hair rendered grey/silver. Fixed in the hair material (`scripts/hair_v204.py`,
also called from `film.py`): base colour through a near-black ramp (#120C0A to #2E211B, strand variation kept), sheen 0 (it read
as silver), specular 0.28, roughness at least 0.5. Lighting unchanged. Re-rendered from the v204 file: every preview frame with MAIN's
hair on screen (f455–499, f823–871, f1385–1533) plus the v202 outline-fix frames; everything else is the watched v201 frame set.
All v203 changes stay (credit only on the 2 s end card, audio peak -6.8 dB, outlines off at 2.5 / 5.7 / 11.9 s).


**v203 change (director review round 2):** the CC-BY credit line is removed from mid-film (it was at 0:20–0:25) and now appears
only on a 2 s end card after the film (sky-blue gradient, credit centred; `scripts/end_card.py`, assembled by
`scripts/assemble_v203.sh`). Preview and 2K are therefore 32.0 s: 30.0 s film + 2.0 s card; audio padded with silence, peak -6.8 dB.
The last caption is clamped to end at 30.0 s so nothing overlaps the card. The `.blend` is identical to v202 (md5 34ccd742c562f21a5388b37e2392b620;
the credit was never in the render, it is an overlay in the preview/final assembly). For the final: render f1–1800, then assemble with
`assemble_v203.sh` at width 1440/1080 (captions + end card), not the old `assemble_preview.sh`.
**Note:** this departs from the client credit rule in LESSONS_LEARNED.md (5 s at end-10 s…end-5 s); done on the director's explicit
instruction. v202 keeps the old timing if it is needed.

**v202 changes (director review, Dec 24 02:37 UTC), everything else identical to v201 (`../WTF007_v201/`, kept untouched):**
- Highlight outlines removed at 0:02.50–3.13 (eye, f150–188), 0:05.73–6.53 (worm, f344–392) and 0:11.90–12.62 (worm, f714–757):
  the compositor strength keys are 0 in those windows (`scripts/camera.py`; applied to the v201 package by a key-only patch).
  Only those preview frames were re-rendered from the v202 file (65 frames); the other outlines (mirror, dish worm, cutaway worm,
  fly, skin) are unchanged.
- Audio: the mix is limited to −6.8 dB sample peak (`scripts/mix_sfx.py`); measured max_volume −6.8 dB on the preview and the 2K.
- Credit line: NOT changed (still end−10 s … end−5 s, 5 s, the client's Dec 2026 rule in LESSONS_LEARNED.md). The director asked for
  a 2 s end card; that conflicts with the client rule ("leave the last 5 s clean"), so it waits for the director's confirmation.
- Re-checked: the changed ranges watched at preview size (no outline, no seam); style_check PASS 5/5.


**Status: built and self-reviewed, NOT client-approved.** The director reviews it before anything goes to the client and
updates `blender/briefs/FINAL_PACKAGES.md`. Nothing has been sent to the client and no paid render was used.

Plan: `blender/director/plans/WTF-007_PLAN.md` (Visual Storytelling Director, audit PASS on pass 2; 8 beats, f1–1800).
VO: `WTF007_v207_VO.mp3` = `blender/director/vo/WTF-007_VO.mp3`, checked by ear (transcript matches the script word for word).

## Files
| File | What |
|---|---|
| `WTF007_v207_60fps.blend` | Render file, 1080×1920, 60 fps, f1–1800, Cycles, everything packed (85 MB). Opens with factory startup, no missing images. |
| `WTF007_v207_preview.mp4` | 540×960 30 fps preview (every 2nd frame, 5 spp + OIDN) with VO, SFX, captions, credit line. |
| `WTF007_v207_2K.mp4` | 1440×2560 version of that same preview (upscaled from the 540 frames). Not a final-quality render. |
| `WTF007_v207_VO.mp3`, `WTF007_v207_VO.words.json` | Client VO (29.88 s) and its word timestamps. |
| `SETTINGS.md`, `CREDITS.md`, `STATUS.md` | Render settings, attributions (1 CC-BY model to credit), log. |
| `RENDER_READY.md`, `render_range.sh` | Split rendering (director protocol). |
| `checks/` | seat check, limb check, style check, grade metrics. |
| `scripts/` | Everything that builds the film (order below). |

## Story and cast
- **WOMAN** = the patient ("she"): bathroom mirror (S1–S3, S12), exam armchair (S4, S9), and her right eye in every macro.
- **MAIN** = the eye doctor, in his canon mustard tee and off-white chinos: examines her from the stool (S4), checks the worm in
  the dish and nods (S6), touches Nigeria on the desk globe (S8), offers his open palm toward her on "inside her body" (S9).
  On screen in S4, S6, S8, S9 (f455–499, f758–905 partly, f1254–1534) ≈ 30 % of the film plus the S9 over-the-shoulder.
- Logo: DA KRAS FILMS on the clinic wall screen (two-shot angles) and on the wall panel behind her chair (S9 over-the-shoulder,
  f1535–1671, 2.3 s, upright; never seen in the mirror).

## Shots (f = film frame at 60 fps)
| Shot | Frames | VO | Picture |
|---|---|---|---|
| S1 | 1–196 | She suddenly felt something wriggling inside her right eye | bathroom, 3/4 close-up, flinch, right eye squeezed, eye outline |
| S2 | 197–335 | and when she looked in the mirror she could actually see | arc round her shoulder onto her reflection, push + zoom |
| S3 | 336–412 | it moving beneath the surface | macro: the worm slides under the clear membrane; the lid closes (blink swap) |
| S4 | 413–499 | (pause) | clinic: her face as the eye opens, cut to the doctor leaning in, examining |
| S5 | 500–757 | Doctors made a tiny incision … and pulled out a living worm | macro: needle draws the slit, forceps draw the worm out, it wriggles |
| S6 | 758–905 | almost three centimeters long | dish + tick ruler (3 cm glows), the doctor's nod, push into the white floor |
| S7 | 906–1253 | The parasite enters … infected fly … beneath the skin | gradient cutaway: worm, the fly lands and bites, larvae enter, the worm glides in the fat layer |
| S8 | 1254–1430 | But the woman had left Nigeria four years earlier | desk globe: fingertip on Nigeria (green), arc to the UK, four year rings, the doctor |
| S9 | 1431–1671 | meaning the worm had likely been living inside her body for at least four years | his palm toward her; her recoil and head-shakes (logo panel behind her) |
| S10–S12 | 1672–1800 | before she finally saw it in the mirror | clean eye (healed slit), blink, flashback worm, back to the frame-1 bathroom flinch (loop) |

## Build order
`base_strip.py` (CantBlink_v201 package → base: exam room, macro eye, both rigs, no animation) → `make_tex.py` (system python,
PIL: logo screen/panel, ruler) → `film.py` (exec's `sets_new.py`: bathroom, cutaway, globe, dish; then worm/incision/tools,
performances, cutaway animation, visibility; then `camera.py`: camera, compositor, render settings, save) → `package.py`
(pack + size budget). Preview: `render_range.sh` (×4 ranges) → `captions.py`, `mix_sfx.py`, `credit_overlay.py` →
`assemble_preview.sh`.

## Checks (on the final file `WTF007_v207_60fps.blend`, md5 34ccd742c562f21a5388b37e2392b620, and the final preview)
| Check | Result |
|---|---|
| Watch every frame | Preview frames watched as they rendered (contact sheets), then the assembled preview (with captions, SFX, credit) watched start to finish on 18 pages of 50 frames (all 900 frames). Faults found and fixed in 16 build rounds (STATUS.md). |
| `blender/style/style_check.py` | **PASS 5/5** (saturation 0.39, vivid 0.33, contrast 0.190, highlights 0.004, brightness 0.50, teal present 50 %). `checks/style_check.txt` |
| NL-K grade (`scripts/grade_metrics.py`) | colourfulness 51.6 ✓, S 0.38 ✓, V 0.56 ✓, clip 0 % ✓, p2 9.4 ✓; median luma 123.3 just above the 90–120 band, p98 194.9 just under 195, SD 45.7 just under 48 (bright white clinic/dish shots and skin-filled macros). Reported, not changed. `checks/grade_metrics.txt` |
| Seat check (`scripts/seat_check.py`, every 12th seated frame) | 0 body–seat crossings (armchair, stool). `checks/seat_check.json` |
| Limb check (`scripts/limb_check_cast.py`, both rigs, every 6th frame, props globe/chair/stool/desk/vanity) | 0 arm-through-body faults visible. Remaining flags: her hands resting on her own thighs while seated (8–9 points), her sleeve against her torso with arms down (4–11 points, the known class), and her LEFT arm overlapping her torso f223–235 while she reaches for the counter: on her far side, hidden by her body, the mirror is not yet in frame; clear from f241. `checks/limb_check_final.json` |
| Packed-file consistency | Frames re-rendered from the final file at preview settings match the preview (f101 RMSE 1.8, f1101 0.25, f1601 0.37 / 255). |
| Factory startup | opens with `--factory-startup`, 0 libraries, 0 unpacked images, VO packed, camera FilmCam, 1080×1920 100 %, 60 fps, f1–1800, PNG output path set. |
| `clip_scan`, `body_prop_cross`, pipeline `limb_check` | Written for MPFB characters; they do not run on the Mixamo-boned Tripo rigs (same as C27/C25). `limb_check_cast.py` + `seat_check.py` cover arm–body, arm–other-character, body–prop and body–seat crossing for both rigs. |

## Render cost
**Render check: PASS.** 3 frames rendered from the packed file at the delivered settings (1080×1920, 64 spp adaptive 0.03,
OIDN, compositor on): f1 (bathroom close-up) 440.7 s, f901 (dish macro, glass) 467.6 s, f1700 (macro eye) 479.9 s, measured on this
4-core cloud CPU with 3 threads while other jobs ran. None black, empty or pink (0 missing-texture pixels); the images are in
`checks/render_check_f*.jpg`. On RenderStreet GPUs expect a small fraction of that. Preview cost here: ~5–7 s per 540×960 frame
(5 spp, 4 threads).

## Known limits (honest list)
- WOMAN is the CantBlink session rig (same Tripo model as the cast WOMAN): a few light specks on her cream sleeves, simple hands
  (kept on her thighs / on the counter / out of frame). The official `claude/cast-nl-rigs` WOMAN could be swapped in later.
- No slit-lamp model: the doctor examines her leaning in from the stool (S4); the incision and extraction are macro shots with
  tool tips only (shafts leave the frame on his side), as the plan's fallback allows.
- f1385–1395: as the camera rises from the globe, MAIN's head enters from the top edge (~0.2 s) before the medium on his face.
- The cutaway skin block is a clean colour-coded cross-section (by design); the fly is a CC0 housefly scan restyled, not a true Chrysops.
- Grade median luma slightly above the VI band (see above).
- The 2K MP4 is an upscale of the 540 preview. The real 1080×1920 deliverable comes from rendering the .blend.

## v206 checks
- Rebuilt from the scripts (r19). Unchanged shots match the watched v205 frames (RMSE 0.6–1.8 / 255). Re-rendered from the v206 file:
  f1–195, f289–411, f413–599, f907–1001, f1263–1431, f1535–1799 (plus the other changed frames).
- Full preview checked at 4 fps against MASTER_CHECKLIST (all 120 frames). style_check PASS 5/5. Audio peak −6.8 dB,
  4 kHz high-pass mean −45 dB. Preview + 2K: 30.0 s, no end card, credit 28.0–30.0 s over the final shot only.
- Known limit: in the mirror close-ups the worm on her real eye is small at 540 px (about 4 px thick), clearer in the 2K;
  it moves, and it is outlined by nothing (no highlight rings or outlines per the Dec 28 rules).
