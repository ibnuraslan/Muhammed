# C18 JungleSoldier_v001: scene plan

**Film:** He Kept Fighting A War That Had Ended 30 Years Earlier
**Spec:** 1080×1920, 60 fps, Cycles, one continuous camera (no cuts), AgX Punchy, deep saturated jungle greens under a cyan sky.

**Status:** blocking. `blocking_board.jpg` holds 24 stills (270×480) from the real build, with the planned camera and acting already keyed. Detail, faces, hands and polish come next.

**Timing:** blocked at 2.4 words/s from 0.3 s, giving frames 1–3392 (56.5 s). Each beat is keyed in its own frame block, so it can be retimed to the client VO beat by beat.

## Cast and set
**Cast**
- **The soldier** is one MPFB model: a young Asian man in a generic olive field uniform (a real MakeHuman shirt and trousers, recoloured, with no insignia).
  - Over the decades the uniform fades and gets patched, his hair greys and the old-skin texture blends in.
  - Generic: no real face or name.
- **The commander** is one MPFB model: an old Asian man in a khaki officer jacket and trousers. Also generic, with no real face or name.

**Set**
- **The clearing:** a sunlit floor ringed by real CC-BY palms, banana plants, monstera and big jungle trees. THE TREE (a buttressed jungle giant) is where he lives for 30 years.
- **The hideout:** a palm-thatch lean-to with rice sacks and an olive supply crate. The crate carries the **DA KRAS FILMS** stencil (logo) on its front.
- **The island:** 1.4 km of jungle hills in a turquoise sea, for the aerial beats.

**Aircraft** (all flat-painted, no national markings)
- A twin-engine drop plane
- A WWII-era prop fighter
- A later jet fighter

**Leaflets:** about 7,000 real paper leaflets with a red/white/blue band, a printed picture block and grey print lines (no readable text). They are a geometry-nodes rain driven by a keyed clock, so they follow a VO retime. They tumble down and settle on the floor.

## Beats: image, camera move, action
| # | Frames / s | VO | Image + action | Camera |
|---|---|---|---|---|
| 1 | 1–368 / 0–6.1 | Leaflets started falling… WWII was over. | **FRAME 1:** we look straight up from the jungle floor. The drop plane roars over the canopy, spewing a blizzard of leaflets that tumble down toward the lens. They rain through the trees onto the soldier crouched in the undergrowth, eyes tracking the plane. One leaflet flutters down in front of him and his right hand **snatches it out of the air** (thumb-and-index pinch, f300). He brings it up and reads it. | Low upward shot from the floor (18 mm), tilting down and falling with the leaflets, then pushing in to a medium close-up on his face and the leaflet. |
| 2 | 369–518 / 6.1–8.6 | But he refused to believe them. | His eyes narrow, his brow drops and his fist **crumples the leaflet** into a ball. He **flings it down** onto the leaflet-strewn floor and shakes his head. | A close orbit on his face, then a whip down after the ball to the ground. |
| 3 | 519–893 / 8.6–14.9 | He thought the enemy… trick him into leaving the jungle, | He rises, scans the sky for the enemy, then turns and stalks back into the jungle in a crouched pace, stepping over the leaflets still falling. | Low angle up at him rising, then a ground-level tracking shot beside him through the clearing. |
| 4 | 894–1243 / 14.9–20.7 | so he stayed hidden… war still happening. | He crouches at his hideout beside the stolen-rice crate (**logo reads in full, about f900–1000, 1.7 s**), head turning, watching the sky. | Medium on his face and the crate, then a big **crane up** over the canopy to the island and the leaflets still drifting. |
| 5 | 1244–1543 / 20.7–25.7 | He survived on coconuts and stolen rice while watching aircraft pass overhead. | The camera dives back down. He grabs a coconut and **smashes it on a rock**: it cracks into two halves with white flesh and a splash of water (f1318). He drags a stolen rice sack in by its neck. An engine roar: he freezes and looks up. | A fast dive from 22 m to his face behind the rock, then a low push-in on the strike, the sack drag, and the upward look. |
| 6 | 1544–1968 / 25.7–32.8 | Whenever he saw military planes… still going on, | A prop fighter **screams low over the canopy**, leaves thrashing. He **sprints** to THE TREE and presses his back to the trunk, eyes darting skyward: proof the war goes on. | A **whip-pan up** after the fighter, a running track behind him, a close-up against the trunk, then a fast rise into the sky after the fighter. |
| 7 | 1969–2168 / 32.8–36.1 | without realizing… completely different conflicts. | In the sky the WWII fighter dives into a cloud bank, and a **jet fighter bursts out** of it (the era changes inside the cloud). | Chases the fighter **through the cloud** (the through-object move: about 12 frames of white), then a speed ramp on the jet banking away. |
| 8 | 2169–2318 / 36.1–38.6 | This continued for almost 30 years. | The jet streaks low over the island. Under the same tree the soldier sits against the trunk while the sun races round (time-lapse light). **He has aged**: grey hair, faded and patched uniform, old skin. | A dive with the jet back into the clearing, then a push-in to his aged face. |
| 9 | 2319–2618 / 38.6–43.6 | The only person… his former commander, | The old commander in khaki **walks into the clearing** and calls out. The soldier starts up, grabs his rifle from against the trunk and steps out to face him. | An orbit from the soldier to the commander walking in, ending in a two-shot. |
| 10 | 2619–2918 / 43.6–48.6 | who travelled… ordered him to stop fighting. | The commander **points** at him and gives the order, then a flat-hand "stop" cuts the air. The soldier stands rigid at attention, rifle upright in his left hand, his face cracking. | Push-ins alternating between their faces, then back to a two-shot. |
| 11 | 2919–3118 / 48.6–52.0 | Only then did he hand over his rifle | He **salutes**, then holds the rifle out upright. The commander's hand closes round the barrel just above his: **real hand-to-hand contact on the rifle**. The soldier lets go. | A close-up on the salute, then a push-in on the two hands on the rifle. |
| 12 | 3119–3392 / 52.0–56.5 | and leave a war that had ended decades earlier. | Relief: his eyes close, a breath, a small smile. They walk out of the jungle together toward the light, the commander carrying the rifle. | A close-up on his face, then a pull-back and crane up as they walk past toward the sea light. |

## Rules applied
**Fewest hand contacts.** Each grip is solved hand-first, with the prop riding the hand bone (Child Of):
- the leaflet pinch
- the crumpled ball in the fist
- the coconut cupped in the palm
- the sack neck
- the rifle as a vertical rod: one hand each, the commander's hand 22 cm above the soldier's

Each of these gets checked in full-res crops.

**Other rules**
- No arm crosses a body, and there is no rifle unslinging (that would put the arms behind the back).
- Relocations of the soldier happen only while the camera is in the sky.
- Exactly one instance of each story object: the whole coconut hides on the strike frame as the two halves appear, and the leaflet swaps to the ball inside the closed fist.

## Fixes already queued from this board (before the preview)
- The fern asset renders as flat cards that block the lens (f600, f850, f1420, f2420, f3350). Remove it near the camera paths and use monstera and banana plants instead.
- The long aged hair reads as female (f2318–f3200). Keep his short hair and grey it, with old skin and a faded uniform.
- Make the crate logo face read at f900–1000 and check it in the preview.
- The rifle model carries a loose cartridge clip (f3080). Strip it.
- Lower the crumpling fist so it never covers his face (f440).
- B10 needs the commander's face, not the back of the soldier's head (f2800).
- f1318 (the strike) is too dark: add a fill light and clear the plants.
- Brighten the floor under the canopy.
