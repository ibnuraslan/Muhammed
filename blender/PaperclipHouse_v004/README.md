# PaperclipHouse_v004: the animated-style rebuild (Batch 2, B36)

**Status: READY.** Signed off by the director on 2026-12-10 after the preview review and the texture check (CLEAN; f190, f1000, f1800 rendered at full res from this exact file, md5 `6ba82b0fdb4985adee14bf2b538f9949`). Send `review/preview.mp4` with the download link.

**How did a man trade a paperclip for a house.** 33.3 s, 1080×1920, 60 fps, Cycles. v004 restyles every shot of v003 to the current `STYLE_ANIMATED.md` (bright, clean CGI with deep, rich colour). Animation and geometry changes are limited to:
- the hand fixes from the finger scan;
- the camera transitions;
- the logo placements.

The client's voiceover and timing are unchanged: frames 1–2000 and every beat on its word (`beats.json`, `timing.json`). The VO file is byte-identical to v003's, nothing is retimed, and there is no time warp. The source `PaperclipHouse_v003` was not touched; v004 is built from its packed `.blend` by `scripts/build_all.sh`.

## Render check: PASS
On the exact file `PaperclipHouse_v004_60fps.blend` (82 MB, md5 `6ba82b0fdb4985adee14bf2b538f9949`), opened with `blender --factory-startup -b`:
- **Contents:** no linked libraries, no unpacked or missing images, no drivers and no Python text blocks. The console shows no errors or warnings; the only notice is a deprecation warning from the check script itself.
- **Scene:** one camera (`Camera`) and no markers. 1080×1920 at 100 %, 60 fps, frames 1–2000.
- **Output:** PNG to `//render/PaperclipHouse_v004_####.png`.
- **Audio:** the VO sound strip is packed and starts at frame 1.
- **Render settings:** AgX Punchy; Cycles adaptive 32 spp at 0.05 with OIDN and fast GI; motion blur off.
- **Full-resolution test renders** (1080×1920, final settings, `-t 4` on a 4-core CPU with no GPU, one fresh Blender process per frame):

  | Frame | Shot | Time |
  |---|---|---|
  | 1 | S01 kitchen | 65.1 s |
  | 1000 | S13 van logo | 83.1 s |
  | 2000 | S28 house reveal | 62.4 s |
  | 938 | S11 close-up with the fir forest | 95.2 s |

  Every log is clean, and no frame is black, empty or pink.
- **Worst frame time: 104.5 s (f938).** This is the slowest of 16 full-resolution frames spread over every set and the costliest shots. It was measured on the render-identical previous build (md5 `9194acde…`):

  | Frame | Shot | Time |
  |---|---|---|
  | 1 | S01 | 67.8 s |
  | 190 | S02 | 76.0 s |
  | 276 | S03 | 77.3 s |
  | 521 | S05 | 93.2 s |
  | 656 | S08 | 75.8 s |
  | 741 | S09 | 78.7 s |
  | 851 | S10 | 92.5 s |
  | 905 | S11 | 101.8 s |
  | 938 | S11 | 104.5 s |
  | 968 | S11 | 93.8 s |
  | 1000 | S13 | 87.1 s |
  | 1489 | S23 | 70.7 s |
  | 1705 | S26 | 75.0 s |
  | 1871 | S27 | 80.9 s |
  | 1960 | S28 | 65.9 s |
  | 2000 | S28 | 64.2 s |

  Every frame measured is at or under 120 s on 4 cores.

## What changed from v003
1. **Look: bright clean CGI, deep rich colour.** v003 read milky, with pastel and neutral walls, a pale grey HDRI sky, blown snow and flat fill light. Now:
   - **Kitchen:** deep teal walls with warm orange-wood cabinets.
   - **Classroom:** terracotta walls.
   - **Garage party:** deep purple.
   - **Studio:** saturated blue with magenta panels.
   - **Outdoors:** a vivid cyan-to-light sky with soft clouds. It is procedural and seen by the camera only; the HDRI still lights the scene.
   - **Snow:** a cooler, lower albedo, so it keeps its shading.
   - **Wardrobe:** garments are deeper and more saturated. The Exec's grey suit is now burgundy and the Director's now has colour. Skin is untouched.
   - **Light:** less fill and top light and a stronger sun, for contrast.
   - **Colour management:** AgX Punchy.
2. **FINGER SCAN fixes** (`scripts/11_restage.py`). The v003 scan found 779 hand-frames with fingertips inside a surface:
   - **Handshakes (S01, S03, S05, S15, S21, S27):** fingers went 20–30 mm into the partner's hand or sleeve. Each handshake window is re-staged as a no-contact deal: the hero gives a thumbs-up in front of his chest and nods, and the partner nods back with the hand relaxed. Every other key in those shots is unchanged.
   - **S22:** the Director's fingers went through the clapper and his own jacket. He now cues "action" with a raised pointing hand, and the clapper is hidden for this shot only.
   - **S02:** the "resting" hands floated 14–16 mm above the counter. Both hands are now set down on the counter top, with fingertips at 1.5–1.7 mm.
