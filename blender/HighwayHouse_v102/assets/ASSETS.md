# HighwayHouse v102 asset library

File: `blender/HighwayHouse_v102/assets/assets_v102.blend`. Every asset is its own collection under the parent collection `ASSETS` (excluded from the view layer). Append or instance the collection you need.
Conventions: metres, transforms applied, origin of the main body at ground centre (z=0 = bottom of wheels/base), forward = +Y, textures packed. Wheels: objects named `<COLL>_wheel_<n>` (n=0 front-most, then by x), children of `<COLL>_body`, origin at the wheel centre; spin about their local X axis. Rolling forward (towards +Y) by a distance d means rotation_euler.x = -d / radius (negative).

| Collection | L x W x H (m) [Y x X x Z] | Forward | Moving parts (spin axis, radius m) | Tris | Notes |
|---|---|---|---|---|---|
| HOUSE | 15.47 x 19.5 x 8.64 | +Y | HOUSE_door | 41,962 | Front (porch, front door) faces +Y. HOUSE_door is a separate child object, origin on the hinge; rotation_euler.z = +100 deg swings it open into the hall. |
| CAR_SEDAN_A | 4.5 x 1.97 x 1.47 | +Y | CAR_SEDAN_A_wheel_0 (X, r=0.336); CAR_SEDAN_A_wheel_1 (X, r=0.336); CAR_SEDAN_A_wheel_2 (X, r=0.336); CAR_SEDAN_A_wheel_3 (X, r=0.336) | 24,918 |  |
| CAR_SEDAN_B | 4.5 x 1.87 x 1.49 | +Y | CAR_SEDAN_B_wheel_0 (X, r=0.359); CAR_SEDAN_B_wheel_1 (X, r=0.359); CAR_SEDAN_B_wheel_2 (X, r=0.359); CAR_SEDAN_B_wheel_3 (X, r=0.359) | 36,146 |  |
| CAR_SUV | 4.8 x 2.11 x 1.67 | +Y | CAR_SUV_wheel_0 (X, r=0.383); CAR_SUV_wheel_1 (X, r=0.383); CAR_SUV_wheel_2 (X, r=0.383); CAR_SUV_wheel_3 (X, r=0.383) | 8,022 |  |
| CAR_HATCH | 4.1 x 2.04 x 1.43 | +Y | CAR_HATCH_wheel_0 (X, r=0.322); CAR_HATCH_wheel_1 (X, r=0.322); CAR_HATCH_wheel_2 (X, r=0.322); CAR_HATCH_wheel_3 (X, r=0.322) | 17,156 |  |
| TRUCK | 16.5 x 3.13 x 5.07 | +Y | TRUCK_wheel_0 (X, r=0.552); TRUCK_wheel_1 (X, r=0.551); TRUCK_wheel_2 (X, r=0.55); TRUCK_wheel_3 (X, r=0.554); TRUCK_wheel_4 (X, r=0.551); TRUCK_wheel_5 (X, r=0.551); TRUCK_wheel_6 (X, r=0.55); TRUCK_wheel_7 (X, r=0.551); TRUCK_wheel_8 (X, r=0.557); TRUCK_wheel_9 (X, r=0.552) | 120,003 | Semi tractor + box trailer as one body (trailer not separate). DA KRAS FILMS logo planes TruckLogo1 / TruckLogo-1 on both trailer sides (children of TRUCK_body). Dual rear tyres are one wheel object per side per axle. |
| EXCAVATOR | 9.4 x 3.13 x 4.79 | +Y | EXCAVATOR_wheel_0 (X, r=0.312); EXCAVATOR_wheel_1 (X, r=0.293); EXCAVATOR_wheel_2 (X, r=0.312); EXCAVATOR_wheel_3 (X, r=0.293) | 124,731 | NEW model (replaces the v101 excavator, which had CAT/225 lettering cut into the mesh). Tracked; wheel objects are the 4 track idlers/sprockets only, the track belts are body and cannot scroll. Arm/bucket static (part of body), arm points +Y. |
| BULLDOZER | 6.0 x 4.01 x 3.31 | +Y | BULLDOZER_wheel_0 (X, r=0.382); BULLDOZER_wheel_1 (X, r=0.382); BULLDOZER_wheel_2 (X, r=0.354); BULLDOZER_wheel_3 (X, r=0.308); BULLDOZER_wheel_4 (X, r=0.308); BULLDOZER_wheel_5 (X, r=0.354); BULLDOZER_wheel_6 (X, r=0.417); BULLDOZER_wheel_7 (X, r=0.417) | 56,275 | Website lettering on the rear deck removed (faint seams remain, not readable). Tracked. Wheel objects are sprockets/idlers/rollers; the tracks are part of the body and cannot scroll. Blade static. Small "LL" emblem left on the cab sides (not a readable brand). |
| GRADER | 8.6 x 3.15 x 2.98 | +Y | GRADER_wheel_0 (X, r=0.657); GRADER_wheel_1 (X, r=0.657); GRADER_wheel_2 (X, r=0.657); GRADER_wheel_3 (X, r=0.657); GRADER_wheel_4 (X, r=0.657); GRADER_wheel_5 (X, r=0.657) | 51,683 | Motor grader, front axle +Y, cab over the rear tandem. Blade static. 6 wheels. |
| PAVER | 6.3 x 4.16 x 3.36 | +Y | - | 143,080 | Tracked asphalt paver (hopper at front +Y, screed at rear -Y). No separable wheels (tracks are body). Decimated from 456k to 143k tris. |
| ROLLER | 4.6 x 2.33 x 3.5 | +Y | ROLLER_wheel_0 (X, r=0.65); ROLLER_wheel_1 (X, r=0.65) | 16,693 | Tandem asphalt roller. Front and rear drums are wheel objects (spin about X). |
| CRANE | 13.36 x 3.16 x 4.85 | +Y | CRANE_wheel_0 (X, r=0.731); CRANE_wheel_1 (X, r=0.731); CRANE_wheel_2 (X, r=0.731); CRANE_wheel_3 (X, r=0.731); CRANE_wheel_4 (X, r=0.731); CRANE_wheel_5 (X, r=0.731); CRANE_wheel_6 (X, r=0.731); CRANE_wheel_7 (X, r=0.731); CRANE_hook, CRANE_cable | 35,361 | LYNX lettering covered. Truck crane, boom stowed over the cab pointing forward. CRANE_hook (origin at the top of the hook block) and CRANE_cable (thin cylinder, origin at its TOP, length = scale.z metres, hangs down -Z) are children of CRANE_body; to lower the hook move CRANE_hook down by d and set CRANE_cable.scale.z += d. |
| DUMP_TRUCK | 8.2 x 2.83 x 3.2 | +Y | DUMP_TRUCK_wheel_0 (X, r=0.544); DUMP_TRUCK_wheel_1 (X, r=0.544); DUMP_TRUCK_wheel_2 (X, r=0.544); DUMP_TRUCK_wheel_3 (X, r=0.544); DUMP_TRUCK_wheel_4 (X, r=0.544); DUMP_TRUCK_wheel_5 (X, r=0.544) | 22,144 | 6x4 tipper (SHACMAN lettering removed). Dump bed is part of the body (not separable). Known issue: the +X side wheels have no rim detail in the source model (plain black discs); film the -X side for close-ups. |
| WORKER | 0.45 x 1.7 x 2.71 | +Y | - | 7,180 | Rigged (armature WORKER_rig + skinned mesh), orange hi-vis overalls + helmet, holds a hammer. Action "WORKER_hammer" (frames 0-233, hammering loop) assigned to WORKER_rig, fake-user. Scaled so the ANIMATED figure is the right size: about 1.6 m tall in its crouched hammering pose (a standing adult of about 1.8 m). The rest-pose bind is oversized in the source (2.71 m), so always use it with the action and never in rest pose. Faces +Y, feet at z=0; the figure sits about 0.3 m towards +X of the origin while animating. |
| WORKER_B | 0.45 x 1.7 x 2.71 | +Y | - | 7,180 | Same rig/animation as WORKER with the overalls recoloured hi-vis yellow (texture edit), for a second crew member. Objects WORKER_B_rig / WORKER_B_mesh_0 / WORKER_B_mesh_1 (hammer); action WORKER_B_hammer. |
| TUNNEL_SECTION | 2.0 x 3.0 x 2.71 | +Y | - | 476 | Built here (no CC0/CC-BY precast box culvert found): outer 3.0 W x 2.6 H, 0.25 m walls/slabs, 2.0 m long along Y (open ends face +/-Y), 2 cm bevels, MAT_concrete (cube-projected UVs). TUNNEL_SECTION_lug = steel lifting lug on the roof centre (child; origin of body at ground centre). |
| KITCHEN_TABLE | 1.02 x 1.6 x 0.85 | +Y | - | 5,992 |  |
| CHAIR | 0.48 x 0.41 x 0.95 | +Y | - | 2,204 |  |
| CUPS | 1.07 x 0.96 x 0.27 | +Y | - | 40,616 | CUPS_mug_0 (red) and CUPS_mug_1 (teal) are separate mugs (9.5 cm tall), each with its origin at its own base centre and laid out in a row (move them freely); CUPS_dishes = v101 ceramic dish set (plates/bowls/cups, one object). |
| FRAME | 0.03 x 0.75 x 0.5 | +Y | - | 3,678 | Picture frame lies in the XZ plane (picture faces -Y / +Y). |
| BOX | 0.52 x 0.39 x 0.34 | +Y | - | 16,952 |  |
| BRIEFCASE | 0.12 x 0.45 x 0.37 | +Y | - | 6,432 | Black hard briefcase, 0.45 m long along X, handle up. |
| TREE_A | 9.08 x 9.09 x 8.5 | +Y | - | 65,611 |  |
| TREE_B | 9.65 x 10.53 x 9.5 | +Y | - | 80,520 |  |
| FENCE | 0.02 x 2.4 x 1.05 | +Y | - | 1,532 | One 2.4 m picket fence panel along X. |
| MATERIALS | 0.0 x 0.0 x 0.0 | +Y | - | 2 | Hidden 1 m plane MATERIALS_holder carrying MAT_asphalt, MAT_concrete, MAT_grass, MAT_plaster (flat, no texture in v101), MAT_woodfloor (all fake-user, textures packed). |

