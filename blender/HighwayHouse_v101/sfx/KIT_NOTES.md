# C32 SFX kit: sources and licences

Every file in this folder is **procedurally synthesised** by `../synth_kit.py` (numpy + scipy;
deterministic seed 32). No third-party recordings are used, so there is no attribution requirement.
Licence: original work made for this project and released as CC0 / public domain.

Why synthetic: download hosts for CC0 packs (kenney.nl) are blocked by this environment's network
policy (HTTP 403 from the proxy), and Freesound needs an API key. Re-run `python3 ../synth_kit.py`
to regenerate the kit byte-identically.

Format: 48 kHz, 16-bit PCM. Peak-normalised to -1 dBFS (loops: -3 to -6 dBFS) with short fades;
the cue gains in `cues.json` set the final level.

| File | What / how it is made | Sync point inside file |
|---|---|---|
| traffic_bed_loop.wav | 10 s seamless loop: 26 doppler pass-bys (cars + 20% trucks, 18 to 55 m) folded circularly over a brown-noise road rumble | n/a (loop) |
| traffic_bed_muffled_loop.wav | the same bed low-passed at 450 Hz (road heard from inside the tunnel) | loop |
| car_passby.wav | close car, 5 m, 28 m/s: tyre noise + engine harmonics, delay-line doppler, 1/r gain, air absorption, pan sweep | closest approach at 2.01 s |
| car_passby_distant.wav | same model, 30 m | 2.0 s |
| car_overhead_rumble.wav | car passing over the culvert: low-passed 380 Hz + tunnel reverb | 2.0 s |
| truck_passby.wav | heavy truck 9 m, 20 m/s: 38 Hz diesel stack, brown-noise rumble, trailer rattle, doppler | 2.53 s |
| air_whoosh.wav | drone/air whoosh: band-pass sweep of pink noise, 2.4 s swell | peak about 1.2 s |
| soft_whoosh.wav | short camera-push / whip-pan whoosh | peak 0.42 s |
| timelapse_whoosh_stream.wav | 11 overlapping L/R streaks over 2.2 s | n/a |
| step_wood_1..3.wav | heel + toe on porch boards: modal body (95 to 690 Hz) + click + thud; var 3 has a board creak | onset 0 |
| step_grass_1..3.wav | soft thud + granular blade crunch | onset 0 |
| step_concrete_tunnel_1..3.wav | heel/toe click on concrete + early reflections and 0.75 s RT tunnel reverb | onset 0 |
| step_gravel_1..3.wav | thud + two dense granular stone clusters (heel, toe) | onset 0 |
| paper_flick.wav | cheque snap + crackle | onset 0 |
| fabric_rustle.wav | two cloth swishes (head shake / gesture) | swishes at 0.15 s and 0.45 s |
| door_creak.wav | screen-door hinge creak (stick-slip resonator) | onset 0 |
| door_spring_slam.wav | spring twang + hinge creak + swing air, then wooden slam with mesh rattle and a small bounce | **slam at 0.40 s** |
| excavator_idle_clank.wav | 36 Hz diesel idle + periodic track clanks, 4 s | n/a |
| hydraulic_hiss_stop.wav | bucket hydraulic hiss + whine, then a metal/earth stop thud | **stop at 0.32 s** |
| bulldozer_rumble.wav | 27 Hz heavy diesel + slower track clank, 4 s | n/a |
| asphalt_paver.wav | diesel + high hiss + mid scrape, 3 s | n/a |
| road_roller_thump.wav | two heavy drum thumps (42 to 95 Hz) + vibration | thumps at 0 and 0.42 s |
| spray_paint_hiss.wav | aerosol hiss, 1.3 s | onset 0 |
| plate_chatter.wav | ceramic tick cloud (2.3 to 4.6 kHz modes) with rising then falling density, 1.6 s | n/a |
| cup_rattle.wav | fewer, lower ceramic ticks, 0.8 s | n/a |
| frame_creak.wav | picture-wire/nail creak, 0.45 s | onset 0 |
| frame_thud.wav | wooden frame landing on the counter + small bounce | onset 0 |
| car_start_pull_away.wav | starter crank (0 to 0.7 s), catch, idle, rev, pull away with tyres and receding distance, 4.8 s | engine catches at 0.7 s |
| tyre_roll_asphalt.wav | close tyre roll on asphalt + pebble ticks, 3 s | n/a |
| birdsong_loop.wav | 10 s seamless loop of FM chirp phrases from 3 "birds" in a small reverb | loop |
| room_tone_loop.wav | 10 s seamless loop, low-passed (no hiss) interior tone | loop |
