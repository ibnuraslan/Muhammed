# C25 CantBlink v201: silhouette children (client rejection). RESOLVED 02:58 UTC, see README/STATUS.

## Every shot with silhouettes, stand-ins or faceless figures (measured on the final build, film_r11)
| Shot | Film frames (60 fps) | Time | What | Objects / scripts |
|---|---|---|---|---|
| S19 school corridor ("and other children / bullied her") | **1777–1855** on screen (shot 1775–1857) | 29.6–30.9 s | 4 flat dark silhouette kid cards, no faces, two gesture frames each, alternating every ~22 f | `Kid0a..Kid3b` planes, `eye_anim.py` lines 168–186; textures from `make_tex.py: make_kids()`; camera `camera.py` S19 keys 1775/1783/1850, `KIDC` (60.3, 10.1) |
| S19 (same shot) | 1817–1886 (on screen until 1855) | 30.3–30.9 s | 5 pink "…" whisper bubbles above the kids | `Whisper0..4`, `eye_anim.py` lines 187–192 |
| Whole film | – | – | WOMAN is a session-built rig from the same Tripo model (a stand-in for the official cast rig, which is now READY) | `scripts/rig_woman/` |

No other silhouette, faceless or stand-in figure appears on screen (checked frame by frame, plus a frustum test for every
kid/whisper object on every frame). Unchanged corridor shots around S19: walk S18 1631–1774 (her alone), S19 end 1858–1932
(her close-up). The corridor walk has no other children in it today.

Plan when the client's reference images land: model/rig 3–4 real 3D children (via the director, no Tripo spend without approval),
place them at the `Kid*` positions (59.5–61.1, 9.6–10.9) with pointing/whispering acting, keep the whisper bubbles, re-render
only S19 (1775–1857, ~42 preview frames) plus any corridor frames where they are added, then watch and re-check.

## Credit line
Client: the credit line only on the end card. **This film has no end card**: the VO ends at 37.52 s and the last shot is a 0.47 s
eye loop (f2263–2290) that loops into frame 1. Until now the credit ran 28.17–33.17 s, right over the S19 kids.
`scripts/assemble_preview.sh` now takes `CREDIT_T0/CREDIT_T1` (seconds) or `CREDIT=none`, so the change is a re-assembly only.
Director decision needed: (a) add a short end card (about 1.5–2 s after the loop, a new render of ~45–60 preview frames, held for
now), or (b) drop the burned-in line and keep the CC-BY credits in the video description (`CREDITS.md`, allowed by CC-BY).
