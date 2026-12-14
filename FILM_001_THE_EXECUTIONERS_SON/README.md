# Film 001 — The Executioner's Son

Production project for the first film (plan: `01_Preproduction/production_plan.pdf`).

## Setup
- `tools/setup_mpfb.sh` downloads MPFB 2 (MakeHuman Plugin for Blender, GPL-3.0) into `.cache/`.
- MakeHuman system assets (CC0: skins, eyes, brows, lashes, hair, teeth, tongue, basic clothes) from
  `https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip`,
  unzipped into MPFB's user data folder.

## Characters
Built on MPFB human bodies (real anatomy, 163-bone rig with face/jaw/eye/finger bones), styled per the character bible.
- `02_Characters/aldric.py` — the executioner (46, ~190 cm).

Check a character: `python3 tools/char_sheet.py aldric OUTDIR` (portrait + front/side/three-quarter test stills).
