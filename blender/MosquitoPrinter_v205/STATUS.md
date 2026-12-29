# MosquitoPrinter v205 status

Updated 2026-12-29 (UTC). **Done, waiting for director review.**

- Full preview render: 1110 / 1110 frames (540×960, 6 spp, 3 CPU workers, ~16 s/frame overall, ~5 h).
- Preview + 2K assembled. All 1110 frames watched (8 pages) and the ending checked at full preview size.
- style_check PASS 5/5. Limb check 0 hits (MAIN, WOMAN) on the packed file.
- Packaging bug found and fixed: package.py turned the credit PNG into JPEG, dropping its alpha, so the packed file rendered black under
  the credit at f2101+. Credit now kept as PNG. Packed file re-rendered with --factory-startup and matches the preview (diff 0.3–5.3 levels).
- Packed .blend 92.9 MB, frames 1–2220, 60 fps.
