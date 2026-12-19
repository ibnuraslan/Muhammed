"""VEYR - THE MONSTER BEYOND THE WALL : shot list v1 (from 01_Preproduction/master_plan.txt, the source of truth).
Director's shots, timings, cameras and dialogue are kept; timings are PROVISIONAL until the animatic.
Same fields as FILM_003 shotlist_v2.py. Ids 010.. step 10. Run: python3 shotlist.py  (prints summary + validates).
Look: studio standard - painterly stylised 3D (Arcane / Blue Eye Samurai quality), original designs.
Sets: SQUARE (outer gate + square + streets), YARD (stable/supply yard), ROAD (road + forest),
MONUMENT (tribute clearing), SETTLE (hidden settlement), MATTE (painted aerials/extreme wides)."""

SQUARE, YARD, ROAD, MONUMENT, SETTLE, MATTE = ("Imperial outer gate & square", "Imperial stable/supply yard",
    "Road beyond the wall / forest", "Old monument clearing", "Hidden settlement", "Painted matte")
CITY = "warm weathered limestone, slate roofs; Elara's faded red scarf the controlled accent"
WILD = "slate grey + cold forest green, mist; warm only in selective light"
DARK = "under-canvas dark, slivers of daylight"
CAMP = "warm lantern amber vs cool forest; red scarf returns"
DUSK = "last daylight through canopy, fire glow"

SHOTS = []
def sh(scene, act, set, seconds, size, angle, lens_mm, move, foreground, subject, background, key_light, palette,
       action, acting="", dialogue="", sfx="", music_cue="", transition="cut", render_cost="low", tech="3D"):
    SHOTS.append(dict(id=f"{(len(SHOTS)+1)*10:03d}", scene=scene, act=act, set=set, seconds=seconds, size=size,
                      angle=angle, lens_mm=lens_mm, move=move, foreground=foreground, subject=subject,
                      background=background, key_light=key_light, palette=palette, action=action, acting=acting,
                      dialogue=dialogue, sfx=sfx, music_cue=music_cue, transition=transition,
                      render_cost=render_cost, tech=tech))

# ---------------- SCENE 01  The Sentence (~23 s) ----------------
sh(1,"sentence",SQUARE,4,"POV","child eye 1.4m",26,"handheld track","pedestrians' shoulders, vegetable crate","Rowan's hands pushing through the street",
   "carriage crossing, barrels; wall above rooftops","early morning low sun, long shadows",CITY,
   "Already running. Vegetable man narrowly avoids him, vegetables spill. Carriage crosses; Rowan squeezes between rear wheel and barrels into the square.",
   "heavy irregular breathing, controlled head bob","MERCHANT: \"Oi! Watch where you're going!\"","footsteps, breath, falling vegetables, wheel squeak, bell","none (no score)","cut","med","3D")
sh(1,"sentence",SQUARE,4,"POV","child eye then dip",26,"handheld push","obstructing shoulders, dress fabric occludes lens","dense crowd; elegant woman gossiping",
   "people on crates, upper windows, roasted-nut vendor","soft morning top light",CITY,
   "Pushes between two men; nobody moves. Crouches and squeezes between the woman's legs, catching her hem; she jumps and screams; friend laughs. Optional brief low external cut on her reaction (comic, not voyeuristic).",
   "","ROWAN: \"Let me through!\" / WOMAN: \"YOU LITTLE CREEP!\"","crowd walla, nut vendor, laughter","","cut","med","3D")
sh(1,"sentence",SQUARE,5,"MS->LOW","eye -> near ground 3/4 -> low up",28,"cut within beat","horse legs, belly","Rowan crawling under the black horse",
   "merchant + guard in conversation midground","morning key, horse rim",CITY,
   "Horse blocks route; Rowan crawls under its belly. Horse stops chewing, lowers head, ears back, snorts. They stare; horse swings head away.",
   "horse acting subtle and independent","MERCHANT: \"Any moment now, I suppose?\" / GUARD: \"Once the bell sounds again.\"","chewing, snort, hooves shift","","cut","med","3D")
