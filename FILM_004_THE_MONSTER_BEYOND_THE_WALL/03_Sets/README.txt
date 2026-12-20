VEYR - THE MONSTER BEYOND THE WALL - 03_Sets

town_gate.py   Scenes 01-03 set: 40 m imperial wall + great gatehouse (3 receding arches, passage, Tripo gate leaves,
               relief, bronze crest, machinery gallery, statues, roof pavilions, towers), public square with the
               sentencing dais + ceremonial bell + security barrier, stalls, crowd, Rowan's timber-framed street,
               stable/supply yard (scene 03), wagon-interior pocket (shot 190), road + forest + mountains beyond.
               Cameras CAM_010..CAM_200 = shotlist.py ids for scenes 01-03; each camera renders at its own frame so
               per-shot props/characters (objects with a "shots" list) and the gate angle are keyed per shot.
setkit.py      Library: Batch/Bank linear meshes, stylised PBR materials from CC0 scans (box-projected, no UVs),
               arch/crest builders, prop + character instancing (pose variants), cameras.
run.sh         Headless launcher (Blender 5.2, Vulkan on lavapipe so Cycles/compositor work without a GPU).

    FILM_004_THE_MONSTER_BEYOND_THE_WALL/03_Sets/run.sh FILM_004_THE_MONSTER_BEYOND_THE_WALL/03_Sets/town_gate.py \
        -- render all [--pct 100] [--samples 64] [--nosave] [--nochars] [--out DIR]
    -> review/sets/town_gate_<shot>.png ; 03_Sets/town_gate.blend (gitignored)

Scale: wall 40 m (director), gatehouse 46 m + pavilion, towers 56 m, passage 11 m x 18 m, gate leaves 5.4 x 16.8 m,
statues 23 m, Rowan 1.50 m, Elara 1.65 m, Varen 1.85 m, guards 1.75-1.82 m, wagon 3.6 m tall, houses 3-5 floors.
Look: true stylised 3D, Cycles, AgX; no painterly filter. Compositor adds only depth haze from the mist pass.
Assets: props_tracked/ (Tripo GLBs, tracked), props/ raw/ tex/ assets_dl/ (gitignored). Credits: CREDITS.txt.
