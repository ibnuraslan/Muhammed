"""Synthetic word timings for ESC-001 until the client VO lands: each plan phrase spread evenly over its beat window
(2.7 words/s + 0.4 s per sentence break, plan table). python3 words.py OUT.json"""
import json, sys
PH = [(0.00, 1.85, "If the internet suddenly disappeared"), (1.85, 5.56, "and every email sent around the world in one day"),
      (5.56, 8.52, "had to be printed and delivered by hand,"), (8.52, 11.48, "you'd need roughly 392 billion sheets of paper,"),
      (11.48, 13.70, "weighing close to 2 million tonnes."), (14.10, 16.70, "Even if each truck carried 20 tonnes,"),
      (16.70, 19.29, "you'd need almost 100,000 fully loaded trucks"), (19.29, 21.51, "just to move one day's emails."),
      (21.91, 23.76, "Park them one behind another,"), (23.76, 27.10, "and if the traffic jam started in Washington, D.C.,"),
      (27.10, 30.43, "it could stretch almost all the way to Miami."), (30.83, 33.79, "But delivering them is only half the problem."),
      (34.19, 36.79, "If one person tried reading every email,"), (36.79, 39.38, "spending just five seconds on each one"),
      (39.38, 40.49, "without ever sleeping,"), (40.49, 43.82, "they'd still be reading more than 60,000 years later."),
      (44.22, 47.19, "So give the job to one million people."), (47.59, 50.18, "Even with all one million reading nonstop,"),
      (50.18, 52.77, "it would take them around 23 days"), (52.77, 56.10, "to finish the emails from just that one day."),
      (56.50, 57.61, "And by then..."), (58.01, 62.46, "more than 9 trillion new emails would already be waiting for them."),
      (62.86, 65.08, "And nobody has even started replying.")]
W = []
for a, b, t in PH:
    ws = t.split(); d = (b - a) / len(ws)
    for i, w in enumerate(ws): W.append([round(a + i * d, 3), round(a + (i + 1) * d - 0.02, 3), w])
json.dump(W, open(sys.argv[1], 'w'), indent=0); print(len(W), 'words, last end', W[-1][1])