sh(1,"sentence",SQUARE,5,"MCU 3/4","Rowan side",40,"short low track out","guard's gloved arm","guard lifts Rowan by the clothes; bite; release",
   "merchant stepping back from muddy boots; horse","morning key",CITY,
   "Gloved hand grabs Rowan, lifts him; he kicks; merchant protects his clothes; Rowan bites the hand (non-graphic), lands awkwardly, sprints; horse returns to chewing.",
   "","GUARD: \"You filthy little rat! What are you doing here?\" / MERCHANT: \"Good heavens!\" / GUARD: \"ARGH! YOU LITTLE—\"","struggle, cloth, yelp","","cut","med","3D")
sh(1,"sentence",SQUARE,5,"EWS->LONG","low behind Rowan -> long lens",24,"lock then cut 135mm","Rowan small, back to camera","the immense gate, statues, soldiers; prisoners walking out",
   "abandoned road into dark forest beyond","sunlit city vs cool wilderness through gate",CITY,
   "REVEAL of gate scale. Crowd quietens. Long lens compresses prisoners: elderly man, limping woman, young prisoner, then the faded red scarf. Elara turns.",
   "Rowan's face: everything else irrelevant","ROWAN: \"MOTHER!\"","crowd fades out","first entry of score on the scarf","cut","high","mixed")

# ---------------- SCENE 02  The Last Goodbye (~45 s) ----------------
sh(2,"goodbye",SQUARE,4,"MCU","shoulder, front-right",65,"lock","prisoner behind her","Elara turns, searching the crowd",
   "soldier's hand on her shoulder","gate shadow edge, soft fill",CITY,
   "Prisoner nearly bumps her; soldier pushes her shoulder; she ignores him, finds Rowan. Cut to Rowan reaching the perimeter: dirt, wild hair, torn sleeve.",
   "eyes search then lock","PRISONER: \"Keep moving!\" / ELARA: \"Rowan?\"","","emotional theme","cut","low","3D")
sh(2,"goodbye",SQUARE,5,"MS track","1m lateral",35,"lateral track","soldiers' legs","Rowan caught between two soldiers",
   "bitten guard emerging; Varen at the gate turning","morning key",CITY,
   "Soldier catches Rowan's arm; bitten guard shouts; Varen looks at Elara, back at Rowan, raises two fingers. Bitten guard offended.",
   "Varen: weighing, then quiet decision","GUARD: \"THAT LITTLE FUCKER BIT ME! GRAB HIM!\" / ROWAN: \"That's my mother!\" / VAREN: \"Let him through.\"","","","cut","med","3D")
sh(2,"goodbye",SQUARE,5,"OTS","above Elara's shoulder",35,"gentle arc","Elara's shoulder + red scarf","Rowan runs into her arms",
   "prisoners through gateway; elderly prisoner glances; girl on father's shoulders","backlight through gate",CITY,
   "Elara kneels; impact pushes her back; she holds him. Father silently lifts his daughter down.",
   "","LITTLE GIRL: \"Papa, what's going to happen to them?\"","crowd murmur","","cut","med","3D")
sh(2,"goodbye",SQUARE,7,"2-SHOT CU","Rowan eye",85,"lock, shallow DOF","","Elara cleans mud from his cheek; holds his face",
   "bokeh crowd","soft key, warm skin",CITY,
   "Thumb cleans cheek; stops at 'I'm coming with you'. She holds his face; voice drops.",
   "thumb stops = the beat; restraint","ELARA: \"Look at you. What have you been doing?\" / ROWAN: \"I'm coming with you.\" / ELARA: \"No.\" / ROWAN: \"But—\" / ELARA: \"Listen to me, Rowan. There's bread beneath the blue bowl at home. Don't forget to eat.\"","","theme","cut","low","3D")
sh(2,"goodbye",SQUARE,6,"MS","behind Rowan",50,"lock","Rowan's back","Elara; Varen approaching behind her",
   "remaining prisoners entering gateway","gate shadow",CITY,
   "Varen signals; soldier carefully takes Rowan; Elara kisses his forehead, stands, breaks, turns away so he can't see her cry.",
   "Elara's face breaks only after she turns","VAREN: \"It's time.\" / ELARA: \"Be brave, my darling.\"","","","cut","low","3D")
sh(2,"goodbye",SQUARE,7,"WS + ECU","eye from city",24,"lock; cut ECU eyes","Rowan foreground","Elara walking toward dark wilderness; gates closing",
   "worker on gate mechanism; chains; dust; merchant moves cart","sunlit city, dark forest strip",CITY,
   "Bell. Chains move, dust falls. Elara looks back once. Rowan's call drowned by grinding iron. ECU Rowan's eyes reflecting the narrowing strip of daylight. Gates meet. Silence.",
   "","(Rowan's call inaudible)","bell, chains, grinding iron, then SILENCE","music cuts with gate","cut","high","mixed")
