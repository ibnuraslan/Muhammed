"""VEYR - THE SHADOW MARKET : shot list v2 (studio-craft rewrite, follows STUDIO_PLAYBOOK.txt).
List of dicts in SHOTS. Ids 010.. step 10. 'act' = setup / market / heist / reunion (pacing bands).
Production: 3-day schedule, CPU render, animation on twos, 2D black shadows with amber glow,
painted mattes + 2.5D parallax for aerials/extreme wides, crowds from repeated extras.
Sets: LOWER (street/market + bakery front), MARKET (Shadow Market int), APT (apartment),
UPPER (jewellery street + restaurant facade), BRIDGE, MATTE (painted aerials)."""

LOWER, MARKET, APT, UPPER, BRIDGE, MATTE = ("Lower City street/market", "Shadow Market int", "Apartment",
                                            "Upper City jewellery street", "Bridge", "Painted matte")
GOLD = "Upper City gold/emerald/bronze, amber lantern hot spots"
LOWC = "Lower City charcoal/blue, Elias rust scarf the only saturated accent"
HOME = "home: warm amber"
MKT = "market: teal/violet, gold lanterns the only warm accent"
HEIST = "heist: gold against black"
CANDLE = "reunion: warm candlelight returns"

SHOTS = []
def sh(scene, act, set, seconds, size, angle, lens_mm, move, foreground, subject, background, key_light, palette,
       action, acting="", dialogue="", sfx="", music_cue="", transition="cut", render_cost="low", tech="3D"):
    SHOTS.append(dict(id=f"{(len(SHOTS)+1)*10:03d}", scene=scene, act=act, set=set, seconds=seconds, size=size,
                      angle=angle, lens_mm=lens_mm, move=move, foreground=foreground, subject=subject,
                      background=background, key_light=key_light, palette=palette, action=action, acting=acting,
                      dialogue=dialogue, sfx=sfx, music_cue=music_cue, transition=transition,
                      render_cost=render_cost, tech=tech))

# ---------------- SCENE 1  A City Divided (setup, 5-6 s, static/slow push) ----------------
sh(1,"setup",UPPER,6,"ECU","eye",100,"pull","curved lantern glass, rain beads","trapped shadow pounding both palms on the glass",
   "out-of-focus restaurant bokeh, gold","inside the lantern: amber core glow, back-lit",GOLD,
   "HOOK. Black shadow pounds silently inside a golden lantern; slow pull reveals the lantern hanging on the restaurant facade, diners laughing behind it.",
   "shadow's fists slow to a stop, head drops - despair read in pose only","","muffled thumps through glass, string quartet inside",
   "Mara's theme: solo celesta, two notes","cut","med","mixed")
sh(1,"setup",MATTE,6,"EWS","high",24,"crane","wet rooftop gargoyle silhouette","gold Upper City, thousands of lanterns","river mist, dark Lower City beyond",
   "warm city glow from below, cold moonlit sky",GOLD,
   "2.5D crane over the painted metropolis; a carriage (tiny) crosses a lit boulevard; the river divides gold from charcoal.",
   "","","rain, distant carriage bells","theme sustains","J-cut","low","matte+2.5D")
sh(1,"setup",LOWER,6,"WS","high",28,"lock","rusted factory gate bars","workers pour out (repeated extras); Mara among them, small","fog, gas lamps",
   "cold top light from a single gas lamp, blue",LOWC,
   "Locked-off through the gate bars: the grey tide of workers; Mara stops, scanning for her son.",
   "Mara: shoulders low, a tired exhale visible in the cold air","","whistle tail, boots on wet cobbles, rain","","cut","med","3D")
sh(1,"setup",LOWER,5,"INSERT","top",50,"lock","scrap tin shelter edge","Elias's hands twisting wire and a tin can into a little scrap bird toy","wet cobbles",
   "soft warm spill from a window, amber on his fingers",LOWC+"; rust scarf in frame",
   "HAND INSERT 1. Small fingers finish the toy's wing; it is crude, precious.",
   "","","tin clicks, rain on the shelter","celesta answer","cut","low","3D")
sh(1,"setup",LOWER,6,"MCU","high",85,"push","shelter post, dark","Elias looks up, sees her, face opens into a grin",
   "Mara bokeh in the crowd","rim from the gas lamp behind, warm window fill",LOWC,
   "He pockets the toy, scrambles out and runs into her coat; she lifts him off his feet.",
   "eyes widen, brows up, a beat of held breath before the grin","","small laugh, coat rustle","","cut","low","3D")

