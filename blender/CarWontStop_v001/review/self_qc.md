# Fix round 1 result: PASS (minor known issues listed in README.md)
The faults below are from the pre-fix preview; all major ones are fixed (see README "Fix round 1").

# C01 CarWontStop v001: self-QC of the current preview (review/preview.mp4)

Build: retimed to the client VO (frames 1–2281; black f2261–2281). The beat frames are in `scripts/vo_beats.json`; the frame numbers in `scene_plan.md` are from the blocking timeline (2815 frames).

**Verdict: FAIL** (my own watch plus a fresh independent reviewer, who read all 10 pages). The .blend is NOT packaged or pushed.

## What reads well
- **Opening (f1–40):** the sedan blasts past the lens with sparks pouring off its brakes.
- **The "FREEWAY ENDS ½ MILE" gantry (f120–175).**
- **The DA KRAS FILMS billboard (f250–300):** 1.5 s or more, unmirrored.
- **The speedometer pinned at 120 (f596–611, f776–796).**
- **The brother-in-law shouting into the phone (B4).**
- **The hover over the stopped queue at the red light (f1431–1491).**
- **The car rushing at the camera, then a swoop over it with the family visible through the windshield (f1571–1626).**
- **The 0.5→0.1 MI road countdown.**
- **The daughter bracing on the seat backs, scared (f2116–2156).**
- **The rush at the red lights, then a hard cut to black.**

## Faults to fix (frames on the VO timeline)
1. **Empty or dark stretches with no character or hero car.**
   - The B6 drone dash: f1271–1416 (2.4 s).
   - The B7 look back down the road: f1501–1566.
   - The countdown ride: f1636–1826 (the hood is never in frame).
   - Empty windshield views: f506–531, f571–586, f806–816 and f1976–2106.
2. **Lens blockers and grazing geometry.**
   - Headrests and seat backs: f546–561, f826–846, f1846–1866, f2111.
   - Shoulders: f436–456, f951–961, f1011–1021, f2166.
   - Console: f756–766.
   - Door and roof pillars: f1186–1261.
   - Hood blur: f406–421, f1826–1831, f2231–2256.
3. **Blurred whip frames:** f11–16, f501, f531, f566, f591, f616–621, f801, f821, f1166–1181, f1266, f1496, f1631, f1971, f2161, f2181.
4. **Characters.**
   - The brother-in-law reads too young, close to the daughter's look. He needs adult male proportions and a heavier face.
   - His hair has a tan gap at the hairline (f1866–1966).
   - Hands enter from the frame edge with no body: f1851–1856, f1976–2106 and f2091–2096.
   - Mark's face is dark or sliced at f1211–1261 and f2171–2176.
   - Mark's right hand sits on the rim and doesn't clearly wrap it (see `hands_fullres_crops.jpg`).
5. **Static holds and beats that don't read.**
   - The brother-in-law close-up holds about 2.25 s (f1026–1161).
   - The pedal stamp doesn't read: the shoe barely moves (f651–746).
   - The planned hand grab failed twice in crops and was replaced by the daughter bracing.
   - The red lights never fill the windshield before the cut.
   - The shops are blank white slabs.

## Render time (full 1080×1920, the file's settings: 24 adaptive samples, OIDN, 4-core CPU)
- f1080 (interior): 132 s, including the first-frame scene sync. This is over the 120 s budget, so the package needs 16 samples.
- f1450 (exterior queue): 49 s.
