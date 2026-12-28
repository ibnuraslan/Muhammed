"""FIC-003 time map: plan (script-timed) frames -> client VO frames (blender/director/vo/FIC-003_VO.mp3, 49.55 s).
Anchors = each beat's first spoken word (faster-whisper word timestamps, FIC-003_VO.words.json) plus the suburb nouns.
Piecewise linear; the 3.1 s tail after the last word stays 1:1."""
FPS = 60
def F(s): return 1 + round(s * FPS)
ANCHORS = [   # (plan frame, VO seconds of the first word of the beat / event)
    (1, None), (366, 5.70), (457, 7.56), (525, 8.80), (700, 12.25), (745, 12.88), (786, 13.56), (816, 14.56), (847, 16.40),
    (961, 18.05), (1086, 19.50), (1310, 23.12), (1512, 26.54), (1647, 28.38), (1915, 31.98), (1984, 33.38), (2141, 35.04),
    (2365, 38.24), (2545, 41.30), (2635, 42.98), (2748, 44.26), (3008, 47.48), (3141, 49.22)]
AN = [(o, 1 if s is None else F(s)) for o, s in ANCHORS]
PLAN_END = 3331
END = AN[-1][1] + (PLAN_END - AN[-1][0])          # new last frame
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
def unwarp(n):
    if n <= AN[0][1]: return AN[0][0] + (n - AN[0][1])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if n <= b1: return a0 + (n - b0) * (a1 - a0) / (b1 - b0)
    return AN[-1][0] + (n - AN[-1][1])
