# PoolDrainTrap_v002: credits

## 3D models (Sketchfab, CC BY 4.0, via the Objaverse mirror)

| Asset | Title | Author | Licence | Source |
|---|---|---|---|---|
| ambulance | Shvan '92 Ambulance - Low Poly model | Daniel Zhabotinsky | CC BY 4.0 | https://sketchfab.com/3d-models/2856dd3c61f940909dced9a5c0379484 |
| pool-house clock | Wall Clock | FelipeMSX | CC BY 4.0 | https://sketchfab.com/3d-models/2e964ac0242e4b1789adfd9549c653dc |
| lifeguard chair | Lifeguard Chair | CadmiumCoffee | CC BY 4.0 | https://sketchfab.com/3d-models/6d73bf37eb734ba69ea3d10298280c07 |
| loungers | Sun lounger 3D | rodestrela | CC BY 4.0 | https://sketchfab.com/3d-models/974e74f55bbd4dc9a85c4a48fc987a18 |
| palms | Palm Tree | Surya | CC BY 4.0 | https://sketchfab.com/3d-models/b9922dd105ee4536b9ca983c26f58e66 |
| swim rings | Inflatable ring | Sebastian Webster | CC BY 4.0 | https://sketchfab.com/3d-models/e27df4cbd35c4666b4690b58e1a3dad6 |
| umbrellas | Beach umbrella | damien59492 | CC BY 4.0 | https://sketchfab.com/3d-models/bc2b553cf87142ada6a721e73d3d96b8 |

Edits:
- Every model is rescaled and re-materialed.
- The ambulance livery is cleaned: every word, number and emblem is removed, the red stripes are kept, and the plates and badges are plain.
- The clock has new keyed hands.

### Ready-to-paste credit lines (video description)
```
3D models (CC BY 4.0, sketchfab.com):
"Shvan '92 Ambulance - Low Poly model" by Daniel Zhabotinsky
"Wall Clock" by FelipeMSX
"Lifeguard Chair" by CadmiumCoffee
"Sun lounger 3D" by rodestrela
"Palm Tree" by Surya
"Inflatable ring" by Sebastian Webster
"Beach umbrella" by damien59492
```

## Sky (CC0)
"Kloofendal 48d Partly Cloudy (Pure Sky)" HDRI by Greg Zaal and Jarod Guest, Poly Haven (polyhaven.com), CC0.

## Characters and clothes (CC0)
MPFB / MakeHuman characters, hair, eyebrows, expression units and garments, CC0, MakeHuman community (makehumancommunity.org):
- garments: female_casualsuit01, female_casualsuit02, male_casualsuit01, male_casualsuit04, shoes01–03
- hair: short01, short02, short04, bob02, ponytail01

The garment textures are recoloured, and the MakeHuman prints are removed (`scripts/00_textures.py`).

## Sound
The SFX bed (`review/sfx_mix.wav`) is synthesised in `scripts/04_sfx.py` with numpy, with no samples and no music. It is original work and is released CC0. The voiceover is the client's recording.

## Everything else
These are modelled procedurally in `scripts/01_build.py` and `scripts/02_animate.py`:
- the lazy river, the drain, collar and grate, the pool house and deck, the towel kiosk with the DA KRAS FILMS sign
- the stretcher, the oxygen mask, the goggles
- the hospital (facade, red-cross emblem, doors, lobby)
- the water, the caustics, the bubbles and the spray

Logo: `blender/assets/brand/` (DA KRAS FILMS).
