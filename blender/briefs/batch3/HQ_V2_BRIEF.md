# Batch 3 HQ v2: production brief for C21–C33 (client order, Dec 16 2026, 21:55 Saudi)

GOAL: a watched moving PREVIEW of every remaining Batch 3 film (C21–C33) within 8 hours, in the NEW style with the NEW cast.
Deadline for your preview: **02:30 UTC (05:30 Saudi)**; absolute client deadline 04:00 UTC (07:00 Saudi). If a check FAILS, fix it and KEEP MOVING; never stop or wait for permission. The client: "no mistakes: facial expression, clothing, animation, movement, structures; never repeat a corrected mistake." Report progress to the director every ~90 min.
Standing approval for free local CPU renders is in CLAUDE.md. Never submit paid renders. Never ask the client anything; decide.

## 0. Read first (in this order, skim fast)
1. Your film's script + direction: `blender/briefs/batch3/BATCH3_BRIEF_16-23.md` or `BATCH3_BRIEF_24-33.md` (C21–C33 sections).
2. `blender/style/STYLE_BIBLE.md` (39 lines): THE LOOK. Mandatory.
3. `blender/LESSONS_LEARNED.md`: faults the client rejected. Skim the headings and the last 6 lessons.
4. `.claude/agents/visual-storytelling-director.md`: run that sub-agent for a FAST plan (cap 20 min), then build.

## 1. Voiceover
ALL 13 client VOs are now in `blender/briefs/batch3/vo/CNN_VO.mp3` + `.words.json`. Time the film to the VO; the VO is the source of truth over the brief script. (Old fallback below only if a VO is missing.)
The client's VO comes later. Time the film from the script: **2.5 words per second** of narration plus 0.5 s per sentence break.
Keep a beat table `blender/<Film>_v101/TIMING.md` (sentence → start/end frame) so it can be retimed to the VO later
(`blender/pipeline/retime_to_vo.py`). Preview has captions of the script text, no audio needed.

## 2. Cast (fixed faces; clothes change per film)
Models (Tripo GLB, textured, NOT rigged) are on branch `claude/beautiful-ptolemy-c5vrcq` in `blender/characters/cast/models/`:
- `leo_hartley.glb`: **Leo Hartley, MAIN CHARACTER.** Mid-40s tall lean American. He is the lead of every film whose lead is an adult man.
- `benny_walsh_suit.glb` (navy suit) and `benny_walsh.glb` (maroon tee): Benny Walsh, chubby, glasses.
- `adam_shah.glb`: Adam Shah, late-20s slim man, grey tee.
- `mia_chen.glb`: Mia Chen, early-30s woman, mustard tee. Any adult female lead.
- `harold_pickett.glb`: Harold Pickett, 70s skinny old man, white moustache.
The last four are being exported now. If missing: `git fetch origin claude/beautiful-ptolemy-c5vrcq && git checkout FETCH_HEAD -- blender/characters/cast/models/`
(fetch ONLY that branch). Build sets while waiting.
Roles that need a child, an animal or a crowd: use FREE assets (Sketchfab CC0/CC-BY via the token, Poly Haven). Never generate with Tripo.
Clothes: recolour textures for colour changes (free). A different garment shape is NOT possible on these meshes: keep the base outfit, and add a separate prop/overlay only if clean (hat, gloves, apron, helmet). Never cloth-sim.

## 3. Look (client's words, all mandatory)
- **SKY / BACKDROP COLOUR (client reference, Dec 17 2026, measured from the client's screenshots; this OVERRIDES every earlier blue):**
  - Edge / outer colour: aqua-turquoise **#2CD3D9** (range #33CAD3–#2CD3D9).
  - Glow behind the subject: soft pale aqua **#B8D8E0** (range #8BCBD5–#BAD8E0), radial, centred behind the character's head and shoulders.
  - "Nowhere" backdrop = radial glow #B8D8E0 centre → #2CD3D9 edges. Outdoor sky = #2CD3D9 high up → paler #B8D8E0 toward the horizon. NO clouds.
  - Measure the sky pixels on every preview: edges within ±10 per channel of #2CD3D9.
- Bright, colourful, glossy: orange/teal, warm subjects on cool backgrounds, crisp specular highlights, soft bloom, AgX Punchy + grade.
- Interiors: walls in blue/teal tones, bright, practical lights.
- **Skin must look like the cast images**: not darkened, not orange. Key light on faces. Grade must not shift skin.
- **NO primitive boxes for real objects.** Houses, cars, trees, furniture, props come from free assets (Poly Haven models/textures,
  Sketchfab CC0/CC-BY with credit in `CREDITS.md`). Real textures. Trees must be real tree models.
- Never open dark. No haze. No side gags: every frame shows the narrated story only.
- Gate: `python3 blender/style/style_check.py <preview.mp4>` must PASS.

## 4. Characters in motion
- Rig: hand-built armature + computed weights works on these meshes (decimate to ~180k verts first). After skinning,
  render the pose zoomed: **no lumps, no melted arms, no limbs through body or props, no crossed arms.**
- Natural motion: CMU mocap or careful keys; walks with weight; hands make real contact with props.
- Faces: the Tripo faces have one fixed expression. Do NOT add shape keys yet (a separate session is building an expression kit).
  Until then, stage emotion through head angle, posture and framing; avoid face close-ups where the fixed smile contradicts the beat.

## 5. Output
**Tonight's deliverable = the FINAL PREVIEW (540x960 30 fps, complete film with VO, watched), by 07:00 Saudi. Do NOT render full-quality 1080p/60 fps frames tonight.**
- New folder `blender/<FilmName>_v101/` (keep any old v00x untouched).
- `.blend` set to 1080×1920, 60 fps, Cycles (final settings), plus the preview made with `blender/pipeline/preview.py`
  at 540×960 30 fps, WATCHED start to end with `watch_pages.sh`.
- Run style_check, clip_scan, limb_check, body_prop_cross on the preview. Fix before reporting.
- Commit + push to your own branch `claude/b3v2-cNN-<slug>`. Reply to the director (`@parent`) with branch, preview path,
  duration, check results and known faults. No PRs. Don't fetch other film branches (disk).

## CAPTION STYLE: FIXED, never change (client, Dec 17 2026; reference: client_notes/caption_reference.png)
- Font: Montserrat ExtraBold (blender/assets/fonts/Montserrat-ExtraBold.ttf, OFL free).
- all lowercase, as spoken, 2–4 words per chunk, ONE line only.
- Size: font px = H*0.034 (33 px at 960 tall; 87 px at 2560).
- White fill, thin dark stroke (1 px @960), soft drop shadow (offset +1,+3 px, blur 3, black 80%).
- Centred horizontally, text top at y = H*0.765 (lower third, below the middle).
- No boxes, no uppercase, no other font. At 2K, scale all values ×2.667.
