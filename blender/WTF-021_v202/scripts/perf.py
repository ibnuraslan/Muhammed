# exec'd from film.py: MAIN's performance (body FK, IK hands, fingers), face beats and blinks. Times in VO seconds.
# head yaw + = turn to his left; the ball/array is to his right (yaw -).
for b in [(0, 30, 18, 28, 0, 12), (1.0, 33, 16, 34, 4, 14), (2.1, 30, 14, 24, 0, 10), (2.6, 28, 26, 28, 0, 10), (3.4, 22, 12, 22, 0, 6),
          (3.9, 24, 12, 24, 0, 2), (4.4, 24, 10, 14, 0, 2), (4.9, 24, 14, 26, 0, 2), (5.6, 26, 22, 24, 0, 10), (6.5, 27, 20, 20, 2, 10),
          (7.6, 26, 22, 22, 0, 12), (8.6, 30, 28, 18, 0, 14), (9.4, 28, 22, 22, 0, 12), (10.6, 26, 26, 24, 2, 12),
          (12.3, 14, 4, 26, 0, 8), (13.2, 12, -4, 22, 0, 8), (14.0, 14, 10, 24, 0, 8), (14.6, 14, 4, 25, 0, 8), (15.3, 14, 11, 23, 0, 8),
          (16.4, 14, 6, 20, 0, 6), (17.1, 24, 18, 4, 0, 0), (18.2, 24, 20, -2, 0, 0), (19.0, 24, 14, 8, 0, 0), (19.7, 18, 0, 24, 0, 4),
          (20.5, 18, 20, 24, 0, 6), (21.3, 18, 16, 34, 2, 8), (21.8, 16, 8, 24, 0, 8), (22.6, 12, -2, 22, 0, 8), (23.3, 12, -4, 22, 0, 8),
          (24.0, 22, 16, 6, 0, 0), (24.8, 16, 10, 26, 0, 6), (25.6, 28, 16, 26, 0, 10), (26.6, 32, 18, 28, 3, 12),
          (27.6, 26, 20, 24, 0, 10), (28.8, 26, 12, 26, 0, 10), (30.0, 20, 10, 24, 0, 8), (30.7, 14, 2, 22, 0, 6),
          (31.3, 8, 2, 12, 0, 0), (32.2, 10, 4, 16, 0, 2), (33.3, 18, 10, 24, 3, 6), (34.5, 18, 12, 20, -2, 6)]:
    body(*b)
HB = V((0.0, 0.0, 0.0))
def bench_L(f):    # left palm flat on the worktop, left of the laptop
    hand('L', f, V((0.41, 0.63, H + 0.028)), V((1, 0.12, -0.05)), V((0, 0, -1)), 1.0)
KB_L = V((0.415, 0.415, H + 0.044)); KB_R = V((0.415, 0.29, H + 0.044))
def typing(t0, t1, seed):
    rr = random.Random(seed); t = t0
    while t <= t1:
        f = T(t); jl = rr.uniform(0, 0.012); jr = rr.uniform(0, 0.012)
        hand('L', f, KB_L + V((rr.uniform(-0.01, 0.01), rr.uniform(-0.01, 0.01), jl)), V((1, -0.05, -0.28)), V((0, 0, -1)), 1.0)
        hand('R', f, KB_R + V((rr.uniform(-0.01, 0.01), rr.uniform(-0.01, 0.01), jr)), V((1, 0.08, -0.28)), V((0, 0, -1)), 1.0)
        t += 0.13
def fade_out(side, f0, f1):
    tgt, po, ik, cr = IKT[side]
    for a in (ik, cr): a.influence = 1.0; a.keyframe_insert('influence', frame=f0); a.influence = 0.0; a.keyframe_insert('influence', frame=f1)
# 0-3.3: left palm on the bench, right arm relaxed
for t in (0, 1.5, 3.0): bench_L(T(t))
# right palm flat on the bench too (a hanging hand lined up with the bead on screen and read as holding it)
for t in (0, 1.5, 2.75): hand('R', T(t), V((0.375, 0.10, H + 0.028)), V((1, -0.05, -0.05)), V((0, 0, -1)), 1.0)
grip(1, 'R', 'flat'); grip(1, 'L', 'flat'); grip(T(2.9), 'R', 'flat')
# 3.3-5.2 typing (lid hides the fingers from the front cameras)
hand('R', T(3.05), KB_R + V((-0.02, -0.04, 0.06)), V((1, 0.08, -0.28)), V((0, 0, -1)), 1.0)
typing(3.35, 5.15, 1); grip(T(3.3), 'L', 'type'); grip(T(3.3), 'R', 'type')
# 5.3-11.9 "without physically touching it": both palms flat on the bench, well away from the ball
def bench_R(f, infl=1.0):
    hand('R', f, V((0.375, 0.10, H + 0.028)), V((1, -0.05, -0.05)), V((0, 0, -1)), infl)
# 5.4-7.0 (director v202): open hands either side of the bead, 11 cm away, palms facing it, following it as it drifts:
# nothing touches it. The bead stays over the array's near edge.
GAP = 0.15
for k in range(8):
    t = 5.4 + k * 0.23; bp_ = ball_pos(T(t))
    # both open palms on HIS side of the bead (between him and it), 13 cm away, facing it: from the side cameras the
    # hands and the bead are clearly apart (palms either side of it lined up with the lens and read as holding it)
    hand('L', T(t), bp_ + V((-0.13, 0.055, 0.015)), V((0.2, 0.0, 1.0)), V((1, -0.25, 0)), 1.0, 'low')
    hand('R', T(t), bp_ + V((-0.13, -0.055, -0.01)), V((0.2, 0.0, 1.0)), V((1, 0.25, 0)), 1.0, 'low')
