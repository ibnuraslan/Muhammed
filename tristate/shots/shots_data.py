"""Tri-State film: the shot list as data. Each VO shot names the END of its VO segment (an ASCII snippet found after the
previous cut); build_shotlist.py slices the segment out of tristate/vo/TRISTATE_Pn_VO.txt itself, so the narration is
never retyped and can never change. NV(...) shots carry no narration (disclaimer, holds) and give their own length.

Fields: set, kind, camera, action, overlay (post template + params), sfx.
kind: CIN cinematic diorama | EXP top-down explainer (blue-grey slab, key object #E3FF00) | MAC extreme macro |
      MAP stylised 3D map (yellow pins) | 2D post card.
Sensitivity: remains are only ever covered shapes (sheets, tarps, body bags), tags and containers. No gore, no decomposition.
People: faceless pale-clay mannequins (egg heads), never close on a face. Real people are never re-created with likeness."""


from shots_data_base import S, NV


PARTS = {}

# ============================================================================================ PART 1: THE DISCOVERY
PARTS[1] = dict(title="The discovery", cold_open_until=17, shots=[
    # --- hook (first ~10 s): rapid cuts, ends on a hard stop
    S("is looking", "PRT", "MAC", "MACRO TRACK along the truck tank",
      "Dusk light slides along the propane truck's steel tank and valve housing as it rolls; headlights flare between pine trunks.",
      "", "diesel, air brakes"),
    S("for a propane tank", "TSP", "CIN", "FAST PUSH-IN low over the gravel drive",
      "A propane bobtail truck crawls up a gravel drive between tall pines toward a low cinder-block building with a steel chimney stack.",
      "", "diesel idle, gravel crunch; low drone starts"),
    S("when he sees", "TSP", "CIN", "TRACK behind him, shoulder height",
      "The deliveryman (work jacket, cap) walks along the side of the building, looking for the tank; propane tank on its legs ahead.",
      "", "boots on gravel, wind in pines"),
    S("what looks like", "TSP", "CIN", "RACK FOCUS from his shoulder to the tree line",
      "Over his shoulder: at the edge of the woods behind the building, a pale shape under a sheet among dead leaves.",
      "", "drone rises; a crow"),
    S("part of a human body.", "TSP", "MAC", "MACRO SNAP-ZOOM, then HARD STOP",
      "The edge of a stained sheet on leaf litter, a corner lifting in the wind. Cut to black for 0.5 s.",
      "", "sub hit, then total silence"),
    # --- teaser
    S("to a crematory", "TSP", "CIN", "SLOW PUSH-IN on the building",
      "The crematory building close: cinder-block walls, a steel door, the chimney stack above, pines pressing behind.",
      "", "wind"),
    S("in rural Georgia.", "TSP", "CIN", "CRANE DOWN from above the pine canopy",
      "The property from high above at dusk: a clearing in dense pines, the crematory building, sheds, a dirt track; edges fall into black.",
      'place(name="NOBLE", sub="WALKER COUNTY, GEORGIA")', "wind, distant dog"),
    S("to meet him,", "TSP", "CIN", "SLOW ORBIT L around him at the office door",
      "He stands at the closed office door; the window beside it is dark. He waits, then looks along the wall.",
      "", "knock on a hollow door, no answer"),
    S("the tank himself.", "TSP", "CIN", "LATERAL TRACK with him",
      "He walks along the back wall past drums and a rusted hand truck toward the propane tank.",
      "", "footsteps, gravel"),
    S("making his delivery,", "PRT", "MAC", "MACRO PUSH along the hose reel",
      "The truck's delivery hose and nozzle hang unused on the reel; the meter reads zero.",
      "", "hose creak, idle engine"),
    S("found something", "TSP", "CIN", "LOW PUSH-IN from behind him",
      "He stops dead at the edge of the clearing, one foot back, the woods dark in front of him.",
      "", "music drops out"),
    S("left outside.", "TSP", "CIN", "HIGH 3/4 CRANE UP",
      "The tree line behind the building: several sheet- and tarp-covered shapes lie among the leaves; he is small at the edge.",
      "", "low string swell"),
    S("Gerald Cook.", "TSP", "CIN", "SLOW DOLLY back as he retreats to the truck",
      "He walks quickly back toward the truck cab, looking over his shoulder.",
      'person(photo=None, name="GERALD COOK", role="PROPANE DELIVERYMAN")', "door handle, cab door"),
    S("help expose", "TSP", "CIN", "FAST CRANE UP and back",
      "The whole property revealed: crematory, storage buildings, concrete burial vaults, an old hearse and a van under the pines.",
      "", "riser"),
    S("filled with the dead.", "EXP", "EXP", "TOP-DOWN DRIFT over the property model",
      "Blue-grey model of the property: one by one, small covered shapes appear across the grounds, each marked by a #E3FF00 pin.",
      "", "soft ticks, one per pin"),
    S("when investigators arrive,", "TSP", "CIN", "TRACK low behind deputies",
      "Two deputies with flashlights walk up the drive toward the building, backs to us; patrol-light glow on the trees.",
      "", "radio chatter, car doors"),
    S("they cannot see:", "TSP", "CIN", "PUSH-IN on the doorway",
      "The deputies' flashlight beams cross the dark doorway of the crematory.",
      "", "drone"),
    S("returned to families,", "HOM", "CIN", "SLOW PUSH-IN across a living room",
      "A family living room at night: on a shelf by a lamp, a plain bronze urn beside a mantel clock.",
      "", "clock tick, house hush"),
    S("ashes.", "HOM", "MAC", "MACRO RACK FOCUS onto the urn",
      "The urn lid catches the lamp light; the rest of the room falls soft. Hold, then cut.",
      "", "clock tick stops; silence"),
    NV(8.0, "2D", "2D", "-", "Two-part disclaimer card (real case, real victims; no remains shown; dramatised reconstruction).",
       "disclaimer()", "room tone only"),
    # --- the search
    S("February fifteenth, 2002,", "TSP", "CIN", "WIDE CRANE DOWN through pines",
      "Grey February morning on the property: patrol cars parked along the track, blue-and-amber light bars glowing through the trees.",
      'date(day="15 FEB", year="2002")', "wind, radio static, music bed in"),
    S("search Tri-State Crematory", "TSP", "CIN", "TRACK behind deputies through the door",
      "Deputies step through the crematory door into the dark, flashlights up.",
      'tag(text="TRI-STATE CREMATORY")', "door scrape, boots"),
    S("in Noble, Georgia,", "MAP", "MAP", "MAP PUSH-IN to the pin",
      "3D relief map of the Georgia–Tennessee–Alabama corner; a yellow pin drops on Noble, just south of Chattanooga.",
      'map(pin="NOBLE, GA", show=["GEORGIA", "TENNESSEE", "ALABAMA", "CHATTANOOGA"])', "pin thud"),
    S("Environmental Protection Agency.", "EXP", "EXP", "TOP-DOWN TRACK along the line",
      "Blue-grey slab: a phone, an EPA office block and a sheriff's star; a #E3FF00 line runs phone -> EPA -> sheriff.",
      'label(text="EPA", at="office")', "line draw, phone ring"),
    S("across the property.", "EXP", "EXP", "TOP-DOWN PULL-OUT",
      "The property model again: dozens of #E3FF00 markers now scattered across the open ground and the tree line.",
      "", "markers tick in"),
    S("As the search expands,", "TSP", "CIN", "LATERAL TRACK through trunks",
      "A line of deputies and investigators spreads out through the pines, flashlight beams sweeping the leaves.",
      "", "footsteps in leaves, radio"),
    S("from the open ground", "TSP", "CIN", "LOW SLIDE over leaves",
      "Small yellow evidence flags in the leaf litter beside covered shapes; boots pass through frame.",
      "", "flag wire twang, leaves"),
    S("into the buildings.", "SHD", "CIN", "PUSH-IN through the shed doorway",
      "A flashlight beam swings into a dark storage building: shelving, boxes, shapes under sheets.",
      "", "metal door creak"),
    S("storage buildings", "SHD", "CIN", "DOLLY along the shelving",
      "Inside the storage building: sheet-covered shapes on the floor and on pallets, tags hanging; an investigator's beam moves across them.",
      "", "drip, buzzing light"),
    S("burial vaults.", "TSP", "CIN", "ORBIT R around the vaults",
      "A row of concrete burial vaults at the woods' edge; one lid shifted. An investigator crouches with a flashlight.",
      "", "concrete scrape"),
    S("human remains.", "TSP", "CIN", "SLOW PUSH-IN on the rear door",
      "An old hearse under the pines, rear door open, a zipped body bag inside; evidence tape across the back.",
      "", "tape flutters"),
    S("So does a van.", "TSP", "CIN", "WHIP PAN to the van",
      "A white van, side door slid open, covered shapes inside; a deputy shines a light in.",
      "", "whoosh, door slide"),
    S("investigators find", "SHD", "CIN", "LOW DOLLY toward two kneeling figures",
      "Two investigators kneel beside a long closed wooden box on the shed floor, flashlights angled down.",
      "", "low pulse"),
    S("still wearing a suit.", "SHD", "MAC", "MACRO SLIDE along the box",
      "The box lid's edge and a dark suit-cloth cuff barely visible in the gap; an evidence tag tied to the handle. Nothing else shown.",
      'phrase(text="still wearing a suit")', "typewriter keys"),
    S("already had funerals.", "FUN", "CIN", "SLOW PUSH down the aisle",
      "A small funeral chapel: a closed casket with flowers, rows of empty chairs, soft lamps.",
      "", "organ tail, room hush"),
    S("made arrangements", "FUN", "CIN", "SLOW ORBIT around the desk",
      "A funeral home arrangement office: two relatives sit across a desk from the director, a brochure of urns open between them.",
      "", "soft voices, muffled"),
    S("happens afterward.", "FUN", "MAC", "MACRO TRACK across the desk",
      "On the funeral director's desk: a signed cremation authorisation form, a pen rolling to a stop beside it.",
      "", "pen roll, paper"),
    S("to be cremated.", "TSP", "CIN", "PUSH-IN up the chimney stack",
      "The crematory building at dusk; the steel chimney stack cold, no smoke.",
      "", "wind; music thins"),
    S("left behind.", "SHD", "CIN", "SLOW PULL-BACK into darkness",
      "Inside the storage building: a row of covered shapes, tags hanging; we pull back until the door frame closes the shot.",
      "", "silence, one heartbeat-like low hit"),
    # --- emergency
    S("governor", "GOV", "CIN", "SLOW PUSH toward the desk",
      "A state office: tall windows, the Georgia state flag, a figure walking to a wide desk (back to camera).",
      'date(day="16 FEB", year="2002")', "footsteps, door"),
    S("state of emergency.", "GOV", "CIN", "ORBIT L around the desk",
      "A state office at night: a figure in a suit signs a document at a wide desk, the Georgia state flag behind (seen from behind, no likeness).",
      'phrase(text="STATE OF EMERGENCY")', "pen scratch, low boom"),
    S("A temporary morgue is established.", "MRG", "CIN", "CRANE DOWN over the clearing",
      "White tents and a refrigerated trailer go up in a clearing by the property; workers carry poles and tables; flood lights on stands.",
      'tag(text="TEMPORARY MORGUE")', "generator hum, poles clank"),
    S("recovering the dead", "MRG", "CIN", "TRACK with them between trunks",
      "Two workers in white coveralls carry a stretcher with a zipped body bag between the pines toward the tents.",
      "", "footsteps, stretcher creak"),
    S("how many more", "TSP", "CIN", "HIGH DRONE TRACK over the canopy",
      "Above the pines at dusk: flood lights in the woods, figures in white working between the trees.",
      "", "generator, radio"),
    S("still on the property.", "EXP", "EXP", "TOP-DOWN, grid lights up",
      "The property model divided into search squares; squares light up #E3FF00 one by one as they are searched.",
      "", "ticks"),
    S("will reach", "MRG", "CIN", "SLOW TRACK down the row",
      "Inside the morgue tent: a long row of gurneys, each holding a covered body bag with a numbered tag.",
      "", "generator hum, music swells"),
    S("three hundred and thirty-nine.", "MRG", "CIN", "FAST CRANE UP high",
      "From high above: rows and rows of covered gurneys and bags under the tent lights. Hard cut to silence.",
      'number(value="339")', "music cuts; silence"),
])

