# LincolnAssassination_v004: render settings

- File: `LincolnAssassination_v004_60fps.blend` (all textures and the VO packed, compressed, opens with `--factory-startup`).
- **Frame range: 1–1503** (25.05 s at 60 fps). Unchanged from v003: the client VO and every beat frame are the same (`beats.json`).
- Resolution 1080×1920, 100 %, 60 fps (fps_base 1.0).
- **One camera, `CAM_Film`** (scene camera, no timeline markers). It moves on one keyed path with two white flashes
  (≤ 0.22 s each, a white card in front of the lens) where the set changes: theatre → street at f893, street → barn at f1131.
- Engine Cycles (CPU or GPU): 24 samples max, adaptive threshold 0.05, OpenImageDenoise (albedo + normal), motion blur off.
  Light paths 6 / diffuse 3 / glossy 3 / transmission 6 / transparent 12 / volume 0, caustics off. Simplify: subdivision 1, textures ≤ 2048.
- Colour: AgX, look "AgX - Punchy". Exposure keyed per set (constant): theatre 0.3, street 0.9, barn 0.2 (as v003).
- Output: `//render/LincolnAssassination_v004_` PNG sequence (set your farm output). The VO is the sequencer strip at frame 1.
- No simulation caches, no drivers, no Python text blocks. The fire is keyed values; nothing reads Scene Time.
- The barn smoke volumes (BarnFireVol*) are switched off for render (they took a barn frame to 164 s); the flame cards and fire lights stay.
- Logo frames (DA KRAS FILMS): playbill banner on the theatre wall above the stage, f1–100, clear of the top hat;
  street poster beside the gallop, f975–1015 (both checked in the preview).
- Measured render times per test frame: see the "Render check" block in README.md.
