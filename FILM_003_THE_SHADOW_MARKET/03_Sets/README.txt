VEYR — 03_Sets  (run everything from the repo's FILM_003 folder: blender -b -P 03_Sets/<script> -- <args>)

CURRENT / ACTIVE
  city_gen.py      Procedural city generator for the wide gorge shots (020/470/480), LOCKED layout in
                   01_Preproduction/CITY_DESIGN.txt. Built on FILM_001 lib (look.toon painted materials, masonry,
                   style.setup_look Kuwahara+bloom post). Building grammar: neoclassical blocks (plinth, string courses,
                   window bays, pilasters, cornice, attic, copper mansard), domes, lantern-crowned towers, palaces with
                   colonnade+pediment; Lower City tenements (pitched slate roofs, balconies, chimney stacks) stacked as
                   an urban hill up the cliff bases with walkways/stair towers; factories+chimneys; river; iron arch
                   bridge; gold train; airships; cable lifts; smoke volumes; mist.
                   Animated 6 s @ 12 fps (camera push, train, airships, lift cabins, smoke, mist, window/lantern flicker).
                     still:  -- still --pct 100 --ver v4   -> review/sets_final/city_ews_v4.png   (~1 min build + 1-2.5 min render)
                     anim:   SAMPLES=6 VTILE=16 ... -- anim  -> review/sets_final/_city_frames/ (then ffmpeg -> city_020_test.mp4)
                   Fast Batch (lists + from_pydata) replaces env_tools.Batch, which is O(n^2) past ~5k primitives.
                   Output .blend: city_gorge.blend (gitignored, regenerate).

EARLIER PASSES (kept for reference; superseded by director decisions)
  setlib.py        shared helpers (textured Poly Haven materials, window grid shader, fog boxes, GN rain/motes, prop import)
  build_sets.py    v1 primitive sets (apartment, bakery, bridge, shadow market, restaurant...) — greybox quality, rejected
  build_cities.py  Upper/Lower street v2 from Tripo HD hero assets — "toy/theme-park", rejected
  build_upper_v3.py  cliff-plateau Upper City (director concept v1) — superseded by gorge layout
  build_gorge.py   first gorge build with Tripo props — superseded by city_gen.py (too slow, not procedural)

ASSETS (gitignored: props/ tex/ assets_dl/ *.blend) — see CREDITS.txt