sh(2,"goodbye",SQUARE,5,"MWS","Rowan side",35,"static","supply carriage crosses foreground","Rowan motionless",
   "crowd dispersing; the offended woman passes; soldiers joke; merchant packs","flat morning",CITY,
   "Guard releases him. Life resumes around him. Huge supply carriage wipes frame; a loaf falls from a crate; worker shrugs.",
   "Rowan still","","dispersing crowd, wheels","","cut","med","3D")
sh(2,"goodbye",SQUARE,6,"CU->MS","ground tilt up",50,"tilt up","loaf under wheels","Rowan staring; resolve forms",
   "second carriage; Varen with convoy supervisor","morning key",CITY,
   "Rowan looks at bread, carriages, gate. Breath steadies: helplessness -> determination.",
   "breath steadies; brows set","VAREN: \"Have the offerings ready before noon.\" / SUPERVISOR: \"Yes, Captain.\"","wheels, hooves","","cut","low","3D")

# ---------------- SCENE 03  The Offering (~40 s) ----------------
sh(3,"offering",SQUARE,4,"ECU","ground 15cm",50,"lock","wheel rolls past","Rowan's hand takes the loaf, wraps it in cloth, into coat",
   "carriages entering courtyard","morning key",CITY,"He follows the carriages.","","","wheels, hooves, distant talk","","cut","low","3D")
sh(3,"offering",YARD,5,"WS","behind left shoulder, rising",24,"track + rise","worker with sack wipes frame","the supply yard operation",
   "barrel lift, woman counting baskets, chicken escaping under carriage","sun into courtyard, timber shade",CITY,
   "Rowan enters through archway, threads the activity; supervisor recognises him.",
   "","WORKER: \"Oh, for fuck's sake!\" / SECOND WORKER: \"Careful! That one's faster than you!\" / SUPERVISOR: \"ROWAN!\"","yard bustle, hens, laughter","","cut","high","3D")
sh(3,"offering",YARD,6,"2-SHOT side","eye",50,"lock","supervisor dominant","Rowan with harness; elderly brown mare",
   "loading continues","timber-filtered sun",CITY,
   "Harness thrust at him; idea forms; mare nudges his face; almost smiles; harnesses while glancing at the supplies.",
   "eyes flick harness->carriage","SUPERVISOR: \"Where the bloody hell have you been? Harness the mare. We're leaving shortly.\" / ROWAN: \"Hello, girl.\"","","","cut","low","3D")
sh(3,"offering",YARD,6,"LONG","through gap",85,"lock","carriage edge + mare's neck, Rowan partial","Varen + 2 guards with convoy supervisor",
   "worker stepping aside","sun",CITY,
   "Rowan overhears; hands stop working.","Varen dry, not cruel","VAREN: \"Leave the offerings at the old monument. I want every man back within these walls before nightfall.\" / CONVOY SUPERVISOR: \"And if the creature arrives before then?\" / VAREN: \"Then I suggest you pray.\"","","","cut","low","3D")
sh(3,"offering",YARD,6,"HIGH 3/4 -> INT","2.5m",35,"lock; cut inside","canvas unfurling","Rowan climbs in between sacks and crates",
   "workers securing the far side","bright exterior -> dark interior",DARK,
   "Canvas thrown; as they move round, Rowan climbs in. Inside: knees to chest, bread in coat, chickens watching, one tilts its head.",
   "","SUPERVISOR: \"Finish covering that carriage!\"","canvas snap, hens","","cut","med","3D")
sh(3,"offering",YARD,6,"CU int / MS ext","inside wide",28,"lock","sacks","Rowan pressed flat; guard lifts canvas",
   "driver at reins","sunlight floods in then darkness",DARK,
   "Footsteps; canvas lifted; chicken clucks; guard peers; driver's joke; canvas dropped; Rowan exhales.",
   "","GUARD: \"What's making that bloody noise?\" / DRIVER: \"A chicken. Unless the grain's learned to speak.\"","boots, cluck","","cut","low","3D")
