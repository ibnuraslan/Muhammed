# SETTINGS: WTF-012_v202_60fps.blend (RenderStreet)
- Frame range: **1-2197** @ **60 fps** (36.6 s: VO 0.00-33.36 s, then the live 2 s end card). Resolution 1080x1920, 100 %.
- Engine: Cycles, CPU/GPU any. Samples 96, adaptive threshold 0.03, OpenImageDenoise. Bounces 6 (diffuse 3, glossy 3, transparent 12).
- Motion blur 0.5 shutter (start). Persistent data OFF. Colour: AgX, look "AgX - Punchy", exposure -0.45.
- Output: PNG RGB 8-bit to `//render/WTF012_####.png`.
- Everything is packed (textures, game atlas, VO). No add-ons, no libraries; opens with factory startup.
- The VO is in the sequencer (frame 1) for reference; the final audio (VO + SFX, peak -7 dBFS) is `WTF-012_v202_mix.wav`.
- Post: captions, the 200,000 counter, the eye/ear/hand icons and the 2 s CC-BY end card are added in post (`scripts/captions.py` +
  `scripts/assemble_segments.sh`), exactly as in the preview MP4.
- **Grade (post, required by the style gate):** apply `ffmpeg -vf "eq=saturation=1.5:contrast=1.28:brightness=-0.03"` to the rendered
  frames before captions (also in `scripts/grade.txt`; the preview and 2K have it). Ungraded frames score 2/5 on `style/style_check.py`,
  graded 4/5.
