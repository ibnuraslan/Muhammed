# LicensedIdentity v202: RENDER READY

Source: **build 30**, packed with every asset (670 MB). It opens with `--factory-startup`.
At f3169 it renders identically to the build that made the watched preview (mean |diff| 0.00/255).

## Get the film
```
cd blender/LicensedIdentity_v202 && ./join_blend.sh
# cats blend_parts/* -> LicensedIdentity_v202.blend and checks
# sha256 a33feebdf67978723c2cf1ad1cd18bb643bf2aa5c9a5fbde1842d744f28fc0ae
```

## Final render
Settings are saved in the file; see `SETTINGS.md` for the times measured here.
**Office frames need more than 15 GB of memory: use 32 GB+ nodes.**

## Preview-spec range render (local)
```
./render_range.sh START END      # -> segments/seg_START_END.mkv (odd frames, 540x960, same look as the watched preview)
```
- Renders one set per process, in 24-frame chunks.
- Retries missing frames (3 passes).
- For the office ranges, set `LI_PERSIST=0`: memory then stays at ~10 GB.

## What is new vs v201
See README.md, "What changed from v201": five shots fixed after the director review and the limb check.
