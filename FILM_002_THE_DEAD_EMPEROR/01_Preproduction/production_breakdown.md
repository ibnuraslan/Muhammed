# Film 002 — THE DEAD EMPEROR: production breakdown

Source: the user's screenplay "The Dead Emperor" (medieval political thriller, original world, no magic).
Dialogue lines may still change; structure, characters and locations are locked enough to build.

## 0. Format and look
- **Master: landscape 1920×1080, 24 fps, 14–15 min.** Upscaled to 4K for YouTube. 2–3 vertical reels (45–60 s)
  cut from the same scenes with extra 9:16 cameras.
- **Style:** mature, stylized 3D animation with painted textures — real adult anatomy and proportions, sculpted
  angular faces, readable expressions, painted cel shading with coloured shadows, thin ink lines, painterly finish
  (lib/look + lib/style). Not cartoon, not photoreal.
- **Faces must stay readable in dim scenes:** every close-up gets a key + rim on the face.
- **Architecture:** monumental Roman proportions + austere medieval stone + Byzantine imperial details. Discipline,
  wealth, authority, intimidation. No fairy-tale castles, no clutter.
- **Per-environment palettes** (no single orange grade):

| Env | Palette | Light |
|---|---|---|
| Throne room | neutral stone, burgundy, restrained gold | tall windows, hard daylight shafts, dust |
| Prince's study | warm brown, soft amber | firelight |
| Corridors (public / service) | pale stone + gold / damp grey | daylight through arches / lantern |
| Erwin's chamber | dark curtains, linen white, dim | blocked daylight slits, candle |
| Aldric's residence | worn wood, ash grey, ember | fireplace |
| Underground prison | desaturated blue-grey | lantern, cold spill |
| Lower Quarter | muted earth tones | dusty daylight |
| Execution square | stone, banners, overcast | flat morning light, smoke later |

## 1. Characters
Scale is fixed in Blender (Aldric 213 cm is the tallest; everyone else 175–188 cm).

| Character | Source | Credits |
|---|---|---|
| Emperor Kaelen (29) | Tripo | ~65 |
| Aldric (52, 213 cm) | Tripo | ~65 |
| Adrian (38) | Tripo | ~65 |
| Emperor Erwin (64) | Tripo | ~65 |
| Princess Seraphine (26) | Tripo | ~65 |
| Tomas (24) | Tripo | ~65 |
| Garran (61, Erwin lookalike) | **Erwin's model**, re-dressed (prison rags, grime, unkempt hair/beard) — no generation | 0 |
| Imperial guard (+ old-guard variant) | Tripo, 1 model, recoloured for the old imperial guard | ~65 |
| Envoy, veteran, archivist, messenger, soldier, councillors, citizens, servants | MPFB bodies + Blender costumes, or free CC0/CC BY | 0 |
| **Total** | 7 generations | **≈455** |

After generation (no credits): full body rig with clean deformation, face rig (jaw, lips, lids, eyes, brows),
expression + viseme shapes, hand rigs; mocap body animation (CMU) + voice-driven lip-sync.

## 2. Environments (built in Blender + free CC0/CC BY assets; no Tripo unless a hero piece is impossible)
ENV-01 throne room (hero set: scenes 1, 2, 10, 11, 12) · ENV-02 prince's study (+ wardrobe hiding a passage) ·
ENV-03 corridors (public + concealed service passages) · ENV-04 Erwin's chamber · ENV-05 Aldric's residence ·
ENV-06 underground prison (two timelines) · ENV-07 Lower Quarter (+ Erwin & commander monument) ·
ENV-08 execution square (platform, viewing stands, palace in the distance) · plus the Iron Court council chamber,
the imperial archives and the abandoned chamber beneath the palace.

## 3. Key props
Throne (dark carved wood, blackened metal, restrained gold), imperial burgundy banner, Kaelen's crown, spear,
folded documents/forged orders/register, military map + markers, cup, wardrobe with passage, imperial bed +
curtains + medicine vessels, imperial medal + cabinet, Aldric's old commander uniform, executioner's axe + block,
rope bindings, prison doors/bars, lantern, archives shelves + ledgers, emergency bell, envoy's sealed letter,
Valtheris + Varkhazan insignia, old-imperial-guard insignia.

