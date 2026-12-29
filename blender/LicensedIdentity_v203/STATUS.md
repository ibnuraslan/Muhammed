# LicensedIdentity v203: STATUS

## Dec 28, director full audit + client rule (no logo/end card): all fixes in one version
| # | Audit item | v203 change |
|---|---|---|
| 1 | Distorted close-ups / eye ECUs | f_cam rule: every face close-up becomes a medium close-up at 50–65 mm (head to mid-chest), wall-safe pull-back; eye-only ECUs gone; expression shape keys capped (brows ≤0.55–0.6, mouth shapes ≤0.6) |
| 2 | MAIN off-model (light hair, pale face) | Hair albedo ×0.5 everywhere (near-black), ×0.2 in the apartment, where exposure drops 0.8 stop; all UI/ad/poster/licence portraits re-rendered with the dark hair |
| 3 | Rings | Every ring is now a thin neon outline framing the named item (app icon, phone avatar, ad tile, contract, pad, photo, laptop items), only while the VO names it. Rings on people (thief, rally) removed. The floating waveform is removed |
| 4 | Floating HUD pills | IDENTITY NOT RECOGNIZED / VERIFIED on a physical bezel screen mounted on the wall behind the character; THEO MARLOW is a status bar in the monitor UI |
| 5 | Flat graphics held too long | Bulletin/WANTED: ≤1 s inserts with the laptop bezel in frame, intercut with MAIN's reaction. Contract/permissions: 1–1.25 s inserts holding each tick, intercut with MAIN's face |
| 6 | Guard's rubbery arm | Drag shot widened to show the guards' bodies |
| 7 | Near-empty / blurred frames | Whip swing at the cuts halved (24° → 12°); every frame will be scanned for near-empty frames after the render |
| 8 | Ending logo + credits | DA KRAS FILMS logo deleted from the set; film ends on the new licensee being scanned, camera pushing in; ONE credit line (0.008×H, white 55 %, soft shadow, 60 px from the bottom) over the final shot |
| 9 | Audio | Peak −6.5 dBFS; looping beds removed |

Build 32 is running, then test frames, then the full re-render (~3057 preview frames, roughly 20 h CPU).

## Dec 29 00:40 UTC: build 37 final source, full re-render started
- Build pipeline (v203): `film.py` → `mcu_pass.py` → `slim.py`.
  - The medium close-up rule and the verdict screens run as a post-pass on the built film.
  - Inside film.py, hidden template meshes at the origin broke the wall check.
- 37 face framings re-shot as medium close-ups, 50–65 mm, 1.18–1.53 m. Where a wall blocked the pull-back, the camera swings ±30–90° around the face.
- IDENTITY NOT RECOGNIZED / VERIFIED: a physical door scanner screen above the thumb pad, in front of the wall slats. A short insert on it lands on each VO line. Floating wall/HUD attempts were dropped.
- Outlines fade in and out over 0.3 s (client highlight rule).
- Ending: the stranger's whole head stays in frame while the camera pushes in.
- Two edit bugs where a trailing comment swallowed code are fixed. One had dropped a guard's pose keys at f3906 since v202.
- Full render: 3057 preview frames, roughly 20 h CPU. Then: watch every frame at 4 fps against MASTER_CHECKLIST, scan for near-empty frames, mix, preview, 2K, package.
