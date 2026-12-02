import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tk, rk, tsets as T, bpy
rk.setup(res=(480, 270), spp=8)
T.box("floor", (0, 0, -0.05), (20, 20, 0.1), rk.M()["wet"])
T.royal_palm((0, 0, 0), seed=1); T.royal_palm((4, 2, 0), h=0.85, seed=2)
T.sun_key(elev=25, azim=-50, energy=2.5)
rk.look(center=(0, 0, 5), extent=12)
rk.camera((-6, -16, 5), (1, 0, 6), lens=30)
rk.grade(); rk.render_to_luma(sys.argv[-1], target=18)
