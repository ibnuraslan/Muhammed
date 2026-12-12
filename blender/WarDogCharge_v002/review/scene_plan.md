# C08 WarDogCharge v001: scene plan

The dog that charged a machine gun nest. 1080×1920, 60 fps, Cycles, one continuous camera.
Timing is the placeholder 2.4 words/s from 0.3 s (96 words, frames 1–2455, 40.9 s). Each beat is keyed in its own
frame block, so it can be retimed per beat when the client VO arrives.

## Look and set
- Bright, saturated WWII-generic battlefield: rolling ochre-green field, a vivid blue sky with soft clouds, white-grey
  smoke plumes (alpha cards and emissive puffs, no volumes), orange-yellow tracer streaks, dirt bursts as hand-keyed debris.
- **Our side** (handler + 2 soldiers): olive one-piece field uniforms (MakeHuman worksuit, tinted), olive M1-type helmets
  (plain, no text). **Enemy** (3 soldiers): slate-grey uniforms and grey helmets. No insignia, flags or text anywhere.
- **The dog**: one rigged German Shepherd (CC-BY Sketchfab rig), with a brown leather harness and a leash ring.
- **The nest**: a horseshoe of real sandbags (CC-BY), front wall 1.3 m with a wide firing slot, a lower back wall
  (0.8 m) with an open entrance, a tripod machine gun (CC-BY) in the slot. 40 m away across no-man's land (craters,
  barbed-wire coils, steel hedgehogs).
- **Logo**: DA KRAS FILMS stencilled on an ammo crate on our trench parapet (f1–~120, white logo on dark green wood),
  and on the canvas banner behind the medal ceremony (~f2150–2455, the main placement, ≥2.5 s, flat-on).

## Beats (frame = 1 + round(word time × 60))

| # | Frames | VO | Image and action | Camera |
|---|---|---|---|---|
| 1 | 1–193 | The dog broke free from his handler | **Frame 1, in motion:** the dog is already clawing up over our sandbag parapet toward the lens, tracers whipping overhead, a dirt burst on the left. The leash runs taut from the harness down to the handler's fist (he crouches in the trench, face straining). On "broke" (f69) the leash clip snaps: the loose end whips back into the trench, the handler lurches forward, mouth open shouting, hand reaching. | Low, ground level just beyond the parapet, looking back at the dog and the handler; pulls back fast and swings to the dog's side as it lands. |
| 2 | 194–418 | and ran directly toward an enemy machine gun position | Full gallop across no-man's land: dirt bursts kick up around the paws (bullets), smoke drifts, he leaps a barbed-wire coil, ears back, tongue out. | Ground-skimming tracking shot at 0.35 m alongside the dog, moving at his speed, slowly arcing from his side to a front-¾ angle (his face toward us). |
| 3 | 419–568 | that was firing at his unit. | The nest ahead: the gun hammers, muzzle flash, tracers stream back over the dog toward our line; two enemy faces behind the gun. | **Through-object move:** the camera rises over the dog and rushes ahead, through the wide firing slot past the gun (≥0.4 m clear), into the nest over the soldiers' heads, then turns back to face the slot. Speed ramp in. |
| 4 | 569–768 | When he reached it, he jumped inside | The dog bursts over the sandbag rim against the sky (slow-motion ramp on "jumped", f694), front legs reaching, dirt and sand spraying from the bags; the gunner turns, eyes wide. | Inside the nest, low, looking up at the rim; the dog flies over the lens line (≥0.8 m above it). |
| 5 | 769–993 | and began attacking the soldiers with his teeth and claws. | He lands, lunges and clamps onto the gunner's sleeve (forearm, PG-13, no throat), shaking his head; the gunner falls back against the wall; the tripod gun is knocked over and tips onto its side; the loader scrambles back. Sand puffs, spent casings bounce. | Tight orbit around the dog's snarling face (jaw open, lips back, eyes fierce), the gunner's frightened face in frame. |
| 6 | 994–1193 | The soldiers panicked, and several of them surrendered. | The gunner and loader press back against the front wall and throw both hands up, open palms, faces terrified; the dog crouches, snarling, stepping forward. | Low behind and beside the dog's shoulder, orbiting to a ¾ view so both the dog's face and the two faces read. |
| 7 | 1194–1318 | One tried to run away, | The third soldier (at the back) scrambles out of the rear entrance and sprints away across the field. | Whip-pan following him out of the entrance, the camera rising over the low back wall. |
| 8 | 1319–1518 | but the dog chased him down, grabbed him, | The dog launches after him, gains fast, leaps and catches his sleeve on "grabbed" (f1469); the runner stumbles to his knees and onto his side, dust bursting. | Low tracking shot alongside the chase, then an orbit as he goes down. |
| 9 | 1519–1693 | and dragged him back toward the others. | The dog backs up, pulling the sleeve; the soldier slides on his back across the dirt (dust trail, heels dragging) toward the nest, where the two others still stand with hands up. | Ground-level, behind the dragged soldier's head-height side, pulling along with them; the nest and the surrendered pair in the background. |
| 10 | 1694–1843 | He was injured during the fight, | Close on the dog: a small clean red graze on his right foreleg; he limps one step, ears flatten, a wince, then he lifts his head. | Push-in from a ¾ medium to a close-up of the leg and face (f/8+). |
| 11 | 1844–2143 | but he kept attacking until the threat to his unit was gone. | He stands guard on the back wall, barking at the three enemies who now kneel with hands on helmets; our handler and two soldiers run in from the background, rifles lowered; the smoke thins and the sun breaks through. The handler kneels beside him, hand on his back. | Orbit around the dog on the wall (low angle, sky behind), ending in a push to his eye (eye fills the frame, still sharp). |
| 12 | 2144–2455 | Afterward, he was awarded multiple medals for what he had done. | Pull back out of the eye into the ceremony (later, golden light, camp tents): the dog sits proudly; the handler kneels and clips a bar of three medals onto the harness (one pinch grip, Child Of the hand, released onto the harness); he stands and salutes; the two soldiers in a line behind salute; the DA KRAS FILMS banner behind them. Ends on a slow push-in to the dog's eyes. | Eye pull-back (the match move through the macro of the eye is the only location change), a crane down to the medal at chest height, then a slow push-in. |

## Safety notes (from LESSONS_LEARNED)
- Hand contacts kept to five: the handler's leash fist (B1), the hands-up poses (open, no contact), the handler's hand on
  the dog's back (B11), the medal pinch (B12) and the salutes (hand at the brow, kept off the helmet rim).
- The dog's mouth on the sleeve: the jaw closes on the sleeve surface, not inside the arm (checked with full-res crops).
- Helmets are Child Of the head bone and sit on the head; the leash is a curve hooked to a harness ring.
- Camera: horizon level (Track To), only through empty space; the firing slot is 1.4 m wide × 0.7 m tall and the camera
  passes through its centre line, clear of the gun.
- PG-13: bites only on sleeves, no blood beyond one small clean red graze, the gun never fires at people on screen.
