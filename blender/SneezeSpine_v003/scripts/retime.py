"""Retime timing_blocking.json to the client VO: every anchor is moved through a piecewise-linear map that sends each
blocking word start to that word's VO start (same 104-word script, same order). Animation is re-keyed from the new anchors."""
import json, sys
blk, old_words, new_words, out = sys.argv[1:5]
T = json.load(open(blk)); ow = json.load(open(old_words)); nw = json.load(open(new_words))
assert len(ow) == len(nw) and all(a["word"].lower().strip(".,") == b["word"].lower() for a, b in zip(ow, nw))
xs = [1] + [w["frame"] for w in ow] + [ow[-1]["frame"] + 25]
ys = [1] + [w["frame"] for w in nw] + [int(round(nw[-1]["end"] * 60)) + 1]
def M(f):
    for i in range(len(xs) - 1):
        if xs[i] <= f <= xs[i + 1]: return int(round(ys[i] + (f - xs[i]) * (ys[i + 1] - ys[i]) / max(1, xs[i + 1] - xs[i])))
    return ys[-1] + (f - xs[-1])
R = {"beats": {k: M(v) for k, v in T["beats"].items()}, "words": {k: M(v) for k, v in T["words"].items()},
     "X": [M(v) for v in T["X"]], "END": ys[-1] + 72, "source": "client VO C12_VO.mp3 (pause-aligned word times, scripts/vo_words.json)"}
# picture-led nudges where the VO is faster than the action can read (all within the spoken word):
# the jolt follows the sneeze by 1/4 s; the dive lands on "spine"; the disc bursts inside "ruptured"
W = {w["word"].lower(): w for w in nw[:18]}
R["words"]["jolt"] = R["words"]["sneeze_end"] + 16
R["X"][0] = W["spine"]["frame"]
R["words"]["ruptured"] = W["ruptured"]["frame"] + 10
json.dump(R, open(out, "w"), indent=1)
print(json.dumps(R)); xs_ = R["X"]; print("X gaps", [b - a for a, b in zip([1] + xs_, xs_ + [R["END"]])])
