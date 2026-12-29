# FIC-005 "The Museum That Displays Things Before They Exist" (v202)

Vertical 1080×1920, 60 fps, Cycles, one camera (hard-cut joins), synced to the client VO. Director plan:
`blender/director/plans/FIC005_MuseumFuture_PLAN.md`. Source version `FIC-005_v201` is untouched.

## Files
- `FIC-005_v202_60fps.blend`: packed RenderStreet file (220.9 MB, **Git LFS**), frames **1–3138**. See SETTINGS.md and RENDER_READY.md.
- `FIC-005_v202_preview.mp4`: 540×960 30 fps preview with VO, SFX, captions and the small credit line over the last 2 s.
- `FIC-005_v202_2K.mp4`: 1440×2560 upscale of the same preview.
- `FIC-005_v202_VO.mp3`, `anchors_vo.json`, `words_vo.json`: VO and the sync record.
- `scripts/`: the whole build (`film.py` → f_setup, f_perf, f_cam, f_final), sets, props, captions, SFX mix, package.
- CREDITS.md (Poly Haven CC0, Freesound CC0), STATUS.md (build log).

## What changed from v201 (director final review of build 28)
1. "he breaks the glass": Leo punches the frosted front pane. It holds a white cracked web for 4 frames, then 200 frosted shards burst, mostly into the case and some onto the floor. Then he reaches in.
2. Continuity: Leo wears a plain olive tee until Thursday. From the Thursday time-lapse cut he wears the mustard staff tee with the "LEO" stitch.
   The "stitched into it" chest close-up is gone; it is now a stitch insert and then his face.
3. Paramedic: the foil blanket covers his legs and waist only. A paramedic in a navy uniform runs trauma shears up the bloody LEO shirt.
   The shirt comes away and shows a white undershirt with a blood stain and a taped gauze pad on the wound. The paramedic lifts the shirt off and holds it out of frame,
   and the curator then carries it in.
4. Audio: SFX low-passed at 2.8 kHz plus a gentle VO high shelf. 4 kHz high-pass mean -43.5 dB (steep) / -40.8 dB (single pole); peak -6.0 dBFS.
5. Leo's close-ups are medium close-ups (48–62 mm, camera 1.0–1.75 m from his face), with no wide-angle distortion.
6. The "CHAMPIONS 2034" plaque insert is about 0.9 s, then the woman at the crate.
7. Fire: procedural volumetric flames plus rising embers replace the flat flame cards.

## Story and cast
MAIN (Leo, the museum employee, the lead); OLDER = the curator (named at the end, ends on his knowing face); SECOND (navy uniform with
reflective bands) = the paramedic; WOMAN = an animated visitor (opening, phone/newspaper/trophy reactions, "Nobody knows"); SECOND/MAIN
copies = baked visitors. No logo, no end card: the hall banners read the fictional "MUSEUM OF TOMORROW".

## Known limits (honest)
- The fire/run section plays about 1.6× faster than built (the VO is fast there; retime ratio 0.59–0.68).
- The body asset has no torso under the shirt, so the reveal shows a white undershirt (no bare skin).
- No trauma-shears sound in the library: short cloth sounds stand in for the cuts.
- Full-resolution farm timing was not measured (the volumes make the fire frames slower).