## 4. Tripo prompts (each generated ONCE)
**Style block (start of every prompt, identical):**
> Stylized 3D character for a mature, premium animated political drama, hand-painted textures, painterly look,
> realistic adult human anatomy and proportions, about 8 heads tall, normal-sized head and hands, sharply
> sculpted angular facial planes, NOT chibi, NOT cartoon, NOT a mobile-game style, NOT photorealistic. Full body,
> standing in a neutral A-pose, front view, neutral expression, mouth closed, nothing in the hands, no weapon, no
> base or pedestal, plain grey background.

**KAELEN** — [Style block] Emperor Kaelen, a 29-year-old man, 183 cm, athletic and upright. Handsome but severe
face: strong straight brows, dark intense eyes, high cheekbones, straight nose, clean-shaven firm jaw. Dark hair
swept straight back. Costume from inside to outside: high-collared black silk tunic; long deep burgundy imperial
robe with broad shoulders, restrained gold embroidery along the collar and front edges; wide black leather belt
with a plain gold buckle; black trousers; tall black leather boots; a thin, understated dark-gold crown band.
Palette: burgundy, black, restrained gold.

**ALDRIC** — [Style block] Aldric, a 52-year-old former imperial commander and now executioner, an extremely tall
and powerfully built man of 213 cm with imposing broad shoulders, thick neck and large hands. Angular, weathered,
hard face: heavy brow ridge, deep-set grey eyes, strong straight nose, high cheekbones, deep lines, an old pale
scar across his left cheek and another through his right eyebrow. Short greying dark hair. Full, close-cut greying
beard with moustache. Costume from inside to outside: plain black linen shirt; fitted black leather jerkin with
dark iron buckles; black leather bracers; wide black belt; black trousers; heavy black boots; a short black hooded
cape on the shoulders with the hood down. Restrained, functional, no decoration. Palette: black and dark grey.

**ADRIAN** — [Style block] Adrian, a 38-year-old court adviser, 178 cm, slim and elegant. Refined face with elegant
bone structure, narrow observant dark eyes, thin arched brows, straight narrow nose, thin lips, clean-shaven. Dark
hair, short and neatly combed with a precise side parting. Costume from inside to outside: high-collared white
shirt; immaculate tailored long charcoal-black doublet-coat to mid-thigh with a narrow silver-grey trim and covered
buttons; slim dark grey trousers; polished black ankle boots; thin black leather gloves. Palette: charcoal black,
silver-grey, white.

**ERWIN** — [Style block] Emperor Erwin, a 64-year-old man, 188 cm, tall, lean and dignified. Mature, distinguished
face: prominent cheekbones, deep-set intelligent grey eyes under heavy-lidded brows, long straight nose, lined
forehead. Grey hair combed back, neatly trimmed silver beard and moustache. Costume from inside to outside: black
high-collared tunic; long dark imperial robe in black and deep burgundy with restrained dark-gold embroidery at the
collar and cuffs; a heavy dark mantle with a dark grey fur collar fastened by a simple gold chain; black boots.
No crown. Palette: black, deep burgundy, dark gold.

**SERAPHINE** — [Style block] Princess Seraphine, a 26-year-old woman, 170 cm, slender with a straight confident
posture. Sharp, intelligent, observant face: dark direct eyes, defined straight brows, high cheekbones, straight
nose, full but restrained lips, natural look. Long dark hair worn in a neat low braid over one shoulder. Costume
from inside to outside: high-necked dark burgundy gown with long fitted sleeves and restrained gold trim at the
cuffs and collar; a dark charcoal travelling cloak with a hood (hood down) fastened at the throat; simple dark
leather shoes. Elegant but austere, no jewellery except a thin gold ring. Palette: burgundy, charcoal, gold.

**TOMAS** — [Style block] Tomas, a 24-year-old man, 180 cm, lean and strong. Open, intense young face: dark eyes,
straight dark brows, straight nose, light stubble on the jaw. Thick dark-brown hair, slightly messy, falling over
the forehead. Costume from inside to outside: worn off-white linen shirt with rolled sleeves; dark brown leather
work vest; plain belt with a small pouch; dark grey wool trousers; worn brown boots. Palette: off-white, brown,
grey.

**IMPERIAL GUARD** — [Style block] An imperial palace guard, 182 cm, strong average build. Face hidden by a polished
steel helmet with a T-shaped face opening and cheek guards; only the eyes and mouth visible in shadow. Blackened
steel cuirass with a single dark-gold imperial emblem on the chest, layered steel shoulder plates, chainmail
skirt over a deep burgundy tunic, steel vambraces and gauntlets, dark trousers with steel greaves, black boots, a
long deep burgundy cloak. Palette: blackened steel, burgundy, dark gold.
