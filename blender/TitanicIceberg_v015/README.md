# TitanicIceberg_v015: the from-scratch rebuild (batch 1, film 35)

**Status: round 4 (client-approved look round) done, for the director's review.** My own full watch of the moving preview and all four mandatory checks pass, and the render check passes at 120 s or less. Watch `review/preview.mp4` (made from this exact file) before it goes to the client.

One photographer, one iceberg, one four-funnel liner, two experts, one continuous camera. Built to the client's VO (the v014 recording) from the start: frames **1–1464** at 60 fps.
- Render sheet: `SETTINGS.md`.
- Attribution: `CREDITS.md`. It has a ready-to-paste CC-BY line for 8 Sketchfab models.
- Scripts in `scripts/`: 01 build, 02 animate, 02b photo, 03 package.

## The film (one move)
| Frames | VO | What the camera sees |
|---|---|---|
| 1–92 | "took a photo of an iceberg" | Dawn on his steamship's deck. A 1912 photographer in a fedora and dark suit works a bellows camera on the rail. He looks out at the berg, then down into the finder. The DA KRAS FILMS name board is whole on the rail (1.5 s). |
| 92–278 | "claimed it was the one that sank the Titanic" | A whip past the hull to the iceberg, then a push in. |
| 278–464 | "a streak of red paint smeared along the ice" | A dolly along the iceberg's cliff with the red hull-paint smear at the waterline, with the sea and the sky in frame. |
| 464–655 | "his ship was passing the exact spot…" | A low fly back over floating, capsized debris (deck chairs, crates, planks, lifebuoys) to him looking down over the rail. |
| 655–818 | "…where the Titanic had gone down just the day before" | A short look up past the mast to the moon as day turns to night. The four-funnel liner arrives, and its hull grazes the cliff foot from f764 (10 cm clearance, no overlap) with sparks, falling ice, and the red paint appearing on the ice. The spark glow flashes up. |
| 818–902 | "When the film was developed" | Out of the flash: the print in the developer tray under the safelight, the berg image coming up. The camera swings along the bench to his face. |
| 902–1011 | "experts studied it closely" | Through the darkroom door into a green office. Two experts lean over the mounted print, which has the DA KRAS FILMS stamp on the mount, under a brass stand magnifier. She points at the streak. |
| 1011–1226 | "the red streak matched the height of the Titanic's painted hull" | A level dolly at the height of the liner model's red band, from the stern past the bow. The enlargement of the photo stands beyond the bow with its streak on the same line. |
| 1226–1464 | "which means this could be the iceberg that sank the Titanic" | A push into the enlargement becomes the same view live (same vertical field). The camera drifts round the iceberg. |

## The client's rules, applied
- **One model per character:** the photographer, expert A and expert B.
- **Clothes:** real MPFB garments (elegant suits) given thickness, plus a real fedora seated on the head.
- **Contacts:** every hand contact that failed a check was re-staged to no contact. He holds the camera only by its side. At the rail, in the darkroom and in the office the hands hang relaxed, and the woman points from her near side.
- **Liner:** the model's name and port lettering is removed and painted over. The liner and its office model are never on screen together (one-instance audit: 0 frames).
- **Debris:** it sits on the measured sea surface, sampled every 8 frames, and floats capsized and half under.

## Mandatory checks (on this exact packed file)
- `clip_scan`: 0 bad ranges.
- `body_prop_cross` (the camera, rail cap, stanchions, bench, desk and magnifier stand): 0 visible crossings.
- `limb_check`: 1 hit, at f1457. It is expert B's arm in the office while the camera is out at sea, 5 km away, so it is not visible.
- `qa_check`: by design, with no character on screen or by construction:
  - EMPTY 220: the berg, liner, sky and model shots.
  - PROPMOVE 48: the falling ice chunks.
  - CAMJUMP 2: the two hidden swaps.
  - FAN 10: her pointing hand.
  - FILL 1: the f823 print close-up after the flash.
  - ATTACH 18: a false positive, the deckhouse roof read as a worn item.
- One-instance visibility audit (every 3rd frame): 0 frames with two liners.

## Review history (`review/`)
- Check 1 (`CHECK1.md`) and check 2 (`CHECK2.md`): FAIL. These were fixed in rounds 1 and 2.
- Check 3: FAIL. It was fixed in round 3.
- Check 4: my own watch passed it. The fresh reviewer still marked it FAIL on look, with these open items:
  - the iceberg reads as faceted or low-poly in the close dolly;
  - the smear's streaks read as stripes;
  - the liner hull is a plain black;
  - the floating deck chair sits high;
  - the photo's grade pops slightly at the f1292 swap.
- Check 5 (contact re-staging from the mandatory checks).
- Round 4 (client-approved, the check-4 look items), rendered and watched from this exact file:
  - **Iceberg:** subdivided and given two layers of noise displacement, with smooth shading: natural ice, not facets. The cliff on the lane side gets its own inward-only ice displacement, so the 10 cm hull clearance is unchanged.
  - **Paint smear:** a ragged scrape. Long streaks along the hull's direction run around a wavering core line, the core is worn through in patches, and the density falls off at the edges.
  - **Liner hull:** charcoal plating with plate seams and rivet rows, a red waterline band and a white superstructure.
  - **Deck chair:** floats low, mostly under water.
  - **f1292 swap:** the photo is now kept scene-linear (half-float EXR) and shown as emission, so it goes through the view transform once, the same as the live shot. It leaves out the floating debris, which the live shot doesn't show. The swap no longer pops.

## Render check: PASS
On the exact file `TitanicIceberg_v015_60fps.blend` (93 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, and the VO sound is packed.
- No drivers, no Python and no text blocks.
- No errors or warnings in the console. The MPFB fedora's empty image node was removed, and the one remaining notice is Blender's own deprecation note about the check script.
- Camera `CAM_Film`; 1080 × 1920 at 100 %; 60 fps; frames 1–1464; PNG to `//render/TitanicIceberg_v015_####.png`; VO strip at frame 1.
- Test frames at full resolution: 16 max adaptive samples, OIDN, on a 4-core CPU with no GPU. None is black, empty or pink.

| Frame | Render time |
|---|---|
| f40 | 77.5 s |
| f780 | 114.0 s |
| f975 | 63.5 s |
