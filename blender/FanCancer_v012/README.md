# FanCancer_v012: the from-scratch rebuild (batch 1, film 30)

**Status: ON HOLD.** I built it in 2 fix rounds, as the brief allows, plus a check-script pass. My own watch of the final preview finds the story clear, and every set switch lands. The fresh reviewer still marked check 3 FAIL; each item and my answer are in `review/CHECK3.md`. Watch `review/preview.mp4` (the preview of this exact file) before it goes to the client.

It is one continuous camera through five sets: the rink, a skin cross-section, the clinic, her home and the rink again. Every set switch happens on a frame filled by the mole or by a phone screen. It is built to the client's VO (the v011 recording), frames **1–2120** at 60 fps.
- Render sheet: `SETTINGS.md`.
- Attribution: `CREDITS.md` (all CC0, so no credit line is needed).
- Scripts: `scripts/` (00 textures, 01 build, 02 animate, 02b call screen, 03 package; `run_all.sh` rebuilds everything).

## The film
- **The rink.** From the ice: the DA KRAS FILMS boards, a skater gliding past, the equipment manager (royal-blue staff jacket) in the team box, and the fan (yellow tee) behind the stands glass. The camera orbits him and pushes into the mole on the back of his neck.
- **The skin.** The same mole on a real-scale skin cross-section (epidermis, dermis, fat, muscle, vessels, follicles). The camera drops to the cut face, where dark cancer cells spread down into the dermis, then rises back into the mole.
- **The note.** Out of his neck to her face through the glass: she hesitates, glances round and nods. She types the note (big blurred letters, unreadable) and presses the phone flat to the glass. He turns round, reads it from a side view, turns and walks off along the box. The camera follows his neck into the mole.
- **The clinic.** The same mole, then the doctor (teal scrubs) checks it with a dermatoscope held in her fist. The camera rounds to his worried face ("it was cancer"), then back to a bandage on his neck and his relieved exhale.
- **The post.** He taps a post on his phone and share icons rise from it ("the story spread"). The camera pushes into his screen.
- **Home.** The same post on her phone. She looks up, her hand goes to her chest, and she beams. A video call opens on her phone: it shows the rink, and the camera pushes into it.
- **The presentation.** The rink: the man and the red player, then a pan to her holding the big $10,000 cheque by its edges. The blue player, cheering fans and confetti, then a crane up to the logo boards.

## The client's rebuild rules
- **One model per character:** the fan, the manager, the doctor, two players and three fans. All are MakeHuman CC0 with real garments, thickness and no open edges.
- **No onesies:** real CC0 tee, jacket, jersey and jeans garments, recoloured with the prints removed.
- **No hats** (the old "floating hat" fault). A real short hairstyle, with the fringe trimmed off her eyes.
- **Every held prop is gripped.** Her phone sits in her palm or is pinched at its edge. The dermatoscope and the cheque are keyed in the world with the fist keyed on them.
- **Mandatory checks on the final file:** clip_scan has 0 bad ranges. The other flags are listed in `review/CHECK3.md`.

## Render check: PASS
On the exact file `FanCancer_v012_60fps.blend` (90 MB, md5 c94d8931b39f13267a2aa80603738138), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, and the VO sound is packed.
- No drivers, no Python and no errors. The only console warnings are a Blender deprecation notice from the check script itself and the CUDA-not-found notice on this GPU-less machine.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–2120, PNG to `//render/FanCancer_v012_####.png`, and the VO strip at frame 1.
- Cycles, 24 max samples, adaptive (threshold 0.05), OIDN, AgX Punchy.
- Three test frames rendered at full resolution on a 4-core CPU with no GPU: **f60 in 71 s, f1000 in 73 s, f1950 in 90 s** (all 120 s or less). None is black, empty or pink.

Mandatory checks on this file: clip_scan has 0 bad ranges, and limb_check has no ARMBACK and no PROPHEAD. The remaining flags are explained in `review/CHECK3.md`.