grip(T(5.3), 'L', 'flat'); grip(T(5.3), 'R', 'flat'); grip(T(7.0), 'L', 'flat'); grip(T(7.0), 'R', 'flat')
# 7.4-11.9 leaning over the bench on both palms, watching the array
bench_L(T(7.45)); bench_L(T(12.0))
# right arm relaxed at his side 7.4-12 s (a palm on the bench put his forearm behind the bead in the side views)
fade_out('R', T(7.05), T(7.5)); grip(T(7.5), 'R', 'relaxed')
for t in (13.0, 16.0): bench_L(T(t))
# 16.8-19.5 typing again (camera behind the lid: the logo shot)
hand('L', T(16.55), KB_L + V((0, 0, 0.03)), V((1, -0.05, -0.28)), V((0, 0, -1)), 1.0)
hand('R', T(16.45), KB_R + V((0, 0, 0.12)), V((1, 0.08, -0.28)), V((0, 0, -1)), 0.0)
typing(16.75, 19.45, 2); grip(T(16.7), 'L', 'type'); grip(T(16.7), 'R', 'type')
fade_out('L', T(19.55), T(20.0)); fade_out('R', T(19.55), T(20.0)); grip(T(20.0), 'L', 'relaxed'); grip(T(20.0), 'R', 'relaxed')
# (no hand gesture near the beam: right arm relaxed until the key press)
rest('R', T(23.3))
# 23.5-24.4 one key press (starts the motor rail), then relaxed
hand('R', T(23.6), KB_R + V((0, 0, 0.05)), V((1, 0.08, -0.28)), V((0, 0, -1)), 1.0)
hand('R', T(23.9), KB_R + V((0, 0, 0.0)), V((1, 0.08, -0.28)), V((0, 0, -1)), 1.0)
hand('R', T(24.15), KB_R + V((0, 0, 0.03)), V((1, 0.08, -0.28)), V((0, 0, -1)), 1.0)
grip(T(23.5), 'R', 'type'); grip(T(24.2), 'R', 'type')
fade_out('R', T(24.3), T(24.8)); grip(T(24.9), 'R', 'relaxed')
# 25.4-34.5: worried lean with the left palm on the bench; the right arm relaxed; left-hand fist pump (away from the ball)
for t in (20.4, 22.0, 25.2): rest('L', T(t))
hand('L', T(25.3), V((0.41, 0.63, H + 0.10)), V((1, 0.12, -0.05)), V((0, 0, -1)), 0.0)
for t in (25.6, 28.0, 30.3): bench_L(T(t))
grip(T(25.5), 'L', 'flat')
hand('R', T(25.2), V((0.375, 0.10, H + 0.10)), V((1, -0.05, -0.05)), V((0, 0, -1)), 0.0)
for t in (25.6, 28.0, 30.4): bench_R(T(t))
grip(T(25.5), 'R', 'flat'); grip(T(30.5), 'R', 'flat')
fade_out('R', T(30.55), T(31.0)); grip(T(31.1), 'R', 'relaxed')
fade_out('L', T(30.45), T(30.75))
hand('L', T(30.6), Wl(0.18, 0.27, 1.02), WD((0.3, 0.2, 1)), WD((0, -1, 0)), 0.0, 'out')
for t, z in ((30.95, 1.30), (31.2, 1.12), (31.4, 1.26), (31.65, 1.10), (31.95, 1.16)):
    hand('L', T(t), Wl(0.20, 0.26, z), WD((0.3, 0.2, 1)), WD((0, -1, 0)), 1.0, 'out')
grip(T(30.8), 'L', 'fist'); grip(T(32.0), 'L', 'fist')
fade_out('L', T(32.05), T(32.6)); grip(T(32.7), 'L', 'relaxed')
hand('L', T(32.9), V((0.41, 0.63, H + 0.10)), V((1, 0.12, -0.05)), V((0, 0, -1)), 0.0)
for t in (33.3, 34.5): bench_L(T(t))
grip(T(33.2), 'L', 'flat')
FACE = [(0, 'focus', 1), (0.9, 'squint', 8), (1.2, 'aha', 8), (2.2, 'awe', 8), (3.0, 'eyeswide', 8), (3.6, 'concentrate', 10),
        (4.9, 'knowing', 8), (5.9, 'halfsmile', 10), (7.3, 'focus', 10), (8.3, 'aha', 8), (9.6, 'concentrate', 10), (12.0, 'awe', 10),
        (13.4, 'awe_smile', 10), (15.0, 'eyeswide', 8), (15.9, 'knowing', 10), (17.1, 'concentrate', 10), (19.7, 'aha', 6),
        (20.5, 'eyeswide', 6), (21.2, 'halfsmile', 8), (22.2, 'proud', 10), (23.9, 'focus', 8), (25.0, 'eyeswide', 8), (25.9, 'worried', 8),
        (27.4, 'concentrate', 10), (28.6, 'focus', 10), (30.5, 'relief', 8), (31.0, 'proud_peak', 8), (32.0, 'proud', 10), (33.0, 'warm', 12)]
BLINKS = [0.6, 3.2, 5.3, 7.0, 9.9, 12.6, 14.9, 16.6, 18.9, 21.0, 23.6, 25.3, 27.1, 29.4, 32.4, 34.0]
