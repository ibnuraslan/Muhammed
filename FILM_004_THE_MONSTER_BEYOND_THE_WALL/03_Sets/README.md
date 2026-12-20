# FILM_004 – 03_Sets: beyond the wall (scenes 04–08)

Sets for *The Monster Beyond the Wall* from the wall's exterior to the hidden settlement. Geography is in
`LAYOUT.txt`. Cameras come from `01_Preproduction/shotlist.py` (lens, id, framing notes); each build script
places them on its own set. Review stills go to `../review/sets/shot_<id>.jpg` at 1920x1080.

| script | set | shots |
|---|---|---|
| `build_valley.py` | wall exterior + gate, causeway, grassland, km-scale forest, mountains, the settlement's rock overhang | 210, 430, 470 |
| `build_forest_road.py` | the forest road: 50–62 m giants, ruins split by roots, broken paving | 220, 310, 440, 450, 460 |
| `build_monument.py` | the old monument clearing (tribute drop), convoy, the beast stepping out of the forest | 230–300 |
| `build_settlement.py` | the hidden settlement: arrival square, seated beast, elder's platform, towers, walkways, bell | 320–420 |
| `lib04.py` | shared library: materials, forest kit (giant/mid trees, ferns, canopy), props, characters, light, cameras, compositor | |

## Run (from this folder; one Blender at a time)

    python3 fetch_assets.py                # CC0 Poly Haven textures + HDRIs -> tex/ (gitignored)
    ./run.sh build_monument.py 230 240     # any subset of shot ids; no ids = every shot of that set
    SAMPLES=32 ./render_all.sh             # every still, all four sets
    PCT=50 SAMPLES=24 ./run.sh build_settlement.py   # quick half-size review pass
    ./run.sh build_valley.py --save        # also writes valley.blend (gitignored)

`run.sh` starts `/opt/bin/blender` with software Vulkan (lavapipe), which the compositor needs on this box.
Renders use Cycles on the CPU with OpenImageDenoise (~2–4 min per 1080p still at 32 samples). `VOL=0` turns off
the local volumes (sun shafts, alcove haze); `NOCOMP=1` turns off the compositor grade.

## Look

A true 3D stylised feature look (Arcane / Blue Eye Samurai): sculpted big shapes, hand-made leaf masses,
textured PBR surfaces with a painted colour hierarchy (value grouping, moss only on up-facing surfaces, large-scale
value break-up), designed light (sun-shaft key lights under the canopy, warm practicals against the cool forest),
aerial perspective from the mist pass, and a light grade (bloom, lift/gain, vignette) in the compositor.
There is no painterly filter (no Kuwahara) and no greybox.

## Assets

* Tripo hero props (`tripo_tasks.txt`): giant tree base, monument, tribute wagon, settlement tower + house, bell
  platform, boulder, root-split ruin, offering crates, canopy tree. Raw exports go to `raw/` (gitignored), are
  decoded with `npx @gltf-transform/cli copy`, then reduced into `props_tracked/` (`process_props.sh`: weld,
  simplify, 1K WebP textures, 1–3 MB each).
* Poly Haven CC0 textures and HDRIs (`fetch_assets.py`). Credits are in `CREDITS.txt`; there are no CC BY assets.
* Characters and the Hollow Beast are appended from `../02_Characters/final/`. A-pose arms are lowered
  automatically (`lib04.relax_arms`) so the review stills read; the beast uses its locked rest pose (crouched 23 m).

## Scale

The beast is crouched 23 m (rest pose) and about 30 m standing. Old giant trees (50–62 m) overtop it; young
stands (10–24 m) only reach part way up its body. The monument is 28 m, the wall 80 m, the gate leaves 25 m, the
wagon 7.5 m and Rowan 1.5 m.

## Known limits (v1)

* The beast cannot stand or reach yet (blocking rig, see `../review/REPORT_v4.txt`), so every shot uses the
  crouched rest pose. 310 shows it crouched among a young stand rather than at full height, and 280 places the
  carriage at its hand instead of in its grip.
* There are no deer, chickens, birds, smoke plumes or animated FX. Characters stand in a relaxed rest pose; they
  are there for scale and blocking only.
* 470 is the END frame of the crane move: the settlement under its rock overhang, and the beast in a canopy gap
  hidden by branches, as the script describes. The wall belongs to the start of that move and reads in 210.