# ---------------- SCENE 2  The Price of Bread (market, ~3.5 s) ----------------
sh(2,"market",LOWER,3,"WS","eye",24,"pan","hanging butcher carcass silhouette","mother and son weave through the crowded market","stalls, haze, a dog",
   "lanterns of stalls, cold blue sky fill",LOWC,
   "Market bustle (repeated extras, on twos). Butcher shouts at a customer; kids chase the dog.",
   "","Butcher (OS): \"That's robbery!\"","crowd walla, haggling, cart wheel","","J-cut","med","3D")
sh(2,"market",LOWER,3.5,"MCU","high",85,"lock","bakery window frame, condensation","Elias's face lit warm by the bakery glow","bread loaves out of focus",
   "warm amber from inside the bakery onto his face only",LOWC+"; the bakery is the only warm window",
   "Elias stares at the bread; his stomach growls; he hides it.",
   "eyes on bread, slow blink, a swallow; embarrassed glance up at mother","","stomach growl, muffled bakery bell","","cut","low","3D")
sh(2,"market",LOWER,3.5,"INSERT","top",50,"lock","counter edge","Mara's palm: coins counted onto the counter - not enough","flour dust",
   "warm bakery key from top, amber",LOWC,
   "HAND INSERT 2. Coins slide one by one; the last slot stays empty.",
   "","","coin clinks, each one slower","theme, two notes, hesitant","cut","low","3D")
sh(2,"market",LOWER,3.5,"MS","low",35,"lock","bread rack","the Baker, kind but firm, shakes his head","bakery interior warm",
   "warm side key, rim",LOWC,
   "Baker slides the loaf back.","brows knit with regret, short exhale",
   "Baker: \"You're three short.\"","oven crackle","","cut","low","3D")
sh(2,"market",LOWER,3.5,"CU","eye",85,"lock","Elias's shoulder (soft, rust scarf)","Mara's face - pride swallowed","cold street behind",
   "cold blue key from street, warm bakery rim on cheek",LOWC,
   "She takes his hand, smiles for him.","jaw tight, then a forced smile; eyes don't smile",
   "Mara: \"Come along, darling.\"","","","cut","low","3D")
sh(2,"market",LOWER,3.5,"MS","eye",35,"lock","puddle in foreground reflecting the carriage","gilded carriage passes; servant tosses half-eaten bread","Elias watching, dog lunges",
   "carriage lamps sweep across frame, gold",LOWC+"; carriage gold is foreign here",
   "The dog snatches the bread from the mud.","Elias's head turns with it; hold","","carriage rumble, dog snarl","","cut","med","3D")
sh(2,"market",LOWER,3,"POV","eye",35,"push","queue of shadowless people","glowing sign SHADOWS PURCHASED - IMMEDIATE PAYMENT","fog, alley",
   "teal neon sign, violet haze","Lower City charcoal fading into market teal/violet",
   "Mara's POV: the sign flickers; the queue's feet cast no shadows on the wet ground.",
   "","","sign buzz, rain thins","theme distorted, detuned","cut","low","3D")
sh(3,"market",MATTE,4,"EWS","high",24,"pull","iron beam silhouette","cavernous Shadow Market, Mara and Elias tiny at the door","rows of extraction stations, hanging lamps",
   "god-rays from skylight, violet; gold lamps",MKT,
   "Establishing (painted matte + 3D figures): the hall swallows them.",
   "","","machine hum, chains","distorted theme, low drones","cut","med","mixed")
sh(3,"market",MARKET,2.5,"MS","eye",35,"pan","railing","a woman with no shadow staggers past, hollow","bare lit floor - nothing follows her",
   "hard top light making the absent shadow obvious",MKT,
   "She steps through a pool of light; floor stays empty.","eyes unfocused, body sways","","shuffling feet","","cut","low","3D")
sh(3,"market",MARKET,3.5,"POV","worm",18,"lock","Elias's small hands in frame bottom","the Merchant towers, face lit from below","giant lamp machine",
   "under-light from the lamp desk, gold; violet rim",MKT,
   "POV up at the towering Merchant; he leans down into lens.",
   "a slow, practiced smile; eyes don't blink",
   "Merchant: \"First time?\"","creak of leather","theme bends down a semitone","cut","low","3D")
sh(3,"market",MARKET,3.5,"OTS","low",50,"lock","Merchant's shoulder and hat brim (black)","Mara nods","extraction chair behind her",
   "gold under-light on her, violet background",MKT,
   "Confrontation begins: escalation step 1 (MCU-equivalent, locked).","tiny nod; swallow","","room tone","","cut","low","3D")