sh(3,"offering",MATTE,7,"EWS -> POV","high, descending",24,"crane down; cut POV","","convoy through the reopened gate",
   "citizens step aside; sweeper; merchant crosses himself","sun -> gateway darkness -> cool forest",CITY+" -> "+WILD,
   "Bell; gates reopen; convoy moves. POV through canvas slit: city recedes, gateway darkness, towering trees beyond. City sound fades to birds, wheels, leaves.",
   "Rowan holds the bread","","bell, hooves on stone, city fades to forest","","J-cut","high","matte+2.5D")

# ---------------- SCENE 04  Beyond the Wall (~35 s) ----------------
sh(4,"beyond",MATTE,5,"EWS aerial -> LOW","aerial; wheel height",24,"aerial track; cut","wheel through puddle, frog","three carriages on cracked road",
   "wall receding, mountains, forest","overcast cool",WILD,
   "Grassland to forest; paving gives way to roots and mud; guard looks into forest; companion tightens coat.",
   "","GUARD: \"I hate this fucking place.\"","wheels, frog plop, wind","","cut","high","matte+2.5D")
sh(4,"beyond",ROAD,6,"POV","carriage height",28,"move with carriage","canvas edges","giant trees through ruins; two deer",
   "mist","shafts through canopy",WILD,
   "Chicken pecks Rowan's sleeve; he moves it; carriage stops; he falls into grain; chicken keeps pecking.",
   "","ROWAN (whispering): \"Stop it.\"","creak, pecks","","cut","med","3D")
sh(4,"beyond",MONUMENT,6,"WS","low, behind convoy",24,"lock","carriage rear","collapsed root-eaten monument; old offering crates",
   "nervous supervisor, unloading workers","dappled cool",WILD,
   "Unloading first two carriages; dropped vegetable basket; Rowan watches through canvas.",
   "","SUPERVISOR: \"Come on. Get everything unloaded.\" / SUPERVISOR: \"Leave it! Just hurry up!\"","","","cut","med","3D")
sh(4,"beyond",MONUMENT,6,"CU -> rack","mare eye",85,"rack focus","mare's head","distant trees moving with no wind",
   "","cool",WILD,
   "Mare freezes, ears to forest; deep crack; tree sways; another; mare panics; louder impact.",
   "","GUARD: \"What the hell was that?\" / SUPERVISOR: \"UNHITCH THE HORSES! NOW!\"","crack, impact, whinny","low drone","cut","med","3D")
sh(4,"beyond",MONUMENT,5,"MS handheld","waist",28,"handheld track","fleeing workers","horses released; barrel rolls into tree",
   "mare looks back at Rowan's carriage","cool",WILD,
   "Retreat; footsteps fade. Inside: Rowan realises he's left; reaches for canvas; ground shakes; he freezes.",
   "","","chaos then quiet; impact","","cut","med","3D")
sh(4,"beyond",MONUMENT,7,"ECU water -> CU","barrel top",100,"lock","water surface ripples","Rowan's face; carriage lifted; the EYE",
   "enormous shadow covers clearing","shadow swallows light; eye selectively lit",WILD,
   "Ripples, bigger ripples, chickens silent, shadow; grip on frame; carriage rises metres; Rowan grabs rope; huge eye in canvas gap. Black.",
   "","","impacts, wood creak, deep breathing over black","","cut to black","med","3D")

# ---------------- SCENE 05  The Creature (~30 s) ----------------
sh(5,"creature",MONUMENT,5,"ECU","Rowan POV",85,"lock","canvas gap","creature eye; finger lifts canvas",
   "","cold daylight floods in",WILD,"Pupil contracts, follows him; finger peels canvas; Rowan screams, crawls back; creature tilts head.",
   "creature expression unreadable","","scream, breath","","cut","med","3D")
sh(5,"creature",MONUMENT,5,"WS -> POV","above carriage",28,"lock; cut POV fall","","Rowan falls from the tilted carriage; a hand catches him",
   "forest floor","cool",WILD,"Sack slides; he steps off the edge; POV forest floor rushes; giant hand catches him; breath knocked out.",
   "","","scream cuts to breathing","","cut","high","3D")
sh(5,"creature",MONUMENT,6,"LOW WS","from palm",24,"lock","fingers","FIRST REVEAL: face + upper body, scars, broken chains",
   "canopy","selective face light",WILD,"He scrambles between fingers; raised to face; nostrils sniff; he covers head; nothing happens; one eye opens.",
   "hold the beat 2-3 s","ROWAN: \"DON'T EAT ME!\"","huge breath","","cut","high","3D")
