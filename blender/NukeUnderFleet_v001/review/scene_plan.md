# C02 "They Put a Nuclear Bomb Under a Fleet": scene plan (blocking)

The film is built from scratch in `blender/NukeUnderFleet_v001/`. It is 1080×1920, 60 fps, Cycles, with ONE continuous camera and no cuts.

Timing is blocked at 2.4 words/s from 0.3 s. Each beat has its own frame block (`beats.json`), so the client VO can retime it beat by beat. Every event is keyed: no Scene Time, no particles.

The blocking board is `review/blocking_board.jpg`. It has 37 stills at 270×480, each stamped with its frame number. It is a rough first pass: the cloud, foam and lighting look are not final.

## Cast and set
- **LSM-60:** a 62 m landing ship, built from parts so it can come apart. It has the round conning tower to starboard, the open well deck, the bow doors and **"60"** painted on both bows. It sits on ground zero.
- **The bomb:** a watertight steel caisson with ribs, yellow bands and a lifting eye. It hangs on a steel cable from a davit over LSM-60's starboard side, 27 m (90 ft) down.
- **The fleet:** 7 grey warships at anchor 170–650 m out: two battleships, two cruisers, two destroyers and a carrier. They are CC-BY models, repainted haze grey with black boot-tops and red anti-fouling. Foreign flags and markings are removed.
- **The lagoon:** deep blue-teal in the middle, turquoise shallows toward a ring of sand islets with palms 3–4 km out.
- **3 sailors:** one MPFB model each, in the 1946 working uniform: a chambray shirt or white tee, dungarees and a white Dixie-cup hat seated on the head bone. Their only contacts are feet on the deck and hands relaxed at their sides. No props are held.
- **Logo:** DA KRAS FILMS is stencilled in white on an olive-drab wooden crate on LSM-60's well deck. It faces the camera, readable at about frames 394–560 (about 2.7 s).

## Beats (frames at 60 fps; blocking timing)
| # | Frames | VO | Image | Camera | Action |
|---|---|---|---|---|---|
| 1 | 1–219 | "They lowered a nuclear bomb 90 feet underwater…" | **Frame 1:** the bomb caisson fills the frame under water, already dropping, with bubbles streaming and light shafts | Starts 3 m from the caisson, follows it down into the blue, then tilts up the cable to LSM-60's hull silhouette | The bomb sinks fast, the winch brakes it at 27 m, it bounces on the cable and swings |
| 2 | 219–394 | "…then positioned military ships directly above it." | The hull rises out of the blue, then breaks the surface beside the white **60** on the bow, rises over the rail and looks aft along the well deck | **Through-object move:** up the cable and through the water surface, then over the rail | The cable is taut, bubbles rise, the swell slaps the hull, and the sailors start walking |
| 3 | 394–744 | "The Navy wanted to know whether warships could survive a nuclear explosion at sea." | The **logo crate** is in the foreground. Three sailors walk toward camera down the well; Sailor 2 glances up at the camera, worried. The crane up shows the whaleboat pulling away with the crew, then the fleet reveal from 160 m up | Backs away ahead of the sailors, then a crane up and a sweeping rise to the fleet wide | The walk (feet planted, arm swing, head turn). The decks are cleared: the crew leaves in the whaleboat with a wake. No people remain on any ship at detonation |
| 4 | 744–944 | "So in 1946, they detonated it." | LSM-60 alone on the calm lagoon, 300 m away on an 85 mm lens, warships either side | A fast dive from high to the water line, pushing in | **"detonated"** (f894): a flash under the water, a dark shock ring races outward and the water glows |
| 5 | 944–1319 | "The ship sitting almost directly above the bomb, LSM-60, was completely pulverized." | A white water dome bulges up and lifts LSM-60 on its top. On **"LSM-60"** (f1144) the column bursts through and LSM-60 breaks into its parts (hull sections, tower, mast, gun tub, deckhouse) and steel debris, flung up and out against the sky. Then the full Baker-type column and cauliflower cap, with the fleet tiny at its foot | **Speed ramp:** a slow orbit while the dome rises (slow motion), then a fast pull back and up to 1.4 km so the whole column fits | Dome rising, the column bursting, spray jets, LSM-60's pieces tumbling and falling back into the spray, and the ring wave leaving |
| 6 | 1319–1469 | "Other ships began sinking almost immediately." | A destroyer rolls hard and goes down stern-first, and a battleship capsizes, as the ring wave and the rolling base surge reach them. The column collapses behind | Down from the wide onto the destroyer on a 50 mm lens, staying outside the surge | Ships heave, roll and sink. The column falls back. Foam churns |
| 7 | 1469–1944 | "And even some that survived the initial explosion were hit with such extreme radiation that they were eventually destroyed." | The low base surge rolls over the surviving carrier's deck and turns **sickly green**. The survivors' hulls pick up a glowing green stain. The light turns late-afternoon; the carrier settles by the stern ("eventually destroyed") | From above and outside the surge, looking down on the mist washing over the deck, then rising wide over the green-stained survivors | Mist rolling and the green glow spreading. The carrier lists and settles, and the clouds dissipate (puffs shrink away; no transparency fade) |
| 8 | 1944–2219 | "The experiment was supposed to test how tough the ships were." | The battered, green-stained carrier is listing hard, with water lapping its flight deck | A descending pass along its hull | The carrier keeps settling and the others rock in the swell |
| 9 | 2219–2535 | "Instead… the ship closest to the bomb was practically erased." | The empty water where LSM-60 was: concentric rings spreading, a fading patch of foam, and nothing else. The last floating fragment of hull plate with **"60"** on it slips under on **"erased"** (f2444) | A slow push-in from 300 m to 120 m, looking down on the rings | Rings spreading, the fragment sinking, and the water settling |

## Rules applied
- **Frame 1 is in motion:** the bomb is already dropping past the lens.
- **Every beat is an action:** sinking, walking, leaving, exploding, breaking, sinking, rolling mist.
- **Aggressive camera:**
  - push-ins
  - a rise through the water surface (the through-object move)
  - a dive
  - an orbit
  - the speed ramp on the detonation
  - a crane up for the reveal
- **Camera safety:**
  - The camera never goes inside the clouds; it stays outside or above the column and the surge.
  - It never passes through a ship or a person.
  - The horizon stays level (world-up look-at, PCHIP path).
- **No people at the detonation:** the sailors leave in the whaleboat, out of frame to the north-east, before beat 4.
- **Faces:** Sailor 2's worried glance up is the face close-up (frames ~460–560). No one is near the blast.
- **Contacts:** feet only. Hands hang relaxed with IK targets beside the thighs, so there are no grips and no held props. The hats are bone-parented and seated on the head.
- **One instance of each story object:** LSM-60's parts are the same objects that fly apart. The fragment appears only while ground zero is off-screen.

## To finish after the plan check (detail pass)
- **Clouds:** smaller, softer, denser puffs so the column, cap and surge read as spray, not cotton balls. The column will be darker grey at its base, the cap brown-grey underneath, and the spray jets streaked.
- **LSM-60's break-up:** bigger, closer and readable.
- **Ending:** foam as broken ring bands on the ripple crests, not a white disc.
- **Hands and faces:** full-resolution crops of every sailor hand and face, a blink and the worried brow.
- **Underwater:** caustic light on the caisson and the light shafts, tuned.
- **Ships:** more detail on the near ones.
- Then the preview, the self-QC and the VO retime once the client's mp3 arrives.
