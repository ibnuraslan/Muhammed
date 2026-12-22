# EarringBuried v001: build status (appended hourly)

## 21:15 UTC: status 1 (build start 19:46 UTC)
- Tripo bust 01a29ea0 exported (glb, 4096 textures) and downloaded. glTF split UV seams were merged; the head is trimmed to the
  left-ear region (never shows the flat-cut right side) and decimated away from the ear; the lobe is subdivided 2x and the
  piercing channel rebuilt as a clean round tunnel with flat openings.
- Built (scripts/02_build.py, 03_anim.py): Geometry Nodes sink/swell/seal rig (one rig drives skin, section and fat lobules),
  macro skin shader (pores, wave wrinkles, roughness breakup, random-walk SSS, inflamed halo), our gold stud with a teal-green
  cabochon, butterfly back with two scroll loops, peel cutaway (Manifold boolean every frame) with dermis/fat/vessels,
  inverted-hull yellow outlines (14 events, one per named word), 9 000 hair curves, aqua backdrop, AgX grade, camera path.
- Test stills: system works; fixing now: cut-box gap at the top of the section, boolean breakage on the sealed fold,
  blocked rear-3/4 camera (hair), framing too tight, outline glow strength, lobule density.
- Measured: 270x480 @16 spp = 21-40 s/frame (4 CPU cores). Preview 540x960 @30 fps (707 frames) is estimated at
  ~45-60 s/frame => ~9-11 h at full quality; the preview will use fewer samples to keep it to ~4-5 h.
- ETA: first full moving preview ~05:00 UTC; package + 2K upscale after the watch-through.
