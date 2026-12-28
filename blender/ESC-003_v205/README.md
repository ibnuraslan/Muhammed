# ESC-003 v205: "Pour One Year of Human Urine Over Manhattan" (Da Kras Films, vertical scale explainer)

| File | What |
|---|---|
| `ESC-003_v205_60fps.blend` | RenderStreet package: 1080x1920, 60 fps, Cycles, **frames 1-4843**, all assets packed, VO strip at f19 |
| `ESC-003_v205_VO.mp3` | the client's VO (79.6 s), starts at film frame 19 (0.30 s pre-roll for the hook) |
| `ESC-003_v205_preview.mp4` | watched preview: 540x960, 30 fps, VO + SFX + captions + finishing LUT, ends on the final shot of MAIN (80.7 s); one small CC-BY credit line over the last 2 s |
| `ESC-003_v205_2K.mp4` | the same preview at 1440x2560 (lanczos + light sharpen), captions re-drawn at 2K |
| `grade/ESC-003_v205_finish.cube` | the finishing grade LUT (see SETTINGS.md) |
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

## v205 = REWORK after the client rejected ESC-003 (Dec 28) + the director's full audit + MASTER_CHECKLIST
Shown the client's way (blender/director/reference/pee_crowd): huge crowds seen from BEHIND with thin yellow arc streams
(never anatomy), numbers as 3D objects in the world, the camera always moving.
- HOOK 0:00-0:01.75: a low push over the backs of a huge crowd on Manhattan's west waterfront, streams arcing ahead,
  the skyline beyond. Then a rise to the whole shore lined with people and a swoop into 34th St ("urinating into Manhattan every
  single day"). The film no longer opens on the ESB (it spoiled the ending).
- Crowd = the studio cast (Adam, Benny, Cole, Frank, Harold, Mia, Leo, the child), ~98,000 instances on the shore and
  ~185,000 on the wall top later. Rows are 2 m apart, so a stream never lands on the person in front. Built by scripts/crowd/ + scripts/crowd.py.
- 1:03-1:07 "everyone on Earth would have urinated another 20 million liters": the crowd stands along the top of the 500 m wall,
  the front row's streams falling into the sea, with a 3D "+20,000,000 L" sign counting in the air over the sea.
- 1:07-1:10 the 8 Olympic pools: the camera flies out over the wall to a row of 8 real Olympic pools (50 x 25 m, blue tiles, lane
  lines, lane ropes, starting blocks) on a lawn across the East River. They fill with yellow one by one, a 3D "8 OLYMPIC POOLS" sign
  stands beside them, then a cut back to the boat.
- The dive is in 3D (no phone or monitor panel): MAIN stands in the boat and puts on the mask (hands to his face); the tank and fins go on.
  He jumps, swims head-first down through the yellow to his garden window 75 m below, takes the phone from the inner sill and swims back
  up. He surfaces holding it up while a 3D 2:30 timer counts. 3D "1 m/s", "25 m", "50 m" and "75 m" hang in the liquid on the way down.
- "Say you forgot your phone inside your home at street level" is his THOUGHT: bubbles rise from his head to a cloud showing his
  street-level window with the phone glowing on the inner sill (neon outline).
- Real Empire State crown: the sea ends at the 86th-floor setbacks (z 323.6). MAIN stands on the tier-2 terrace with the stepped
  limestone crown, the fluted tower, the drum, the dome and the spire rising behind him. No flat deck block. The film ends on him, camera pushing in.
- No label pills (no "YEAR 1 · 75 m" etc.), no phone/dive/timer panels, no rings or circles, no dotted diagram lines, no glowing seal discs.
  Numbers are 3D signs in the world: 20 cm, 1.5 m, 6 m, 75 m (counting with the level), the dive markers, 2:30, +20,000,000 L,
  8 OLYMPIC POOLS, and YEAR 1 -> 5 riding beside the boat.
- Highlights only as the subject's own neon outline while the VO names it (0.3 s fades): drains, sewers, subway tunnels, the wall,
  the ESB, buses, traffic lights, the ESB top.
- No logos in the scene: the DA KRAS FILMS billboard on the wall and the print on the boat are gone (plain grey boat).
- Director audit: at 0:07.5 he bends at the waist (no squat). At 0:13-0:18 there's no frozen hold: he points to the tunnel, the outlet and
  everywhere while the camera orbits. The wall aerial is ~1.5 s (the wall rises faster). At 0:46-0:51 he leans over the side and watches
  the level climb. MAIN's hair is near-black in every shot.
- No end card, no CREDITS box: the film ends on its final action shot (80.7 s). One small CC-BY line (0.008 x H, white at 55%, soft shadow,
  60 px at 1920 above the bottom) over the last 2 s.
- SFX follow the new picture (crowd streams, splashes in/out, the pools filling). Peak -6.2 dB, 4 kHz high-pass mean -42 dB.

## Render check (v205 packed file)
Same settings and checks as v201 (factory startup, no missing files, VO strip f19, frames 1-4843, 1080x1920 60 fps, CPU compositor).
The v201 full-res test frames (f1 292 s, f2422 620 s, f4843 248 s on a 4-core CPU) apply: v202/v203 only change the world shader, camera keys
and the pill/decal fixes. Preview frames (540x960, 2 spp) rendered from this exact packed file.