## Clean-up done (no readable brands)

- CAT lettering removed from GRADER (decal faces repainted to the dark band colour, CATERPILLAR roof sign recoloured yellow). The v101 excavator was swapped for a clean model. LYNX lettering on CRANE covered with body-colour cards, purple trim recoloured dark grey. SHACMAN letters deleted from DUMP_TRUCK. Number plates blanked on CAR_SEDAN_B and CAR_SUV textures. STOP sticker and model-number text painted out on ROLLER, and its rusty texture cleaned to flat yellow. The only lettering left is DA KRAS FILMS on the TRUCK trailer.
- Materials: roughness >= 0.35, normal maps <= 0.25, saturation boosted about 25%, construction yellow = #F2B705 (linear 0.89, 0.47, 0.0).

## Wheel centres (world, asset at origin)

- **CAR_SEDAN_A**: CAR_SEDAN_A_wheel_0 (-0.765, 1.278, 0.336), CAR_SEDAN_A_wheel_1 (0.775, 1.278, 0.336), CAR_SEDAN_A_wheel_2 (-0.765, -1.283, 0.336), CAR_SEDAN_A_wheel_3 (0.775, -1.283, 0.336)
- **CAR_SEDAN_B**: CAR_SEDAN_B_wheel_0 (0.756, 1.283, 0.359), CAR_SEDAN_B_wheel_1 (-0.756, 1.283, 0.359), CAR_SEDAN_B_wheel_2 (0.756, -1.35, 0.359), CAR_SEDAN_B_wheel_3 (-0.756, -1.35, 0.359)
- **CAR_SUV**: CAR_SUV_wheel_0 (0.78, 1.502, 0.383), CAR_SUV_wheel_1 (-0.793, 1.502, 0.383), CAR_SUV_wheel_2 (0.78, -1.39, 0.383), CAR_SUV_wheel_3 (-0.793, -1.39, 0.383)
- **CAR_HATCH**: CAR_HATCH_wheel_0 (-0.789, 1.182, 0.322), CAR_HATCH_wheel_1 (0.789, 1.182, 0.322), CAR_HATCH_wheel_2 (-0.789, -1.396, 0.322), CAR_HATCH_wheel_3 (0.789, -1.396, 0.322)
- **TRUCK**: TRUCK_wheel_0 (-1.223, 6.77, 0.552), TRUCK_wheel_1 (1.231, 6.764, 0.552), TRUCK_wheel_2 (-1.201, 0.518, 0.552), TRUCK_wheel_3 (1.202, 0.516, 0.555), TRUCK_wheel_4 (1.201, -0.781, 0.554), TRUCK_wheel_5 (-1.201, -0.785, 0.551), TRUCK_wheel_6 (-1.2, -4.557, 0.55), TRUCK_wheel_7 (1.203, -4.557, 0.554), TRUCK_wheel_8 (-1.199, -5.819, 0.558), TRUCK_wheel_9 (1.203, -5.819, 0.555)
- **EXCAVATOR**: EXCAVATOR_wheel_0 (-1.182, -0.465, 0.369), EXCAVATOR_wheel_1 (1.182, -0.493, 0.388), EXCAVATOR_wheel_2 (-1.182, -3.805, 0.369), EXCAVATOR_wheel_3 (1.182, -3.882, 0.388)
- **BULLDOZER**: BULLDOZER_wheel_0 (-0.645, 2.097, 1.137), BULLDOZER_wheel_1 (0.645, 2.097, 1.137), BULLDOZER_wheel_2 (-0.907, 1.048, 0.567), BULLDOZER_wheel_3 (-0.557, 1.048, 0.567), BULLDOZER_wheel_4 (0.557, 1.048, 0.567), BULLDOZER_wheel_5 (0.907, 1.048, 0.567), BULLDOZER_wheel_6 (-0.903, -2.395, 0.638), BULLDOZER_wheel_7 (0.903, -2.395, 0.638)
- **GRADER**: GRADER_wheel_0 (-1.018, 3.591, 0.657), GRADER_wheel_1 (1.008, 3.591, 0.657), GRADER_wheel_2 (-1.018, -1.78, 0.657), GRADER_wheel_3 (1.008, -1.78, 0.657), GRADER_wheel_4 (-1.018, -3.172, 0.657), GRADER_wheel_5 (1.008, -3.172, 0.657)
- **ROLLER**: ROLLER_wheel_0 (0.0, 1.611, 0.65), ROLLER_wheel_1 (-0.0, -1.611, 0.65)
- **CRANE**: CRANE_wheel_0 (-0.96, 1.758, 0.731), CRANE_wheel_1 (1.159, 1.758, 0.731), CRANE_wheel_2 (-0.96, -0.021, 0.731), CRANE_wheel_3 (1.159, -0.021, 0.731), CRANE_wheel_4 (-0.96, -2.395, 0.731), CRANE_wheel_5 (1.159, -2.395, 0.731), CRANE_wheel_6 (-0.96, -4.172, 0.731), CRANE_wheel_7 (1.159, -4.172, 0.731)
- **DUMP_TRUCK**: DUMP_TRUCK_wheel_0 (-0.936, 2.552, 0.544), DUMP_TRUCK_wheel_1 (0.929, 2.552, 0.544), DUMP_TRUCK_wheel_2 (-0.775, -1.132, 0.544), DUMP_TRUCK_wheel_3 (0.756, -1.132, 0.544), DUMP_TRUCK_wheel_4 (-0.775, -2.455, 0.544), DUMP_TRUCK_wheel_5 (0.756, -2.455, 0.544)