sh(5,"creature",MONUMENT,7,"MWS profile","side",50,"lock","","hand returns Rowan to the carriage; chicken pecks fingertip",
   "","cool soft",WILD,"Chicken pecks twice; creature withdraws; Rowan sees cloth bandage on a finger; creature steadies the load.",
   "creature patience; Rowan confusion","","pecks, wood","","cut","med","3D")
sh(5,"creature",ROAD,7,"EWS track","3m",35,"track","branches","creature at full height carrying the carriage",
   "warm lights appear far ahead","cool forest, warm specks",WILD,
   "Trees reach only partway; birds scatter; chains swing. Inside: chicken pecks, Rowan doesn't notice. Lights: one, another, dozens. Creature calls; distant bell answers.",
   "","","footfalls, chain, call, bell","theme turns curious","cut","high","mixed")

# ---------------- SCENE 06  The Revelation (~40 s) ----------------
sh(6,"revelation",SETTLE,6,"OTS -> EWS","behind Rowan in carriage",24,"push through branches","branches parting","the hidden settlement",
   "watchman with bronze bell; people emerging; children run","warm lanterns, smoke, cool rock",CAMP,
   "Forest opens on the vertical settlement; bell rings; people emerge.","Rowan disbelief","WATCHMAN: \"HE'S BACK!\"","bell, voices","warm","cut","high","matte+2.5D")
sh(6,"revelation",SETTLE,6,"WS ground","ground",28,"lock","creature's foot","children in its path",
   "woman calling","warm",CAMP,"Foot placed aside; boy climbs on foot, shaken off, laughs; creature kneels and sets carriage in the square; unloading; nobody afraid.",
   "","WOMAN: \"Children! Out of his way!\"","laughter, thud","","cut","high","3D")
sh(6,"revelation",SETTLE,6,"MS track","eye",35,"track with Rowan","","Rowan climbs down",
   "bread handed out; elder checks vegetables; children at hen cages; carpenter greets creature","warm",CAMP,
   "Creature answers the carpenter with a quiet grunt. Rowan cannot understand.","","CHILD: \"Chickens! He brought us chickens!\"","grunt, chatter","","cut","med","3D")
sh(6,"revelation",SETTLE,6,"LONG","eye",85,"lock through movers","passing villagers","elderly prisoner by fire; red-scarf woman with water cup",
   "","firelight",CAMP,"Feet washed, soup given; the woman turns: Elara. Cup slips.","","ROWAN: \"Mama?\"","cup drop","theme","cut","low","3D")
sh(6,"revelation",SETTLE,9,"MS -> 2-SHOT","Elara side",50,"track -> lock","","reunion; the loaf",
   "elderly woman picks up cup","warm",CAMP,"She grabs his shoulders; he gives her the damaged loaf; her face collapses; embrace.",
   "Elara realises what he did","ELARA: \"Rowan?! What are you doing here?\" / ROWAN: \"I thought you were dead.\" / ROWAN: \"I brought you something to eat.\"","","theme full","cut","low","3D")
sh(6,"revelation",SETTLE,7,"pull-back to EWS","eye -> high",35,"slow pull back","","mother and son; the creature seated beside the square",
   "villagers tend its hand; girl sits in its palm","warm",CAMP,"Creature's eyes soften. Rowan sees it differently.","","","settlement life","","dissolve","high","mixed")

# ---------------- SCENE 07  The Other Side (~30 s) ----------------
sh(7,"other side",SETTLE,6,"MWS side track","eye",35,"track","","Rowan and Elara hand in hand",
   "scouts with stretchers and lanterns; kids playing exile","warm",CAMP,"Scouts greet the elderly prisoner; child plays soldier.","",
   "ELARA: \"They were waiting in the forest when the gates closed. They brought us here.\" / CHILD: \"You're sentenced to exile!\"","","","cut","med","3D")
sh(7,"other side",SETTLE,6,"WS","behind Rowan",35,"slow push","","elder on platform cleans the creature's finger wound",
   "","warm",CAMP,"Groan; fingers contract; relax. Rowan sees broken iron restraints at the wrist.","","ELDERLY MAN: \"Easy, big fellow. Almost done.\"","groan","","cut","med","3D")
