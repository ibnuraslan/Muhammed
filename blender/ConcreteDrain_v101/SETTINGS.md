# ConcreteDrain_v101: render sheet

Read back from `ConcreteDrain_v101_60fps.blend` (Blender 5.2.2). **Status: PREVIEW ONLY** (client: tonight's deliverable is the
watched 540×960/30 fps preview; no full-quality render was made).

| Item | Value |
|---|---|
| File | `ConcreteDrain_v101_60fps.blend`, 91 MB, compressed, md5 `a8fd65157da25d0e4946376410d15089`, plain git (no LFS). All images packed (≤1K JPEG/PNG, cast 2K). The watched preview was rendered from this exact file (frames 757–1429 from a revision differing only in off-range keys). |
| Engine | Cycles, CPU saved (GPU fine). 64 samples adaptive (0.05), OIDN, max bounces 8, caustics off, persistent data on |
| Resolution / fps | 1080 × 1920, 60 fps |
| Frame range | **1–2515** (41.9 s = client VO 40.9 s + 1 s tail) |
| Camera | `CAM`, one camera; hard cuts at 197, 373, 1500; swarm wipe at 2048 (clip start keyed 0.33 m for 1985–2047) |
| Colour | AgX, look "AgX - Punchy", exposure +0.6, display curve S-curve (0.25→0.10, 0.75→0.95). Style gate tested. Do not override. |
| Motion blur | Off (animated look) |
| Output | PNG RGB 8-bit to `//render/ConcreteDrain_v101_####.png` |
| Audio | VO strip from frame 1 (`//ConcreteDrain_v101_VO.mp3`). SFX for the preview are mixed outside Blender (`scripts/mix_audio.py`). |
| Sims / caches | None. Rain, swarm, pour, flow, flood are keyed meshes/instances (retime-safe). |
| Logo | Wheelbarrow tray (S1/S3), plate above the $/DAY counter, frames 2229–2515 |