sh(3,"market",MARKET,3,"CU","low",85,"lock","lamp chain","the Merchant studies her","black void",
   "gold under-light, hard",MKT,
   "Escalation step 2, locked camera.","eyes narrow, one brow lifts a hair","","hum rises","","cut","low","3D")
sh(3,"market",MARKET,2.5,"ECU","eye",100,"lock","","Mara's eyes","",
   "single gold kicker in the eyes",MKT,
   "Escalation step 3, locked: her eyes. She closes them.","slow blink, lashes wet","","hum peaks then cuts","","cut","low","3D")
sh(3,"market",MARKET,3.5,"INSERT","top",50,"lock","chair arm","Mara's hand removes her shawl, grips the arm of the chair","rust scarf of Elias at edge",
   "gold cone",MKT,"HAND INSERT 3. Knuckles whiten.","","","leather creak, clamp","","cut","low","3D")
sh(3,"market",MARKET,4,"WS","low",24,"push","machine gears (dark, foreground)","Mara's giant shadow thrown on the wall, stretching and tearing free","rings rotating, Mara small and rigid",
   "hard white-gold beam from the lamp, black shadow on lit wall",MKT,
   "SILHOUETTE 1. The 2D shadow distorts, peels from her feet and is sucked into a glass jar; the lid clamps shut over the amber swirl.",
   "Mara rigid, eyes shut","","rising whine, wet tearing","theme distorted, screams on strings","cut","high","2D-FX")
sh(3,"market",MARKET,3.5,"INSERT","top",50,"lock","ledger","Merchant's ringed hand drops coins into Mara's palm","",
   "gold under-light",MKT,
   "HAND INSERT 4. Paying her, he says it quietly.","",
   "Merchant (quietly): \"You'll feel the cold. Everyone does.\"","coins","","cut","low","3D")
sh(3,"market",MARKET,3,"MS","low",35,"lock","coin scale","the Merchant, smile returned","shelves of glowing jars",
   "gold under-light",MKT,"He turns away already.","polite, dead eyes",
   "Merchant: \"Pleasure doing business.\"","","","cut","low","3D")
sh(3,"market",MARKET,3.5,"INSERT","high",35,"lock","crate slats","a worker loads the sealed jar into a crate stamped 'UPPER CITY - LUMIERE JEWELLERS'","stacks of crates",
   "gold lamp cone",MKT,"Fix (a): plant the jar's destination.","","","crate lid hammered","","cut","low","3D")
sh(3,"market",MARKET,3,"WS","top",28,"lock","","mother and son walk across the lit floor: two figures, one shadow","pool of gold light",
   "hard top light",MKT,
   "SILHOUETTE 2 / top shot. Elias looks down: his shadow is there, hers is not.",
   "Elias stops; looks from floor to her","","footsteps","","J-cut","low","3D")

# ---------------- SCENE 4  Something Is Missing (loss) ----------------
sh(4,"market",APT,3.5,"MS","eye",50,"push","candle flame (soft)","the candlelit wall: only Elias's shadow","Mara's empty patch of wall",
   "candle from table, amber",HOME,
   "SILHOUETTE 3. One shadow chewing; a blank space where hers should be.","","","candle hiss","","cut","low","2D-FX")
sh(4,"market",APT,3,"WS","high",24,"lock","doorframe, dark","cramped apartment; Mara slices bread, Elias eats","leak drips into a tin",
   "warm amber candle, cold blue window",HOME+" (thinned: cold window bleeding in)",
   "Locked-off; the bread they could not afford, now on the table.",
   "Mara watches him eat, smiling; she doesn't eat","","drip in tin, knife on crust","theme on solo piano, fragile","cut","low","3D")
sh(4,"market",APT,3.5,"CU","high",85,"lock","blanket edge","Mara shivering under two blankets","cold window",
   "cold blue moonlight key, faint amber rim",HOME+" losing to blue",
   "She hides the shiver when he looks.","breath visibly frosts; she forces a smile","","wind on glass","","cut","low","3D")
sh(4,"market",APT,3.5,"INSERT","eye",50,"lock","his hair","Mara's hand brushing Elias's hair","",
   "candle, amber",HOME,"HAND INSERT 5. The tender ritual; her fingers tremble with cold.","","","brush strokes","theme, two notes","cut","low","3D")
