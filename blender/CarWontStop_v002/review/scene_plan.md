# C01 "His Car Wouldn't Slow Down": scene plan (CarWontStop_v001)

1080×1920, 60 fps, Cycles, **one continuous camera**, built from scratch. Night, deep colour: navy-to-violet sky,
orange sodium lamps, a deep-red sedan, red brake and signal lights, cool cyan dash light inside the cabin.

**Timing (blocking, no VO yet):** 2.4 words/s from 0.3 s (+0.4 s per "..."). Every beat is generated from its own time
block in `scripts/timing.py`, so when the VO arrives I put the word times in `vo_beats.json` and **re-run the build**:
nothing gets time-stretched. Film = frames 1–2815 (46.9 s); hard cut to black at f2795, right after "hold on".

**How it's staged:** the car stays at the origin and the world (road, lamps, signs, traffic, the intersection) scrolls
past it at the car's speed. The four people sit in the car (one MPFB model each, real MakeHuman garments).
Seats: Mark drives (front left), his wife front right, the daughter rear centre, the brother-in-law rear right.
The rear-left seat stays empty because the camera leaves the car through that window in B5.

**Assets:** red sedan "Kiri '86" (CC-BY, full interior), traffic from "Generic passenger car pack" (CC-BY), box truck
"LCT 3000 '95" (CC-BY). Badges, number plates and the "4X4" car removed. The signs, the speedometer dial and the
road paint are generic textures made in `scripts/00_textures.py`. No brands.

**Logo:** the DA KRAS FILMS logo (white on a deep-blue panel) on a lit **roadside billboard** in B1, readable about
f250–340 (1.5 s) from the chase camera. No logo near the crash moment.

| Beat | Frames | VO | Image (the action) | Camera |
|---|---|---|---|---|
| B1 | 1–468 | "The freeway ended in half a mile... and his car was still doing 120 miles an hour." | **Frame 1:** a low ground-level view of the red sedan screaming at the lens at night, sparks pouring off its glowing red-hot brakes. It blasts past the lens, then the "FREEWAY ENDS ½ MILE" gantry sign rushes overhead and the logo billboard flies by. Slower cars get torn past in the right lane. | On the asphalt, still in the world while the car passes 2 m away (the car fills the frame, whip-tracked at ≤ 22°/frame). Then a speed-ramp chase up behind it (sign read f120–195, billboard read f250–340). Then a swing low along the left side to the front of the car. |
| B2 | 468–793 | "Mark Saylor was driving a loaner car with his wife, daughter, and brother-in-law" | Inside: Mark's white-knuckled hands locked on the wheel; his wife's frightened face; the daughter and the brother-in-law in the back. The speedometer needle is pinned at 120 and quivers. | **Through the windshield** into the cabin (between the front heads). It pans Mark → his hands → the wife → the back seat, then a macro on the speedometer in the centre of the dash (f/8+). |
| B3 | 793–993 | "when the brakes suddenly stopped slowing them down." | Mark's foot stamps the brake pedal: it goes all the way to the floor, three times, and nothing happens. The needle stays at 120. | It dives from the gauge down into the driver's footwell (between his right shin and the console) onto the pedal and shoe, then rises back to the needle. |
| B4 | 993–1368 | "His brother-in-law called 911 from inside the speeding car, telling the dispatcher they couldn't stop." | The brother-in-law, phone at his left ear, his face lit by the phone glow, shouting. The daughter is beside him, scared. Orange lamp light sweeps through the cabin every second. | It rises over the front seat backs (between the headrests) and holds a medium close-up on him, with a slow push, a turn to the daughter and back. |
| B5 | 1368–1517 | "Mark kept trying the brakes..." | Mark's strained face, his foot pumping (pedal keyed). Through the far windows, slower cars are torn past. | It crosses the empty rear-left seat and **exits through the rear-left window**, then swings forward outside to look in through the driver's window at Mark. |
| B6 | 1517–1792 | "but ahead of them was an intersection filled with stopped vehicles." | Up over the roof: the freeway ends (the median barrier stops at a yellow crash cushion). Far ahead, an intersection: a red signal over every lane, a queue of stopped cars with their red brake lights, a box truck, and lit shops on the corners. | A **speed-ramp dash ahead**: it climbs over the car and races about 900 m down the road at drone height, decelerating to hover above the queue at the red light. |
| B7 | 1792–2142 | "And at 120 miles an hour, half a mile disappears in about 15 seconds." | Looking back up the road: the car's headlights and sparks coming at the queue. Then riding the hood: the painted countdown "0.5 MI … 0.1 MI" rushes under the car while the red lights grow ahead. Lamp streaks give the speed lines. | It **whips 180°** at the hover and dives back up the road to meet the car (speed ramp), swoops over it and turns to ride just above the hood, looking forward. |
| B8 | 2142–2541 | "The last thing his brother-in-law told the dispatcher was that they were approaching the intersection..." | The brother-in-law shouting into the phone. Then, over the front seats, through the windshield: the red brake lights and the red signal growing fast. | **Down through the windshield** again, a close-up on him, then a turn forward over the seat backs to the road ahead. |
| B9 | 2541–2795 (black to 2815) | "and then told everyone inside the car to hold on." | Everyone braces. The daughter's hand grabs her mother's hand, reaching back between the seats; fear on her face. Mark's arms lock on the wheel. The red lights fill the windshield. **CUT TO BLACK on "hold on"**, before any impact (no crash shown). | It holds on the daughter and the joined hands, whips forward, then **rushes between the front heads, through the windshield, at the red lights**, with a hard cut to black at f2795. |

**Built to the lessons:**
- Fewest hand contacts: Mark's two wheel grips (`grip_object` on the rim), the brother-in-law's phone (Child Of his wrist,
  calibrated grip), the wife's palm on the dash, and one hand-to-hand grab in B9. That grab is the riskiest contact: it gets a
  full-resolution crop check, and if it fails it falls back to the daughter gripping the seat back.
- Faces with emotion on every interior beat (brows, jaw, squint keyed): fear (wife, daughter), strain (Mark), shouting (brother-in-law).
- The camera moves only through empty space: windshield and window glass are thin and see-through, and the path stays
  ≥ 20 cm from heads and seat frames. Level horizon. No hold over 2 s.
- No particles or Scene Time: sparks are keyed looping streaks; everything is generated from the beat table (retime-safe).

## Blocking board (`review/blocking_board.jpg`, 270×480, 6 spp)
Frames, left to right and top to bottom: 1, 12, 30, 150, 300, 420, 540, 600 / 700, 780, 870, 1100, 1250, 1460, 1600, 1720 / 1830, 1950, 2050, 2250, 2480, 2600, 2700, 2790.

**Known blocking gaps (all fixed in the build pass):**
- The needle isn't keyed yet: it reads 80 and must sit pinned at 120.
- The footwell (f870) is too dark: it needs a footwell light and a pedal macro with DOF.
- B4 (f1100/1250): the wife's seat back fills the lower half. The camera goes higher and closer to the brother-in-law; his face also needs a rim light.
- B7 dive (f1830–2050): the car reads too small and dark, so the camera meets it sooner. The headlights, sparks and countdown paint need to be brighter.
- B9 (f2600): the hand grab isn't staged yet, and the daughter's face needs to show.
- Faces need the rim light, SSS and catchlights (quality bar), plus a haze in the headlight beams.
