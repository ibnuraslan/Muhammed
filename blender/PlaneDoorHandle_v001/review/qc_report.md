# C07 self-QC — preview #7 (no client VO yet: blocked at 2.4 wps, SFX bed only)

`review/preview.mp4` is preview #7: every 5th frame, 270×480, Cycles 4 spp, played at real speed, with the SFX bed. All 12 contact pages were watched.

## Scans (pipeline scripts, run on the preview .blend)
| check | result |
|---|---|
| qa_check | CAMJUMP 0, ROLL 0, CLAW 0, FAN 0, HOVER 0, FACEPRESS 0, BACKHEAD 0. EMPTY appears only where intended (exterior and cockpit-glass frames). PROPMOVE is the decompression debris, arrows and fog (intended). ATTACH is the dangling oxygen masks (intended). |
| clip_scan | no `other` (character-into-character) hits after the PAX8 seat fix. `self` hits are seated passengers' hands resting on their own thighs (inherited seated poses). |
| IK contact | 0 mm: lever (6 mm at one heave peak), assist bar, both jambs, FA forearm wrap, captain yoke |
| full-res crops | jamb grip f525–575, FA wrap f1650 (fingers closed over his forearm), lever fist |

## Fixed since preview #4 and the fresh-subagent harsh review
- His face no longer presses into the porthole or door during the heaves.
- The plug door bursts out and tumbles away in view (it used to vanish between two frames).
- The cutaway no longer flips about 130° as the camera passes overhead: the roll is smoothed.
- The hand-over from the interior to the exterior camera no longer pops.
- Two passengers (PAX3 and PAX8) shared one seat. PAX8 now has its own seat.
- The runway was about 7 km from the touchdown point (a Blender 5.2 baked-offset bug); it is now under the touchdown.
- The approach comes in over the runway threshold and markings.
- Touchdown is low and head-on: the wheels hit with a large smoke burst, the wing sweeps over the lens, and the plane rolls away through a smoke trail.
- Edge-light glare balls and the black approach ground are fixed.
- The FA's wrap of his forearm is now on the visible side and in frame.

## Known weaker stretches (next round)
- **Myth hang f101–496:** the hero stays in one crouch on the assist bar for a long time, and his face reads mostly in profile.
- **Cutaway f851–1196:** a long overhead hold. The arrows read, but faces are tops of heads.
- **f2036–2046:** sun specular blobs on the cockpit glass.
- **f2266–2386:** the closed door from outside is a thin seam line.
- **Reference side-by-side and render check:** pending. They run after the VO retime, on the packaged .blend.