3. **One continuous camera.** v003 hard-cut at all 18 shot changes. Each is now an in-camera transition of 10 frames (0.17 s):
   - **Whip pans** inside a set (S01>S02, S08>S09, S10>S11, S11>S13, S21>S22, S26>S27, S27>S28). Up to 62° of yaw, at most 20° per frame.
   - **White flashes** between sets. They are fully white for only 2 frames.
4. **Logo, readable for well over 1.5 s.** The van side (0.85 s) was the only readable logo in v003. Added:
   - **The hero's T-shirt:** a white DA KRAS FILMS print on his purple top. It is front-on and large in S02, S11 and S24, readable on 1,729 frames in total.
   - **Studio panels:** the logo on the magenta panels in S14, S21 and S22.
5. **Render speed.** Every frame renders in at most 120 s on 4 CPU cores. The settings are adaptive 32 spp at 0.05, OIDN and fast GI (see `SETTINGS.md`).

## Checks on this exact file (details in `review/checks.md`)
- **FINGER SCAN: PASS.** 0 fingertips inside any surface and 0 floating near-contacts, on every frame. The only fingertip contact is S02, both hands on the counter (f122–251), at **1.49–1.69 mm**. Close-up crops: `review/finger_scan_S02_closeups.jpg`.
- **Hands of different people:** never closer than 10 cm.
- **A person on screen:** the longest gap is 9 frames (0.15 s, a white flash), against a limit of 0.7 s.
- **Transitions:** whips and white flashes are 10 frames each (0.17 s), at most 2 frames of them fully white. There is no time warp (1.0×).
- **Logo:** the shirt print is fully readable for 2.05 s straight in S02 (f125–247) and on 1,729 frames in total.
- **body_prop_cross:** 0 visible crossings.
- **clip_scan:** 0 bad ranges.
- **qa_check:** only by-design flags (whip frames, the sky-stage dome, the set-up changes).
- **limb_check:** only the documented shoulder and deltoid false positives.
- **Moving preview:** `review/preview.mp4`, rendered in full with `pipeline/preview.py` from the final build (md5 `9194acde…`; the committed file renders identically). I watched every contact page from `watch_pages.sh` start to finish (8 pages, 400 frames).

## Shots (frames on the VO timeline)
| Frames | VO words | Picture |
|---|---|---|
| 1–121 | He traded a single red paperclip | Teal kitchen: paperclip and fish pen on the counter; the hero, behind the counter, gives PenLady a thumbs-up and nods |
| 122–251 | for a fish-shaped pen | Close-up: hands resting on the counter, the fish pen in front, the T-shirt logo front-on; he looks down, then up |
| 252–414 | Then he traded the pen for a custom doorknob | Terracotta classroom: pen and doorknob on a side table; KnobMan presents them, thumbs-up and nods |
| 415–529 | The doorknob became a camp stove | Camp meadow: the camp stove on the grass; Camper presents it, thumbs-up |
| 530–613 | which became a generator | Street drive: the red generator; Worker presents it |
| 614–680 | then a keg party | Purple garage party: bulbs, balloons, keg; everyone cheers |
| 681–760 | then a snowmobile | Garage: SledGuy presents the blue snowmobile; the hero nods |
| 761–895 | He kept trading upward until he eventually had | Snow trail under a deep blue sky, past the parked snowmobile |
| 896–979 | a trip across Canada | Close-up: the hero looks out over the mountains |
| 980–1031 | a van | The van with the white logo on its side |
| 1032–1100 | a recording contract | Blue studio, logo panel: the Exec (burgundy suit) presents the contract and keys |
| 1101–1249 | and even a year of free rent | The brick house: contract and keys on a side table; Landlady presents, thumbs-up |
| 1250–1345 | Eventually, one trade gave him a movie role | Studio, logo panel: snow globe and clapperboard on the side table; the Director presents, thumbs-up |
| 1346–1420 | (a movie role) | Film set: the hero acts in the lights; the Director cues off-frame |
| 1421–1621 | By then, people around the world were following the story | Neighbours on the sidewalk point; then the hero's close-up on the sky stage |
| 1622–1787 | Exactly one year after starting with one paperclip | The hero walks along the front path to the blue house |
| 1788–1907 | he traded that movie role for | Clapperboard and house keys on a side table at the porch; the Mayor presents, thumbs-up |
| 1908–2000 | an entire house | The house reveal: arms up in a V, the house behind him, a deep sky with clouds |

## Files
- `PaperclipHouse_v004_60fps.blend`: the package (see `SETTINGS.md`)
- `PaperclipHouse_v004_VO.mp3`, `PaperclipHouse_v004_VO.words.json`, `beats.json`, `timing.json`
- `review/preview.mp4`: the moving preview (every 5th frame, 270×480, with the VO), rendered in full from the final build (render-identical to this file; see `review/checks.md`)
- `review/checks.md`, `review/finger_scan.json`, `review/finger_scan_S02_closeups.jpg`
- `scripts/`: the rebuild chain from the packed v003 file (`build_all.sh`):
  - 11 hand re-stage
  - 12 look
  - 13 transitions
  - 15 logos
  - 14 package

  Plus the checks: `finger_scan.py`, `hand_closeups.py`, `hand_gap.py` and `person_check.py`.
- `CREDITS.md`: the CC-BY block for the video description (unchanged from v003)
