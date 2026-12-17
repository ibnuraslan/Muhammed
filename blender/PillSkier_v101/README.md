# C30 "He Accidentally Took 30 Meth Pills During A War": PillSkier v101 (HQ v2 style)

Status: **PREVIEW for the director** (timed to the client VO; watched; checks in CHECKS.md). Not yet reviewed by the client.

- Plan: `blender/director/plans/PillSkier_PLAN.md` (director plan, audited). The build simplified some beats; see "Deviations from the plan" below.
- Timed to the CLIENT VO (`blender/briefs/batch3/vo/C30_VO.mp3`): 47.5 s = 2850 frames at 60 fps, VO strip in the file. Beat table + key sync frames: `TIMING.md`.
  Built first on the script timing, then every keyframe was warped onto the VO with `blender/pipeline/retime_to_vo.py` (`scripts/anchors.json`).
- Credits: `CREDITS.md` (CC-BY Sketchfab models go in the video description).
- Build scripts (reproducible): `scripts/` (rig.py = hand-built armature + computed weights, poselib.py = poses, build.py = the whole scene).

## File
`PillSkier_v101_60fps.blend`: 1080×1920, 60 fps, frames 1–2850, VO strip, Cycles, one camera, everything packed.
Render settings: adaptive sampling, 64 max samples, threshold 0.04, OIDN (albedo + normal), bounces 6/3/3, transparent 8,
caustics off, persistent data, motion blur 0.35, AgX Punchy. Output: PNG to `//render/PillSkier_v101_`.

## Story on screen (one continuous camera; hidden joins are whip pans and sky matches). Frame numbers: see TIMING.md
1. Macro of a leather glove holding a palm full of white pills over a steel tin on a supply crate; the pills pour into the tin; pull-out to Leo and his unit (Adam, Benny) at the forest edge.
2. Push back in: the glove dips into the tin and comes out with ~30 pills stuck to the palm ("30 pills"); seen from behind, Leo raises the glove and tips his head back ("swallowed"); whip pan to an eye macro, the pupil dilates.
3. Tilt up into the sky, sky-match into the chase: Leo leads the unit on skis through the pines; enemy muzzle flashes at the far tree line, snow puffs near the skis.
4. He speeds up, the unit falls behind and stops; low wide: one man alone ("alone").
5. Fly-along with the distance counter (60 MILES on "60 miles", 250 MILES on "250 miles"); dusk → bright moonlit night → dawn on "day and night".
6. A snow mound, the mine: snow geyser on "land mine" (PG, no injury detail); he is thrown and lands on his back.
7. Top-down on him lying in the crater, breathing; whip pan back to the eye macro, still wide open ("awake").
8. Sky match out of the eye on "Finally": the ski plane banks overhead, lands, taxis back; a rescuer's glove reaches toward the lens.

## Logo frames (DaKrasFilms_logo_dark.png, in-scene)
- Side of the pill tin in the macro shots, and both sides of the plane fuselage at the end (exact frames in TIMING.md).

## Cast and wardrobe
- Leo Hartley (lead): Tripo cast mesh decimated to 210k, hand-built 19-bone rig with computed, radius-gated weights. The tee is
  recoloured olive and the chinos khaki; the arms are wool sleeves and the hands leather gloves (assigned by bone weights). He wears a
  steel helmet (prop, Child-of the head bone), wooden skis and bamboo poles (modelled props).
- Adam Shah and Benny Walsh (his unit): the same rig method, recoloured, helmets, decimated to 70k (only ever mid or far). Their arms are fused to the hips on these meshes, so their arms stay locked to the torso (legs, lean and poles do the skiing); arm swing tore their hips in tests.
- Enemies: three recoloured duplicates of Leo (white smocks, white helmets) kneeling at a tree line 45–55 m away, only ever tiny in frame.
- Faces keep their fixed Tripo expression. Leo is never shown in a face close-up: the gulp is seen from behind, and the eye macros use a separate eye model.

## Deviations from the plan (time-boxed HQ v2 preview)
- The glove macro uses one leather glove model, not a wool glove, and there are no individual finger moves.
- The camera does not push into a reflection in the cornea. The joins are whip pans and sky matches instead.
- The distance counter is a 3D text in front of the lens (graphic), placed above the caption band.

## Checks
See `CHECKS.md` (style_check, clip_scan, limb_check, body_prop_cross, watched preview).
