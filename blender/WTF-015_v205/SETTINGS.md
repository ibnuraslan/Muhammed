# SETTINGS: WTF-015_v204_60fps.blend (RenderStreet)
- Frame range: **1-2791** @ **60 fps** (46.5 s: VO 0.00-44.51 s, then a 2 s live end card). Resolution 1080x1920, 100 %.
- Engine: Cycles, CPU/GPU any. Samples 96, adaptive threshold 0.03, OpenImageDenoise. Bounces 6 (diffuse 3, glossy 3, transparent 12).
- Motion blur OFF (hard cuts between sets; the camera is keyed per frame). Persistent data OFF. Colour: AgX, look "AgX - Punchy", exposure 0.
- Output: PNG RGB 8-bit to `//render/WTF015_####.png`.
- Everything is packed (textures, scan screens, logo decals, VO). No add-ons, no libraries; opens with factory startup (checked).
- The VO is in the sequencer (frame 1) for reference; the final audio (VO + SFX, peak -7 dBFS) is `WTF-015_v204_mix.wav`.
- Post: captions and the 2 s end card (logo + CC-BY credit line) are added in post (`scripts/captions.py` + `scripts/assemble_segments.sh`),
  exactly as in the preview MP4. Credits appear on the end card only.
- **Grade (post, required by the style gate):** apply `ffmpeg -vf "eq=saturation=1.5:contrast=1.28:brightness=-0.03"` to the rendered
  frames before captions (also in `scripts/grade.txt`; the preview and 2K have it).
- Logo reads (DA KRAS FILMS): book cover on the reading table f1-78, the car door f1194-1314, the end card f2665-2791 (post).
- Review fixes in v202 (after watching the preview): `scripts/review_patch1_car_camera.py` and `scripts/review_patch2_orb.py` were applied
  to the packed file (car leaves the set at f1315; office orb becomes a small spark f603-651; camera nudge f589-671). `film.py` carries the
  car and orb fixes; the small camera nudge exists only as patch 1.
- **v202 (director review fixes)**: `scripts/review_patch3_v202.py` applied once to the packed v201 file (which already had patches 1-2):
  MRI 30.4-34.9 s re-shot as four held shots with hard cuts (scan monitor seen in the room behind MAIN; scan close-up only
  34.2-34.9 s); recovery blanket starts at her hips (hands rest on her, nothing through the blanket/rail), raised fold over her feet,
  her body +3 cm; ending 44.4-46.5 s is a slow push-in on her and MAIN. `film.py` does not contain these v202 changes.
- **v203 (director review of v202)**: `scripts/review_patch4_v203.py` applied once to the packed v202 file: car 19.9-21.9 s now a
  tracking front-quarter shot through the passenger window with both characters seated in the cab (root/leg/IK keys only inside
  f1195-1314, MAIN's arm IK switched on only there, hands on the wheel; glass made see-through, black window backing
  `Cube.019_black_0` hidden); the recovery wave is removed (right hand stays resting); ending push-in 44.4-46.5 s strengthened.
  Pose snapshot before/after: identical outside f1195-1314 and the wave (f2599+). `film.py` does not contain v202/v203 changes.
- **v204 (director full audit + client rule Dec 28)**: applied to the packed v203 file, in order:
  `scripts/patch5_v204.py` (sections A-H: removals, voice glow, home armchair + book, office seated handover, balcony suitcases +
  hurry + address, hospital walk + corridor sign, MRI doctor SECOND, recovery under the blanket + hand hold; helpers in
  `scripts/v204_lib.py`), then the size passes `scripts/slim_v204.py`, `slim2`..`slim6` (package < 95 MB plain git: SECOND
  decimated + 1K maps, prop/shoe/trouser decimation, dedupe, leftovers deleted), then `scripts/patch6_v204_end.py` (ending camera).
  Scan texture regenerated without the ring (`scripts/make_tex.py`). Captions: `scripts/captions.py` (no end card; one-line credit).
  `film.py` does not contain the v202-v204 changes. Saved with Blender compression on (smaller file, same scene).
