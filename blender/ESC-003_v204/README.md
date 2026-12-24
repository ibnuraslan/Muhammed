# ESC-003 v204: "Pour One Year of Human Urine Over Manhattan" (Da Kras Films, vertical scale explainer)

| File | What |
|---|---|
| `ESC-003_v204_60fps.blend` | RenderStreet package: 1080x1920, 60 fps, Cycles, **frames 1-4843**, all assets packed, VO strip at f19 |
| `ESC-003_v204_VO.mp3` | the client's VO (79.6 s), starts at film frame 19 (0.30 s pre-roll for the hook) |
| `ESC-003_v204_preview.mp4` | watched preview: 540x960, 30 fps, VO + SFX + captions + finishing LUT, then a 2 s CREDITS end card (82.7 s) |
| `ESC-003_v204_2K.mp4` | the same preview at 1440x2560 (lanczos + light sharpen), captions re-drawn at 2K |
| `grade/ESC-003_v204_finish.cube` | the finishing grade LUT (see SETTINGS.md) |
| `SETTINGS.md`, `CREDITS.md`, `TIMING.md`, `STATUS.md` | render settings, asset credits, VO timing, build log |
| `scripts/` | full rebuild: `set.py` -> `film.py` (+`film_devices.py`, `film_camera.py`) -> `retime_to_vo.py` with `anchors.json` -> `package.py` |

Story: MAIN (our main man) is the on-screen doer: on the Empire State roof in the yellow sea (hook, frame 1), rewind to a dry
34th St, he points at the drain, stamps the seal mat flat, stands on the 500 m wall, slaps START, watches the street flood from his
stoop, rides his boat up through day 1 / week / month / year, the phone + dive panels (75 m, 2:30), the 8 pools, the long rise to the
ESB crown, and ends standing on the roof surrounded by the sea. Non-graphic: nobody is shown urinating; the liquid is a stylised amber sea.

Logo: DA KRAS FILMS sign on the wall walkway (film f1420-1500, ~1.3 s sharp + approach) and the boat-tube decal (S7-S11, many seconds).
Rules applied: SEATING (boat seat: thighs on the tube, feet on the hull floor; checked front/side/3-4/top), NATURAL POSTURE (no kneeling:
he stands and stamps the mat), fewest hand contacts (flat palms only, no grips), SFX only from visible sources.

## v202 = v201 after the director's FAIL review (Dec 24)
Cloud-free aqua sky (#2CD3D9 edges, #B8D8E0 glow) for camera + reflections; near-empty frames reframed (0:10 subway, 0:21 aerial);
dive panel fully in frame; push-ins/orbits on the static stretches (0:40-0:51, 1:01-1:09, the ending); credits only on a 2 s end card;
audio peak -6.2 dBFS; client hook rule (frame 1 = a moving push-in on MAIN). Also: pools orbit re-staged (no pool walls filling the frame),
steeper wall approach. style_check: 5/5 with the finishing LUT.

## v203 = v202 after the director's second review ("close", Dec 24)
- Near-empty frames removed: "drains sewers" is now an over-the-shoulder shot of MAIN with the street and taxis; "drain tunnel / sewer outlet"
  stays on MAIN after the stomp; "taller than the / empire state building" frames the wall walkway from above with the Da Kras sign.
- Dive panel (0:52-1:03): the camera drifts across the panel, then cuts to MAIN's reaction and back; it is never static.
- S12 opens on MAIN in the boat. The roof transfer is framed on the mast.
- Ending: the camera pushes in to a close shot of MAIN (no pull-away). The 2 s credits card follows on MAIN's last frame.

## v204 = v203 after the director's third review ("close", Dec 24)
- No cyan outlines on the submerged cars (0:33.75) or on the survey pole / depth gauge (0:35.25): those three compositor rims are removed.
- Pools (1:03.5-1:09.75): the 8 pools now line up as an avenue behind MAIN. He is large in the foreground of the boat, three-quarter to camera,
  turns his head to the pools and reacts (eyes wide, jaw drop, surprise, resigned) while the counter runs to +20,000,000 L above them.
- Aerial (0:15.75-0:23.5): the camera stays on MAIN at the street for his reaction (looks around for the escape routes, hands to hips, determined).
  Then a fly-over of about 3 s over the sealed city (the orange seal discs still glow) to the rising wall. It comes in along the wall top
  (city, river and the 500 m label in frame) and lands on MAIN at the walkway in about 4 m. There are no frames of blank wall face and no top-down wall shot.
- SFX moved with the new camera (rise whoosh, walkway whoosh, a cloth rustle on the hands-to-hips).

## Render check (v204 packed file)
Same settings and checks as v201 (factory startup, no missing files, VO strip f19, frames 1-4843, 1080x1920 60 fps, CPU compositor).
The v201 full-res test frames (f1 292 s, f2422 620 s, f4843 248 s on a 4-core CPU) apply: v202/v203 only change the world shader, camera keys
and the pill/decal fixes. Preview frames (540x960, 2 spp) rendered from this exact packed file.
