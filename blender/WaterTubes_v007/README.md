# WaterTubes_v007: the from-scratch rebuild (batch 1, film 33)

**Status: ON HOLD.** Delivered after the 3 client-approved fix rounds. The render check passes (below). My own watch of the final preview finds the story readable. A fresh harsh reviewer still marked it FAIL; the open items are listed below. Watch `review/preview.mp4` (every 5th frame, with the VO) before anyone pays for a render.

One man, one tube ring, one continuous camera, built to the client's VO (the v006 recording), frames **1–1769** at 60 fps. The render sheet is `SETTINGS.md` (with the beat-by-beat camera move); attribution is in `CREDITS.md` (CC-BY block ready to paste). Scripts: `scripts/` (00 textures, 01 build, 02 animate, 03 package; `lib_wt.py` has the ring, fill and flood maths).

## The film
- **Front yard:** he watches the long blue tube swell from its valve (green hose from the house tap); the DA KRAS FILMS print is on the tube.
- **The ring:** the camera cranes up as the coupled tube segments fill all the way round the house.
- **The flood:** the brown surge rushes down the street, then sweeps across the neighbour's lawn and piles up with foam against her house; he looks east, hands up.
- **The cutaway** (entered and left by a fast tilt across open sky): a clean cross-section of the full tube with its water line; white arrows press down (the weight), brown flood water and orange arrows push from the street side, and the tube does not move.
- **The hit:** the surge hits the ring with spray and flows round it; the inside stays dry. It drains, leaving mud only outside the ring.
- **Aftermath:** the neighbour on her muddy lawn with a wet sofa and debris; he presents his dry lawn, smiles, and fist-pumps on "He used water to stop water" as the camera cranes up.

## The client's lessons applied
- One model per character all film; real CC0 MakeHuman garments (his jacket, shirt and jeans; her T-shirt and jeans) with thickness, chest/crotch keys flattened.
- No hand contacts at all (a palm-on-tube test failed the reach audit on the blocking pass and was re-staged out, LESSONS rule 15).
- No props moving by themselves: the floaters move with the water, the arrows are explainer graphics.
- Nobody stands on water: the neighbour is only seen after the water has drained.
- No cuts: one camera; the two set switches are on open-sky frames inside fast tilts.

## Open items (fresh reviewer, check 4; not fixed after the 3 approved rounds)
1. The flood water and the foam front can read as an opaque brown slab or sand dune in the wide shots (0:08–0:12, 0:18–0:21), though it is glossy with flow streaks up close.
2. "The homes nearby were wrecked" (0:22.3): the neighbour house has mud, debris, a wet sofa and a mud-stained base, but no visible structural damage.
3. Cutaway: the orange push arrows sit near the left frame edge at 0:16.7–0:17.9, and the tube's outer surface shows as a flat light-blue panel beside the section when the camera arcs left (0:16.2–0:17.0).
4. B4 (0:09–0:11): the surge reaches the house, but the lower frame is lawn for about 1.5 s before the water arrives.
5. Arm holds: his point (0:12.3–0:13.7) and her raised forearms (0:22.3–0:23.3) are held with little change.
Reviewer items I checked and do not agree with: "logo over 1.5 s" (the brief asks for at least 1.5 s; it reads about 1.7 s), and "houses hover" (fixed in round 2 with foundations).

## Checks on this package (`review/`)
- clip_scan: 0 bad ranges.
- body_prop_cross (TubeRing, Valve, Hose, WetSofa): 0 visible crossings.
- limb_check ARMBODY: upperarm points at the shoulder only (the documented false positive), 3–6 points in the raised fist pump f1613–1769, checked in a 540×960 close render: the shoulders deform cleanly, no arm through the torso.
- qa_check: EMPTY in the cutaway and the character-free flood and aerial shots (by design); CAMJUMP f831 and f1087 (the two set switches, on sky frames inside the tilts); ATTACH = the valve cap (a tube part, not a worn item); PROPMOVE = the cutaway arrows and the floaters; FAN = his deliberate point pose (f727–805).

## Render check: PASS
On the exact file `WaterTubes_v007_60fps.blend` (87 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, no drivers, no text blocks; the VO sound is packed. No errors or warnings in the console.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–1769, PNG to `//render/WaterTubes_v007_####.png`, VO strip at frame 1, no markers.
- Test frames at full resolution (24 adaptive samples, OIDN) on a 4-core CPU, no GPU: **f20 88.7 s, f700 66.7 s, f960 66.3 s, f1130 69.9 s, f1700 71.7 s** (all ≤ 120 s). None is black, empty or pink.
