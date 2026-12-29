"""No VO yet: synthetic word timings from the plan's beat table (script timing 2.7 w/s inside each beat window).
python3 words_from_beats.py OUT.words.json   -> [[start, end, word], ...]  (replace with transcribe.py output when the VO lands)"""
import json, sys
BEATS = [(0.50, 5.69, "During a routine space mission, an astronaut sees something impossible drifting beyond the station."),
 (6.09, 7.20, "A suburban house."), (7.60, 8.34, "Then another."),
 (8.74, 13.92, "Soon an entire neighborhood floats silently in orbit — lawns, cars, mailboxes, everything perfectly intact."),
 (14.32, 15.80, "He enters one house."), (16.20, 17.69, "Dinner is still warm."),
 (18.09, 21.42, "A television is playing a news broadcast from 1997."),
 (21.82, 24.78, "Family photos show people reported missing decades ago."),
 (25.18, 27.03, "Then he notices something worse."),
 (27.43, 31.51, "On the wall is a framed photograph of his own family."), (31.91, 32.65, "Taken tomorrow."),
 (33.05, 35.27, "He rushes back toward the station."),
 (35.67, 39.00, "But through the window, he watches the station disappear."),
 (39.40, 42.00, "In its place, another house slowly materializes."), (42.40, 43.51, "His childhood home."),
 (43.91, 45.39, "The front door opens."),
 (45.79, 49.86, "And his mother, who died years ago, steps outside and says:"),
 (50.11, 52.34, "\u201cYou took longer than the others.\u201d")]
out = []
for a, b, txt in BEATS:
    ws = [w for w in txt.replace('\u2014', ' ').split() if w.strip()]
    lens = [max(2, len(w.strip('.,:;\u201c\u201d'))) for w in ws]; tot = sum(lens); t = a
    for w, l in zip(ws, lens):
        d = (b - a) * l / tot; out.append([round(t, 3), round(t + d, 3), w]); t += d
json.dump(out, open(sys.argv[1], 'w'), indent=0); print(len(out), 'words')