sh(7,"other side",SETTLE,7,"CU insert -> tilt","close",65,"tilt up","rust","Rowan's hand over the restraint: the imperial crest",
   "","raking warm",CAMP,"The guards' crest under rust. Realisation.","","ROWAN: \"That's the emperor's crest.\" / ELDERLY MAN: \"They used to keep him in chains.\" / ELDERLY MAN: \"Now they pay him to stay away.\"","","dark turn","cut","low","3D")
sh(7,"other side",SETTLE,6,"LOW intimate","beside hand",50,"lock","giant finger","Rowan hands cloth; touches the finger",
   "","warm",CAMP,"Creature lowers head; Rowan half-steps back, stops, strokes; creature closes its eyes.","HAND INSERT payoff","ELDERLY MAN: \"Thank you, lad.\"","","","cut","low","3D")
sh(7,"other side",SETTLE,5,"WS silhouette","eye",35,"lock","","Rowan beside the resting hand; child gives fruit",
   "fires, flute, storage","last daylight through canopy",DUSK,"Elara watches; the guardian above them.","","","wooden flute","","fade to black","med","3D")

# ---------------- SCENE 08  The Next Exile (~30 s) ----------------
sh(8,"next exile",SQUARE,5,"LOW WS","outside gate",24,"lock","","teenage prisoner alone as gates close",
   "guard walking back","cold",WILD,"Gates slam; dust; he looks around - the other side of the wall.","","PRISONER: \"Please! I'll never do it again!\"","slam","","cut","high","3D")
sh(8,"next exile",ROAD,5,"MS track","front",35,"track backwards","","prisoner backing along the road",
   "birds scatter","cool",WILD,"Roar; he runs, trips on a root; shadow covers him; creature emerges.","","PRISONER: \"PLEASE!\"","roar (Scene 05 call)","","cut","med","3D")
sh(8,"next exile",ROAD,6,"POV ground","prisoner",24,"lock","","hand descends; Rowan stands in the palm",
   "","cool with warm rim",WILD,"Rowan (repaired clothes, satchel) climbs down, offers bread.","rhyme of Scene 05","ROWAN: \"Hey.\" / PRISONER: \"Is it going to eat me?\" / ROWAN: \"I thought so too.\" / ROWAN: \"Are you hungry?\"","","theme returns","cut","med","3D")
sh(8,"next exile",ROAD,6,"MS","prisoner eye",65,"lock","","prisoner takes the bread; both lifted in the palm",
   "two scouts with lanterns in the trees","cool + lantern warm",WILD,"Trembling hands; Rowan helps him aboard.","","ROWAN: \"Come on. You're safe now.\"","","","cut","low","3D")
sh(8,"next exile",MATTE,8,"EWS crane","behind creature, ascending",24,"crane up + forward","canopy","creature carries the boys; scouts follow",
   "distant wall; settlement lights under the rock","golden canopy, warm lights",CAMP,
   "Rise over the trees, reveal settlement; bell; the creature answers - comforting now. Black. Title THE MONSTER BEYOND THE WALL / VEYR.",
   "","","bell, roar","theme full, L-cut over titles","cut to black","high","matte+2.5D")

TARGET = (250, 275)   # master plan: ~4:10-4:35

def validate():
    errs = []
    total = sum(s["seconds"] for s in SHOTS)
    if not TARGET[0] <= total <= TARGET[1]:
        errs.append(f"runtime {total}s outside {TARGET}")
    for s in SHOTS:
        if not 0.3 <= s["seconds"] <= 12: errs.append(f"{s['id']} seconds {s['seconds']}")
        if s["scene"] not in range(1, 9): errs.append(f"{s['id']} scene")
    if sorted({s["scene"] for s in SHOTS}) != list(range(1, 9)): errs.append("missing scene")
    return total, errs

if __name__ == "__main__":
    total, errs = validate()
    for sc in range(1, 9):
        ss = [s for s in SHOTS if s["scene"] == sc]
        print(f"Scene {sc:02d}: {len(ss):2d} shots {sum(s['seconds'] for s in ss):5.1f}s")
    print(f"TOTAL {len(SHOTS)} shots, {total:.1f}s = {int(total//60)}:{int(total%60):02d}")
    print("VALID" if not errs else "ERRORS: " + "; ".join(errs))
