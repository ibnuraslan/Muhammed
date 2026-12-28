# C29 SmootBridge v205 (_v5): asset credits

## CC BY 4.0 (Sketchfab, downloaded via the Objaverse mirror). The credit line is required in the video description.
| Asset | Author | Source |
|---|---|---|
| Generic passenger car pack (traffic, recoloured) | Comrade1280 | https://sketchfab.com/3d-models/20f9af9b8a404d5cb022ac6fe87f21f5 |
| Art Deco Skyscraper (generic tower, re-skinned, scaled to 442.7 m) | BellePelouse | https://sketchfab.com/3d-models/2f776aa033604bfd8ef27023921c6bb8 |
| Low Poly Skyscrapers (skyline, re-skinned glass) | exleute | https://sketchfab.com/3d-models/4d51f4281a8649528569021411820d28 |
| BUILDINGS PACK 1 (riverside rows) | G. | https://sketchfab.com/3d-models/34141fb0cf2442ca97caa616a13b792b |
| Sailboat | JinnMx | https://sketchfab.com/3d-models/546a398c655943dab83d0d5356e44405 |
| Smartphone | Rafael Benites de Souza | https://sketchfab.com/3d-models/03c75adf5d9a426a9435d20cc76090be |
| Paint Bucket with Red Paint | Una.K.Carlstrøm | https://sketchfab.com/3d-models/447c8c13ff4d463793de744d4e3cc814 |
| Paint Brush | bogdanzloy20280 | https://sketchfab.com/3d-models/f74bfe01ca1e459b8c730a8881ea88bb |
| Tape measure | LisaGrint | https://sketchfab.com/3d-models/d1d1c4b27f5c45a29910830e268f7ee2 |
| A piece of chalk | luntikboy | https://sketchfab.com/3d-models/e9877cd684104676b2efe39608952bd1 |

On-screen credit line (client rule Dec 28: ONE small line, font 0.008×H, white 55 %, soft shadow, ~60 px from the bottom, over the final shot only, f2730–2820; `scripts/credit.py`). In the video it reads "CC BY 4.0, Sketchfab: …" with the same ten names. Description credit line:
"3D models (CC BY 4.0): Comrade1280, BellePelouse, exleute, G., JinnMx, Rafael Benites de Souza, Una.K.Carlstrøm, bogdanzloy20280, LisaGrint, luntikboy (Sketchfab)."

## CC0 (Poly Haven)
- Street Lamp 01 (Josh Dean); Asphalt 02, Concrete Floor 02 (Rob Tuytel); Plaster Brick Pattern, Metal Plate textures; Kloofendal 48d Partly
  Cloudy pure-sky HDRI (Greg Zaal, Jarod Guest), used for lighting only (the camera sees the client's #2CD3D9 → #B8D8E0 gradient).

## Studio-owned
- Cast: MAIN (Tripo 01a29ec3, rig from C27 FortyFruitTree_v201 + C32 hair/skin fix) as Oliver Smoot; YOUNG (Tripo 01a2a2e1, export
  01a2a2e3, fallback rig in `scripts/rig_young.py`) as students A and B (B recoloured).
- Phone UI and the map texture: generated in `scripts/make_ui.py` (v101), generic "Measure distance" app, no logos or real names.
- DA KRAS FILMS logo (`blender/assets/brand/`) on the paint-can label. Montserrat ExtraBold (OFL) for captions, curb paint and counters.

## SFX (preview mix): studio library `claude/sfx-library` + the v101 set, all CC0 1.0 (BigSoundBank, OpenGameArt), no attribution required
punch_pcm-thwack_003 (palm slaps), cloth_rustle-rustle_002/005, bodyfall_body-fall_002/004, step_jumping-on-concrete_001,
writing_chalk-on-bitumen_001, movement_brush-on-concrete_001, metal_tin-can_001, tools_workshop-workshop-ratchet_001 (tape),
pop_blip-select_001, pop_blip-ui_001, clock_audio-tick_001, paper_text-scroll_001 (phone UI), cheer_hand-clap_001 (palm dust),
swish_swosh_003/005, swish_qubodup-megaswosh_001, designed_riser_002, thud_bfh-hit_001, car_cars-passages_001,
traffic_street-and-roads_001 (bed, the visible traffic). Copies in `sfx/`, cue list in `scripts/mix_sfx.py`.