## HOUSE details (for staging)

- Footprint 19.5 m (X) x 15.47 m (Y), height 8.64 m (roof ridge). Origin at ground centre of the whole model bbox (incl. porch steps and garage).
- Front faces **+Y**. Covered front porch with brick base and 4 columns along the front wall; garage wing on the -X side (2-car door facing +Y).
- **Porch floor height z = 0.646 m** (top of the brick porch slab; steps descend towards +Y).
- **Front door** (object `HOUSE_door`, glazed, opens inward): closed bbox min (4.019, 4.117, 0.646) max (4.905, 4.292, 3.039); door centre approx (4.46, 4.20, 1.85); facing +Y (step out of the door = +Y). Hinge at (4.91, 4.2, 0.646) (object origin). Open: rotation_euler.z = +100 deg. Door leaf height approx 2.39 m, width 0.88 m.
- Windows (glass centre xyz, size, sill height = bottom of glass), front (+Y) first:

| Glass object | Centre (x, y, z) | Size (x, y, z) | Sill z | Faces |
|---|---|---|---|---|
| Object_156 | (-6.1, 7.08, 4.63) | (0.52, 0.02, 0.81) | 4.23 | +Y |
| Object_62 | (-6.1, 7.08, 2.74) | (5.09, 0.01, 0.42) | 2.53 | +Y |
| Object_106 | (-1.43, 2.74, 2.1) | (1.16, 0.02, 1.15) | 1.53 | +Y |
| Object_132 | (0.72, 4.2, 2.1) | (0.72, 0.02, 2.01) | 1.09 | +Y |
| Object_136 | (2.55, 4.2, 2.1) | (0.72, 0.02, 2.01) | 1.09 | +Y |
| Object_140 | (6.38, 4.2, 2.1) | (0.72, 0.02, 2.01) | 1.09 | +Y |
| Object_144 | (8.24, 4.2, 2.1) | (0.72, 0.02, 2.01) | 1.09 | +Y |
| Object_124 | (-9.37, 2.39, 2.1) | (0.02, 0.72, 2.01) | 1.09 | -X |
| Object_128 | (-9.37, 5.34, 2.1) | (0.02, 0.72, 2.01) | 1.09 | -X |
| Object_152 | (-9.37, -5.23, 2.53) | (0.02, 0.52, 1.11) | 1.97 | -X |
| Object_120 | (-6.01, -6.4, 2.1) | (0.72, 0.02, 2.01) | 1.09 | -Y |
| Object_116 | (-3.54, -6.4, 2.1) | (0.72, 0.02, 2.01) | 1.09 | -Y |
| Object_148 | (-1.27, -5.23, 2.35) | (0.72, 0.02, 1.41) | 1.65 | -Y |
| Object_27 | (1.69, -4.59, 2.01) | (1.27, 0.02, 2.26) | 0.88 | -Y |
| Object_94 | (3.89, -4.59, 2.31) | (1.54, 0.02, 1.85) | 1.38 | -Y |
| Object_112 | (7.15, -6.4, 2.1) | (0.72, 0.02, 2.01) | 1.09 | -Y |

