"""VEYR - THE SHADOW MARKET : shot list v1 (37 shots, 190 s).
Each shot: id, scene, set, seconds, framing, lens, move, action, acting, dialogue, sfx, fx,
plus 'comp' (sketch template) and 'figs' (figures for the storyboard sketch: type, x 0-1, ground y 0-1, scale)."""

def S(id, scene, set, seconds, framing, lens, move, action, acting="", dialogue="", sfx="", fx="", comp="street", figs=(), props=(), light="L"):
    return dict(id=id, scene=scene, set=set, seconds=seconds, framing=framing, lens=lens, move=move,
                action=action, acting=acting, dialogue=dialogue, sfx=sfx, fx=fx, comp=comp,
                figs=list(figs), props=list(props), light=light)

SHOTS = [
# S1 0:00-0:20
S("010",1,"Restaurant int",5,"ECU>WS","50mm","Pull back","Shadow pounds inside golden lantern; pull back reveals restaurant: diners, musicians, waiter.","Trapped shadow: palms flat on glass, desperate.","","Muffled thumps under string quartet","Amber shadow 2D on lantern glass",comp="lantern_ecu",light="C"),
S("020",1,"Restaurant ext / city matte",5,"WS>EWS","24mm","Crane up","Carriage passes in rain; crane up over glowing gold metropolis.","","","Rain, hooves, distant music","Painted matte, rain particles",comp="aerial_gold",props=["carriage"]),
S("030",1,"City aerial matte",3,"EWS","24mm","Track right","Travel across the river to the Lower City: chimneys, smoke, decay.","","","Wind; music fades to industry hum","Matte pan, smoke cards",comp="aerial_lower"),
S("040",1,"Lower City street",4,"WS","35mm","Static","Factory whistle; workers pour out of gates, Mara among them.","Mara tired, shoulders low, scanning for Elias.","","Factory whistle, footsteps","Crowd = silhouette cards",comp="street",figs=[("mother",.55,.85,1),("worker",.3,.85,1),("worker",.75,.85,1),("worker",.42,.8,.8)],props=["chimney"]),
S("050",1,"Lower City street",3,"MS>MLS","50mm","Pan L","Elias under a small shelter builds a toy from scrap, sees her, runs to her.","Elias lights up, drops tools, runs.","","Tinkering clicks, running steps","",comp="street",figs=[("child",.3,.85,1.4),("mother",.8,.85,1.2)],props=["shelter"]),
# S2 0:20-0:45
S("060",2,"Lower City market",4,"WS","24mm","Track L with pair","Crowded market: butcher argues, kids chase a dog, broken cart. Mara and Elias weave through.","","Butcher (OS): \"That's robbery!\"","Market walla, barking","",comp="market",figs=[("mother",.45,.85,1),("child",.52,.85,1),("worker",.15,.85,1),("dog",.75,.88,1)],props=["cart"]),
S("070",2,"Bakery",4,"MCU","85mm","Static","Elias at bakery window, face lit warm; stomach growls.","Longing, then embarrassed at the growl.","","Stomach growl","Warm window glow",comp="window",figs=[("child",.45,.95,2.2)],light="R"),
S("080",2,"Bakery",5,"CU insert>MS","50mm","Tilt up","Coins on counter. Baker: \"You're three short.\"","Baker flat, not cruel.","Baker: \"You're three short.\"","Coins clink","",comp="counter",figs=[("baker",.7,.95,1.5),("mother",.3,.95,1.5)],props=["coins"]),
S("090",2,"Bakery",4,"OTS MCU","85mm","Slow push","Mara looks at bread, at Elias, collects coins. \"Come along, darling.\"","Mara hides the hurt behind a smile.","Mara: \"Come along, darling.\"","","",comp="counter",figs=[("mother",.35,.95,2),("child",.75,.95,1.3)]),
S("100",2,"Lower City market",4,"MLS","35mm","Static","Carriage passes; servant tosses half-eaten bread; the dog grabs it.","Elias watches the bread go.","","Wheels, bread thud, dog snaps","",comp="street",figs=[("child",.2,.85,1.2),("mother",.28,.85,1.2),("dog",.65,.9,1)],props=["carriage"]),
S("110",2,"Shadow Market ext",4,"WS","35mm","Slow push","Glowing sign SHADOWS PURCHASED - IMMEDIATE PAYMENT; queue outside. Mara stops.","Mara stops dead; decision forming.","","Electric buzz of sign","Amber neon sign",comp="sign",figs=[("mother",.25,.88,1.2),("child",.32,.88,1.2),("worker",.6,.85,1),("worker",.68,.85,1),("worker",.76,.85,1)]),
# S3 0:45-1:15
S("120",3,"Shadow Market int",5,"WS","24mm","Dolly in","Extraction stations under hanging lamps; old man counts coins with trembling hands.","","","Machine hum, coin counting","Amber lamp cones",comp="machine_room",figs=[("old",.3,.85,1),("mother",.7,.88,1.1),("child",.76,.88,1.1)]),
S("130",3,"Shadow Market int",4,"MS","50mm","Pan with her","A woman with no shadow struggles to walk; nothing follows her on the floor.","Hollow, unsteady.","","Shuffling steps","No shadow pass on her",comp="interior",figs=[("woman",.5,.88,1.6)],light="R"),
S("140",3,"Shadow Market int",4,"Low MS","35mm","Static","Merchant looms: \"First time?\"","Merchant smooth, predatory smile.","Merchant: \"First time?\"","","",comp="interior",figs=[("merchant",.65,.95,1.5),("mother",.25,.95,1.2)]),
S("150",3,"Shadow Market int",4,"MLS","35mm","Static","Mara removes her shawl, sits under the huge mechanical lamp.","Resolve; hands shake slightly.","","Chair creak","",comp="machine",figs=[("mother",.5,.88,1.2)]),
S("160",3,"Shadow Market int",6,"WS","24mm","Slow push","Beam throws giant shadow on wall; rings rotate; shadow distorts and is pulled into a glass container, sealed.","Mara rigid, eyes shut.","","Rising whine, glass seal clunk","2D shadow distortion, amber energy",comp="extraction",figs=[("mother",.35,.88,1)]),
S("170",3,"Shadow Market int",4,"CU","85mm","Static","Silence. Silver coins dropped in her palm: \"Pleasure doing business.\"","Merchant bored. Mara numb.","Merchant: \"Pleasure doing business.\"","Coins, then silence","",comp="hands",props=["coins"]),
S("180",3,"Shadow Market int",3,"Top-down MS","35mm","Tilt down","Elias looks down: his shadow is there, his mother's is not.","Elias confused, then frightened.","","Low drone","Shadow pass: only child",comp="floor"),
# S4 1:15-1:35
S("190",4,"Apartment",5,"WS","24mm","Static","Cramped apartment, leak drips into a tin. Mara slices bread, Elias eats.","Mara smiles, watching him eat.","","Drip, knife on bread","Single candle key",comp="apartment",figs=[("mother",.38,.85,1.2),("child",.62,.85,1.1)],props=["table","candle"]),
S("200",4,"Apartment",5,"MS","50mm","Slow push to wall","Candle wall shows only his shadow.","","","Candle flicker","Only child's shadow cast",comp="wall_shadows",figs=[("mother",.3,.9,1.3),("child",.55,.9,1.3)],props=["candle"]),
S("210",4,"Apartment",4,"MCU","85mm","Static","Mara shivers under two blankets.","Cold to the bone, hiding it.","","Teeth chatter, wind","",comp="closeup",figs=[("mother",.5,1,2.4)]),
S("220",4,"Apartment",6,"MS","50mm","Static","Night: she brushes his hair; he stares at the empty wall.","Tender gesture (motif!). Elias resolute.","","Brush strokes","",comp="wall_shadows",figs=[("mother",.4,.9,1.3),("child",.55,.9,1.1)],props=["candle"]),
# S5 1:35-2:00
S("230",5,"Bridge",5,"WS","24mm","Track with cart","Elias crosses the bridge on a delivery worker's cart.","Elias determined, small.","","Wheels on cobbles, river","",comp="bridge",figs=[("worker",.45,.8,1),("child",.52,.8,.9)],props=["cart"]),
S("240",5,"Upper City jewellery street",6,"EWS","24mm","Crane down","Spectacular Upper City: performers, music, wine, thousands of lanterns.","Elias awed.","","Orchestra, laughter","Lantern field matte",comp="upper",figs=[("child",.5,.9,1),("rich",.2,.88,1),("rich",.8,.88,1)]),
S("250",5,"Upper City jewellery street",5,"MS","50mm","Push in","Lantern outside a jewellery shop: silhouette makes the hair-brushing gesture. Elias: \"Mama?\"","Recognition hits.","Elias: \"Mama?\"","Music drops away","Amber shadow in lantern",comp="lantern_street",figs=[("child",.3,.92,1.3)],props=["lantern"]),
S("260",5,"Upper City jewellery street",4,"CU","85mm","Static","Hands meet through the glass. Pedestrian: \"Move, boy.\"","Elias tearful; shadow presses back.","Pedestrian: \"Move, boy.\"","Glass tap","",comp="hands_glass"),
S("270",5,"Upper City jewellery street",5,"MLS","35mm","Static","Lantern too high; he drags a crate under it and climbs.","Effort, grit.","","Crate scrape","",comp="lantern_street",figs=[("child",.45,.78,1.2)],props=["lantern","crate"]),
# S6 2:00-2:40
S("280",6,"Upper City jewellery street",5,"Low WS","24mm","Static","Officer: \"Get down from there!\" His huge shadow falls over Elias.","Officer blustering. Elias freezes.","Officer: \"Get down from there!\"","Whistle","Officer shadow over boy",comp="officer",figs=[("officer",.75,.95,1.5),("child",.4,.75,1.1)],props=["lantern","crate"]),
S("290",6,"Upper City jewellery street",5,"MS","35mm","Handheld shake","Elias smashes the glass; the shadow escapes; the shop's light dies.","Desperate swing.","","Glass smash, light pops","Amber burst, glass sim",comp="smash",figs=[("child",.45,.8,1.3)],props=["lantern","crate"]),
S("300",6,"Upper City jewellery street",6,"WS","24mm","Pan R","Other lanterns tremble; a restaurant worker recognises a shadow and unlocks its lantern.","Worker: shock to joy.","","Rattling glass","Lantern shake FX",comp="lantern_row",figs=[("worker",.6,.9,1.2)]),
S("310",6,"Upper City jewellery street",7,"MLS","35mm","Static","Street-cleaner and carriage driver free more shadows; crowd overwhelms the officer.","Officer swamped, cap knocked off.","","Crowd roar","Crowd = silhouettes",comp="crowd",figs=[("officer",.5,.9,1.2),("worker",.3,.9,1),("worker",.7,.9,1),("worker",.2,.88,.9),("worker",.82,.88,.9)]),
S("320",6,"Restaurant ext",8,"WS","35mm","Tilt up","Restaurants go dark; patrons on balconies; shadows race across the walls.","Patrons gasp.","","Lights clunk off one by one","2D shadow FX on walls (combine beats)",comp="wall_race",figs=[("rich",.3,.45,.7),("rich",.7,.45,.7)]),
S("330",6,"City aerial matte",9,"EWS","24mm","Crane up","District darkens street by street; a river of silhouettes crosses the bridge.","","","Swelling score","Matte light-off animation, silhouette stream",comp="aerial_dark"),
# S7 2:40-3:10
S("340",7,"Lower City street",6,"WS","35mm","Track L","Blacksmith's shadow returns; old woman finds hers; children laugh.","Joy, disbelief.","","Laughter, anvil ring","Shadows slide in on ground",comp="street_return",figs=[("worker",.25,.85,1.1),("old",.55,.85,1),("child",.75,.85,.9)]),
S("350",7,"Apartment",7,"MS>CU","50mm","Push in","Mara by the dying fire; her shadow slides under the door and reconnects to her feet. She can't move.","Overwhelmed, frozen.","","Ember crackle, soft whoosh","Shadow slide FX",comp="door_shadow",figs=[("mother",.35,.88,1.4)],props=["door"]),
S("360",7,"Apartment",7,"MLS","35mm","Static","Door opens: Elias breathless and dirty. Mara kneels; he runs into her arms.","Tears, relief.","Mara (whisper): \"...darling.\"","Door creak","Back-light through door",comp="door_open",figs=[("child",.62,.88,1.2),("mother",.35,.88,1.2)],props=["door"]),
S("370",7,"Apartment",10,"MS>CU wall","50mm","Dolly past them","Camera moves past them to candlelit wall: two shadows embrace. Cut to black; title VEYR.","","","Score resolves; silence","Title card",comp="embrace"),
]

if __name__ == "__main__":
    print(len(SHOTS), "shots,", sum(s["seconds"] for s in SHOTS), "s")
