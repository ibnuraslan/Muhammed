# FloodedRestaurant_v001 (batch 3, C16): "He Flooded His Own Restaurant To Save It"

**Status: built from scratch, blocked at 2.4 words/s (frames 1–2660, 44.3 s) — waiting for the client VO. NOT a farm package yet.**
The `.blend` is pushed only after the VO retime, the moving preview with the VO, and the render check (batch 3 brief).
`review/preview.mp4` is the moving preview of the current build (every 5th frame, 270×480, silent until the VO arrives).

One character (the owner, MPFB, one model), one continuous camera (`CAM_Film`), built to `beats.json`. Scripts in `scripts/`:
`01_build` (sets, owner, props, water, look) → `02_animate` (+ `02c_camera`) → `03_package` → `render_check`.
Assets: `CREDITS.md` (one CC-BY model: the motor pump).

## The film (beats at 2.4 w/s)
1. **b1 f1–393** OPEN in motion: clear water gushing from a hose into the dining room, chairs floating, the owner calm with the red pistol nozzle (one wrap grip, nozzle Child Of `wrist.R`); teal water volume, rippled surface, animated caustics on the tiles; his jeans darken below the waterline.
2. **b2 f394–543** along the jet to the foaming impact.
3. **b3 f544–718** through-object move #1: out through the open east window over the raging brown river (logs), reveal of the building with the **DA KRAS FILMS** sign (readable ~f690–790).
4. **b4 f719–843** down along the river and into the mud water (a ≤0.3 s mud veil over the lens = the hand-off).
5. **b5 f844–1193** the memory: the same room dry, a brown surge with foam crest and spray bursts the doors, tables tip, chairs tumble and drift, lamps flicker out; the water rises over the lens.
6. **b6 f1194–1518** back: he fills it first (level 1.0 m), satisfied smile, drops the nozzle into the water (f1472).
7. **b7 f1519–2118** the cross-section (front cut away): blue clean water inside (semi-transparent face, he stands in it), brown floodwater outside (higher), blue arrows push OUT and orange arrows push IN, meeting at the walls; soil strata close the cut.
8. **b8 f2119–2393** the river drops into its bed; the motor pump on the patio drains the room (suction hose through the window, discharge into the river).
9. **b9 f2394–2468** through-object move #2: in through the doorway; floor dries, lamps flicker back on.
10. **b10 f2469–2660** welcome gesture with a smile, then pull back out through the doorway to the facade and the sign (~f2600–2660) over a sunny wet street with puddle reflections.

## Rules applied
- Idle arms are FK (relaxed, slightly bent); IK only for the nozzle grip, the point and the welcome (the IK solve twisted the upper arm and ballooned the sleeve).
- Water levels, wave fronts and flow are keyed Geometry-Nodes modifier inputs (they follow a VO retime); spray drops are hand-keyed objects; no particles, no Scene Time.
- Quality bar: DOF focused on the look-at point (f/2.8 close-ups → f/16 wides), motion blur (shutter 0.15, opens on the frame), key + cool rim + blue fill.
- Two scene hand-offs happen behind a swirling mud veil on the lens (≤0.3 s); everything else is one continuous move.

## Known limits (honest)
- The b2 jet insert (~f400–500) shows the jet and splash without his face (~1.5 s).
- f651–656: a fast whip over the river reads soft (motion blur on the turn).
- The welcome is palms-up at waist height with bent elbows; the smile is moderate at preview size.
- b5: the second half of the memory (~f1100–1180) is mostly brown water with drifting chairs and debris.
- Section: he is small behind the blue face in the wides.

## Checks on this build (before packaging)
- **Moving preview**: `review/preview.mp4` + `review/pages/` — watched start to finish; the grip-hold fix (f1–560, f1196–1485) and the pump-to-room path (f2266–2396) were re-rendered from the fixed build and spliced in.
- **clip_scan** (step 12): 0 bad ranges.
- **limb_check** (step 10): 1 hit, ARMBODY f1681 (2 points of the left upper arm at the shoulder during the FK→IK blend into the point; matches the documented shoulder false-positive pattern; full-res crops clean).
- **qa_check** (step 12): CAMJUMP f844/f1194 and FILL f841/f1189 = the two intended mud-veil hand-offs; EMPTY = the beats with no person by design (river, memory, pump, section close-ups); PROPMOVE = floating chairs, logs, spray (water moves them); CLAW f1–373 = the nozzle wrap grip, FAN f1669–1717 = the pointing hand — both checked in full-res crops (`review/hands_*.jpg`) and clean; INSIDE f1237/f1249 = rays from just above the water surface (frames clean in the preview).
- **Full-res hands**: nozzle grip now held to the release (it used to drift open by f1300 — fixed), point, idle and welcome hands.
