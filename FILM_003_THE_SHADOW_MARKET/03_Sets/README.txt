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

INTERIORS (Shadow Market 130-240, apartment 250-290 / 500-550) - same painted pipeline as lower_market.py
  Render on this CPU box with the Vulkan backend (lavapipe), EGL is not available:
     export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json; unset VK_DRIVER_FILES
     blender -b --gpu-backend vulkan -P 03_Sets/shadow_market.py -- render 130,200 [--nosave]
     blender -b --gpu-backend vulkan -P 03_Sets/apartment.py -- render 250,260,550 [--nosave]
  cast_lib.py      shared: real cast from 02_Characters/final (appended once, posed variants by aimed limbs + world-axis
                   spine/neck rotations, pure matrix maths = ~0.7 s per pose), grim faces via the face-bone props
                   (sad + brows_down, no smile; Merchant keeps a thin half-smile), ghost shadows (real posed mesh with a
                   translucent dark/amber smoky material), storm jars (teal thick glass + amber swirling storm inside with
                   a ghost silhouetted against it), god-ray frustums, smoke ribbons, render_shots(show/hide per shot:
                   "!<shot>" lists objects hidden in that shot only).
  shadow_market.py vast vaulted cavern (40 x 78 m, vault crown 30 m), three tiers of jar shelving with gantries (near
                   boards: ~1300 instanced jars with real ghosts; the rest batched low-poly storm jars), queue of ~30 real
                   cast in hunched waiting poses along a rope line, Merchant's desk + jar rack, monumental extraction
                   machine (rings keyed 1-240) in front of a lit halo, extraction stations with seated customers and small
                   ghosts, LUMIERE JEWELLERS crates, skylight shafts in haze. Build ~1.5 min, EEVEE 40-115 s/frame.
  apartment.py     cramped top-floor room: candle (real shadow: Elias casts, Mara's instance does not until 500/550),
                   bread, two thin blankets on a floor mattress, peeling plaster (brick patches, flakes, damp), leak into a
                   tin, rain window with the gold Upper City far above. Build 1 s (+cast), EEVEE 25-40 s/frame.

EARLIER PASSES (kept for reference; superseded by director decisions)
  setlib.py        shared helpers (textured Poly Haven materials, window grid shader, fog boxes, GN rain/motes, prop import)
  build_sets.py    v1 primitive sets (apartment, bakery, bridge, shadow market, restaurant...) — greybox quality, rejected
  build_cities.py  Upper/Lower street v2 from Tripo HD hero assets — "toy/theme-park", rejected
  build_upper_v3.py  cliff-plateau Upper City (director concept v1) — superseded by gorge layout
  build_gorge.py   first gorge build with Tripo props — superseded by city_gen.py (too slow, not procedural)

ASSETS (gitignored: props/ tex/ assets_dl/ *.blend) — see CREDITS.txt
