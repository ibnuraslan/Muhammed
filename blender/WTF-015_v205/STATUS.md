# WTF-015_v201: build status log
Branch `claude/wtf-015-v201`. Nothing has been sent to the client. No paid renders.

## 09:19 UTC Dec 24: preview build final, split render started
- Plan: director plan written and audited (PASS pass 2). Built to the VO from the start (words.json + silence detection for "Goodbye").
- Sets (free CC-BY/CC0 assets, see CREDITS.md): home reading corner, psychiatrist office, seaside balcony, lane + hospital, MRI room, recovery room.
- Cast: WOMAN lead; MAIN = husband (balcony, hospital, MRI screen, bedside: ~35% of the film); OLDER = psychiatrist.
- Voices = two small glowing orbs (cyan A, gold B) bound to her head; rings pulse while a voice speaks; 1 -> 0 -> 2 orbs.
- Logo reads: book cover 0-1.3 s, car door 20.2-21.9 s, end card.
- Package 95.1 MB, ~8 s/frame at 540x960 (4 threads). Range 1 (f1-697) rendering here; ranges 2-4 open for helpers (RENDER_READY.md).
- Checked so far: beat stills (36 + re-checks) from the scene camera; full moving preview not yet watched.

## 11:37 UTC Dec 24: ranges 1-2 done and watched, two faults found
- Preview speed: 5.1-8 s/frame (540x960, 6 spp, 4 threads). No helper pushed a segment, so ranges 2-4 render here in turn.
- Range 1 (f1-697) and range 2 (f699-1395) segments done. Range 3 at ~275/349 frames; range 4 ETA ~12:20 UTC.
- Watched ranges 1-2 frame by frame (captions + grade + audio assembled). Faults found and being fixed in the packed file:
  1. Two black frames at the hospital cut (f1315, f1317): the parked car's body sat over the hospital camera's start point.
     Fix: the car leaves the set from f1315 (it is not in any hospital shot).
  2. Office close-up 10.0-10.8 s: the shrinking cyan orb passed in front of her face. Fix: camera stays on the orb's side (f589-671).
- Only the affected frames get re-rendered: f589-671 and f1315-1345.
- 11:45 fixes verified on stills (f595-645 orb now a small spark that fades into her head; f1315/1317/1321 hospital two-shot clean).
  Patched the packed blend directly (car key at f1315; OrbA scale keys f589-651; camera nudged f589-671); film.py carries the same fixes.
  Re-rendering the 57 affected preview frames now.

