# C28 RealWinnie_v101 — review notes (preview 540x960 30 fps, VO-timed, f1-2762)

Preview = the packed `RealWinnie_v101_60fps.blend` (md5 in the commit message), rendered with `scripts/preview_hq.py`
(Cycles 4 samples + OIDN, every 2nd frame), audio = client VO + on-screen SFX (`SFX.md`), script captions burned in.
Unchanged ranges were spot-checked against the final file (RMSE 0.0002 / 0.0013 = render noise).

## Watched and fixed during this session
- sh1: cub now ends facing the camera.
- sh2: cub raised so its head shows over the hunter's shoulder.
- sh3: re-staged: cub held in both hands in front of Leo's chest, closer camera, local face fill under the helmet brim;
  collar/tag resized, tag reads WINNIE; rank track framed waist-down (identical soldier faces not shown).
- sh4: crane-up now reveals the liner (funnels, sky).
- sh5: Leo and keeper face each other (no pivot-on-the-spot); rail beat re-staged closer, Winnie centred and larger.
- sh9/10: page and loose pages were floating off the desk front: now on the desk, father seated closer, camera over his
  left shoulder; desk teddy turned to face camera and moved back so it does not cover the final push.
- Leo/keeper/father root transforms were interpolating between shots (slow spin): now held (CONSTANT).
- 1-frame empty gap at the sh3 -> tag cut removed.

## Checks
- style_check: see commit/report (run on the final preview MP4).
- body_prop_cross (desk, chair, papers, lamp, fence x8, bench): 0 visible crossings.
- arm_check.py (bone-axis limb_check for these rigs; the pipeline limb_check only knows MPFB bone names):
  only the hunter, 1 axis point per arm near the chest in the rifle/carry poses, always from behind (occluded by his back).
- clip_scan.py: not valid on the fused Tripo meshes (flags thousands of "self" hits on soldiers in a plain standing pose
  that render clean); not used as a gate. Visual watch used instead.

## Known faults / flags for the client
- Child: free CC-BY cartoon-style model; never face-on (seen from behind / far profile on the ride). FLAG.
- Hunter, keeper, father and visitors are all Benny Walsh (suit) recoloured; hunter/keeper/visitors seen from behind.
- Leo's right upper arm shows a light texture stretch in the sh3 lick close-up (weights at the sleeve).
- Bear clips are sped up ~1.4x by the VO retime (walk speed and travel stay matched).
- Pen reads small (red cap) in the father's hand; no ink-line draw-on animation (static sketch on the page).
