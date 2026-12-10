import json, re, sys
T = json.load(open(sys.argv[1])); WD = T["words"]; X1, X2, X3, X4, X5, X6 = T["X"]; END = T["END"]
SN, JOLT, RUP, CG = WD["sneeze_snap"], WD["jolt"], WD["ruptured"], WD["cage"]
BK = X2 + 34; SIT = WD["lost_move"]; PK = WD["painkillers"]; STOP = WD["terrified"]; FING_UP = STOP + 26; TW = STOP - 50
TT0 = WD["walking"] + 24; TT1 = TT0 + 84; HL0 = X5 - 88
src = open("02c_camera.py").read(); segs = src.split("\n  [")[1:]; bad = 0
for si, s in enumerate(segs):
    fr = [eval(m) for m in re.findall(r"^    \((.+?),\s+lambda", s, re.M)]
    ok = all(b > a for a, b in zip(fr, fr[1:]))
    print("seg", "ABCDEFG"[si], fr, "" if ok else "  <-- OUT OF ORDER"); bad += not ok
TOSS = [int(X4 + 30 + i * (WD["in_bed"] - 50 - X4 - 30) / 5) for i in range(6)]
for name, L in (("TOSS", [X4] + TOSS + [WD["in_bed"]]), ("pill", [X4, PK - 50, PK - 38, PK - 20, PK + 70, WD["halluc"] + 10, HL0, X5]),
                ("park", [X6, TT0, TT1, WD["sneeze_caused"], TW, STOP, FING_UP, END - 40]), ("sofa", [X2, BK, SIT, SIT + 20, WD["extreme_pain"], X3]),
                ("open", [1, SN, WD["sneeze_end"], JOLT, JOLT + 24, X1, RUP, WD["trapped"], X2])):
    ok = all(b > a for a, b in zip(L, L[1:])); print(name, L, "" if ok else "  <-- OUT OF ORDER"); bad += not ok
sys.exit(bad)
