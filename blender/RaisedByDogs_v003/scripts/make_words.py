"""Word timing: from the client VO transcript (scripts/C05_VO.words.json, faster-whisper) when present, else provisional 2.4 words/s.
Writes scripts/vo_words.json and beats.json (frame = 1 + round(t*60)); END = last word + 0.5 s."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
BEATS = [
 ("B1_found", "When rescuers finally found her... she barked, growled, and moved around on all fours."),
 ("B2_cold", "Years earlier, she had crawled into a dog kennel trying to escape the cold."),
 ("B3_stayed", "But instead of leaving... she stayed with the dogs for around five years."),
 ("B4_copy", "She began copying the animals around her until she stopped behaving like a normal child."),
 ("B5_eat", "She would eat like them, pant, lick herself, and had lost the ability to properly speak."),
 ("B6_protect", "And when authorities tried to take her away... the dogs aggressively protected her."),
 ("B7_lure", "They eventually had to lure the pack away with food just to reach her."),
 ("B8_society", "She was brought back into society... but some of those behaviours never completely disappeared."),
]
VOW = os.path.join(H, "C05_VO.words.json")
vw = json.load(open(VOW)) if os.path.exists(VOW) else None
t = 0.3; dt = 1 / 2.4; words = []; beats = []
for key, s in BEATS:
    w0 = len(words)
    for w in s.split():
        if vw:
            a, b, ww = vw[len(words)]; words.append(dict(w=ww, t0=a, t1=b))
        else:
            words.append(dict(w=w, t0=round(t, 3), t1=round(t + dt * 0.9, 3))); t += dt
    beats.append(dict(beat=key, text=s, t0=words[w0]["t0"], t1=words[-1]["t1"], f0=1 + round(words[w0]["t0"] * 60), f1=1 + round(words[-1]["t1"] * 60)))
json.dump(words, open(H + "/vo_words.json", "w"), indent=0)
END = 1 + round((words[-1]["t1"] + (0.5 if vw else 1.0)) * 60)
json.dump(dict(provisional=not vw, source="C05_VO.mp3 (client)" if vw else "2.4 wps", end=END, beats=beats), open(H + "/../beats.json", "w"), indent=1)
for b in beats: print(b["beat"], b["t0"], b["t1"], b["f0"], b["f1"])
print("END", END, "words", len(words))
