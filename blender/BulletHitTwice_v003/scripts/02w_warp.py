# BulletHitTwice v002 stage B part 2 (exec'd by 02_animate.py after the acting): the acting was keyed on the blocking
# timeline (2.4 words/s, frames 1-3024). Every key is warped here, piecewise-linearly, onto the client VO (frames 1-2320).
# Director round 1: no picture stretch may run faster or slower than 1.3x, so every VISIBLE span keeps a ratio within
# 0.77-1.3. The content that is cut (the bark macro and cross-section, most of the time-lapse, most of the fire) is
# collapsed: the camera (03_camera.py, designed on the VO timeline) is never on it, or shows it for <= 0.7 s as a
# real-time event (the fire, the seasons strobe).
ANCH = [(60, 1),            # b1 opens on the bullet already at his temple (the first 1 s of creep is cut)
        (194, 114),         # b2 "but the bullet only grazed him"
        (375, 253),         # impact in the bark on "burying itself" (his face in the foreground)
        (445, 326),         # he straightens
        (548, 340),         # (cutaway cut) his turn to look back starts
        (724, 510),         # he has walked away ("moved on")
        (930, 550),         # (time-lapse cut to a 0.7 s seasons strobe) the old man walks back in
        (1122, 795),        # palm on the scar, the axe; the yank lands on "too thick"
        (1269, 947),        # b6 picture starts 0.35 s before "so"
        (1280, 956), (1378, 1054),   # the logo shot at 1x (1.6 s), the man pressing the bundle behind the crates
        (1645, 1268),       # the blast on "blast"
        (1795, 1300),       # (fire cut to 0.53 s) the bullet comes out
        (2196, 1612),       # smash to black after "again"
        (2208, 1624), (2344, 1790), (2362, 1804), (3024, 2320)]
def warpf(x):
    if x <= ANCH[0][0]: return ANCH[0][1] + (x - ANCH[0][0]) * (ANCH[1][1] - ANCH[0][1]) / (ANCH[1][0] - ANCH[0][0])
    for (a0, b0), (a1, b1) in zip(ANCH, ANCH[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return ANCH[-1][1] + (x - ANCH[-1][0])
_n = 0
for act in bpy.data.actions:
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.co.x = warpf(kp.co.x); kp.handle_left.x = warpf(kp.handle_left.x); kp.handle_right.x = warpf(kp.handle_right.x); _n += 1
                    fc.update()
B0, E0 = dict(B), dict(E)
B = {k: int(round(warpf(v))) for k, v in B0.items()}; B["end"] = 2320
E = {k: int(round(warpf(v))) for k, v in E0.items()}
END = B["end"]; sc.frame_start, sc.frame_end = 1, END
sc["B"] = json.dumps(B); sc["E"] = json.dumps(E); sc["B0"] = json.dumps(B0); sc["E0"] = json.dumps(E0); sc["ANCH"] = json.dumps(ANCH)
log("warp keys", _n, "B", B, "E", E)
# the named points the camera stage needs (it runs on the saved file)
_V = {}
for _k in ("LINE", "PERP", "TEMPLE", "BARK", "BN_", "LODGE", "HEAD2", "EXIT", "G1", "G2", "HD2", "AX_STAND", "AX_BACK", "SCAR_STAND",
           "W_DIR", "DP", "DN", "SIDE", "MBOX", "cside", "cdir", "FEND", "RUN_B", "HP0", "LIE", "MAN1", "MAN2", "FU_STAND", "CR_STAND", "DYN_STAND"):
    _V[_k] = list(globals()[_k])
sc["V"] = json.dumps(_V)