# Parts 2-7 follow the same structure; see shots_data_p2_7.py
try:
    from shots_data_p2_7 import PARTS as _P
    PARTS.update(_P)
except ImportError:
    pass


# Second shots of long VO segments: each is its own composition (new scale or subject), never a re-angle.
NOSPLIT = {"P1-34"}
BALT = {
    "P1-09b": dict(kind="CIN", cam="POV PUSH round the corner",
                   act="His point of view: the white 1,000-gallon propane tank on its blocks at the edge of the woods, nobody about."),
    "P1-12b": dict(kind="MAC", cam="GROUND-LEVEL MACRO SLIDE",
                   act="Inches above the leaf litter: a tarp's weighted edge, a stone on its hem, leaves on the plastic; the human-length shape rises beyond."),
    "P1-24b": dict(kind="MAC", cam="MACRO ORBIT on the badge",
                   act="The sheriff's six-point star close: ball tips, raised rim, seal; the yellow line arrives at it."),
    "P1-38b": dict(kind="MAC", cam="LOW TILT UP to the cap",
                   act="The flue's rain cap against the dusk sky: cold steel, rust streaks, guy wire; no smoke at all."),
    "P1-39b": dict(kind="MAC", cam="FLOOR-LEVEL RACK along the tags",
                   act="Ground level inside the shed: one manila tag on a string in focus, the row of covered shapes soft behind it."),
    "P1-44b": dict(kind="CIN", cam="SLOW PUSH at the tree line",
                   act="A flood light on its stand throws white light into the pines; a recovery worker in coveralls stands at the edge of the woods."),
}

try:
    from shots_data_p2_7 import BALT as _B
    BALT.update(_B)
except ImportError:
    pass
