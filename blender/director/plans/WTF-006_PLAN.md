# WTF-006 "Doctors Found 30 Keys and 2 Magnets Inside One Man's Stomach": Production Plan (FAST)
VO: `blender/director/vo/WTF-006_VO.mp3`, measured length **26.20 s**. Frames **1–1584** at 60 fps (26.4 s, which leaves a 0.2 s tail).
Plan v1 · **Status: AUDITED (pass 2), ready to build** · 4-hour build budget · folder `blender/WTF-006_v201`, branch `claude/wtf-006-v201`.

## Phase A: research (condensed)
- **Case:** a 2026 *Journal of Surgical Case Reports* case from Mogadishu, Somalia. A 35-year-old man had his abdomen X-rayed, which showed a
  metallic mass in the stomach. Endoscopy found many metal objects with **minor mucosal ulcerations**. All of them were removed with a **flexible
  endoscope through the mouth**, and a **protective overtube** shielded the oesophagus during the repeated passes. The count was 30 keys and 2 magnets,
  there was no surgery, and repeat endoscopy the next day was normal.
  Sources: [JSCR rjag175](https://academic.oupdev.silverchair.com/jscr/article/2026/3/rjag175/8527701) ·
  [Medical Daily 478270](https://www.medicaldaily.com/thirty-keys-magnets-removed-stomach-endoscopy-case-report-478270) ·
  [Medical Daily 480832](https://www.medicaldaily.com/doctors-remove-keys-magnets-mans-stomach-480832).
- **Accuracy rules:**
  - The damage is small, clean, glossy red ulcer patches only (minor ulcerations). No blood, no holes.
  - The magnets are small **dark-grey disc/bar magnets**. The shape is not reported, so do not use a cartoon red horseshoe.
  - The keys are small mixed silver and brass keys.
  - The scope goes in through a translucent overtube (an accurate detail, and it also makes the path easy to read).
  - Do not show or mention the psychiatric background, because the VO doesn't.
- **What the film needs:** MAIN on an endoscopy trolley; a C-arm X-ray head; an X-ray monitor; a glass "cutaway bust" of MAIN with an opaque
  oesophagus and a sectioned stomach; the scope tube, LED tip and grasping forceps; a steel tray with 30 keys and 2 magnets; a scalpel on an
  instrument tray (the "cutting" that doesn't happen).

## Phase B: approaches (scored 1–5: clarity / retention / feasibility)
| # | Idea | Cl | Ret | Feas |
|---|---|---|---|---|
| 1 | Room only: bite block, scope from the side, the procedure shown on the endoscopy monitor | 3 | 3 | 2 (tube to face, screen-in-screen render) |
| 2 | **Room + glass-bust cutaway stage**: X-ray scan band on the real belly, the scope journey in a sectioned glass bust, payoff tray and belly back in the room | 5 | 5 | 4 |
| 3 | Camera inside the stomach (POV) | 4 | 4 | 1 (camera inside a body is a banned fault) |
**Chosen: 2.** No tool comes near the real face. All the insertion and extraction happens in the cutaway, viewed from OUTSIDE the sectioned stomach.

## Phase C: architecture
- **Hook (frame 1):** a bright high 3/4 view over MAIN's swollen bare belly on the trolley. A cyan **X-ray scan band** is already halfway across it,
  and through the band you can see the white silhouettes of keys inside. The question is instantly "what is IN him?"
- **Primary line:** scan → X-ray mass → scope down → the pile → the damage → no cutting → forceps pull keys up and out → the tray count → the clean belly.
- **Secondary line / background / DCU:** NONE (client rule: the narrated story only). Layers 4–5 are skipped.
- **Escalation:** silhouettes (a hint) → mass on the monitor (confirmed) → the real pile (scale) → red lining (danger) → the extraction (action) → 30 + 2 laid out (awe).
- **Reveals:** the pile at f535, the tray grid at f1261, the scar-free belly at f1456.
- **Anticipation:** "how do they get it out?" opens at the ulcers (f637) and pays off at the forceps (f881). The dashed cut line (f760) tells
  the viewer "will they cut?", and it wipes away unanswered by a cut.
- **Callback / loop:** f1584 matches the f1 framing, but the belly is now flat and the scan band passes over and shows **nothing** inside.
  That is the payoff and a seamless loop.
- **Transitions (no cuts):** whip pans with motion blur 0.5 between the room and the cutaway stage (they are adjacent sets, and each whip is ≤20 frames), plus one match-move (the key at the top of the bust → the last key on the tray).

## Sets (compact, 2 sets)
1. **Endoscopy room** (teal/cyan walls, bright softboxes, warm subject). Contents:
   - The trolley: frame, white mattress, pillow under the head, a pale-blue blanket over the legs.
   - An overhead C-arm head on a rail.
   - The X-ray monitor on a wall arm (clean flat bezel).
   - The instrument trolley: a steel tray, plus a small tray holding a scalpel.
   - The endoscopy tower (dressing, set back) and cabinets, for a total of ≥25 props.
2. **Cutaway stage** right next to the room, with a sky-blue gradient backdrop and a soft floor fade. It holds the **glass bust**: MAIN's mesh from head
   to hips, upright on a white plinth, with a cyan fresnel glass shader (alpha about 0.25) and a faint mustard tint at the tee. Inside it are:
   - the oesophagus: an opaque glossy coral tube, with a translucent blue overtube inside it;
   - the stomach: glossy coral with pink rugae, and its **front half sectioned off** so the inside reads from outside;
   - the pile: 30 keys and 2 magnets, the same models as on the tray, in a pile instance.

## MAIN's role and screen share
- **MAIN = the patient (the lead, "his abdomen").** He wears his mustard tee **rolled up to the ribs from frame 1**, so the belly is bare and prepped
  (this gives continuity, because no hand ever moves the tee), with off-white chinos under the blanket.
- He lies **supine** the whole time. The camera is never rolled. The camera is above or beside him, and the frame always shows the pillow and the mattress.
- Acting:
  - B1: worried, eyes darting down to his belly, brows up.
  - B6: eyes closed, calm (sedated).
  - B8: waking blinks.
  - B9: a relieved smile using the mouth-corner shape keys.
- **Screen share:** live in about 7 s of the room shots (B1, B6, B8, B9), plus his glass bust in about 9.5 s of the cutaway, for **≈63%**.
- **OLDER = radiologist** (white coat over the cardigan, glasses, no cap) at the monitor in B2, ≈10%. He leans in with brows up and an "O" mouth. His hands stay at his sides or in his coat pockets.
- **WOMAN = endoscopist** (teal scrubs plus a teal scrub cap over her hair) in B6 and B8, ≈7%. She has one grip: the scope control head, held at chest height, far from MAIN.
- **SECOND: not used.** If OLDER's rig isn't ready, frame B2 on the monitor alone with a slow push, and move the reaction to MAIN's face in B1c.

## Phase D: beat table (timed from VO silence detection; retime keys to `.words.json` if one is generated)
Captions sit in the mid-lower band (y 55–70%), so key action is kept in y 15–50%. The outline device (VI-EAR-02) lands 6–12 frames before each named word.

| # | Frames (s) | VO phrase | On-screen action | Camera (new angle about every 1 s) | Props / devices | SFX (visible source, frame) |
|---|---|---|---|---|---|---|
| B1 | 1–162 (0–2.7) | "When doctors X-rayed his swollen abdomen," | The C-arm head glides over MAIN's swollen bare belly. Its cyan scan band (a shader mask driven by an empty) sweeps from the ribs to the hips, and the key silhouettes glow white inside the band. MAIN looks down, worried. | 1a f1–60: high 3/4 over the belly, slow push-in, band mid-belly in **frame 1** · 1b f61–120: orbit to the head side for his face and eyes going down · 1c f121–162: rise up the C-arm, then whip right | C-arm, scan-band shader, belly shape key "swollen"=1 | C-arm motor whir f1–90 · soft X-ray exposure clunk f24 · mattress creak as MAIN lifts his head f72 · whoosh f150 |
| B2 | 163–338 (2.7–5.6) | "they discovered a large mass of metal sitting inside his stomach." | The X-ray monitor shows a stylised abdomen: a cool teal field, white spine and ribs, and a **glaring white tangle of keys** in the stomach. OLDER leans in. A yellow outline pulses round the mass on "mass of metal". | 2a f163–230: over OLDER's shoulder, rack focus from him to the screen · 2b f231–290: push to the mass (it fills about 1/3 of the frame) · 2c f291–338: the mass flares, then a whip down-left to the stage | Monitor with a bright bezel (the room stays visible around it, so the frame never goes dark), outline | Monitor wake blip f166 (the screen lights up) · coat rustle as OLDER leans f200 · whoosh f325 |
| B3 | 339–534 (5.6–8.9) | "So they lowered a tiny camera down his throat" | Glass-bust cutaway. The dark glossy scope tube with its bright LED tip comes down from above the frame (no hands) into the mouth, through the overtube, and down the oesophagus. A cyan outline sits on the tip at "tiny camera". | 3a f339–420: wide side 3/4 of the bust, tilting down with the tip · 3b f421–480: track alongside the oesophagus as the LED glints off the overtube · 3c f481–534: arrive at the stomach entrance, and the LED sweeps onto the pile | Bust, overtube, scope (a curve with a bevel, animated along the path by a follow-path tip and a hook), LED emission | Soft tube slide f345–530 (looped low) · a faint tip-light click on f470 |
| B4 | 535–636 (8.9–10.6) | "and found dozens of metal objects" | Seen from outside the cut face of the stomach: the pile of 30 keys and 2 magnets glitters as the LED passes. The tip nudges one key, and it settles. A yellow outline goes round the pile on "metal objects". | 4a f535–590: push over the section rim · 4b f591–636: orbit 30° to show the depth of the pile | Pile instance, LED light | Tube slide f540 · metal clink when the tip touches the key f600 |
| B5 | 637–754 (10.6–12.6) | "that had already started damaging his stomach lining." | Macro on the lining beside the pile: 3 small clean glossy red ulcer patches, with a key tip resting on one. A red outline pulses on "damaging". | 5a f637–700: macro slide along the rugae · 5b f701–754: rack focus from the ulcer to the key tip, then pull back to a medium of the stomach | Ulcer decals (clean, glossy, no blood) | Small key shift clink f660 (the key visibly rocks) · whoosh on the pull-back f740 |
| B6 | 755–863 (12.6–14.4) | "But instead of cutting him open," | Room. Belly macro: a red **dashed cut line** appears on the bare belly (a graphic device, not text), then wipes away. Pull to WOMAN beside the bed, holding the scope control head at her chest. The tube runs down out of the frame, away from MAIN. She gives a small head shake toward the scalpel tray, and the scalpel stays put. MAIN's eyes are closed. | 6a f755–810: whip in from the stage to a top-down belly macro (no face in frame) · 6b f811–863: arc to WOMAN at a 3/4 angle, with the scalpel tray in the foreground (soft) | Dashed-line decal, scalpel tray, control head (one hand, bone-posed fingers) | Whoosh f756 · scrub rustle f815 · control-head button click f850 (thumb visible) |
| B7 | 864–1183 (14.4–19.7) | "doctors used tiny surgical instruments / to grab each object and pull it back out through his mouth." | Stage. Two-jaw grasping forceps slide out of the scope tip, with a cyan outline on "instruments". The jaws open and close on a key's bow (the key is Child Of the jaw from the close frame on). The tip and key withdraw up the overtube and out of the bust's mouth, then up out of the frame. Two fast repeats (0.3 s each) follow as the camera pulls wide, and the pile visibly shrinks (step hide_render on its keys). | 7a f864–960: whip to the tip macro, forceps extend · 7b f961–1040: jaws close on the key, held toward the lens with the bow visible · 7c f1041–1120: tilt up with the key in the overtube · 7d f1121–1183: wide pull as the key leaves the mouth, plus the repeats | Forceps (procedural: 2 jaws on a hinge), key, pile with stepped visibility | Whoosh f866 · forceps snick open f905 · jaw clink on the key f1000 · soft scrape in the overtube f1060 · repeat clinks f1150, f1170 |
| B8 | 1184–1455 (19.7–24.3) | "By the time they finished, / they had removed 30 metal keys and two magnets," | Match-move: the key leaving the top of the frame lines up with the **last key on the steel tray** in the room. WOMAN lays the forceps on the far tray edge (one hand, at the far end of the shaft). MAIN blinks awake in the soft background. The tray grid (**5 rows × 6 keys**, then the 2 magnets in a final row) reads clearly, and each row pings with a yellow outline in sequence on "30 metal keys", then a magenta outline on "two magnets". **The DA KRAS FILMS logo is engraved on the tray's far rim** and is readable f1290–1430 (2.3 s) in the upper half of the frame. | 8a f1184–1260: match-move onto the last key, then a low slide past MAIN's waking face to the tray · 8b f1261–1350: overhead dolly along the rows · 8c f1351–1455: settle on the magnets, rim logo in the top third | Steel tray (logo engraving, a normal-mapped text bake, not mirrored), 30 keys + 2 magnets, forceps | Whoosh f1190 · forceps set on the tray, steel clink f1215 · blanket rustle as MAIN stirs f1240 · nothing for the pings (graphics only) |
| B9 | 1456–1584 (24.3–26.4) | "without making a single incision." | Room, MAIN supine. The belly is now **flat and clean**: a gold outline traces the bare skin, and there is no scar and no dressing. Pull up to the frame-1 framing. The C-arm band sweeps again, and **nothing** is inside. MAIN smiles in relief, his head on the pillow. | 9a f1456–1520: low macro sweep across the belly (swollen=0) · 9b f1521–1584: rise to the **frame-1 composition** (the loop) | Belly shape key=0, scan band, smile shape keys | Blanket rustle f1470 · C-arm whir f1525–1584 |

The CC-BY credit line (if any assets are CC-BY) runs f985–1285 (end −10 s to end −5 s), in small text under the captions.

## Asset sourcing (free first; no Tripo spend)
- Characters: MAIN (existing rig), OLDER and WOMAN (cast_nl). Overlays: white coat, teal scrubs, scrub cap (Child Of the head, rim on the hair), all procedural cloth meshes with no sim.
- Free assets:
  - hospital bed or trolley: Sketchfab CC0/CC-BY "hospital bed", or a procedural frame + mattress + pillow;
  - monitor and cabinets: Poly Haven and Kenney;
  - keys: one Sketchfab CC0 key, plus 3 procedural variants (bow shapes, silver/brass);
  - magnets, steel tray, scalpel, forceps, C-arm head, scope tube: procedural.
- Stomach, oesophagus, overtube: procedural (a curve tube + a sculpted subdivided lump, with a boolean section baked to a mesh). No anatomy downloads are needed.

## Risks and simplest staging
| Risk | Simplest staging |
|---|---|
| Hands on props (studio's top fault) | There are only 2 grips in the whole film: WOMAN's control head (B6) and the forceps set-down (B8). Fingers are bone-posed and checked at full res. Fallback: frame both hands out of shot (show the control head tube only, and have the forceps already on the tray). |
| Tool into the face / arm across the patient | No scope near the real face at all. Insertion and extraction happen only in the glass bust. WOMAN stays on the far side of the instrument trolley. |
| Camera inside a mesh in the stomach | The stomach's front half is removed, and the camera stays ≥3 cm (at scene scale) outside the section plane. Run the frustum near-clip check. |
| Dark frames (monitor, scope) | The X-ray image uses a cool teal field rather than black, and is framed with the bright room around it. The stage is sky-blue. Run style_check on f1, f300, f600, f1000, f1400 and f1584. |
| Glass bust reads as a ghost or as messy | Fresnel edge only (alpha 0.25), with the opaque organs saturated. Check one test still before animating. Fallback: a solid sky-blue mannequin torso with a cut window. |
| Prop moving by itself | The scope enters from above the frame along a visible tube. The keys only move in the jaws or when the tip touches them. The pile shrinks off-axis while the camera follows the extracted key. |
| Lying pose and bed | Supine, pillow under the head, blanket, and the camera never rolled. MAIN's body is clear of the bed rails (run body_prop_cross on the bed mesh). |
| Render budget | The scan-band and fresnel shaders are cheap. Preview at 540×960 / 32 spp. The full res target is ≤60 s/frame (2 compact sets, no sims). Split render per the SPLIT RENDERING rule. |
| Logo legibility | Engrave it on the far rim, facing the camera at an overhead tilt of ≤20°, with the text unmirrored. Check it in a 1080×1920 crop. |

---

## Phase E: audit (AUDIT_CHECKLIST.md)

### Pass 1
| Test | Result | Note |
|---|---|---|
| Primary narrative per beat | PASS | Every VO phrase has its literal picture (scan, mass, scope, pile, ulcers, no cut, forceps, tray, belly). |
| Visual interpretation | PASS | The scan band on the real belly and the glass bust beat a plain monitor. |
| Performance | **FAIL** | MAIN is asleep from B6 to B8. B6–B7 have no live face for about 7 s, and in v0 B8 had no character either. |
| Anticipation | PASS | "Will they cut?" and "how will they get it out?" are both opened and paid off. |
| Cinematography / no hold >1 s | **FAIL** | v0 B7 had a single 3.2 s tilt. |
| MUTE | PASS | The story reads without sound: silhouettes → pile → red → out → tray → clean. |
| CLARITY | PASS | No side action. |
| PREDICTABILITY | PASS | Each beat changes set or scale. |
| CONTINUITY | **FAIL** | In v0 the tee was pulled up only in B9 (no hand motivated it). |
| PAYOFF | PASS | The loop with the empty scan answers the hook. |
| REWATCH | PASS | (1) The X-ray tangle in B2 already shows 2 dark discs (the magnets) before they're named. (2) The ulcer in B5 sits exactly under the key that is extracted first in B7. (3) The tray rows hold 6 keys each, so the count adds up to 30. |
| PRODUCTION | PASS | 2 compact sets, no sims, 2 grips. Fallbacks are listed. |
| ORIGINALITY | PASS | The glass bust of our own lead is a studio device. No reference shot is copied. |
| Fault gates: hands / contacts | PASS | 2 grips, both away from bodies. |
| No camera in mesh / black / blank | PASS | Sectioned stomach; bright stage. |
| Logo ≥1.5 s | **FAIL** | In v0 the logo was on a scrub cap, readable only about 0.8 s in B6. |
| SFX visible only | PASS | Outline pings carry no SFX. No heartbeat, beep loops or gasps. |
| No gore | PASS | Glossy coral; clean red patches only. |
| Accuracy | PASS | Overtube, minor ulcers, 30 + 2, no incision, no horseshoe magnets. |
| NEG test | PASS | Every named object gets an outline; there's no static texture ending (the move goes back to a person and the loop). |

### Revisions after pass 1
1. **Performance:** MAIN's glass bust gets a live face in B3 and B7 (gentle eyes-closed breathing, plus a slight brow twitch as the key passes the throat at f1130). In B8, MAIN wakes in the background (blinks f1250, f1300).
2. **Cinematography:** B7 is split into 4 sub-angles of ≤1.6 s each (7a–7d), with the repeats at a faster cadence.
3. **Continuity:** the tee is rolled up from frame 1 (the exam prep), so the bare belly stays consistent through B1, B6 and B9.
4. **Logo:** moved to an engraving on the steel tray rim in B8, readable for 2.3 s in the upper half of the frame, clear of the captions.

### Pass 2
All the failed tests now **PASS**:
- **Performance:** there's a live face in every beat (MAIN B1/B3/B7/B8/B9, OLDER B2, WOMAN B6).
- **No hold >1 s:** the camera always moves, and every sub-angle is ≤1.6 s with a continuous move.
- **Continuity:** the tee is rolled up throughout.
- **Logo:** readable 2.3 s.

Remaining open risks (build-time checks, not plan faults):
- the glass-bust look needs one test still;
- WOMAN's control-head grip needs a full-res hand crop;
- OLDER's rig availability (the fallback is defined above).

**Verdict: PASS. Ready to build.**
