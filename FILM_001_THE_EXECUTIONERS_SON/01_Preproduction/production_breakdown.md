# Film 001 — The Executioner's Son: production breakdown

Source of truth: `production_plan.pdf` (story, screenplay, 34-shot list, palette, lenses) and
`concept/aldric_tomas_concept.png` (concept art for our own Aldric and Tomas: silhouette, hair, beard,
costume layering, contrast between the two). All characters are original to this film.

## 0. Look bible (applies to everything)

- **Stylised, painted 3D, not realistic.** Real anatomy underneath (MPFB bodies), but graphic shapes on top:
  strong silhouettes, angular planes in faces, simplified detail, hair and beards as bold sculpted masses
  with a few clean strands, never realistic hair cards.
- **Shading:** painted cel shading (`lib/look.toon`): 2–3 hard-ish tone steps with brush-broken edges,
  coloured shadows (never grey), warm key / cool fill / rim light. No realistic skin textures, no pores.
- **Line:** thin dark ink lines on silhouettes and creases (Freestyle), painterly post (Kuwahara + bloom)
  via `lib/style.setup_look`.
- **Faces:** heavy readable brows, clear eyelids, defined nose bridge and lips; expressions must read at
  thumbnail size. Ageing/scars drawn as painted lines and shapes.
- **Cloth:** layered, thick, with big simple folds and worn edges; every costume has at least 3 layers.
- **Palette** (from plan): shadows #202932, stone #596673, skin #887968, royal gold #80633B,
  royal red #632E35, freedom #D5AE76. Cold world; warmth only in the king's clothes, torches, the ending.
- **Format: long-form YouTube video, landscape 1920×1080, 24 fps, 12–15 minutes.**
  Reels: 2–3 vertical (1080×1920) cut-downs of 45–60 s per video, made from the same scenes and assets
  (extra vertical cameras on the chosen moments; no extra asset generation). Reel scripts come from the user.
  Lenses: 24 establishing, 35 movement, 50 dialogue, 85 close-ups, 100 details.

## 1. Characters

Every character is built with `lib/mpfb_tools.build_human` (MPFB body + 163-bone rig with face, jaw, eye,
lid and finger bones) + `equip` (CC0 eyes, brows, lashes, teeth, tongue) + `lib/stylize` (painted
materials, `extract_region` to cut hair/beard shells from the shaped head so they fit exactly, `attach`
to bind props to bones). Each character lives in `02_Characters/<name>.py` with `build()` returning
`(body, rig)`, and must look right in `tools/char_sheet.py <name>` (portrait, front, side, 3/4).

### ALDRIC — the executioner (protagonist)
- **Read in one glance:** a huge, tired, kind man forced to do a terrible job. Wide triangular silhouette:
  massive shoulders and cloak, narrower legs.
- **Body:** 46, ~190 cm, very broad shoulders and chest, thick neck and forearms, big hands, slight stoop.
- **Face:** long rectangular face, heavy brow ridge, deep-set exhausted eyes with dark under-eyes,
  strong straight nose with a break, high hard cheekbones, downturned mouth, deep forehead and
  nasolabial lines. Scar cutting **through his left eyebrow** (a gap in the brow + a pale line).
- **Hair:** long, dark, greying at the temples, pulled back into a rough **topknot**; a few loose strands
  falling over the forehead and temples.
- **Beard:** full, thick, dark, **grey at the chin and jaw**, squared off, with a moustache joining it.
- **Costume (inside → out):** dark charcoal wool tunic (long sleeves) → heavy brown **leather apron/
  jerkin** with a buckled strap across the chest and shoulder → leather **bracers / cloth wraps** on the
  forearms → wide belt → dark trousers, worn boots → **deep wine-red wool hooded mantle** hanging off
  the shoulders (hood down), frayed hem.
- **Props:** executioner's axe (see Props), held low in the right hand.
- **Palette:** cloak #632E35 (desaturated, dark), leather #4A3326, tunic #23262B, skin warm tan.
- **Expressions needed:** neutral-weary, recognition/shock ("Father?"), grief holding back tears,
  resolve/defiance ("No."), tenderness ("Let's go home").