sh(4,"market",APT,3.5,"MCU","eye",85,"push","Mara's shoulder (soft)","Elias stares at the empty wall","candle glow",
   "candle key from below-left, blue moon rim",HOME,
   "He makes a decision.","jaw sets, brows lower, hold 2 s, slow breath","","","","J-cut","low","3D")

# ---------------- SCENE 5  The Discovery (market-tempo, approach to heist) ----------------
sh(5,"market",BRIDGE,3.5,"WS","high",24,"lock","bridge railing silhouettes","Elias hides in a delivery cart crossing the bridge","river mist, Upper City glow ahead",
   "Upper City glow back-light, cold blue fill",LOWC+" -> gold ahead",
   "SILHOUETTE 4. The cart rolls across a gold-lit sky; a small figure peeks out.","","","cart wheels, river","theme with a pulse","J-cut","low","3D")
sh(5,"market",MATTE,3,"EWS","high",24,"crane","banners, string lights","spectacular Upper City street; Elias tiny at the bottom","performers, thousands of lanterns",
   "gold everywhere",GOLD,"2.5D crane down into the street.","","","music, wine glasses, laughter","street band source music","cut","low","matte+2.5D")
sh(5,"market",UPPER,3,"OTS","eye",50,"push","Elias's rust scarf and shoulder","a pedestrian shoulders past","golden shop windows",
   "warm shop windows",GOLD,"He is shoved aside.","Pedestrian sneers",
   "Pedestrian: \"Move, boy.\"","","","cut","low","3D")
sh(5,"market",UPPER,3,"POV","low",100,"push","lantern glass edge","through the glass: Mara's shadow pressing against the jeweller's lantern, under the LUMIERE sign","shop window",
   "amber inside the lantern",GOLD,
   "POV 2 through the lantern glass: it is her - the curve of her shawl.","","","heartbeat","theme","cut","low","2D-FX")
sh(5,"market",UPPER,2.5,"CU","eye",85,"lock","","Elias's face, mouth open","gold blur",
   "amber lantern glow on his face",GOLD,"Recognition.","",
   "Elias: \"Mama?\"","","","cut","low","3D")
sh(5,"market",UPPER,3.5,"MS","low",35,"lock","crate (stamped LUMIERE, from the market)","Elias drags the crate and climbs","lantern high above",
   "gold back-light",GOLD,"He climbs; the stamp reads the same as the one in the Shadow Market.","effort, grit","","crate scrape","","cut","low","3D")

# ---------------- SCENE 6  The Shadows Escape (heist, 1.5-2 s, bursts 0.3-0.5) ----------------
sh(6,"heist",UPPER,2,"MCU","low",50,"lock","lantern bracket","the Officer below, pointing up","black street",
   "gold street lamp under-light",HEIST,"Low angle on the Officer.","red face, brows down",
   "Officer: \"Get down from there!\"","","","cut","low","3D")
sh(6,"heist",UPPER,1.5,"INSERT","low",50,"lock","","Elias pulls the scrap bird toy from his pocket","",
   "gold rim",HEIST,"HAND INSERT 6. Fix (c): the toy from S1 becomes the hammer.","","","","percussion drop - then SILENCE","cut","low","3D")
sh(6,"heist",UPPER,2,"CU","low",85,"lock","lantern glass","Elias raises the toy; his mother's shadow's palm meets his side of the glass","black",
   "amber from the lantern only",HEIST,
   "HAND beat (fingers on the glass). SILENCE 2 s: room tone only; shadow palm meets boy's palm through the glass.","eyes locked, one breath",
   "","room tone only","silence","cut","low","2D-FX")
sh(6,"heist",UPPER,0.4,"ECU","worm",100,"lock","","toy strikes glass","",
   "white flash",HEIST,"SMASH. 2-frame white flash.","","","glass explodes + everything hits","percussive theme","flash","low","2D-FX")
sh(6,"heist",UPPER,1.8,"WS","worm",24,"handheld","lantern shards","Elias full-body pose atop the crate; shadow bursts free, shop light dies","jeweller's window going dark",
   "gold to black",HEIST,"Peak broad pose.","","","shatter tail, rush of wind","percussive theme","cut","med","mixed")
sh(6,"heist",UPPER,0.5,"INSERT","eye",50,"whip","","other lanterns tremble down the street","",
   "gold",HEIST,"Burst.","","","glass rattling","","flash","low","2D-FX")
sh(6,"heist",UPPER,1.5,"MS","low",35,"handheld","restaurant door","a waiter recognises a shadow, unlocks its lantern","black",
   "gold to black",HEIST,"Fix: release spreads.","shock to joy","","latch click, flash whoosh","","cut","low","3D")
