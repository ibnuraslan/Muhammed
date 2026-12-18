"""Scene 01 — Throne room, afternoon. Shot list v3 (planning only, nothing rendered).

v3: replanned after the user's review of preview v1. Fewer shots (40, was 67), every shot has a story
reason; no filler inserts. Actions that belong together stay in one shot (doors open + entrance,
eyes open + look over, kneel, descent + hand back). Doors open onto a real lit antechamber, never sky.

Each shot: (id, seconds, framing, lens_mm, camera, action, expression, line, sound)
  line : dialogue spoken in this shot ("(VO)" = heard over this picture). Dialogue shot lengths are
         re-timed to the voice takes by timeline.py; silent shot lengths are the planned beat.
"""
SHOTS = [
 # --- ENTRANCE ---------------------------------------------------------------------------------------
 ("01", 7.0, "EWS from the dais, symmetrical", 24, "Behind and above the throne, looking down the whole aisle; static",
  "The hall in shadow. The doors far away part slowly; afternoon light from the antechamber floods the aisle. "
  "Aldric stands in the doorway, a dark giant silhouette against the lit gallery, then starts walking",
  "-", "", "deep iron hinge groan, long reverb; first footsteps"),
 ("02", 4.5, "MWS low tracking, front", 35, "Low, ahead of Aldric, dollying back as he walks; pillars and guards pass in the foreground",
  "Aldric walks down the aisle through the light shafts; heavy, measured stride; guards stand rigid", "Aldric neutral, eyes ahead",
  "", "footsteps echo"),
 ("03", 1.5, "CU", 85, "One guard, side-on, Aldric passes soft in the background",
  "The guard's eyes follow Aldric; his head does not move", "Guard look", "", "footsteps"),
 ("04", 3.5, "WS, Aldric's eyeline", 50, "Over Aldric's shoulder toward the dais as he approaches",
  "Kaelen on the throne, cheek resting on his left hand, eyes closed. Adrian beside the throne, a folded document behind his back",
  "Kaelen eyes closed", "", "footsteps"),
 ("05", 2.5, "WS profile", 35, "Side-on, wide: the aisle, the seven steps, the throne",
  "Aldric stops at the foot of the seven steps; the steps and the throne tower above him", "-", "", "last footstep; echo dies"),
 # --- THE SUMMONS ------------------------------------------------------------------------------------
 ("06", 2.6, "MCU slightly high", 50, "From the steps, looking down at Aldric",
  "Aldric speaks evenly; he does not bow", "Aldric neutral", "ALDRIC: Your Majesty. You sent for me.", ""),
 ("07", 3.0, "CU", 50, "Kaelen, head on hand, slight 3/4",
  "Kaelen's eyes open slowly; without lifting his head his gaze travels down Aldric and back up", "Kaelen eyes closed -> open, look down -> up", "", ""),
 ("08", 1.4, "MCU", 50, "Kaelen, same set-up",
  "Kaelen, lazily", "Kaelen mild contempt", "KAELEN: How peculiar.", ""),
 ("09", 1.3, "MCU", 50, "Aldric",
  "Aldric's eyebrows rise slightly", "Aldric brows up 40%", "", ""),
 ("10", 4.5, "MCU", 50, "Kaelen",
  "Kaelen, still resting on his hand", "Kaelen contempt", "KAELEN: The lowest servant in this palace remembers to kneel,", ""),
 ("11", 3.5, "MCU", 85, "Adrian beside the throne",
  "Adrian's mouth curls a fraction", "Adrian contempt 30%", "(VO) KAELEN: yet the man who once commanded its armies appears to have forgotten.", ""),
 ("12", 3.0, "MS -> MCU", 50, "Kaelen, slow push in",
  "Kaelen lifts his head from his hand and sits up", "Kaelen cold", "KAELEN: Must I remind you what you are, executioner?", "cloth rustle"),
 ("13", 4.5, "WS side, low", 35, "Wide, side-on, low",
  "Aldric's face stiffens; the giant lowers himself onto one knee and bows his head", "Aldric jaw set, eyes down", "", "armour creak, knee on stone"),
 ("14", 1.6, "MCU", 85, "Adrian",
  "Adrian watches with quiet satisfaction", "Adrian smile 25% + contempt", "", ""),
 ("15", 4.4, "OTS high", 40, "Over Kaelen's shoulder down the steps",
  "Aldric kneeling, head bowed, speaks to the floor", "Aldric eyes down", "ALDRIC: Forgive me, Your Majesty. I was unaware that I had caused offence.", ""),
 # --- ADRIAN'S BARB ----------------------------------------------------------------------------------
 ("16", 4.5, "MS two-shot", 35, "Kaelen and Adrian from below the dais",
  "Kaelen repeats the word, amused, then turns his eyes to Adrian", "Kaelen contempt, look to Adrian",
  "KAELEN: Unaware? ... Is ignorance becoming fashionable among my subjects?", ""),
 ("17", 5.5, "MS tracking", 40, "Behind the throne, tracking with Adrian",
  "Adrian walks slowly behind the throne and emerges on its other side, speaking as he goes", "Adrian contempt + smile 20%",
  "ADRIAN: I fear some men become so accustomed to standing beside greatness, Your Majesty,", "soft footsteps"),
 ("18", 3.0, "CU high", 85, "Aldric, head bowed",
  "Aldric listens, eyes on the floor", "Aldric eyes down, jaw set", "(VO) ADRIAN: that they begin mistaking themselves for it.", ""),
 ("19", 4.0, "MCU", 50, "Kaelen",
  "A faint laugh; then he looks down at Aldric", "Kaelen cold smile -> contempt, look down",
  "KAELEN: An unfortunate affliction. ... Wouldn't you agree, Commander?", "faint laugh"),
 ("20", 1.8, "EWS top-down", 24, "High above the steps",
  "Aldric small on the floor, kneeling. Silence", "-", "", "silence"),
 ("21", 4.4, "CU", 50, "Kaelen",
  "Mock apology", "Kaelen brows up -> contempt", "KAELEN: Oh. Forgive me. You no longer hold that distinction.", ""),
 ("22", 1.6, "CU", 85, "Aldric",
  "Aldric's jaw tightens; his eyes stay on the floor", "Aldric angry 40% held, eyes down", "", ""),
 # --- THE ACCUSATION ---------------------------------------------------------------------------------
 ("23", 4.5, "MCU", 50, "Adrian, the document in frame",
  "Adrian unfolds the document and speaks reasonably", "Adrian polite, determined",
  "ADRIAN: Perhaps you should be more grateful for His Majesty's mercy, Aldric.", "paper"),
 ("24", 5.5, "CU slow push", 85, "Aldric, head bowed",
  "Slow push in on Aldric while Adrian goes on", "Aldric eyes down, breathing",
  "(VO) ADRIAN: Have you ever heard of a man accused of murdering an emperor who was spared the executioner's blade?", ""),
 ("25", 3.0, "MCU low", 35, "Below Aldric's eyeline: even kneeling he looms",
  "Aldric's head snaps up", "Aldric angry 60% -> determined", "ALDRIC: I did not murder Emperor Erwin.", "armour clink"),
 ("26", 2.6, "WS", 35, "From behind the guard line toward the dais",
  "The chamber silent. One guard's eyes flick toward Adrian; Adrian notices", "Guard look; Adrian cold", "", "silence"),
 ("27", 4.0, "MCU", 50, "Kaelen",
  "Kaelen begins to laugh; the laugh grows, then stops dead", "Kaelen smile -> laugh -> cold, instant", "", "laughter echoes, cut"),
 ("28", 6.8, "CU", 50, "Kaelen",
  "Kaelen, very quiet", "Kaelen angry 60%",
  "KAELEN: Your innocence is not yours to declare, Aldric. Nor is it your place to question my judgment.", ""),
 ("29", 6.0, "MS low", 35, "Low angle on the dais",
  "Kaelen rises from the throne and speaks down at him", "Kaelen angry + contempt",
  "KAELEN: Do not mistake the preservation of your miserable existence for permission to speak freely.", "robe sweep"),
 # --- THE SPEAR --------------------------------------------------------------------------------------
 ("30", 5.0, "WS side", 35, "Side-on, wide on the steps",
  "Kaelen descends the steps; two guards fall in behind him. Without looking back he extends his right hand", "-", "", "steps, armour"),
 ("31", 2.6, "MS", 50, "The guard on Kaelen's right, Kaelen's open hand in the foreground",
  "The guard hesitates, then offers his spear; his fingers tremble", "Guard fear 50%", "", ""),
 ("32", 5.9, "MCU", 50, "Adrian",
  "Adrian, dry and cutting", "Adrian contempt + smile 30%",
  "ADRIAN: Good heavens, man. Are you offering His Majesty a weapon, or the contents of your palms?", ""),
 ("33", 2.8, "MS", 50, "Guard and Kaelen's hand",
  "The guard hurriedly wipes the shaft on his uniform and presents it again; Kaelen takes the spear", "Guard fear 30%", "", "cloth on wood, grip"),
 ("34", 3.0, "MS", 35, "Low, between Kaelen and Aldric",
  "Kaelen walks to Aldric, lowering the spear point toward his face; Aldric does not move", "Kaelen cold; Aldric still", "", ""),
 ("35", 5.0, "CU", 50, "Kaelen over the spear",
  "Kaelen, measured", "Kaelen determined",
  "KAELEN: For months, I have listened to men tell me that grief can deceive the eyes.", ""),
 ("36", 1.6, "INS profile", 85, "Spear tip and Aldric's cheek",
  "The point stops inches from Aldric's cheek", "Aldric still", "", "metal hum"),
 ("37", 6.4, "CU", 50, "Kaelen, slow push",
  "Kaelen goes on, never blinking", "Kaelen contempt -> cold",
  "KAELEN: That darkness distorts the appearance of a man. That memory is an unreliable witness.", ""),
 ("38", 5.8, "MS two-shot profile", 85, "Both faces in profile, the spear between them",
  "Kaelen leans closer", "Kaelen angry 40% + smile 15%",
  "KAELEN: But tell me, Aldric. How many seven-foot men have you encountered within these walls?", ""),
 ("39", 2.0, "ECU", 85, "Aldric's eyes",
  "Aldric slowly raises his eyes to meet Kaelen's", "Aldric eyes down -> up, determined", "", ""),
 ("40", 5.5, "CU -> ECU push", 50, "Slow push into Kaelen's face",
  "Kaelen holds Aldric's eyes; the hall's sound drains into the crackle of a distant fireplace",
  "Kaelen angry 50%, still", "KAELEN: Because I have only ever known one.", "room tone fades -> fireplace (into Scene 2)"),
]


def total():
    return sum(s[1] for s in SHOTS)


if __name__ == "__main__":
    t = total()
    print(f"{len(SHOTS)} shots, {t:.1f} s ({int(t//60)}:{t%60:04.1f}), avg {t/len(SHOTS):.2f} s")
