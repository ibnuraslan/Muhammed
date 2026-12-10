# B05 LoveCanal v005: The Love Canal Disaster, animated restyle (director round 1 on v004)

**Status: AWAITING DIRECTOR REVIEW.** Do not submit a paid render before the director signs off.

v005 finishes the director's notes on v004 (`../LoveCanal_v004/` stays untouched; see its README for the full restyle and the people added to every shot).

- **Format:** vertical, 1080×1920, 60 fps, Cycles, frames **1–1966**.
- **Sound and timing:** the client VO (`LoveCanal_v005_VO.mp3`) is unchanged. No warp above 1.3×.
- **Camera:** one camera (`Camera`) with v003's hard cuts. No whips or flashes.
- **Cast:** MPFB humans in real MakeHuman garments.

## Render check: PASS
Checked on the exact delivered file, `LoveCanal_v005_60fps.blend` (md5 `ffcafc78c018d319264ad8e5597e477e`, 87 MB):
- **Opens clean:** opens with `--factory-startup -b`, no missing images, no linked libraries, VO strip present, everything packed.
- **Output settings:** 1080×1920 at 100 %, 60 fps, range 1–1966, camera `Camera`, PNG to `//render/LoveCanal_v005_`.
- **Test renders:** full-resolution, 4 CPU threads, cold start, 16 spp with adaptive threshold 0.1 plus OIDN. None are black, empty or pink.
- **Texture check CLEAN:** every frame below was inspected, and every texture is on the right object.

| frame | shot | time |
|---|---|---|
| 1 | S1 street, bike | 43.2 s |
| 376 | S4 father close-up | **74.6 s (worst)** |
| 700 | S7 cut-away push-in | 38.2 s |
| 983 | S10 dump | 31.1 s |
| 1430 | S16 basement | 60.6 s |
| 1660 | S19 logo truck | 40.9 s |
| 1875 | S22 hospital | 56.9 s |
| 1966 | S22 last frame | 56.4 s |

**Worst frame time: 74.6 s** (frame 376), within the 120 s budget. The renders are in `review/render_check/`.

## Director notes on v004 → v005
1. **Finger scan: 0 on-screen faults.** `review/finger_scan.json` was taken **every frame** (1–1966) on the final animation. It has 3,938 contact samples, **0 on screen** inside a surface and **0 on screen** in the 3–6 mm band, so every touching fingertip on screen sits 0–3 mm above its surface.
   - **S1 bike grips:** each finger is curled to the bar radius.
   - **S6 neighbour's hand:** the "house" contact was a false hit on a hidden template object, `LIB_house0`, in the render-disabled `LIB` collection. The scan now skips render-disabled collections.
   - **S16 father's fingers:** settle on his trousers at 0.5–2.8 mm.
   - **Also fixed:** the S7 neighbour's dress, the S9 glove on the drum, and the dress and suit edges.
   - **Tools:**
     - `scripts/12_finger_fix.py` moves the hand: the IK target snaps to the real wrist, then searches for the smallest clearing offset. Prop contacts are kept touching, and every frame is verified.
     - `scripts/23_finger_curl.py` bends each finger by up to ±40° to put its tip in the 0.5–2.8 mm band, or clear of the surface, verifying every frame.
   - **Fault frames off screen:** fingers inside loose garments on parked or overrunning characters. These are not rendered.
2. **S19 logo held at least 1.5 s.**
   - `scripts/22_logo_hold.py` applies one continuous time map to every action: S19 runs 1608–1694 → **1608–1700** (×1.069) and S20 runs 1695–1784 → 1701–1784 (×0.933).
   - The VO is untouched, so S20's picture starts 6 frames (0.1 s) after its line.
   - The DA KRAS FILMS logo on the truck box reads for **93 frames (1.55 s)**, frames 1608–1700.
3. **S7 neighbour readable** (`scripts/20_s7.py`). The camera now pushes from the full cut-away wide to a medium-wide of the neighbour, who walks up to the front edge of the lawn. The cut face stays under her.

## Other checks
- **Person in frame** (`review/person_check.json`): the camera ray-tests each character's head, chest and pelvis every 3rd frame. The longest stretch without a visible person is **0 s**.
- **Moving preview:** `review/preview.mp4` is a preview of this exact package with the VO, every 5th frame at 270×480. `review/pages/p01–p08.jpg` hold all 394 frames, and all were watched.

## Rebuild
1. Start from `LoveCanal_v004/work/e5.blend` (v004's build).
2. Run the changes: `20_s7.py` → `22_logo_hold.py` → `23_finger_curl.py`.
3. Run the finger loop, `scripts/loop.sh` (local scan → `12_finger_fix.py` → `23_finger_curl.py`, verified per frame).
4. Run `15_render_opt.py`, then `../pipeline/package_for_farm.py`.
5. Run the checks: `finger_scan.py` (every frame), `person_check.py`, the preview, and `render_check.py`.
