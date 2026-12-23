# Batch 3 next-level rebuild (C22–C33): shared brief (Dec 23 2026)

## Cast (Tripo HD v3.5, 8K PBR). The rigs are built once on branch claude/cast-nl-rigs (folder blender/characters/cast_nl/)
| Key | Tripo model_id | GLB export task | Look |
|---|---|---|---|
| MAIN (the lead in EVERY film) | 01a29ec3-711e-7bff-945d-161c10853dd0 | (rig already exists, see below) | short dark hair, thick moustache, mustard tee, off-white chinos, grey slides |
| YOUNG | 01a2a2e1-f9c6-7d6c-accf-f9ae17b98f43 | 01a2a2e3-8aad-74b4-b293-7d8942fa5005 | curly black hair, cream varsity jacket, red sweater, red jeans, grey sneakers |
| OLDER | 01a2a2e2-7f30-71ea-b4cd-db7305643ead | 01a2a2e3-b91f-7a34-9dbd-0c3c0abdc14c | flat cap, glasses, white moustache, patterned cardigan + scarf, mustard trousers, loafers |
| WOMAN | 01a2a2e3-fbbd-72d2-adf9-e4628f945a55 | 01a2a2e5-2771-7c1c-854f-0c20434fecd3 | long wavy dark hair, red/cream rugby shirt, cream flared jeans, red sneakers |
| SECOND | 01a2a2e3-fa13-7e66-8b45-ec298316fd90 | 01a2a2e5-29c7-75ee-9e9f-eb950517f21a | dark hair, maroon hoodie (recolour from bright red), grey joggers, white sneakers |

MAIN rig: branch claude/c27-fortyfruit-v201 (blender/FortyFruitTree_v201), with the hair/skin fix from claude/c32-highway-v201.
The other four are rigged by the cast session on claude/cast-nl-rigs. A film session that needs one before it is ready builds sets
and shots first and pulls the rig when it lands (watch blender/characters/cast_nl/READY.md on that branch).

## MAIN CHARACTER RULE (client): MAIN appears in EVERY film in a real on-screen role (see LESSONS_LEARNED.md)
| Film | MAIN's role | Supporting |
|---|---|---|
| C22 ConcreteDrain | NEIGHBOUR who watches, floods, swats mosquitoes, reacts (25–35% screen) | WOMAN = the homeowner (the VO says "she") |
| C23 Raft133Days | castaway (lead) | (none) |
| C24 SurpriseExecution | prisoner (lead) | OLDER = judge, SECOND = guard |
| C25 CantBlink | surgeon who builds the sling (on screen throughout) | WOMAN = patient |
| C26 MosquitoPrinter | lead scientist | WOMAN = colleague |
| C28 RealWinnie | soldier who buys and names the cub (period uniform) | OLDER = hunter; real black bear (free asset) |
| C29 SmootBridge | Smoot, lying across the bridge (lead) | YOUNG = fellow students |
| C30 PillSkier | the soldier who skis away (lead, WWII winter gear) | SECOND = squad mate |
| C31 MimePolice | the mime (lead, striped shirt and white face) | SECOND = corrupt cop, OLDER = mayor |
| C33 LoadedGloves | the father who grabs the glove | YOUNG + SECOND = boxers |
Costume/period changes are overlay garments or texture recolours, never a cloth sim.

## Method (every film)
READ: CLAUDE.md, blender/LESSONS_LEARNED.md, blender/briefs/batch3/HQ_V2_BRIEF.md (CAPTION STYLE + SKY), the film's section in
BATCH3_BRIEF_16-23.md / 24-33.md plus blender/briefs/batch3/vo/CNN_VO.mp3 + .words.json,
blender/director/reference/COMPETITOR_DEEP_ANALYSIS.md (NL-*, F1–F13, grade targets; overrides the old style bible) and
blender/director/reference/negative/README.md.
REUSE the C27 pipeline (highlight devices, NL-K grade, SFX workflow, IK grips) from claude/c27-fortyfruit-v201 (gh api raw, no git fetch).
QUALITY:
- a hook in frame 1 with a hand or face mid-action; every VO phrase shown literally;
- 45%+ close-ups of hands, props and face;
- expressions change about every 0.3 s; exaggerated readable acting on key words;
- dense photoreal free CC0/CC-BY sets, no empty grass, sky or walls; highlight devices on named objects.
KNOWN FAULTS TO AVOID:
- blank or flat frames; heads or foreheads cropped; mirrored text;
- hands through props or bodies (Child Of grips, body_prop_cross = 0); arms flung sideways or bent behind the body;
- clay-looking hair; a dim ending; floating props.
DELIVER: a 540×960 30 fps preview with the VO, SFX and captions. WATCH EVERY FRAME. Run style_check, clip_scan, limb_check and
body_prop_cross, and fix everything. Then push blender/<Film>_v201/ (packed .blend at 1080×1920 60 fps, the preview, a 2K ≤95 MB,
SETTINGS/CREDITS/README) to claude/<film>-v201. Every 60 min, append a status (with measured s/frame and an ETA) to STATUS.md and push.
Never send anything to the client. Never spend Tripo credits without asking the director.
Free local CPU renders are pre-approved; no paid renders; no secrets; no long foreground sleeps.
Commits end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XfwPSmLbHQF2WV66wM8mt5

RULE: match the cast to the VO pronouns (she/he) and the story. MAIN takes the lead only when the VO allows it; otherwise he gets a visible supporting role.

## SEATING RULE (client, Dec 23 2026; the fault has recurred many times)
Characters sitting THROUGH chairs, sofas, stools or benches is banned. For every seated frame:
- Check the furniture's FRONT direction against the character's facing.
- Put the pelvis bone on the seat surface (seat height measured), the back clear of or touching the backrest (never inside it), the thighs on top of the seat, and the feet on the floor.
- Run body_prop_cross (or the rig-specific arm/body check) on every seated frame against every seat mesh. It must return 0 visible crossings.
- Render one full-res still per seated set-up from the front, the side and a 3/4 angle, and look at it before rendering the range.
A film with one seat intersection fails review.

## NATURAL POSTURE RULE (client, Dec 24 2026, from C23)
No unnatural kneeling. Characters do not drop to their knees to work, fish, pick things up or talk. Use what a real person would do:
stand, bend at the hips, squat on their feet with heels down or up, or sit properly on a seat (see SEATING RULE). Kneel only when the
script explicitly says so. Check every low pose at full res from front, side and 3/4 before rendering.
## SPLIT RENDERING (director, Dec 24): to hit the client's 4-hour deadline
When your preview build is final, do NOT render the whole preview yourself:
1) Push the packed preview-ready .blend (all assets packed; it must open with factory startup), plus a render script
   `render_range.sh START END` that renders 540x960 preview frames with your exact settings and encodes them as a lossless
   segment (ffmpeg -c:v ffv1 to seg_START_END.mkv).
2) Write blender/<Film>_v201/RENDER_READY.md with: the total frame range, the suggested split into 4 equal ranges, and the
   expected s/frame.
The director will start 4 helper sessions. Each renders one range and pushes its segment to your branch under segments/.
Then you concatenate the segments (lossless), add the VO, SFX and captions, WATCH EVERY FRAME, fix any range (re-render only that
range yourself), and make the 2K. Render your own range 1 meanwhile, so no time is wasted.
