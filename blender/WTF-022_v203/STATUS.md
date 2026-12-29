# WTF-022_v203 build status

Source: WTF-022_v202 (kept untouched). Inputs: director full audit (7 items), client rules Dec 28 (no logo/end card/white
box/title card; neon-outline highlights only; one small credit line over the last 2 s; story order = VO),
`blender/briefs/MASTER_CHECKLIST.md` (branch claude/beautiful-ptolemy-c5vrcq).

## Build (Dec 29, morning UTC)
- `scripts/v203_fixes.py` on the packed v202 blend: 48 ring/panel/logo objects removed, neon rims added, ceiling-hung
  display, 3D 343 m/s, dipole field lines, tray retimed, MAIN acting in S9, camera rebuilt from `camera_v203.py`, credit
  compositor. Saved `WTF-022_v203_60fps.blend` (46 MB, packed).
- Test stills at 20 frames across the film checked; fixes made: compositor forced to CPU (GPU default crashed headless),
  field lines recoloured from white to cyan, chamber rim strengthened, R hand lifted out of the button housing (limb check
  re-run: 0 hits).
- SFX re-timed in `mix_sfx.py`; audio peak -6.0 dB, HF mean -42.1 dB.

## Render (10:22–13:12 UTC)
- Every preview frame (odd frames 1–2099 → 1050), 540×960, 8 spp + denoise, 2 workers × 2 threads, from the packed v203 file.

## Final checks (13:15 UTC)
- `final_preview.sh`: preview + 2K, 1050 frames, 35.000 s; audio peak -6.0 dB, mean -26.4 dB.
- Assembled preview watched start to finish (5 fps timestamped pages in `checks/`); 2K credit crop checked at 34.5 s.
- style_check PASS 5/5.
- Status: **ON HOLD** pending director re-review. Nothing sent to the client.
