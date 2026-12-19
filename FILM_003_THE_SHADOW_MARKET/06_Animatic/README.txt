FILM 003 animatic (picture only, greybox layout).  Run everything from the repo root.

  python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/characters.py        # once: decimate + rig chars -> cache/chars.blend
  python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/render_all.py --still -j 4   # quick layout stills (renders/stills)
  python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/render_all.py -j 2           # all shots (skips finished ones; --force, ids)
  python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/assemble.py          # captions, flashes, black -> review/animatic_v1.mp4 + contact

characters.py  11-bone quick rig per character, weights from body-region landmarks, named poses (aimed bones)
build_sets.py  LOWER / MARKET / APT / UPPER / BRIDGE / MATTE greybox sets
shots.py       one function per shot id (camera, cast, poses, foreground, 2D flat shadows)
common.py      render settings (EEVEE 1 sample, 640x360, 12 fps), materials, primitives, flat_shadow()
render_shot.py one shot per process; animated shots draw every 2nd frame (ANIMATIC_STEP=1 for full 12 fps)
preview_sheet.py / pose_test.py  review helpers (write to the scratch dir)