sh(6,"heist",UPPER,0.4,"INSERT","eye",50,"whip","","another lantern bursts","",
   "white flash",HEIST,"Burst + flash.","","","pop","","flash","low","2D-FX")
sh(6,"heist",UPPER,1.8,"MS","low",35,"handheld","crowd shoulders","the Officer swamped, cap knocked off","shadows streaming",
   "gold rim",HEIST,"Crowd (repeated extras) overwhelms him.","eyes wide","","crowd roar","","cut","med","3D")
sh(6,"heist",UPPER,0.5,"INSERT","eye",50,"whip","","a street-cleaner smashes a lantern with his broom","",
   "white flash",HEIST,"Burst + flash.","","","smash","","flash","low","2D-FX")
sh(6,"heist",UPPER,2,"WS","low",24,"pan","balcony rail","restaurant facade goes dark; patrons gasp; silhouettes race across walls","",
   "last gold windows dying",HEIST,"SILHOUETTE 5: shadows sprint across the lit facade.","","","gasps","","cut","med","2D-FX")
sh(6,"heist",MATTE,3,"EWS","top",24,"crane","","the Upper City darkens street by street; a river of silhouettes pours across the bridge","",
   "gold extinguishing to black, amber river",HEIST,
   "2.5D crane up: the gold map goes out in waves.","","","roar fades to wind","theme swells","smash-to-black","med","matte+2.5D")

# ---------------- SCENE 7  Home (reunion, 6-8 s, final 8-12 s) ----------------
sh(7,"reunion",MATTE,5.5,"EWS","high",24,"push","Lower City rooftops","fix (d): the river of shadows pours into the Lower City streets","chimney smoke, dawn-blue",
   "amber river glow from below",CANDLE+" in the amber river; city still charcoal",
   "Opens on the flood of silhouettes spilling down alleys.","","","music only","full theme begins","J-cut","low","matte+2.5D")
sh(7,"reunion",LOWER,5,"WS","eye",28,"lock","window frame","a blacksmith's shadow returns; an old woman finds hers; children laugh","haze",
   "warm windows relit",CANDLE,"Joy in the street (repeated extras).","disbelief to joy","","music only","full theme","cut","low","3D")
sh(7,"reunion",APT,6,"MS","eye",50,"push","dying fire embers","Mara's shadow slides under the door and reconnects to her feet","candlelit wall",
   "candle amber",CANDLE,
   "MATCH CUT target: shadow rejoining her feet rhymes with the extraction tear.","frozen; breath catches; slow blink","","music only","","match","low","2D-FX")
sh(7,"reunion",APT,6,"OTS","high",35,"lock","Mara's shoulder","door opens: Elias breathless, dirty; space between them","dark stairwell",
   "candle from her side, warm",CANDLE,"Wide space between them; neither moves.","his chest heaving; hold 2 s",
   "","music only","","cut","low","3D")
sh(7,"reunion",APT,5,"MCU","eye",85,"push","door edge (dark)","Elias in the doorway, soot on his cheek, rust scarf torn","stairwell dark",
   "candle key from the room, warm",CANDLE,"He sees her shadow on the floor, whole again.","lip trembles; slow blink; breath shudders out","","music only","","cut","low","3D")
sh(7,"reunion",APT,6,"CU","eye",85,"lock","","Mara's face, tears","candle bokeh",
   "candle key",CANDLE,"She kneels.","brows lift, lips part, a breath out",
   "Mara (whisper): \"...darling.\"","","","cut","low","3D")
sh(7,"reunion",APT,6,"INSERT","eye",50,"lock","","their hands meet; he presses the broken toy into her palm","",
   "candle",CANDLE,"HAND INSERT 7. Hands meeting; she is warm again.","","","","","cut","low","3D")
sh(7,"reunion",APT,10,"MS","eye",50,"push","candle flame (MATCH from the lantern glow)","they embrace; camera slides past them to the wall: two shadows embracing, held",
   "candlelit wall",
   "candle amber, the brightest value on the shadows",CANDLE,
   "CIRCULAR ENDING: the empty dark lantern of the opening answered by the embracing shadows. Cut to black; title VEYR.",
   "bodies still; only breath","","music only","theme resolves; L-cut music over black and title","smash-to-black","low","2D-FX")


if __name__ == "__main__":
    print(len(SHOTS), "shots,", sum(s["seconds"] for s in SHOTS), "s")
