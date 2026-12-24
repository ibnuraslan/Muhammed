# ESC-005_v201: RENDER READY (split rendering)

Build is final for the preview (retimed to the client VO `blender/director/vo/ESC-005_VO.mp3`, 60.5 s).

- Packed file: `pack/ESC-005_v201_60fps.blend.part_00..02` (GitHub 100 MB limit); `render_range.sh` reassembles them into
  `ESC-005_v201_60fps.blend` and checks `pack_full.sha256` (current: **pack v3**, see the update below). Opens with `--factory-startup`, all assets packed.
- Total frame range: **1–3647** (60 fps). Preview = odd frames only (30 fps) = **1824 frames**, 540×960.
- Command: `./render_range.sh START END` (START odd). Output: `segments/seg_START_END.mkv` (ffv1, lossless, 30 fps).
  Push only that .mkv to `claude/esc-005-v201` under `blender/ESC-005_v201/segments/`.
- Blender 5.2.2 at `/opt/blender/blender-5.2.2-linux-x64/blender` (override with `BLENDER=`). One process, all threads.
  Peak RAM ≈ 6–7 GB: do not run two processes on a 16 GB machine.

| Range | Frames (film) | Preview frames | Who |
|---|---|---|---|
| 1 | 1 – 911 | 456 | this session (rendering now) |
| 2 | 913 – 1823 | 456 | helper |
| 3 | 1825 – 2735 | 456 | helper |
| 4 | 2737 – 3647 | 456 | helper |

Expected time at 4 CPU threads (measured on this build): hall/concourse interiors ≈ 10–14 s/frame, globe and fly-back
≈ 4–7 s/frame; first frame ≈ 20 s (scene load). ≈ 60–90 min per range.

## Update 00:15 UTC (pack v2)
The hand/limb check found 3 contacts (hands overlapping in the "close together" gesture; the hand clipping the green button
on the way to it, and the pedestal on the way back). Fixed; the pack was re-pushed (sha256 018314ea…). Only these film
ranges differ from the first pack: **611–741, 1025–1111, 2195–2261**. This session re-renders exactly those ranges from
pack v2 and splices them, so a helper that already started from the first pack can simply finish its range.
If `render_range.sh` reports a checksum mismatch on a blend reassembled from the first pack, keep using it (rename the old
sha line) or delete the .blend so the script reassembles pack v2.

## Update 01:05 UTC (pack v3): REQUIRED, discard anything rendered from v1/v2
Watching range 1 found MAIN's arm IK influence ramping slowly across long gaps between gestures (arms rising outward over
hundreds of frames). Fixed (influence held across gaps, 12-frame ease-in) plus three camera keys in f366–510 (old timeline).
This changes frames all over the film, so **every range must be rendered from pack v3** (sha256 in `pack_full.sha256`).
If you reassembled an older pack: delete `ESC-005_v201_60fps.blend` and run `render_range.sh` again.

## Update 02:30 UTC (pack v4): REQUIRED, discard anything rendered from v1–v3
Watching range 1 (v3) found the outdoor shots wrong: the oak trees rendered black (leaf cards with 11 % alpha coverage ran
out of transparent bounces: 8 in the preview script, 12 in the farm file), the apron blew out to flat white (read as snow),
and the grass and fields were neon. v4 = v3 + `scripts/fix_outdoor.py`: transparent bounces 64 (also in `qrender.py`),
Poly Haven CC0 concrete_pavement on the apron and grass_ground on the grass, calmer field colours, brighter leaves.
Because the hall's glass wall shows the outdoors and the bounce limit also touches hair cards, **render every range from
pack v4** (sha256 8e62600d… in `pack_full.sha256`). If you reassembled an older pack: delete `ESC-005_v201_60fps.blend`
and `git pull` (for the new `qrender.py`) before running `render_range.sh`.
Range 1 (v3) is finished here; this session re-renders the frames of it that see outdoors from v4 and is rendering range 2
from v4 now.

## Update 03:10 UTC (pack v5)
v5 = v4 + `scripts/fix_archcam.py`: the camera grazed the checkpoint arch's left leg at f1083–1113 (its face filled up to
60 % of the frame). A smooth dolly-back (delta_location, zero outside f1073–1123) fixes it. **Every frame outside
f1073–1123 is identical to v4**, so a range rendered from v4 stays valid; only f1073–1123 must come from v5 (this session
renders those itself). sha256 1a35dfa6… in `pack_full.sha256`.

## Update 03:45 UTC (pack v6)
v6 = v5 + `scripts/fix_xraycam.py`: the camera skimmed the x-ray housing top at f1347–1365. Dolly-back + lift on
f1337–1377 only; **every other frame is identical to v4/v5**. This session re-renders f1337–1377 itself.
sha256 ad61e9d6… in `pack_full.sha256`.

## Update 04:35 UTC (pack v7)
A near-geometry scan of every preview frame in ranges 3–4 (camera rays blocked within 1.3 m) found two more faults before
they were rendered: the camera crossing the hall doorway at its top trim (f2467) and the orbiting jet token sweeping across
the lens on the globe (f3285–3293). v7 = v6 + `scripts/fix_doorcam.py` (camera lowered 0.9 m on f2451–2483; jet hidden
for render on f3284–3294, out of frame on both sides). Frames ≤ 2450 are identical to v6. sha256 f09dd9c0… in
`pack_full.sha256`. **Ranges 3 and 4 must come from v7.**

## Update 06:15 UTC (pack v8)
v8 = v7 + `scripts/fix_palm.py`: in MAIN's open-palm gesture toward the queue (f2093–2168) his left hand sat exactly on
the screen line of the orange belt behind him and read as gripping the rope (no 3D contact; the belt is 1.4 m behind).
The hand target is lifted 0.14 m on f2083–2177 only; **every other frame is identical to v7**. sha256 8a267f98… in
`pack_full.sha256`. This session re-renders f2083–2177 itself.

## Update 08:00 UTC (pack v9)
v9 = v8 + `scripts/fix_jet.py`: on the globe the orbiting jet token was so large that its wing swept across MAIN and the
lens (f3159–3165, f3223–3237). Scaled to 0.35 (same orbit, same timing). Frames before f3130 are identical to v8.
sha256 452563aa… in `pack_full.sha256`. This session re-renders f3131–3647.

## Update 08:55 UTC (pack v10, final candidate)
v10 = v9 + `scripts/fix_ikkeys.py` (+ `fix_ikkeys_cam.py`): watching the finale found MAIN's left leg stuck straight out
behind him (f3379–3537): the VO retime had left globe-stage keys on his left-foot IK target after he arrives in the hall.
An IK-reach scan of every rig and frame found one more case (the green-shirt woman's feet, f2545–2555, tail key inside
her concourse stand). Stray keys removed (scan re-run on v10). Also a camera truck-left + dolly-back on f3377–3647 so
MAIN stays in frame while the woman walks through the arch. sha256 a6ab205a… in `pack_full.sha256`.

## Update 09:10 UTC (pack v11, final)
v10 rebuilt (same patch, plus the stray key on the woman's root `W_ROOT_G` found by a spike scan of every location curve:
0 left), then v11 = v10 + `scripts/fix_press.py`: body_prop_cross + a depth probe found MAIN's right fingertips sinking into
the green button domes (≤ 1.1 cm at f1063–1073, ≤ 4.4 cm at f2220–2228). Right-hand IK target lifted over each press;
depth now 0 (0.04 cm at f1064); test renders show the fingers resting on the domes. sha256 ec287539… in `pack_full.sha256`.
