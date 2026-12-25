> **SUPERSEDED: render `blender/LicensedIdentity_v202/` instead** (build 30, director fixes).
> The build-17b parts below predate many v201 fixes. Do not render them.

# LicensedIdentity v201: RENDER READY (split rendering, Dec 24)

Preview build: **build 17b** (all fixes; replaces builds 15, 16q, 17; 03:05 UTC), packed with every asset.

**If you rendered from the earlier build-15 parts: re-join and re-render.** That package swapped some GLB-packed textures (package.py de-duplicated images by file name) and re-encoded textures to JPEG, so characters rendered slightly differently from the watched preview (mean 6.8/255 in close-ups). The new package renders identically to the build (mean |diff| 0.01/255, test frame 1131).
It opens with `--factory-startup`. Test frame 721 from the packed file matches the build render (mean |diff| 0.45/255).

## Get the film
The packed .blend is 674 MB (textures kept exactly as built), so it is pushed as 8 parts under GitHub's 100 MB file limit:
```
blender/LicensedIdentity_v201/join_blend.sh      # cat the parts -> LicensedIdentity_v201.blend, sha256 checked
```
sha256 `419b8f3f370dcf5db2118d494e418b50daa2d4b19439745d52287192116cd0a4`

## Render a range
```
cd blender/LicensedIdentity_v201 && ./join_blend.sh && ./render_range.sh START END
# -> segments/seg_START_END.mkv (30 fps = the odd film frames START..END, 540x960); push it under segments/
```
- Settings are identical to the watched preview:
  - Cycles CPU, 540x960, 6 spp + OIDN, 4 bounces, motion blur;
  - static per-set visibility;
  - texture limit OFF in the booth, 1024 elsewhere.
- It splits the range at the set boundaries and renders 24-frame chunks, one fresh Blender process each (memory creeps up inside a process: office hit the 14 GB limit after ~35 frames). Missing frames are retried automatically (3 passes); re-running resumes.
- It checks that every odd frame exists before encoding.
- Env: `BLENDER` (default /opt/blender/blender-5.2.2-linux-x64/blender), `THREADS` (default 4).
- Segment codec: x264 CRF 10, visually lossless. A lossless FFV1 quarter would be >300 MB, over GitHub's file limit. `SEG_LOSSLESS=1` forces FFV1, but then split the file before pushing.
- **Memory: office frames need ~14 GB.** Run ONE Blender at a time in a 14–16 GB container. A second process OOM-kills the office render.

## Frame range and split
Film: frames 1–6113 at 60 fps (101.9 s). The preview uses the odd frames (30 fps).
f1–316 (booth opening) is already rendered at full spec by this session.

| range | film frames | odd frames | content | who |
|---|---|---|---|---|
| 1 | 317–1765 | 725 | office S2, street, café, apartment | this session (rendering now) |
| 2 | 1767–3215 | 725 | apartment, bank CCTV, rally, apartment, office | helper |
| 3 | 3217–4665 | 725 | office (guards, elevator, pad) | helper |
| 4 | 4667–6113 | 724 | office (double, signing), booth ending + logo | helper |

With more helpers, an 8-way split (start odd):

317–1041, 1043–1765, 1767–2491, 2493–3215, 3217–3941, 3943–4665, 4667–5391, 5393–6113.

## Expected time (4 threads, measured)
| set | s/frame |
|---|---|
| booth | 11–12 |
| street / café | ~12 |
| office | ~18 |

A quarter range takes ~725 frames × ~16 s ≈ 3.2 h; an eighth ≈ 1.6 h.
