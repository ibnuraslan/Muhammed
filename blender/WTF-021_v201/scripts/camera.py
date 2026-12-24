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
# 1 hook: low 3/4, the ball floats in front of his face; slow arc right
ck(0.0, (0.86, -0.30, 1.40), mix(B(0), HEAD(0), 0.45), 28, 10)
ck(1.0, (0.86, -0.20, 1.42), mix(B(1), HEAD(1), 0.45), 29, 10)
ck(2.0, (0.90, -0.27, 1.42), mix(B(2), HEAD(2), 0.40), 27, 10)
# 2 pull back + tilt down: empty air under the ball (no string), array below, him behind
ck(2.5, (1.10, -0.24, 1.32), V((0.58, -0.02, 1.24)), 25, 9)
ck(3.0, (1.30, -0.12, 1.14), V((0.56, 0.0, 1.18)), 24, 8)
# 3 side view: he types, the ball travels left and forward
ck(3.8, (1.22, 0.86, 1.44), V((0.34, 0.15, 1.30)), 22, 8)
ck(4.6, (1.28, 0.60, 1.44), V((0.34, 0.12, 1.30)), 22, 8)
ck(5.2, (1.20, 0.28, 1.38), V((0.36, 0.12, 1.30)), 24, 8)
# 4 empty palms, then his face (ball in the foreground)
ck(5.9, (1.12, -0.10, 1.25), mix(B(5.9), HEAD(5.9), 0.55), 26, 8)
ck(6.7, (1.04, -0.04, 1.30), mix(B(6.7), HEAD(6.7), 0.62), 30, 8)
# 5 crane down past the ball to the array; first rings; his pointing hand
ck(7.4, (1.05, -0.18, 1.42), mix(B(7.4), HEAD(7.4), 0.35), 28, 8)
ck(8.2, (1.08, -0.40, 1.48), mix(ARRC + V((0, 0, 0.10)), HEAD(8.2), 0.62), 22, 8)
ck(9.0, (0.95, -0.26, 1.32), ARRC + V((-0.03, 0.0, 0.0)), 28, 10)
# 6 macro glide over the 256 transducers (f/16), rise to the full grid + label from his side
ck(9.6, (AX + 0.16, AY - 0.13, GRID_Z + 0.13), ARRC + V((-0.02, 0.0, 0.0)), 30, 22)
ck(10.4, (AX + 0.10, AY + 0.13, GRID_Z + 0.15), ARRC + V((-0.05, 0.0, 0.0)), 30, 22)
ck(11.0, (AX + 0.12, AY - 0.33, GRID_Z + 0.25), ARRC + V((0.0, 0.02, 0.02)), 28, 13)
ck(11.6, (1.06, -0.46, 1.34), mix(ARRC + V((0, 0, 0.10)), HEAD(11.6), 0.55), 23, 10)
# 7 up the beam axis, then the full column with him behind it
ck(12.3, (0.98, -0.26, 1.06), V((0.50, 0.05, 1.25)), 24, 8)
ck(13.0, (1.20, -0.30, 1.20), V((0.45, 0.10, 1.28)), 24, 8)
# 8 the ball held in a node: low angle, orbit, push (his face above)
ck(13.8, (1.02, -0.42, 1.12), mix(B(13.8), HEAD(13.8), 0.30), 30, 8)
ck(14.6, (0.98, -0.50, 1.16), mix(B(14.6), HEAD(14.6), 0.25), 34, 8)
ck(15.4, (1.04, -0.12, 1.20), mix(B(15.4), HEAD(15.4), 0.25), 34, 8)
ck(16.2, (0.95, -0.07, 1.22), mix(B(16.2), HEAD(16.2), 0.30), 34, 9)
# 9 behind the laptop: the DA KRAS FILMS sticker on the lid low in frame, his face above; whip up to the ball rising
LID = V((0.585, 0.375, 1.02))
ck(16.9, (1.22, 0.55, 1.22), V((0.40, 0.33, 1.28)), 28, 8)
ck(18.0, (1.18, 0.47, 1.23), V((0.38, 0.33, 1.30)), 29, 8)
ck(19.0, (1.16, 0.40, 1.25), V((0.38, 0.30, 1.32)), 28, 8)
ck(19.7, (1.06, 0.10, 1.28), mix(B(19.8), HEAD(19.8), 0.3), 30, 8)
# 10 down and sideways: track the ball, his head follows
ck(20.3, (1.04, -0.18, 1.24), mix(B(20.3), HEAD(20.3), 0.3), 30, 8)
ck(20.9, (1.04, -0.08, 1.16), mix(B(20.9), HEAD(20.9), 0.3), 30, 8)
ck(21.4, (1.04, 0.06, 1.16), mix(B(21.4), HEAD(21.4), 0.3), 30, 8)
# 11 crane up the ruler to 40 cm; wide on ruler + array + ball + him
RL = V((AX - 0.10, AY - 0.185, H))
ck(21.9, (0.95, -0.04, 1.02), RL + V((0, 0, 0.12)), 32, 8)
ck(22.7, (1.04, 0.00, 1.32), RL + V((0.04, 0.06, 0.36)), 28, 8)
ck(23.5, (1.26, -0.12, 1.38), V((0.45, 0.04, 1.25)), 22, 8)
# 12 the motor rail carries the block in (3/4 high, then tracking it)
ck(24.2, (1.25, -0.62, 1.50), V((0.48, -0.05, 1.08)), 26, 8)
ck(25.0, (1.12, -0.58, 1.32), BLKC(25.0) + V((-0.05, 0.05, 0.12)), 28, 8)
# 13 front low: the block under the ball, the beam breaks, the ball dips; he leans in, worried
ck(25.8, (1.08, -0.18, 1.08), V((0.52, 0.02, 1.14)), 24, 8)
ck(26.6, (1.03, -0.06, 1.12), V((0.52, 0.04, 1.17)), 25, 8)
# 14 the waves bend around the block (block, rings, ball and his face in one frame)
ck(27.4, (1.16, -0.34, 1.30), V((0.55, 0.02, 1.14)), 24, 8)
ck(28.3, (1.20, -0.06, 1.33), V((0.55, 0.03, 1.15)), 24, 8)
ck(29.2, (1.10, -0.22, 1.36), V((0.55, 0.02, 1.18)), 25, 8)
# 15 the beam re-forms, rise to eye level, his face behind the ball (frame-1 echo); the left-hand fist pump in frame
ck(30.0, (1.06, -0.12, 1.33), V((0.54, 0.04, 1.20)), 26, 8)
ck(30.9, (1.04, -0.16, 1.34), mix(B(30.9), HEAD(30.9), 0.45), 26, 9)
ck(31.8, (1.00, -0.12, 1.33), mix(B(31.8), HEAD(31.8), 0.50) + V((0, 0.05, 0)), 25, 9)
# 16 end card: slow pull back with a 10 deg arc (motion to the last frame)
ck(32.8, (1.18, -0.28, 1.33), mix(B(32.8), HEAD(32.8), 0.45), 25, 8)
ck(34.5, (1.50, -0.14, 1.40), V((0.45, 0.10, 1.24)), 24, 8)
