# word frames at 2.4 w/s from 0.3 s (replace with VO word timestamps later)
WORDS = open(__file__.replace("beats.py", "../script.txt")).read().split()
def _frames():
    t = 0.3; out = []
    for w in WORDS: out.append(1 + round(t * 60)); t += 1 / 2.4
    return out
WF = _frames()
END = 3324
BEATS = [(0, "He pulled the spring"), (8, "bent it into"), (17, "catch a small fish"), (22, "Then he used that fish"),
         (34, "cut the bigger fish"), (47, "The smell attracted"), (59, "He even used bait"), (75, "the shark attacked him"),
         (79, "So he grabbed"), (93, "His ship had been"), (107, "But by repeatedly"), (118, "he managed to survive")]
def W(i): return WF[i]
