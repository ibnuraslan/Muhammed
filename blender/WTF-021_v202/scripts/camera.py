# exec'd from film.py: one camera, PCHIP through framings (time s, location, target, lens, f-stop). New angle about every 1 s.
CK = []; TRACK = {}
def B(t): return ball_pos(T(t))
def HEAD(t):
    sc.frame_set(T(t)); vl.update()
    M = RIG.matrix_world @ RIG.pose.bones[P + 'Head'].matrix
    return M.translation + M.col[1].xyz.normalized() * 0.09 + WD((0.07, 0, 0))
def mix(a, b, k): return V(a) * (1 - k) + V(b) * k
def ck(t, loc, tgt, lens, fs=8.0): CK.append((T(t), V(loc), V(tgt), lens, fs))
ARRC = V((AX, AY, GRID_Z))
def BLKC(t): return V((CAR_X(t), AY, H + 0.06))
def CAR_X(t):
    k = max(0.0, min(1.0, (t - 24.1) / 1.8)); return AX - 0.24 * (1 - k)
# v202 (director audit): cameras mostly on MAIN's right (-Y) side so the bead column (always over the array) sits beside him,
# never in front of his body; the array is in frame whenever the bead is; face close-ups at 50 mm; push-in ending.
def TWO(t, k=0.5): return mix(B(t), HEAD(t), k)
# 1 hook (0-2.1 "Scientists managed to suspend"): moving push-in, MAIN leaning over the floating bead
ck(0.0, (0.74, -1.10, 1.42), TWO(0.0, 0.45), 28, 8)
ck(1.0, (0.71, -0.97, 1.40), TWO(1.0, 0.45), 30, 8)
ck(2.0, (0.70, -0.84, 1.36), TWO(2.0, 0.40), 33, 9)
# 2 (2.1-3.5 "a tiny ball in midair"): close on the bead with empty air down to the array
ck(2.6, (0.44, -0.58, 1.17), V((AX, AY, 1.11)), 40, 11)
ck(3.3, (0.48, -0.60, 1.20), V((AX, AY, 1.10)), 38, 11)
# 3 (3.6-5.2 "move it in different directions"): side two-shot, he types, the bead travels over the array
ck(3.9, (0.50, -1.00, 1.38), V((0.44, 0.08, 1.24)), 28, 8)
ck(4.7, (0.58, -0.96, 1.38), V((0.46, 0.05, 1.24)), 28, 8)
# 4 (5.3-7.0 "without physically touching it"): his open hands either side of the bead, the array below, his face above
ck(5.4, (0.66, -0.72, 1.34), mix(B(5.4), HEAD(5.4), 0.35), 30, 9)
ck(6.2, (0.62, -0.66, 1.30), mix(B(6.2), HEAD(6.2), 0.30), 32, 9)
ck(6.9, (0.66, -0.70, 1.34), mix(B(6.9), HEAD(6.9), 0.35), 31, 9)
# 5 (7.25-9.5 "They did this by combining sound waves"): his face at 50 mm, then crane to the array as the waves rise
ck(7.6, (0.78, -0.40, 1.52), HEAD(7.6) + V((0, 0, -0.04)), 50, 5.6)
ck(8.05, (1.00, -0.10, 1.78), mix(ARRC, HEAD(8.05), 0.45), 26, 10)
ck(8.5, (0.80, 0.30, 1.42), ARRC + V((0.0, 0.0, 0.10)), 30, 10)
ck(9.2, (0.82, -0.40, 1.30), ARRC + V((0, 0, 0.04)), 32, 11)
# 6 (9.5-11.9 "hundreds of tiny ultrasonic speakers"): steep macro glide over the cans (f/16), then the whole array (outline)
ck(9.8, (AX + 0.13, AY - 0.16, GRID_Z + 0.24), ARRC + V((0.0, 0.0, 0.0)), 30, 16)
ck(10.5, (AX + 0.02, AY - 0.20, GRID_Z + 0.26), ARRC + V((0.0, 0.02, 0.0)), 30, 16)
ck(11.0, (0.76, -0.50, 1.15), V((AX, AY, 1.06)), 30, 11)
ck(11.5, (0.86, -0.72, 1.24), mix(ARRC + V((0, 0, 0.15)), HEAD(11.5), 0.42), 28, 10)
# 7 (11.9-13.3 "creating an invisible beam"): rise up the column, MAIN beside it
ck(12.2, (0.66, -0.98, 1.34), TWO(12.2, 0.42), 28, 8)
ck(13.0, (0.64, -0.92, 1.34), TWO(13.0, 0.45), 29, 8)
# 8 (13.3-16.5 "... hold a small object against gravity"): the bead in its node, gravity vs push arrows, his reaction
ck(13.5, (1.00, -0.10, 1.74), mix(B(13.5), HEAD(13.5), 0.45), 28, 10)
ck(13.9, (0.78, 0.28, 1.36), B(13.9) + V((0, 0, -0.08)), 40, 11)
ck(15.0, (0.80, 0.26, 1.38), B(15.0) + V((0, 0, -0.07)), 42, 11)
ck(15.22, (1.04, 0.24, 1.44), B(15.22) + V((0, 0, -0.04)), 36, 10)
ck(15.5, (1.08, -0.10, 1.52), mix(B(15.5), HEAD(15.5), 0.55), 30, 9)
ck(15.8, (0.80, -0.46, 1.44), mix(B(15.8), HEAD(15.8), 0.55), 34, 9)
ck(16.6, (0.78, -0.42, 1.52), HEAD(16.6) + V((0, 0, -0.04)), 50, 5.6)
# 9 (16.5-19.6 "By controlling these sound waves, they could move objects up"): side two-shot while he types; tilt to the bead rising
ck(17.4, (0.42, -0.98, 1.36), V((0.42, 0.10, 1.24)), 28, 8)
ck(18.6, (0.50, -0.96, 1.36), V((0.44, 0.06, 1.24)), 28, 8)
ck(19.5, (0.68, -0.94, 1.36), mix(B(19.6), HEAD(19.6), 0.35), 30, 9)
# 10 (19.8-21.7 "down, and sideways"): track the bead, the array in frame
ck(20.3, (0.68, -0.92, 1.34), mix(B(20.3), HEAD(20.3), 0.35), 30, 9)
ck(20.9, (0.68, -0.90, 1.30), mix(B(20.9), HEAD(20.9), 0.35), 30, 9)
ck(21.5, (0.70, -0.90, 1.30), mix(B(21.5), HEAD(21.5), 0.35), 30, 9)
# 11 (21.7-23.5 "from nearly 40 centimeters away"): crane up the ruler to 40, then wide on ruler + array + bead + him
RL = V((AX + 0.20, AY + 0.18, H))
ck(22.0, (0.82, -0.80, 1.10), mix(B(22.0), RL + V((0, 0, 0.14)), 0.5), 30, 10)
ck(22.8, (0.82, -0.88, 1.38), mix(B(22.8), RL + V((0, 0, 0.36)), 0.5) + V((-0.04, 0, -0.06)), 28, 10)
ck(23.5, (0.90, -0.80, 1.50), V((0.40, 0.05, 1.22)), 26, 8)
# 12 (23.8-25.4 "They even managed to levitate objects"): 3/4 high, the key press, the rail carries the block in, the bead comes down
ck(24.3, (0.96, -0.82, 1.56), V((0.46, -0.02, 1.08)), 27, 8)
ck(25.1, (0.90, -0.74, 1.44), V((0.50, -0.02, 1.08)), 28, 8)
# 13 (25.4-27.3 "behind physical obstacles"): low on the array: the block in front, the bead right behind it, his worried face above
ck(25.9, (0.80, -0.78, 1.46), mix(V((AX, AY, 1.00)), HEAD(25.9), 0.30), 28, 10)
ck(26.8, (0.76, -0.76, 1.48), mix(V((AX, AY, 1.00)), HEAD(26.8), 0.30), 29, 10)
# 14 (27.3-30.4 "... travel around the obstruction"): the rings widen around the block edges and close again above it
ck(27.7, (0.80, -0.76, 1.44), mix(V((AX, AY, 1.00)), HEAD(27.7), 0.30), 30, 10)
ck(28.7, (0.76, -0.74, 1.46), mix(V((AX, AY, 1.00)), HEAD(28.7), 0.30), 30, 10)
ck(29.7, (0.72, -0.76, 1.44), mix(V((AX, AY, 1.02)), HEAD(29.7), 0.30), 30, 10)
# 15 (30.45-32.5 "and reform the beam on the other side"): front-right three-quarter: the bead (right, over the array,
# the beam re-lit) and MAIN (left) in one frame; relief and fist pump
ck(30.6, (1.10, -0.80, 1.40), mix(B(30.6), HEAD(30.6), 0.45), 30, 9)
ck(31.6, (1.06, -0.76, 1.40), mix(B(31.6), HEAD(31.6), 0.45), 31, 9)
# 16 ending (32.0-34.5): push in on MAIN with the drifting bead kept in frame (credit line over the last 2 s)
ck(32.5, (1.04, -0.74, 1.40), mix(B(32.5), HEAD(32.5), 0.45), 31, 9)
ck(34.5, (0.86, -0.58, 1.40), mix(B(34.5), HEAD(34.5), 0.50), 34, 8)
