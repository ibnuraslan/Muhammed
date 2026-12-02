# Tri-State Part 1: storyboard v1 (hub review)

`contact_sheet.jpg` / `contact_sheet_small.jpg` (all 54 frames with VO, camera, action), `storyboard.pdf` (6 per page),
`frames/P1-xx.jpg` (1920x1080 with the post overlay laid on), `raw/` (clean 960x540 plates, no overlays).
Stills only, 960x540, 12 spp + OIDN. No animation rendered.

## What changed vs the rejected Romand board
- Real assets: Poly Haven CC0 scanned trees (decimated variants, instanced), furniture, props, PBR textures on every
  surface; buildings/vehicles modelled to real dimensions (no CC vehicle source reachable from here).
- People: MakeHuman CC0 bodies with real 2000s clothes and natural poses (Antwerp rig), restyled as faceless clay
  mannequins (egg heads, clay-tone garments). No symbolic stand-ins: explainers use real miniature mannequins/buildings.
- Every frame has a lit subject; depth fog (mist pass) layers exteriors; 0 clipping on every frame (BVH check), no
  crossed hands (checked), seated figures placed on ray-cast seat surfaces.
- No text in any render: date/tag/place/person/phrase/number/disclaimer are post layers (`tristate/graphics/ov.py`).
- Remains appear only as draped sheets/tarps, closed body bags, tags, boxes and containers.

## Self-review: known weak spots (will improve in the animation pass)
- P1-23 map is plain (state slabs + pin; labels are post). P1-05 sheet macro reads only as a covered shape.
- Vehicles (truck, hearse, van, patrol cars) are hand-modelled and still a little boxy up close.
- Person cards are EMPTY "PHOTO NEEDED" slots (real photos only): see tristate/PHOTO_SLOTS.md.
