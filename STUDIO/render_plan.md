# Render plan — 10 parallel sessions per film

## Setup (once per session)
1. Start a new cloud session on this repository (branch with the latest approved shots).
2. Run `FILM_xxx/tools/setup_mpfb.sh` and install the MakeHuman CC0 asset pack (see FILM README).
3. Check one test frame renders before starting the batch.

## Splitting the work
- The shot list is divided into **10 render batches of roughly equal frame counts** (`07_Shots/render_batches.json`,
  generated from the approved shot list). Session N renders batch N only.
- Each session writes frames to `08_Renders/batch_NN/<shot>/f_####.png` and is **resumable**: existing frames are
  skipped, so a restarted session continues where it stopped.
- Finished batches are uploaded/committed as image sequences (or compressed per shot) for assembly.

## Settings
- Final: 1920×1080, EEVEE, final samples, painted look on. Animation on twos (12 fps) unless a shot is marked 24 fps.
- Reels: vertical cameras on chosen moments rendered as a separate small batch (1080×1920).
- Estimate: 12–15 min film ≈ 1–2 days at 12 fps, 2–4.5 days at 24 fps on 10 CPU sessions.

## Assembly (one session)
1. Collect all batches, check for missing frames.
2. Assemble shots in order, add voices (ElevenLabs), music, sound effects, colour grade.
3. Upscale the landscape master to 4K with Real-ESRGAN, encode for YouTube.
4. Cut 2–3 vertical reels (45–60 s) from the reel batch.