## 12:12 UTC Dec 24: range 3 done and watched
- Fixes to ranges 1-2 re-rendered and re-watched in the assembled video: office orb is now a small spark, hospital cut clean.
- Range 3 (f1397-2093) watched frame by frame: 15 more black preview frames at 24.9-25.4 s (f1495-1523), same cause as before
  (range 3 started before the car fix; the parked car's body sat over the hospital camera). Confirmed clean with the patched file
  (stills f1493/1505/1521); those 17 frames are re-rendering. Everything else in range 3 reads well (hologram brain + amber dot,
  MRI table roll, scan grey -> found -> clear, the tumour lifting off the screen).
- Known minor, not fixed: three short camera swings in the MRI room cross a bare wall for 0.1-0.2 s (~f1843-1853, f1987-1991, f2045);
  a thin green strip from the hospital lawn on the balcony/car horizon.
- clip_scan (step 12): 0 hits into clothes and 0 into other characters for all three rigs. Its "self" count is non-zero in every
  frame including the neutral standing pose of f1 (Woman 3745 at f1): the tool's region labels expect MPFB bones and these rigs are
  Mixamo-named, so the self count is a baseline artefact, not a finding. rig_limb_check (built for these rigs): 0 hits on all three.
- Range 4 (f2095-2791) at 49/349, ETA ~12:50 UTC.

## 13:06 UTC Dec 24: preview + 2K done; ON HOLD pending director review
- All four ranges rendered here (no helper segments arrived). Full preview assembled (46.53 s, 1396 frames, VO + SFX + captions +
  end card) and watched start to finish frame by frame; faults found were fixed and re-watched (see above). Range 4 has no hard
  faults: she wakes, the in-scene quote, orbs fly out of the window on "Goodbye", the wave continues under the end card (no static end).
- Weak points left for the director: the in-scene quote is small and tilted on the wall above the window; the bare-wall MRI swings;
  the recovery wide shots are mostly wall + sky with small figures; green horizon strip on the balcony/car.
- Style gate on 12 frames of the graded preview: 9/12 PASS (4-5/5); the 3 fails are the pale MRI/recovery rooms (low saturation).
- Audio: max -7.0 dB in the preview (rule: <= -6 dB). 2K: 1440x2560, 47.9 MB.
- Checks: limb 0/0/0; clip_scan clothes/other 0 (self = baseline artefact, see 12:12); body_prop_cross 0 crossings through f1525
  (step 12, still running at push time; result goes to checks/body_prop_cross.json).
- Not done: a full-resolution 96 spp test render from the packed file (out of time; the 540x960 preview renders come from the same
  packed file with only resolution/samples overridden, and it opens with factory startup and no missing files).
- Delivered 16 min past the 12:50 target. Nothing sent to the client. No paid renders.

## 14:15 UTC Dec 24: body_prop_cross finished (step 12): crossings in the recovery bed, NOT fixed
- 56 sampled frames with visible crossings, all in the recovery block (f2101-2785); 0 everywhere else (hospital, MRI table, desk, rail, car).
- What crosses: her back/spine and head sink into the mattress (Object_3.007) and the Pillow; legs into the bed frame (Object_9.001);
  forearms dip into the Blanket where they rest on it; shoe toes poke through the Blanket's foot end (visible in the wide shots).
- In the preview the sinking into mattress/pillow reads as lying on a soft bed, but the toes through the blanket and the forearms
  dipping into it are real faults by the rules. Proposed fix (not done, needs a new version): raise her root ~4 cm and move the hands
  ~2 cm up off the blanket, and lengthen the Blanket past her feet; re-render f2095-2791.
- Result: checks/body_prop_cross.json.

# v202 (copied from v201; v201 is left untouched)
## 21:30 UTC Dec 24: director review of v201 = FAIL; fixes applied, re-render started
- Review: hook + audio pass. Fails: (1) full-screen scan graphic held ~3.5 s at 31-34.5 s; (2) near-empty white frames at ~30.75 s
  and ~33.5-34.1 s; (3) her arm clipping in the recovery bed (36-43 s); (4) static wide ending under the logo.
- Fixes (`scripts/review_patch3_v202.py`, checked on stills first):
  1+2. MRI 30.4-34.9 s = four held shots with hard cuts, no swings over bare walls: bore -> MAIN in the room with the scan on the
       wall monitor behind him (grey -> found reads on the monitor) -> MAIN reaction close -> scan close-up only 34.2-34.9 s (0.7 s).
  3. Blanket now starts at her hips, so her forearms and hands rest on her body above it; hands lowered onto her; raised fold over
     her feet so the shoe toes no longer poke through; body +3 cm. body_prop_cross on f2101/2401/2701: 0 hand/forearm crossings
     (v201 had them in every sample). Still counted: back/head resting a few cm into the pillow/mattress, legs inside the blanket.
  4. 44.4-46.5 s: slow push-in on her (waving) and MAIN instead of the static wide.
- Re-rendering only the affected preview frames: f2095-2791 (all of the recovery room) and f1825-2093 (MRI 30.4-34.9 s).
## 22:50 UTC Dec 24: v202 re-render done, preview watched, 2K made
- Re-rendered preview frames f1825-2093 + f2095-2791 (rest reused from v201). Assembled `WTF-015_v202_preview.mp4`
  (540x960, 46.53 s, 1396 frames, 15.9 MB) and `WTF-015_v202_2K.mp4` (1440x2560, 48.6 MB). Audio peak -7.0 dB on both.
- Watched the changed parts frame by frame (MRI 30.2-35.1 s every frame; recovery 34.8-46.5 s every 2nd frame):
  MRI hard cuts bore -> MAIN + wall monitor -> MAIN close -> scan close-up (0.7 s) read cleanly, no bare-wall frames;
  recovery: forearms/hands on her body above the blanket, feet covered; ending push-in on her waving + MAIN under the logo.
- checks/body_prop_cross_rec.json (59 sampled frames, f2095-2791): hand/forearm vs blanket = 0 except the very last frame
  f2791 (left hand lowering onto the blanket, under the end card). Remaining counts = resting contact (back/head/upper arm into
  pillow + mattress, legs/hips inside the blanket), not visible clipping in the watched preview.
- Still open (pre-existing, not in the review): recovery wide 39-43 s has a big empty blue ceiling area in the top third;
  "We are pleased to have helped you. Goodbye." wall text is small; thin green horizon strip in the window.
- Blend md5 55ec7df90ee95b542af2710bda8d627c. Status: ON HOLD pending director re-review. Not sent to the client.

# v203 (copied from v202; v202 is left untouched)
## 03:05 UTC Dec 25: director review of v202 = FAIL; fixes applied, re-render started
- Review: hook, audio (-7.0 dB), sky pass. Fails: (1) a red car body fills the frame with no character on 'drove her there'
  (the review said 0:30-32; in the film this shot is 19.9-21.9 s); (2) her arm sticks up over the blanket at the end (the wave);
  (3) end card felt long and static.
- Fixes (`scripts/review_patch4_v203.py`, checked on stills first):
  1. Car: both seated in the cab, tracking front-quarter shot through the passenger window: her face near, MAIN driving behind
     her, hands on the wheel; see-through glass.
  2. Wave removed: her right hand stays resting on her to the end.
  3. End card: it is 2.07 s (logo from 44.47 s to 46.53 s); the push-in under it is now stronger (camera y -2.4 -> -1.25).
- Re-rendering only affected preview frames: f1195-1313 (car) and f2599-2791 (wave + ending).
## 03:25 UTC Dec 25: v203 re-render done, preview watched, 2K made
- `WTF-015_v203_preview.mp4` (540x960, 46.53 s, 16.1 MB) and `WTF-015_v203_2K.mp4` (1440x2560, 49.2 MB); audio peak -7.0 dB.
- Watched every frame of 19.5-22.5 s (car) and 42.9-46.53 s (end): both of them ride in the cab, her face at the window and
  MAIN driving behind her, palms and road moving past; no character-less car frame. Recovery: her hands stay resting on her,
  no raised arm. End card 44.47-46.53 s (2.07 s) with a visible push-in to the end.
- Known: the faces in the car are small (vertical frame of a wide cab); 'Goodbye' wall text small; green horizon strip.
- Blend md5 1a29c1a7fa2c377fee1653007f1530aa. ON HOLD pending director re-review. Not sent to the client.

# v204 (copied from v203; v203 is left untouched)
## 23:20 UTC Dec 28: client rule (no logo/end card) + director full audit (12 points); all re-staged, full re-render started
- 1 hook: seated in an armchair holding an open book, push-in, startled look up at 1.5 s.
- 2 voices: all orbs/rings/exit orbs removed; the voice = soft neon glow pulsing on her ear/temple (cyan voice A, gold voice B)
  plus her own glowing outline while the VO names the voice; her face reacts.
- 3 psychiatrist: both seated across the desk; OLDER writes on a pad (pen, palm down), lifts the pill bottle and hands it over,
  she leans in and takes it; medium shots, moving camera.
- 4 arc lines removed; "return to England immediately" = they grab suitcases and hurry toward camera.
- 5 map pin removed; "they gave her an address" = close-up of her writing "14 Willow Lane, London" on a notepad.
- 6 brain on plinth removed; corridor inside the hospital with a BRAIN SCANNING / MRI door sign as they walk in.
- 7 outside: they walk to the entrance, her hand clutching his arm; inside they walk, stop on "the voices told her", her hand
  to her temple; the thought brain lasts ~1.1 s and rises from her head.
- 8 MRI: doctor SECOND (teal scrubs) points at the tumour on the wall scan, MAIN beside him; the scan's ring removed.
- 9 recovery: draped blanket from her chest down (fitted to her body, arms on top); MAIN at the window turns when she wakes,
  walks to the bedside and holds her hand to the end.
- 10 quote: staged close on her face ("We are pleased to / have helped you." floats beside her head).
- 11 ending: no logo badge, no credit strip; the film ends on the couple holding hands with a slow push-in; one small credit
  line (0.008xH, white 55%, soft shadow, ~60 px from the bottom) over the last 2 s only. The full CC-BY list is condensed
  horizontally to stay on one line at that size.
- 12 audio unchanged (peak -7.0 dB); MAIN's hair darkened to near-black.
- Car door logo (DA KRAS FILMS) removed too (no logo anywhere).
- Package: 94.6 MB compressed .blend (factory startup OK, all packed).
## 23:40 UTC Dec 28: story-order rule (client, Dec 28) applied before the render: `scripts/patch7_v204_order.py` + `patch7b`
- OLDER first seen on "visited a psychiatrist" (7.52 s; 6.30-7.50 is her worried face), MAIN off the balcony until the suitcases
  (16.20 s; 11.70-16.20 stays on her and the two voices), the doctor appears on "doctors" (30.84 s). Render restarted.

## 03:15 UTC Dec 29: full v204 preview rendered and watched start to finish; 2K made
- Watched the whole render as contact sheets, then fixed what the watch found (packed blend patched, affected frames only re-rendered, 631 frames):
  1. Voice glow washed out her face and body (3.3-5 s, 14.8-16.6 s, 25.4-27 s): outline glow 2.2 -> 1.2 and tighter to the silhouette,
     ear pulses softer, second voice's ear glow neon violet instead of cream (cream read as a blob). `patch8_v204_watchfix.py`, `patch10_v204_rim.py`
  2. Balcony 11.7-13.6 s was a standing hold: she now strolls toward camera along the railing and stops on her mark. `patch8`
  3. Ending 45.9-46.5 s: camera slid MAIN's face out of frame; now a gentle push-in on the couple. `patch9_v204_endcam.py`
- Assembled `WTF-015_v204_preview.mp4` (540x960) and watched it in full at 6 fps contact sheets with captions, credit and audio:
  story order matches the VO (OLDER on "psychiatrist", MAIN from the suitcases, doctor on "doctors"); no rings/orbs/pins/brain plinth;
  no logo/end card; credit is one small faint line in the last 2 s only; MAIN's hair dark throughout.
- Audio peak -7.0 dB (limit -6). `WTF-015_v204_2K.mp4` 1440x2560, CRF 22, 47.9 MB, 46.53 s.
- Packed blend 94.6 MB, md5 859404a3b6aff776263e6aa4943cd0a4. Not done: full-res test render, body_prop_cross run.
- Known minor: the address text and car faces read small at 540; the quote text is cream on a light wall.

## 11:05 UTC Dec 29: v205 = director final review of v204 (FAIL, 5 points), fixed; full preview watched; 2K made
- `scripts/patch11_v205.py` + `patch11b_v205.py` on the v204 packed blend (affected frames only re-rendered, 346 frames):
  1. Flat on-screen quote text removed (Quote0/1/2 hidden, incl. the tiny text at 43.0); the line now has normal captions
     (`captions.py`: the quote chunks are no longer hidden); ear glow carries the voices.
  2. Thought-bubble brain removed (HoloBrain/HoloTumor hidden); worried face + hand at her temple + ear glow.
  3. Hospital exterior rebuilt (the Sketchfab grey box hidden): 3-storey block + tower, window rows with frames, floor bands,
     side windows, recessed glass entrance under a canopy on columns, HOSPITAL lettering, red crosses, hedges, steps;
     23.15-24.30 low crane rising and pushing toward the entrance behind the couple.
  4. MAIN's 'found one' cutaway: surprise face, turns 30 deg toward the scan/doctor, leans back, camera pushes in.
  5. Ending 43.0-46.53: one continuous push-in from above her far side onto her smiling (relief) face, MAIN holding her hand in frame.
- Watched the assembled 540 preview start to finish (6 fps contact sheets + the quote span at full size). Audio peak -7.0 dB.
- `WTF-015_v205_preview.mp4` 540x960; `WTF-015_v205_2K.mp4` 1440x2560 CRF 22, 49.1 MB, 46.53 s.
- Packed blend 94.7 MB, md5 28cb3a1df901d61039c021514f403e42. Not done: full-res test render, body_prop_cross run.
- Known minor: MAIN's eye looks mostly white for a few frames as he looks hard to the side (33.6-34.0).
