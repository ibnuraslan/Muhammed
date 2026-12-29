# MosquitoPrinter_v205: C26 "They Built A 3D Printer Using Part Of A Mosquito"

**Status: v205 = the director's full audit of v204, plus the client's Dec 28 rules (no end card, small credit line only, neon
outline highlights, no rings, strict story order). The whole film was re-rendered (all 1110 preview frames), and the final 37.0 s preview MP4
was watched start to finish (8 pages, every frame, with captions). The ending was also checked at full preview size.
NOT client-approved. Director review first.** v201–v204 are kept untouched. Nothing has been sent to the client.

## v205 changes
Times below are on the v205 preview (30 fps; film frame = 2 × preview frame + 1).
1. **No end card, no logo, no white box, no "DA KRAS FILMS" anywhere.** The film ends on the final action shot (0:33.3–37.0): a slow
   push-in on MAIN presenting the print and WOMAN nodding beside him. Frame range is now 1–2220 (37.0 s; was 2310).
2. **Credit = one small line** over the last 2 s of that shot only (f2101–2220): Montserrat ExtraBold 15 px at 1080×1920 (≈0.008×H),
   white at 55% opacity, soft shadow, bottom 60 px above the frame edge, 0.1 s fade-in. It is composited inside the .blend
   (`scripts/credit.py`, `textures/credit_line.png` made by `scripts/make_credit.py`), so the client's render carries it.
   Wording: "3D models: Sketchfab artists, CC BY 4.0 (full list in the description) · textures + SFX: Poly Haven, Freesound (CC0)".
   The 13 CC-BY author names don't fit on one line at this size (1487 px > 1080), so they stay in `CREDITS.md` for the video description.
3. **Max ~2 s without a character.** Each long object-only stretch flagged in v204 is broken into object beats of 2 s or less,
   intercut with a reaction:
   MAIN at the monitor 0:07.4, 0:15.8, 0:22.4, 0:25.7; WOMAN facing camera 0:09.9 (worried), 0:24.0, 0:30.2, 0:33.2.
   The longest object-only run in v205 is 2.0 s (the mosquito-on-leaf shot, 0:31.2–33.1).
4. **No circles or rings.** All three rings are removed. The highlighted subject's own outline glows instead and keeps its colours, only while the VO
   names it, with 0.3 s fades: tube lumen (cyan), the tube on the monitor (lime), the sand grain (white-cyan). The lattice's coloured fill became a rim
   outline. The proboscis outline in the nature shot stays (it is the subject the VO names).
5. **Floating labels removed** ('human hair', 'mosquito tube', 'normal nozzle', …).
6. **Logo plate on the printer base removed** (hidden in render and viewport).
7. **Near-empty frames:** the tweezer blur at 0:02 is cut (the film goes to MAIN at the microscope); the tube-tunnel glare is now
   ~0.5 s (0:06.9–7.4).
8. **Story order:** every shot was checked against the VO word times. Nothing appears before the VO introduces it (grain and needle shots
   start within ~0.4 s of their word).
9. **Sound:** SFX re-cued to the new cuts (whoosh at each cut, sounds tied to on-screen actions, label pops removed). Peak −6.5 dB after
   AAC encode; 4 kHz high-pass mean −41.1 dB.
10. **Packaging fix found in this version:** package.py had recompressed the credit PNG to JPEG and dropped its alpha, so the packed
    file rendered a black frame under the credit. The credit layer now stays PNG; the packed file matches the preview (see Checks).

## Files
- `MosquitoPrinter_v205_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2220, 92.9 MB). See `SETTINGS.md`.
- `MosquitoPrinter_v205_preview.mp4`: 540×960 30 fps preview with VO, SFX, captions and the credit line (every 2nd frame rendered).
- `MosquitoPrinter_v205_2K.mp4`: 1440×2560 upscale of the preview (45 MB).
- `MosquitoPrinter_v205_mix.mp3` (VO + SFX, in the .blend) and `MosquitoPrinter_v205_VO.mp3` (clean VO padded to 37.0 s).
- `CREDITS.md`: assets and SFX. `STATUS.md`: build log. `checks/`: limb checks, style check, packed-vs-preview sheet.
- `scripts/`: `set.py` → `film.py` (+ `perf.py`, `woman.py`, `props_anim.py`, `devices.py`, `credit.py`, `camera.py`), `make_credit.py`,
  `captions.py`, `mix_sfx.py`, `exr_render.py` / `exr_to_jpg.py`, `assemble_preview.sh`, `package.py`, `rig_limb_check.py`, `rig_extract.py`.
  Plan: `blender/director/plans/MosquitoPrinter_v201_PLAN.md`.

## Cast
- **MAIN** (lead scientist): Tripo 01a29ec3 rig with the hair/skin fix and blue nitrile gloves. Now also in the four monitor reaction beats.
- **WOMAN** (colleague): `claude/cast-nl-rigs` Woman_rig.blend. Now also in the four face-to-camera reaction beats and the final shot.

## Rebuild
```
blender -b --factory-startup --python scripts/set.py -- ASSETS_DIR set.blend
python3 scripts/make_credit.py
WOMAN_RIG=Woman_rig.blend blender -b set.blend --python scripts/film.py -- main_rig.blend film.blend
blender -b film.blend --python scripts/package.py -- MosquitoPrinter_v205_60fps.blend MosquitoPrinter_v205_mix.mp3 TMPDIR
```

## Checks (on the delivered preview / packed file)
| Check | Result |
|---|---|
| Watched every frame: all 1110 frames of the final v205 preview MP4 (8 pages, with captions) + the ending at full preview size | no rings, labels, logo or end card; object-only runs ≤ 2.0 s; credit line only in the last 2 s |
| style_check.py (preview) | **PASS 5/5** (saturation 0.43, vivid 0.35, contrast 0.198, highlights 0.012, brightness 0.49, teal 86%) |
| Cast-rig limb check, every 2nd frame, whole film, on the packed file (arm vs torso, arm vs arm, hands vs printer/bed/slide/monitor; WOMAN also vs MAIN) | **0 hits** for MAIN and for WOMAN (checks/limb_main_v205.json, checks/limb_woman_v205.json) |
| Packed file vs preview (factory-startup render, frames 595 / 1495 / 2171 / 2219) | match: mean abs diff 5.3 / 0.3 / 3.0 / 2.7 levels (checks/packed_vs_preview.jpg, top = packed, bottom = preview) |
| Packed file settings | 1080×1920, 60 fps, frames 1–2220, one sound strip (mix), AgX High Contrast, exposure −1 |
| Audio | 37.0 s, peak −6.5 dB, 4 kHz HP mean −41.1 dB |

## Known limits (honest list for the director)
1. Faces: the 22-key Tripo face kit stays slightly toy-like next to the sets.
2. The credit line is white over the light trousers at the bottom of the final shot. It is readable thanks to its shadow, but low-contrast in
   places (the client's spec asked for 55% white).
3. The reaction beats reuse two set-ups (MAIN at the monitor, WOMAN facing camera) with different expressions, so they read as a pattern.
4. The procedural micro-printer, chitin tube, sand grain and lattice are stylised (no third-party asset for them).