### TOMAS — the son
- **Read in one glance:** young, thin, terrified but brave; soft round shapes vs his father's blocks.
- **Body:** 19, ~174 cm, lean, narrow shoulders, long neck.
- **Face:** softer oval face, big expressive eyes, straight brows, small scar under the chin, bruise and
  graze on the left cheekbone, mud on the face.
- **Hair:** messy, thick, dark brown, falling over the forehead and ears.
- **Costume:** dirty, torn off-white **linen shirt** (open collar, loose sleeves) → rope belt → brown
  trousers, barefoot or rag-wrapped feet. **Wrists tied with rope** behind his back. Black cloth
  **prisoner hood** at the start of the film.
- **Palette:** linen #B8AC96 dirtied, trousers #4B3A2C, hood #1B1A1F.
- **Expressions:** fear, hope, love, closing his eyes ("I won't look at you, Father").

### KING VARRAN — antagonist
- 58, ~178 cm, thin, upright. Narrow pale face, sharp cheekbones, thin lips, cold heavy-lidded eyes,
  silver hair to the shoulders, thin golden crown. Black-and-gold layered robes with a fur-trimmed
  mantle, rings. Minimal gestures, smiles when others suffer.

### CAPTAIN IONA — royal guard commander
- 37, ~177 cm, athletic, perfect posture. Weathered face, short black hair, strong jaw. Dark steel plate
  over mail, burgundy cloak, helmet she removes in the climax.

### Extras (shared rigs, varied heads/costumes)
- 5 executioners (Aldric's costume with variations), 5 prisoners (Tomas costume variations),
  4–8 royal guards (Iona's armour, helmets on), 20–30 citizens (low-detail instances).

## 2. Environment — the royal execution courtyard (`03_Environments/courtyard.py`)
- Grey stone castle walls and a tall square **tower** with crenellations; arches.
- **Royal balcony** at the north end with stone balustrade, red-and-gold banners.
- Six **execution stations** in a row: wooden platform, block, sawdust; Aldric + Tomas at the third.
- Wet **cobblestones** (puddles, reflections), wooden crowd barriers on both sides, crowd behind.
- Huge **wooden gates** at the south end (open in the climax onto foggy sunrise).
- Torches and braziers on the walls, banners, a royal bell.
- Weather: early morning, light rain, fog layers for depth; cold blue-grey light, warm torches.
- Built procedurally (modular wall/arch/tower pieces) with painted materials; only what cameras see.

## 3. Props (`04_Props/props.py`)
- Executioner's **axe** (long ash handle wrapped in leather, broad bearded blade, nicked and wet;
  **maker's mark** decal slot on the blade for the studio logo later).
- Prisoner **hood** (black sack cloth, gathered at the neck; also a "removed" version in a hand).
- **Rope** wrist restraints; execution **block** with axe scars; platform; banners; torches; bell;
  crowd barriers; crown; guard spears.

## 4. Proof of concept — 12 seconds (shots A–D in the plan)
- A 0–3 s: extreme close-up of the axe, rain running down the blade.
- B 3–6 s: the hooded prisoner whispers "Father?"
- C 6–9 s: Aldric's expression changes; he reaches for the hood.
- D 9–12 s: the hood comes off — Tomas.
Voices: commercially licensed Piper voices (see `05_Audio`). Rendered only after everything is approved.

## 5. Work packages (parallel agents)
| Package | Owner | Output | Done when |
|---|---|---|---|
| WP1 Aldric | agent | `02_Characters/aldric.py` + costume | char sheet matches the Aldric spec and concept image (silhouette, topknot, grey-chin beard, cloak, apron, bracers) |
| WP2 Tomas | agent | `02_Characters/tomas.py` + costume, hood, rope | char sheet matches Tomas spec and concept image |
| WP3 Environment | agent | `03_Environments/courtyard.py` | establishing + two eye-level test stills read as a rainy castle courtyard with balcony, tower, stations, gates |
| WP4 Props | agent | `04_Props/props.py` | axe, hood, rope, block, banners, torches test stills |
| Integration | lead | PoC scene, lighting, cameras, voices | the 12 s animatic, then approval |