Note: windows on the +Y front wall at y=4.20 are the four tall porch windows (sill 1.09 m above ground = 0.45 m above the porch floor). Glass objects are joined into HOUSE_body; the positions above are measured before joining.

## Set dressing kit

File: `blender/HighwayHouse_v102/assets/assets_dress.blend`. Every asset is its own collection under the parent collection `DRESS` (excluded from the view layer); each holds one mesh object `<COLL>_body`. Same conventions as above: metres, transforms applied (location 0, scale 1), origin at ground centre (z=0 = base), front faces +Y, textures packed, materials restyled (roughness >= 0.45 on textured inputs / >= 0.5 on constants, normal maps <= 0.25, base-colour textures saturation x1.2). No readable text or logos. Contact sheet: `assets/assets_dress_sheet.jpg` (camera front-right, from +Y/+X).

| Collection | L x W x H (m) [Y x X x Z] | Tris | Notes |
|---|---|---|---|
| BUSH_A | 1.40 x 1.40 x 1.00 | 496 | Stylized dome shrub, layered light-green leaf cards. |
| BUSH_B | 1.64 x 1.57 x 1.00 | 988 | Round leafy shrub, darker green (pairs with BUSH_A for variety). |
| HEDGE | 0.85 x 2.54 x 1.23 | 3,072 | Built here (procedural): trimmed hedge segment 2.5 m long along X, rounded edges, lumpy displacement, MAT_hedge (procedural greens + light bump). Tile along X every ~2.45 m. |
| FLOWERBED | 0.88 x 2.00 x 0.70 | 5,188 | Brick planter 2.0 x 0.8 x 0.35 m (long along X) with 8 flower clumps (red/yellow/orange/blue) on the soil at z=0.30. |
| FLOWERS | 0.50 x 0.49 x 0.40 | 644 | Single flower clump to scatter (CC0). |
| GRASS_TUFT | 0.30 x 0.24 x 0.30 | 756 | Stylized grass clump for scattering. |
| TREE_C | 4.48 x 4.52 x 11.00 | 5,627 | Pine/conifer, tall clean trunk, fairly sparse crown (alpha leaf cards). |
| TREE_D | 5.33 x 6.69 x 10.00 | 7,413 | Birch, white trunk, alpha leaf cards. |
| ROCK | 1.20 x 1.20 x 0.98 | 11,318 | Grey boulder. Scale freely (0.5-2x). |
| MAILBOX | 0.50 x 0.25 x 1.20 | 2,072 | Classic US mailbox on a wooden post; door faces +Y (put +Y towards the road), red flag on the +X side. Embossed "US Mail" on the door painted out (colour, roughness and normal map). |
| BENCH | 0.50 x 1.60 x 0.72 | 714 | Wooden park/garden bench, 1.6 m along X, seat faces +Y. |
| NEIGHBOR_HOUSE_A | 4.90 x 9.58 x 5.50 | 3,152 | Small single-storey house, grey-green siding, dark shingle roof, 9.6 m along X; front door + picture window face +Y. For 80-200 m distance. |
| NEIGHBOR_HOUSE_B | 11.43 x 8.47 x 8.50 | 26,875 | Two-storey blue farmhouse, white trim, covered porch + steps facing +Y. For 80-200 m distance. |
| BARN | 8.22 x 15.71 x 8.00 | 464 | Weathered wooden barn, 15.7 m along X, big doors on +Y and on the -X gable end. |
| CONE | 0.44 x 0.39 x 0.71 | 266 | Orange/white traffic cone with black base (texture a little scuffed). |
| BARRIER | 0.60 x 3.00 x 0.81 | 804 | Concrete jersey barrier, 3.0 m long along X. Line them up every 3.0 m. |
| SIGN_ROADWORK | 0.10 x 1.27 x 2.29 | 204 | Built here: orange diamond (0.9 m sides, centre 1.65 m) with black border and a worker-with-shovel pictogram, NO text, on a galvanised post. Face is +Y. |
| DIRT_PILE | 4.20 x 4.50 x 1.50 | 2,506 | Mound of earth (photoscan sand pile, tinted brown, roughness 0.9). |
| SITE_TRAILER | 2.47 x 6.00 x 2.45 | 5,197 | Grey/white site office container, 6 m along X, door + steps and windows on +Y. No text. |
| PORTABLE_TOILET | 1.22 x 1.22 x 2.30 | 216 | Blue portable site toilet, door faces +Y. Green sponsor-logo panel recoloured to the body blue. |

Skipped: GARDEN_FENCE (the existing FENCE in assets_v102.blend is already a white picket panel), PIPES/GRAVEL_PILE (the only usable gravel scan came in as a broken sliver; use DIRT_PILE scaled down + MAT_concrete/grey tint if gravel is needed).
