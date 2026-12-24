# ESC-003 v201: "Pour One Year of Human Urine Over Manhattan" (Da Kras Films, vertical scale explainer)

| File | What |
|---|---|
| `ESC-003_v201_60fps.blend` | RenderStreet package: 1080x1920, 60 fps, Cycles, **frames 1-4843**, all assets packed, VO strip at f19 |
| `ESC-003_v201_VO.mp3` | the client's VO (79.6 s), starts at film frame 19 (0.30 s pre-roll for the hook) |
| `ESC-003_v201_preview.mp4` | watched preview: 540x960, 30 fps, VO + SFX + captions (+ CC-BY credit line 10 s-5 s before the end) |
| `ESC-003_v201_2K.mp4` | the same preview at 1440x2560 (lanczos + light sharpen), captions re-drawn at 2K |
| `segments/seg_*.mkv` | lossless (ffv1) 30 fps preview segments of the split render (LFS) |
| `SETTINGS.md`, `CREDITS.md`, `TIMING.md`, `STATUS.md` | render settings, asset credits, VO timing, build log |
| `scripts/` | full rebuild: `set.py` -> `film.py` (+`film_devices.py`, `film_camera.py`) -> `retime_to_vo.py` with `anchors.json` -> `package.py` |

Story: MAIN (our main man) is the on-screen doer: on the Empire State roof in the yellow sea (hook, frame 1), rewind to a dry
34th St, he points at the drain, stamps the seal mat flat, stands on the 500 m wall, slaps START, watches the street flood from his
stoop, rides his boat up through day 1 / week / month / year, the phone + dive panels (75 m, 2:30), the 8 pools, the long rise to the
ESB crown, and ends standing on the roof surrounded by the sea. Non-graphic: nobody is shown urinating; the liquid is a stylised amber sea.

Logo: DA KRAS FILMS sign on the wall walkway (film f1420-1500, ~1.3 s sharp + approach) and the boat-tube decal (S7-S11, many seconds).
Rules applied: SEATING (boat seat: thighs on the tube, feet on the hull floor; checked front/side/3-4/top), NATURAL POSTURE (no kneeling:
he stands and stamps the mat), fewest hand contacts (flat palms only, no grips), SFX only from visible sources.

## Render check: PASS (Dec 24 2026, 01:40 UTC, on the exact packed file)
- Opens with `blender --factory-startup -b ESC-003_v201_60fps.blend`: no missing images, no libraries, no driver/Python errors, scripts not needed.
- Scene camera FilmCam, 1080x1920 @ 100 %, 60 fps, frames 1-4843, PNG output `//render/ESC003_`, VO strip at f19 (packed).
- Full-resolution test frames (64 spp adaptive, OIDN, motion blur, compositor on CPU): f1, f2422, f4843 rendered clean
  (not black, not empty, no pink/missing textures). Measured on a 4-core CPU container: 292 s, 620 s, 248 s per frame
  (a GPU/many-core farm node is far faster; f2422 is the heaviest: the sea's transmission + volume close to the boat).
- The f2422 check caught a mirrored boat-logo decal (its back face seen across the boat). Fixed (one-sided decal) and the
  487 affected preview frames re-rendered before the final preview was assembled.
