# Zack look recipe (v1, Dec 18 2026)

The reusable shading, lighting and grade that takes a Tripo character from "flat bake" to the
polished Zack-D / Zohraiz explainer look. The client wants Tripo characters (not Character
Creator), so all of the quality comes from shading, light and compositing on top of the Tripo
model. Every number below is in code: `zack_look.py` (`LOOK`) and `look_scene.py` (`STAGE`).

## Scripts (blender/look/)
| Script | What it does |
|---|---|
| `zack_look.py` | Material upgrade for ANY cast character: skin, eyes, hair, cloth. `blender -b char.blend --python zack_look.py -- out.blend [--prefix Main]`. Finds the prefix itself (`<P>_Body` + `<P>_Eye_L`, or a static mesh from `tripo_static.py`). |
| `tripo_static.py` | Raw Tripo GLB (one mesh, one atlas) to parts: skin / eye / hair / shirt / trousers / footwear, classified by the albedo texel + height, one vertex-vote cleanup pass, scaled to the given height. For stills of an unrigged model. |
| `look_scene.py` | Stage: render settings, soft world, 3-light rig, 75 mm camera, compositor (grade + backdrop + bloom + lens). |
| `beauty.py` | Stills: `hero` (full body on the glow, floor shadow), `closeup` (3/4, 75 mm), `face` (before/after), `env` (HDRI room + real glossy floor). |
| `env_floor.py` | Floor plane that carries the HDRI's own ground, lit by the HDRI, so shadows and reflections are real. |
| `clip_anim.py` | The 10 s test clip on a rigged cast character (30 fps). |

Character convention (cast v2 rigs): faces +X, `<P>_Body` skin, `<P>_Eye_L/R`, `<P>_Hair`,
`<P>_Shirt`, `<P>_Trousers`, `<P>_Rig` with Mixamo bone names. All masks read the
`rest_position` attribute (switched on by the script), so they never swim when face keys or the
armature deform the mesh. Face landmarks are measured from the rig (eye centres, IPD, nose
tip, ears), so no per-character numbers are needed.

