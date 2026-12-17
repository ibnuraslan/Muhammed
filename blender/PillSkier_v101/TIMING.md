# C30 PillSkier v101: beat table, timed to the CLIENT VO

Source: `blender/briefs/batch3/vo/C30_VO.mp3` + `C30_VO.words.json` (46.9 s). The VO wording is the source of truth.
The film was built to the script timing (61.8 s, 3708 frames) and then retimed onto the VO with `blender/pipeline/retime_to_vo.py`,
using the beat anchors in `scripts/anchors.json` (each beat's old frame mapped to the second its key word is spoken).
Film: 1–2850 at 60 fps = 47.50 s (the VO ends at 46.9 s, followed by a short tail on the rescuer's hand and the plane).

| # | VO sentence | Start s | End s | Frames |
|---|---|---|---|---|
| S1 | During World War II, soldiers were sometimes given stimulant pills to help them stay awake and keep moving. | 0.00 | 5.46 | 1–329 |
| S2 | One soldier reached into the container trying to take a single pill. | 6.12 | 9.44 | 368–567 |
| S3 | But around 30 pills stuck to his hand and he swallowed the entire dose. | 10.20 | 14.40 | 613–865 |
| S4 | He then started skiing away from enemy soldiers while leading his unit through the wilderness. | 15.14 | 19.16 | 909–1151 |
| S5 | But the amount of meth in his system was so extreme that he eventually lost the rest of his men and continued alone. | 20.00 | 25.88 | 1201–1554 |
| S6 | He skied more than 60 miles while completely isolated. | 26.42 | 29.48 | 1586–1770 |
| S7 | Then kept moving day and night until he had traveled roughly 250 miles. | 30.18 | 34.38 | 1812–2064 |
| S8 | Eventually, he stepped on a land mine and was badly injured. | 35.04 | 38.14 | 2103–2289 |
| S9 | But the drugs were still keeping him awake, so he remained conscious while waiting for rescue. | 38.76 | 42.90 | 2327–2575 |
| S10 | Finally, a plane spotted him and carried him back to safety. | 43.70 | 46.46 | 2623–2789 |

## Key sync points (new frames)
- f1: palm full of pills (hook)
- f88: pills poured into the tin
- f454: glove dips into the tin
- f642: ~30 pills stuck to the palm ("30 pills")
- f776: gulp, seen from behind ("swallowed")
- f825: whip pan to the eye macro, pupil dilates
- f905: sky match into the ski chase ("started skiing")
- f941: enemy muzzle flashes + snow puffs
- f1258: unit falls behind
- f1532: alone ("alone")
- f1586: counter starts
- f1641: 60 MILES ("60 miles")
- f1843: dusk → bright night → dawn ("day and night")
- f1986: 250 MILES ("250 miles")
- f2193: land-mine snow geyser ("land mine")
- f2327: lying in the crater, breathing
- f2414: eye macro again, still wide awake ("awake")
- f2623: sky match: plane appears ("Finally, a plane")
- f2730: plane lands
- f2803: rescuer's glove reaches toward the lens

## Logo frames (new frames)
- Pill tin side decal: f1–215 and f416–754
- Plane fuselage, both sides: f2775–2850
