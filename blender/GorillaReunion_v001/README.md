# GorillaReunion_v001 — C17 "The Gorilla Remembered Him After Five Years"

Status: IN BUILD / REVIEW — not delivered. No .blend pushed yet (pushed only after PASS and the client-VO retime).

- Timeline: blocked at 2.4 words/s (no client VO yet), 3180 frames @ 60 fps. See SETTINGS.md, beats.json.
- Build: `scripts/01_build_men.py` → `02_rig_gorilla.py` → `03_build_set.py` → `04_animate.py` → `04b_look_fixes.py` → `04c_contact_solve.py` → `05_camera_light.py` (QA: `scripts/contact_scan.py`) (assets: see CREDITS.md).
- Review: `review/scene_plan.md`, boards `review/blocking_board*.jpg`, preview `review/preview.mp4` (when pushed).

## SFX (`review/sfx_mix.wav`)
- SFX only, mono 48 kHz, full length, aligned to frame 1, peak -18 dBFS (about 12 dB under a normalised VO), no music.
- Sources: 100 % synthesised by `scripts/06_sfx.py` (numpy noise/oscillator synthesis). No third-party samples, so there's no licence or credit needed.
- Events: gallop thuds, leaf bursts, whooshes on the whips, footsteps on dirt, birds, a low heartbeat under the slow-motion charge, two soft gorilla grunts, and hug/grab thumps.
- Note: levels were checked with ffmpeg volumedetect. The mix hasn't been listened to by ear in this cloud session, so the director should listen.

## Render check
Pending (runs on the packed file after the VO retime).
