# SETTINGS: FIC-002_v202
- File: `FIC-002_v202_60fps.blend` (all textures packed), stored as `.part0` + `.part1` + `.sha256` (172.6 MB > GitHub's 100 MB limit):
  `cat FIC-002_v202_60fps.blend.part* > FIC-002_v202_60fps.blend && sha256sum -c FIC-002_v202_60fps.blend.sha256`. Scene `Scene`, camera `FilmCam` (one camera).
- Resolution 1080×1920 @ 100%, 60 fps, **frames 1–2781** (46.35 s: client VO 0–44.34 s + 2.0 s moving tail).
- Timed to the CLIENT VO (`FIC-002_v202_VO.mp3`, packed; strip in the sequencer from frame 1). Retimed from the provisional build
  with `scripts/FIC-002.anchors.json` (per-sentence anchors).
- The preview/2K append a 2 s credit end card after frame 2781 (director rule); the .blend renders the film only.
- Cycles: 64 samples max, adaptive threshold 0.04, OIDN (albedo + normal), bounces 6 / diffuse 3 / glossy 3 / transmission 6 /
  transparent 12, caustics off, persistent data on, simplify subdivision 2, motion blur 0.5 shutter.
- Colour: AgX, look Punchy, exposure 0.2; compositor: 11 outline devices (object index), fog glow, grade curve, saturation 1.10.
- Output: PNG RGB to `//render/FIC-002_####.png`.
- Logo (DA KRAS FILMS): menu cover f1–≈40 (VO-timed), receipt header ≈ f2400–2700 (VO-timed).
