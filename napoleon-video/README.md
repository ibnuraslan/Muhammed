# What Happened to Napoleon's Soldiers After Waterloo?

Cel-shaded 2D/3D history documentary (9 min 59 s, 720p), built with `toolkit/`.

- `napoleon.mp4` – 720p, CRF 24 (66 MB)
- `thumbnail.jpg` – 1280×720
- `title.txt` – title options, description, chapters, sources
- `src/` – narration script and VO builder (bm_fable, en-gb), timeline, character/prop library (`nap.js`), sets (`napsets.js`, `napbuild.js`), maps and documents (`napmaps.js`), shot helpers (`napfx.js`), section files `nx1.js`–`nx5.js` (135 cues), audio mix (`mix_nap.py`), thumbnail script and review helpers.

To rebuild: copy `src/*.js` and `tl_nap.json` into a copy of `toolkit/three/`, then run `node cap3.js <1-5> ../out 4 all` per section (the URL in `cap3.js` already points at `tl_nap.json` with prefix `nx`).
