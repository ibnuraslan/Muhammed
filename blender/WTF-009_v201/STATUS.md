# WTF-009_v201 "Tiny Robots That Swim Through Blood to Attack Clots": build status log
Branch `claude/wtf-009-v201`. Nothing has been sent to the client. No paid renders.

## 09:20 UTC Dec 24
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, the sheet brief and the batch3_nl cast brief (incl. SPLIT RENDERING).
- VO `blender/director/vo/WTF-009_VO.mp3` (commit 4edf328) transcribed with faster-whisper small.en: 94 words, 0.00–31.24 s,
  **matches the WTF_SCRIPTS.md text word for word**.
- Director plan: `blender/director/plans/WTF-009_PLAN.md` (audited, pass 2 PASS) + build deviations appended at its end.
- Built (`scripts/build.py` + `artery.py`; base = the WTF-005_v201 package for the lab set and the MAIN rig, rebuild ≈ 30 s):
  S1 lab hook (MAIN at the microscope, push-in) → S2 artery (cells streaming, needle injects 6 rice-shaped robots, fly to the clot,
  amber medicine stalls short of it, flow stops, gap dots) → S5 lab (MAIN turns the dial, the ring magnet on the vessel-model tube lights
  and spins) → S6 artery (rotating field rings, robots flip end-over-end along the wall, blood swirls, medicine streams to the clot, clot
  erodes and glows) → S7 lab (clot in the robot tube dissolves, "6×" tag, "1×" on the slow tube, MAIN laughs, camera keeps orbiting).
- Test sheets fixed: camera passing through cells (GN shrinks instances within ~2 units of the lens), clot buried under the cell pile
  (thin pile only), black seam on the cells, black coil before switch-on, field rings cutting through the robots (rings moved inward).
- Captions (client style), VO+SFX mix (51 visible-source cues, peak −6.4 dBFS), end card overlay ready.

## 10:20 UTC
- Proxy (270 px, every 8th frame) watched start to finish; fixes: S1 face visible from frame 1, S2 camera kept above the robots' drift,
  S5/S7 end framings keep MAIN's head, S6 camera off the wall (robots no longer pass the lens), field rings replaced by rotating cyan
  dash bands painted on the artery wall (no geometry near the lens or the robots), medicine deeper amber, bigger 6× tag, 1× moved off it.
- Limb check (arms/hands vs torso/head/legs, arm vs arm, hands vs bench/box/dial/tubes/ring, every 4th frame in frustum): 0 hits after
  two fixes (fingers over the control box edge in S5; right hand behind the clear tubes in S7 → now on the box top).
- Glass tubes re-shaded (they read as metal). Style gate with the per-shot grade in `scripts/assemble.sh`: PASS 4/5 (contrast 0.167 low).
- Final preview package md5 042c3ee81a91c2baeb642b9a967dc7a5 (27.6 MB, factory-startup OK, VO packed). RENDER_READY.md written.
- Split render: range 1 here (16 s lab / 21–30 s artery frames at 540×960; ETA 11:25), helper sessions started 10:13 for ranges
  2 (505–1007), 3 (1009–1511), 4 (1513–2014). S1 (f1–157) will be re-rendered here from the final package (glass change) and spliced.

## 10:55 UTC (hourly status)
- Range 1 (f1–503) here: frame 323/503, measured 16 s/frame (lab) and 24–28 s/frame (artery) at 540×960 → ETA 11:40, then S1
  (f1–157) re-render from the final package (~20 min, ETA 12:00).
- Helpers (started 10:13, rendering since ~10:22): ranges 2, 3, 4 → expected 12:00–12:20 at the same speed.
- Assembly dry-run on the proxy OK (grade, captions, end card overlay with logo + CC-BY line on the moving tail, VO+SFX mux).
- Then: concatenate, WATCH EVERY FRAME, fix ranges if needed, 2K, push.

## 12:20 UTC: preview done (T+3:25)
- All segments in and assembled: `WTF-009_v201_preview.mp4` (540×960, 30 fps, 33.57 s, 1007 frames; VO + SFX + captions + end card)
  and `WTF-009_v201_2K.mp4` (1440×2560, 51 MB).
- **Watched every frame** (contact pages of every preview frame for all 4 ranges + full-size zooms on the hands at the dial, on the box and at the tubes).
  Fixes found by watching: S7 head crop (f1735–1771, f1829–1895) → camera keys changed, f1701–1919 re-rendered and spliced; S1 re-rendered
  with the clear-glass tubes.
- Known and accepted, for the director's review: the six robots overlap each other for ~0.4 s right at the needle tip (f259–265, small);
  red cells that pass the lens shrink to a small dark dot for ~0.2 s (f1225–1239); the clot erosion at the end of S6 is mostly hidden behind
  the cell pile; the medicine "gap" before the clot reads through the pulsing gap dots more than through empty space; the lab
  bench fills the lower third of the S5/S7 frames.
- Checks: limb check 0 hits; style gate PASS 4/5 on the final preview (contrast 0.174 is the only low metric); audio peak −6.4 dBFS;
  SFX only for visible sources; credits only on the end card (moving footage under it, no static ending); logo on the control box.
- Package md5 b106cdb3dd240d7b79cd5a4c474a3e5e, render check PASS (README.md). Nothing sent to the client. No paid renders. Status: ON HOLD for director review.
