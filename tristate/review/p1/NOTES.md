# Tri-State Part 1: storyboard v3 (hub review)

v3 (hub notes): tarps/sheets are real cloth simulations over hidden human-length forms (head, shoulder, feet bumps,
folds to the ground), dark blue-grey plastic, weighted with stones, leaves on top (P1-04/05/11/12/12b, shed P1-28/29/39);
P1-32 white cargo van, sliding door open on a lined cargo bay with two closed bags inside, lit by the deputy's
flashlight; P1-24 EPA = grey multi-storey office miniature (window grids, canopy, parapet) with a yellow rim/door-glow
accent; every second shot has its own composition and caption (P1-34b removed, P1-34 extended); P1-33/34 lit (box,
tag, investigators readable).


v2 (hub notes): exposure lifted (cinematic frames mean luma 29-31, explainers ~42); second angles are new shots
(P1-09b tank POV, P1-12b ground-level tarp edge, P1-24b badge macro, P1-34b cuff macro, P1-38b flue cap, P1-39b tag row,
P1-44b flood light + tech); detailed hand-modelled vehicles (funeral coach with landau bar + curtains, cargo van,
police sedan with light bar, bobtail with a real hose reel + nozzle + meter); plain steel flue with rain cap and guy
wires; white frame tents with rafters, valance, rolled walls, guy lines + a ribbed reefer trailer; relief map
(AWS Terrain Tiles + US Census state borders, Georgia amber, Noble pin, Chattanooga dot); EPA explainer = detailed
office-block miniature + desk phone + six-point badge; clean search grid; tarps weighted with stones/branches and
covered in leaves; dark interiors keyed; P1-08 natural knock. 0 clipping on every frame.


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
- Vehicles are hand-modelled (no Sketchfab token); P1-32 van front still reads a little simple.
- Person cards are EMPTY "PHOTO NEEDED" slots (real photos only): see tristate/PHOTO_SLOTS.md.