## Skin (`<P>_Skin`, head + arms + hands + feet): v2, Dec 18 2026
Target, from the client: Zack D / Zohraiz skin, which is soft, clean and slightly stylised, with gentle SSS, a satin sheen (not glossy, not matte), fine pores on the cheek and temple, faint pink at the nose and ears, and short stubble. The **Tripo albedo is the base and is not tinted.** The v1 look (SSS 0.2, coat, cheek redness) was rejected as plastic, waxy and pinkish.
- **Subsurface:** Random Walk (Skin), weight **0.13**, radius **(1.0, 0.42, 0.25)**, scale **0.003 m**, IOR 1.40 (warm red scatter, light).
- **Tripo maps are wired (checked):**
  - Normal: `TEX_normal` (Non-Color) → Normal Map at strength **0.9** (rig arm skin uses the rig's `armskin` reduction) → pore bump → micro bump → BSDF.
  - Roughness: our map × 0.75 + Tripo `rm` G channel (Non-Color) × 0.25.
- **Roughness map (v3b):** T-zone (forehead ellipse, nose band, chin) **0.50**, cheeks **0.54**, rest **0.52**, ±0.04 micro-noise. Satin range 0.42–0.55.
- **Specular:** IOR level **0.45**, broken up ±30 % by noise (scale 300/m). **Coat: 0** (it caused the plastic look).
- **Pores:** small round pits at Voronoi F1 cell centres (scale **1400**/m, about 0.7 mm spacing), bump strength **0.20** on the face and 0.08 on the hands/arms (×(0.4 + 0.6·face mask)), distance 0.25 mm. Micro noise bump at 2600/m, strength 0.05.
- **Colour (v3b):** skin saturation **0.97**, lids −0.20. Faint redness at the nose tip **0.05** and ears **0.07**, none on the cheeks. The global compositor saturation 1.2 is **masked off the skin** (`<P>_Body` has pass index 7; Object Index ID mask in `look_scene.compositor`).
- **Stubble:** in the lower face below the nose with the lips masked out: albedo multiplied toward (0.32, 0.26, 0.24) by **0.12**, plus fine dots (Voronoi 2600/m) **0.30**.
- **Light for skin:** the key is **1.6 m** (softer), with fill at **40 %**, so there are no harsh highlights on hands.
- **De-lighting: OFF.** Flattening the baked light in UV space printed light patches on the cheek, forehead and neck (atlas islands). The Tripo albedo is used as is.

## Eyes
Rigged characters (`<P>_Eye_L/R` eyeballs):
- **Eyeball:** procedural, keeps the character's iris colour. Pupil (r < 0.17) near black, iris band 0.21–0.52 with radial fibres (stretched noise, overlay 0.85), dark limbal ring at 0.565, sclera **(0.82, 0.78, 0.74)** (off-white), slightly warmer toward the edge, faint veins (noise-warped Voronoi edges, colour (0.62, 0.20, 0.18), 35 %, outer sclera only). Roughness 0.35, SSS 0.15 @ 1 mm.
- **Cornea:** a separate shell `<P>_Cornea_L/R` (a copy of the eyeball with the same armature and weights, so it follows the eye bones), scaled **1.012** with a **0.6 mm** bulge over the iris. Shader: Fresnel (IOR **1.376**) mix of Transparent and GGX Glossy (roughness **0.015**), so you get a wet film and a sharp catchlight from the key light. It casts no shadow. True transmission is not used on purpose: with caustics off it blacks out the iris (LESSONS_LEARNED §3).
- **Lids:** the rig's lids rotate around the eyeball. The 1.2 % shell stays inside the lid rim (checked closed in the clip blinks).
Static Tripo meshes (painted eyes): the eye faces get `<P>_EyeSurface`: the texture under a clear coat 1.0, IOR 1.376, roughness 0.015, base roughness 0.25, value ×1.08.

## Hair (`<P>_Hair` mesh)
- Base colour = Tripo texture × a root-to-tip ramp: distance from the head centre, 8th → 97th percentile mapped to **0.72 → 1.22** (darker roots, lighter tips).
- Roughness **0.60**, anisotropic **0.2** (tangent: radial Z), specular **0.15**, sheen **0.30**. Metallic off. Strand break-up noise bump at 1100/m, strength 0.30.
- Eyebrows (static meshes, inside the hair part): mixed 18 % toward (0.16, 0.09, 0.05), roughness 0.72.
- **Flyaways:** **46** thin bevelled curves (radius **0.07 mm**, length 25–70 mm, tapering, with a slight curl and droop) seeded on the outer 15 % of the hair silhouette. They are parented to the Head bone (rigid) and use the hair material.
- Limit: the Tripo hair is sculpted clumps with baked highlights, so up close it still reads as "sculpted hair". A real fix is curves hair, which is a later step.

## Cloth (shirt, trousers)
- Roughness at least **0.72** (Tripo map clamped), specular **0.30**, metallic off.
- Sheen **0.30**, sheen roughness 0.45.
- Knit: wave bands (scale 260/m, distortion 2) × Voronoi stitch loops (scale 520/m), bump strength **0.12** (trousers 0.07), distance 0.3 mm, layered over the Tripo normal.
- The `ShirtSwap` group is untouched (colour swap still works).

## Lighting (`look_scene.light_rig`)
- **Key:** area **1.6 m** square (v2; v1 was 1 m), **40 W** at **1.2 m** from the face, warm white (1.0, 0.94, 0.86), azimuth 28–40° to the camera side, elevation 24–28°. For wider shots the distance grows and power scales with distance² (full body: 3.2 m, size ×2.2).
- **Fill:** 1.5 m area on the opposite side, low (8°), 40 % of the key (v2; v1 30 %), cool white (0.92, 0.97, 1.0).
- **Rim:** 0.5 × 1.4 m strip behind (azimuth −150°, elevation 30°), 55 W at the face distance, cool white.
- **World** (camera-invisible thanks to Film Transparent): flat (0.62, 0.80, 0.86) at 0.35, a sky-tinted ambient.

## Camera
- **75 mm** on faces (sensor 36 mm, fit Auto = vertical in 9:16). Close-up 0.6–0.9 m, medium 2.0 m, full body 6.2 m.
- Clip: push-in from 2.05 m to 0.88 m, smoothstep, with 15 % linear blended in so it never stops. Handheld: sum-of-sines drift, ±0.12° pitch/yaw, ±0.08° roll, ±1.5 mm.
- No DOF on faces (the backdrop is a flat glow anyway).

## Render
- Cycles CPU, **256 spp**, adaptive threshold 0.01, OIDN with **Albedo + Normal**, prefilter **Accurate**.
- Bounces: max 10, diffuse 4, glossy 4, transmission 8, transparent 24. Caustics off, filter glossy 1.0, indirect clamp 8.
- 1080×1920. The test clip runs at **30 fps** like the reference (films stay at 60 fps per PRODUCTION_RULES unless the client says otherwise).
- **Film Transparent: on.**
- `render.compositor_device = 'CPU'`. The default GPU compositor aborts headless (no libEGL), which is why every render here sets it.

## Grade and compositing (`look_scene.compositor`)
Scene view transform = **Standard** (sRGB encoding only). The grade runs **inside** the compositor:
1. Render Layers → Premul Key (to straight)
2. **Convert To Display: AgX, look "AgX - Medium High Contrast"**
3. Convert Colour Space sRGB → Linear Rec.709
4. **Hue/Sat: saturation 1.2** (character only)
5. Set Alpha (render alpha) → Premul Key (to premultiplied)
6. **Alpha Over** onto the backdrop image
7. **Glare: Bloom**, quality High, threshold **0.9**, size **0.5**, strength 0.35
8. **Lens Distortion:** distortion **0.015**, dispersion **0.02**, Fit on

Why the order: AgX cannot output a saturated cyan like #2CD3D9. Measured: the best it reaches is about (130, 205, 208). So the backdrop must go in after the grade, in display-referred values.

**Backdrop:** a radial glow, **#B8D8E0** at the centre to **#2CD3D9** at the edges. It is a vertical ellipse (r² = 0.75·dx² + 0.6·dy², smoothstep to 1.05), packed as a float EXR at the render size. The lens distortion and bloom change the measured corners slightly, so measure every preview: the edges must be within ±10 per channel.

## Environment shots (`beauty.py env`): REJECTED, do not use
The client rejected photo/HDRI backgrounds (Dec 18 2026): every film uses only the aqua glow. The code is kept for reference only.

- World = a Poly Haven HDRI (example: *Empty Warehouse 01*, Sergej Majboroda, CC0), rotated so the deep hall sits behind the character (40° for that HDRI).
- **Floor** = an 80 m plane whose albedo is the HDRI ground projected from the capture point (1.6 m), × π / E_up (E_up = the HDRI's upward irradiance, computed), clamped at 0.9. Roughness 0.22, coat 0.35 at roughness 0.06, so you get real contact shadows and glossy reflections that blend with the background.
- Key at 60 % on top, no fill, rim at 70 %. The grade is the same, with no backdrop.

## Captions
Per HQ_V2_BRIEF "CAPTION STYLE": Montserrat ExtraBold, lowercase, 2–4 words, one line, font px = H·0.034, white with a 1 px dark stroke (at 960) and a soft shadow (+1, +3, blur 3, 80 %), centred, top at y = H·0.765.
