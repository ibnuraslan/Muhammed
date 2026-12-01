# ToucanBeak_v010: the from-scratch rebuild (batch 1, film 28)

**Status: ON HOLD — for the director's watch.** The render check passes (below). My own watch of the final moving preview
from this exact file, and three fresh-reviewer rounds, leave the residual points listed under "Known residual points".
Watch `review/preview.mp4` (every 5th frame, with the VO) before it goes to the client.

One toucan, one vet, one continuous camera, built to the client's VO (the v009 timing), frames **1–1932** at 60 fps.
Render sheet: `SETTINGS.md`. Attribution: `CREDITS.md` (CC BY credits, ready-to-paste block). Scripts: `scripts/`
(00 extract the CC-BY assets from v009, 01 build, 02 animate, 03 package, `audit.py` contact audit, `render_check.py`).

## The film
- **Jungle:** the keel-billed toucan on a mossy branch, a fig hanging in front. A stick comes down from above the frame and smashes the upper beak (slow motion, pieces fly, no blood); the bird flinches. It tries for the fig: the stump can't close and the fig swings away; frustrated shakes; push in to the stump.
- **Clinic** (inside a short flash, same stump framing): the vet scans the stump with a handheld scanner (red laser line); pull back to the clinic, the DA KRAS FILMS sign above the wall display.
- **Explainer room** (the camera flies through the wall display, no cut): the cyan scan above another toucan's whole beak; the missing half grows out of the stump; a toucan with a heavy dark metal beak is pulled forward and down (red arrow); the printer prints the full-size beak layer by layer, its cut face showing the thin shell and the honeycomb inside.
- **Back in the clinic** (out through the display): a positioning rig holds the new beak by a soft clip, lines it up on the stump and presses it on — the glue squeezes out along the join — and a pin driver pushes the pin in, while the vet works the rig's knobs.
- **Payoff** (inside a short flash, same beak framing): the same branch; the toucan with its fitted beak takes the fig, tosses it and swallows.

## Fixes against the v009 rejection list (BATCH1_FAULTS #28)
No lens blockers (checked every page); a textured feathered bib, no blob deformation; no second bird; one perch, no teleporting;
the fig hangs on a real twig and the beak never passes through it (audit: 18 mm min); no white blocks; one beak model and colour all film;
continuous camera (two flashes and one fly-through); real MakeHuman shirt-and-jeans garment on the vet; the bird alive (breathing, blinks,
head moves); no holds over ~1 s; no black end frames; the fitted beak shown clearly on the bird at the end.

## Changes from the brief (please confirm)
- **Beat 9–10:** the brief has "gloved hands align the prosthetic". Eight hand-held versions failed the reach / contact / coverage checks
  (hands into the lower beak, covering the new beak, or the beak floating off the hand). Re-staged per R10: a positioning rig aligns and
  presses the beak on and drives the pin; the vet's gloved hands work the rig's knobs. Contact audit: every hand and prop ≥ 7 cm from the bird.

## Client fix: one beak at every moment
- The extra beak at the start and end was a leftover v009 broken-tip mesh (`Beak_tip_piece`) that came in with the asset library and was never hidden. It is now hidden all film.
- Each beak object shows only in its beat: the broken tip and shards only while they fly (f128–299), the explainer models only in the explainer room (f504–1639), the new beak from f1250. A per-frame visibility audit (every frame 1–1932) confirms the toucan has exactly one upper beak at every moment. The strike stick is hidden after f236.

## Known residual points (my watch of the final preview)
- f511–546: the vet's grip on the scanner reads weakly (the handle is mostly hidden behind the scanner head from this angle).
- f1–96 and f1751–1796: the end of the overhead branch that the fig's twig hangs from shows at the top of the frame (pale bark); it is scenery, not the strike stick.
- Borderline (fresh reviewer): the red arrow scales in from nothing (f985–1005); the printer nozzle's carriage is thin; a rig bar passes
  behind the white scan beak (f1336–1346).

## Render check: PASS
On the exact file `ToucanBeak_v010_60fps.blend` (74 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, no drivers, no texts/Python; one packed VO sound strip `VO` at frame 1.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–1932, PNG to `//render/ToucanBeak_v010_####.png`, AgX Punchy, 18 adaptive samples + OIDN.
- No errors; the only console line is a Blender deprecation notice from the check script itself.
- Full-resolution test frames on a 4-core CPU, no GPU, re-measured on this final file: **f300 102.8 s, f1250 47.0 s, f1900 97.9 s** (limit 120 s). None black, empty or pink.
- `review/preview.mp4` and `review/pages/` were rendered from this exact final file.
