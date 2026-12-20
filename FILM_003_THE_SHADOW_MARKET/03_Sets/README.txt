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
                   v2 pass: arcaded ground floors, pedimented piano nobile + balconies, giant pilasters, avant-corps,
                   mansards with dormers + chimneys, 4 palaces (portico + colonnaded great dome), 4 clock/bell towers,
                   strata/buttressed cliffs + arcaded rim wall + vegetation, tenement balconies/laundry/stairs, sawtooth
                   factories, river glints/lamps, rigid airships, train on bridge for the whole clip.
                   Speed: only MoonKey casts shadows (area/rim shadows cost ~3 min/frame). Env: CAMZ/TGTZ camera,
                   NOFLICKER=1 (skip emission flicker), FRAMES=a-b. 1080p still: -- still --pct 200 --ver 1080_v2
                   v3 pass (director: "toy-like, not studio"): LOW camera on a Lower City roof terrace (CAM const) looking up the
                   gorge, foreground balustrade + shadow lantern (left); cliffs tower, urban hill = tall stacked tenement
                   facades + 45-75 m tenement towers; mega-train scaled 1.35x on a wider bridge moved closer (BY=300), viaduct
                   runs inland on both rims into arched iron terminal train sheds (train starts inside the left shed, never
                   pops out of a building); painted smoke ribbon cards (fire-lit base, sooty plumes rising past the rims)
                   replace the invisible smoke volumes; factory glass + forge point lights glow; river glints shrunk (they
                   were the stray bright rectangles); Kuwahara 3 (was 6) so far detail stops smearing; Upper City: 2 extra
                   palaces turned toward camera, more domes/towers/spires, rooftop statue rows, colonnaded fronts, varied
                   floor counts. Env: LENS (24), TGTZ (150).
                   Fast Batch (lists + from_pydata) replaces env_tools.Batch, which is O(n^2) past ~5k primitives.
                   Output .blend: city_gorge.blend (gitignored, regenerate).

  upper_street.py  Upper City close set v2 (shots 310 street / 460 restaurant square), dusk->night, street-level cams.
                   Facade grammar in upper_facades.py (real recessed windows with frames/mullions/glazing bars, reflective
                   glass, curtains and a warm/dim/dark room behind every window; shopfronts; balconies; pilasters; cornices;
                   mansards). Brass shadow-lantern posts with storm glass + baked Mara ghost, real cast crowd (LOD meshes,
                   instanced pose variants), steam carriages, banners, wet cobbles, per-shot frustum culling.
                     blender -b -P 03_Sets/upper_street.py -- all|310|460      (~85 s build, 310 ~2 min, 460 ~1.3 min)
  upper_insert.py  Shadow-lantern inserts 010 / 330 (ghost of a real posed cast mesh in a filigree brass lantern, teal bokeh).
                     blender -b -P 03_Sets/upper_insert.py -- both|010|330     (~40 s/frame)
  upper_pbr.py     PBR procedural set materials + real3d() (Kuwahara bypass, grade, fast GI). TOON=1 = old painted look.
  upper_lantern.py Lantern + ghost library (lathe/curve brass, storm + glass + ghost/aura materials, cast posing).
                   Report: review/sets_final/UPPER_STREET_REPORT.txt

EARLIER PASSES (kept for reference; superseded by director decisions)
  setlib.py        shared helpers (textured Poly Haven materials, window grid shader, fog boxes, GN rain/motes, prop import)
  build_sets.py    v1 primitive sets (apartment, bakery, bridge, shadow market, restaurant...) — greybox quality, rejected
  build_cities.py  Upper/Lower street v2 from Tripo HD hero assets — "toy/theme-park", rejected
  build_upper_v3.py  cliff-plateau Upper City (director concept v1) — superseded by gorge layout
  build_gorge.py   first gorge build with Tripo props — superseded by city_gen.py (too slow, not procedural)

ASSETS (gitignored: props/ tex/ assets_dl/ *.blend) — see CREDITS.txt
