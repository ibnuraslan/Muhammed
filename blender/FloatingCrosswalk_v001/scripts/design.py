# FloatingCrosswalk v001: shared layout + timing (exec'd by the build scripts).
# World: the street runs along +Y (traffic in the right lane drives toward +Y). Road x in [-5, 5], kerbs 0.15 m.
from mathutils import Vector
ASSETS = "/tmp/claude-0/s/651265990835/scratchpad/assets"
BRAND = "/home/user/Muhammed/blender/assets/brand"
FPS = 60
def F(sec): return 1 + round(sec * FPS)

# ---- timing (blocked at 2.4 words/s from 0.3 s until the client VO arrives; each beat keyed in its own block)
BEATS = [  # (name, start_s, first words)
    ("B1_open_brake", 0.30, "They paint ordinary white crosswalk stripes onto the road,"),
    ("B1b_dark_shapes", 4.05, "then add carefully placed dark shapes underneath and beside them."),
    ("B2_above", 8.22, "From above, it looks like nothing more than a strange pattern."),
    ("B3_driver_angle", 12.80, "But when a driver approaches from the correct angle,"),
    ("B3b_rise", 16.55, "the shadows make the white stripes appear to rise off the road like solid blocks."),
    ("B4_point", 22.80, "And that's exactly the point."),
    ("B5_drivers", 24.88, "Drivers who might normally speed through a crosswalk"),
    ("B5b_think", 28.22, "suddenly think there's something directly in front of them"),
    ("B5c_slow", 31.97, "and instinctively slow down."),
    ("B6_barrier", 33.63, "So instead of installing an actual barrier across the road,"),
    ("B6b_disappears", 37.80, "they created one that disappears the moment you look at it"),
    ("B6c_seat", 42.38, "from anywhere except the driver's seat."),
]
END_S = 45.5
FRAME_END = F(END_S)

# ---- crosswalks: 9 stripes 0.5 m wide (gap 0.5) across the road, 3 m long along Y
STRIPE_X = [-4.5 + i * 1.0 for i in range(9)]
STRIPE_W = 0.5
STRIPE_L = 3.0
BLOCK_H = 0.45            # height of the virtual block the paint imitates
EYE_Z = 1.20              # driver eye height
DRIVER_X = 1.38           # driver's eye x in the right lane (left-hand-drive car centred on x = 1.75)
EYE_BACK = 7.5            # design eye is this far before the near stripe edge
SUN_DIR = Vector((0.55, 0.35, -1.0)).normalized()   # the painted shadow direction (falls right and away)

XW_B = 0.0                # crosswalk B (built by the workers) centred at y = 0
XW_A = -55.0              # crosswalk A (the opening shot), further back down the street
def eye_for(yc): return Vector((DRIVER_X, yc - STRIPE_L / 2 - EYE_BACK, EYE_Z))
E_B = eye_for(XW_B)
E_A = eye_for(XW_A)
