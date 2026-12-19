# exec'd by s02_film.py - the six sets.  Characters face -Y at yaw 0 (yaw 90 faces +X, 180 faces +Y, -90 faces -X).
# ------------------------------------------------------------------ facade kit (Poly Haven modular_urban_apartments_facade, CC0)
_KIT = {}


def kit(n):
    if not _KIT:
        path = [os.path.join(PH, "modular_urban_apartments_facade", f) for f in os.listdir(os.path.join(PH, "modular_urban_apartments_facade")) if f.endswith(".blend")][0]
        before_img = set(D.images)
        with D.libraries.load(path, link=False) as (src, dst):
            dst.objects = list(src.objects)
        fix_paths(set(D.images) - before_img, os.path.dirname(path))
        for o in dst.objects:
            if o: _KIT[o.name] = o
        CREDITS.add("modular_urban_apartments_facade")
    return _KIT[n]


def kp(n, x, y, z, rz=0.0):
    o = kit(n).copy(); link(o); o.parent = None
    o.location = (x, y, z); o.rotation_euler = (0, 0, R_(rz)); return o


def building(x0, y, bays, floors, facing=0, shop=None, col_tint=None):
    """facade along +X from x0 (module spans [x-3,x] in kit space), front facing -Y (facing=0) or +Y (facing=180)."""
    sgn = 1 if facing == 0 else -1
    for i in range(bays):
        x = x0 + sgn * 3 * (i + 1) if facing == 0 else x0 - 3 * i
        for j in range(floors):
            z = 0.75 + j * 3.0
            if j == 0:
                if shop and i in shop:
                    kp("wall_door_window_small_01", x, y, z, facing); kp("door_window_small_01", x, y, z, facing)
                else:
                    kp("wall_window_centered_large_01", x, y, z, facing); kp("window_centered_large_01", x, y, z, facing)
            else:
                kp("wall_window_centered_double_01" if (i + j) % 2 else "wall_window_centered_large_01", x, y, z, facing)
                kp("window_centered_double_01" if (i + j) % 2 else "window_centered_large_01", x, y, z, facing)
            if j < floors - 1:
                kp("cornice_standard_standard_01", x, y, z + 3.0 - 0.1, facing)
        kp("base_standard_01", x, y, 0, facing)
        kp("crown_standard_standard_01", x, y, 0.75 + floors * 3.0, facing)
    # interior backing behind the windows (soft lit rooms, no see-through to the sky)
    L_ = 3 * bays; H_ = 0.75 + floors * 3
    xc = x0 + sgn * L_ / 2 if facing == 0 else x0 - L_ / 2 + 1.5
    bk = plane("interior_%d" % int(x0), L_, H_, (xc - (0 if facing == 0 else 0), y + sgn * 0.7, H_ / 2), (90, 0, 0 if facing == 0 else 180),
               m=mat("Interior", (0.55, 0.62, 0.7), rough=0.9, emit=(0.95, 0.85, 0.7), estr=0.35))


# ================================================================== BOOTH  (0,0)  S1 + S21
B0 = Vector((0, 0, 0))
floor = cyl("Booth_floor", 9.0, 0.02, (0, 0, -0.01), m=mat("StudioFloor", (0.35, 0.62, 0.66), rough=0.35), verts=96)
plat = cyl("Booth_platform", 2.3, 0.12, (0, 0, 0.06), m=M_WHITE, verts=96, bevel=0.02)
ringm = mat("TealLight", (0.1, 0.8, 0.85), emit=(0.15, 0.9, 1.0), estr=4.0)
bpy.ops.mesh.primitive_torus_add(major_radius=2.32, minor_radius=0.025, location=(0, 0, 0.125), major_segments=128, minor_segments=8)
tor = bpy.context.active_object; tor.name = "Booth_ring"; tor.data.materials.append(ringm)
logo = plane("Booth_logo", 1.1, 0.31, (0.0, -1.62, 0.2), (62, 0, 0), m=mat_img("LogoDark", os.path.join(BRAND, "DaKrasFilms_logo_dark.png"), 1.0, alpha=True, emissive=False))
logo_bed = box("Booth_logo_bed", (1.25, 0.08, 0.42), (0, -1.66, 0.16), m=M_WHITE, rot=(62 - 90, 0, 0), bevel=0.01)
# geodesic frame (wire icosphere, upper part) with 30 cameras aimed at the sitter's head
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=2.6, location=(0, 0, 0.5))
dome = bpy.context.active_object; dome.name = "Booth_dome"
import bmesh as _bm
bm = _bm.new(); bm.from_mesh(dome.data)
_bm.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.25], context='VERTS'); bm.to_mesh(dome.data); bm.free()
wf = dome.modifiers.new("wire", 'WIREFRAME'); wf.thickness = 0.035; wf.use_replace = True
dome.data.materials.append(mat("Strut", (0.92, 0.93, 0.95), rough=0.3, metal=0.6))
HEAD = Vector((0, 0, 1.22))
cam_pts = sorted([dome.matrix_world @ v.co for v in dome.data.vertices if 0.6 < (dome.matrix_world @ v.co).z < 2.6], key=lambda p: math.atan2(p.y, p.x))
cam_pts = [p for i, p in enumerate(cam_pts) if not (p.y < -1.4 and abs(p.x) < 1.2 and p.z < 1.6)][:36]
FLASH_M = mat("Flash", (1, 1, 1), emit=(1, 1, 1), estr=30.0)
BOOTH_FLASH = []
for i, p in enumerate(cam_pts):
    r = ph("Camera_01", p, 0, 1.0)
    d = (HEAD - p).normalized()
    r.rotation_euler = d.to_track_quat('-Y', 'Z').to_euler()
    fl = cyl("flash_%d" % i, 0.035, 0.004, p + d * 0.16, m=FLASH_M, verts=16)
    fl.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    fl.visible_diffuse = fl.visible_glossy = True
    BOOTH_FLASH.append(fl)
for k, (pos, tg) in enumerate((((2.6, -2.2, 2.2), (0, 0, 1.2)), ((-2.6, -2.0, 2.0), (0, 0, 1.2)), ((0.0, 3.0, 2.6), (0, 0, 1.3)))):
    area("Booth_soft%d" % k, pos, tg, 230, size=1.8)

stool = ph("metal_stool_02", (0, 0, 0.12), 0, 1.45)
# control desk + monitor (portal screen) to the sitter's front-right
CTRL = Vector((2.7, -3.3, 0))
ph("metal_office_desk", (CTRL.x, CTRL.y, 0), 35, 0.85)
mon_b, mon_s = device("Booth_monitor", 0.9, 0.52, 0.04, (CTRL.x - 0.15, CTRL.y + 0.15, 1.05), (90, 0, 215), ui("scr_facemesh.png"))
ph("potted_plant_01", (CTRL.x + 1.2, CTRL.y - 0.4, 0), 0, 1.0)
for k in range(3):
    cb = cyl("cable%d" % k, 0.018, 3.5, (0.9 + 0.12 * k, -1.6, 0.02), m=M_PLASTIC, rot=(0, 90, 35 + 8 * k), verts=12)
chart = plane("Booth_chart", 0.6, 0.45, (-2.0, -2.6, 1.35), (90, 0, -35), m=mat_img("Chart", ui("ad_thumb_1.png"), 0.8, emissive=False))
# 12 holo copies of LEAD's head (static, from the rest mesh) — built in the shots file once LEAD is posed at rest

# ================================================================== OFFICE (100,0)  S2, S11-S20
O = Vector((100, 0, 0))
M_FLOOR_O = mat("OfficeFloor", (0.62, 0.36, 0.18), rough=0.32, coat=0.25)
box("Office_floor", (16, 13, 0.1), (100, 0.5, -0.05), m=M_FLOOR_O, bevel=0)
box("Office_wallN", (16, 0.2, 3.4), (100, 6.1, 1.7), m=M_TEAL, bevel=0)
box("Office_wallW", (0.2, 13, 3.4), (92.1, 0.5, 1.7), m=M_TEAL, bevel=0)
# east wall with the glass door gap (y -1..1)
box("Office_wallE1", (0.2, 4.9, 3.4), (108.1, -3.45, 1.7), m=M_TEAL, bevel=0)
box("Office_wallE2", (0.2, 5.0, 3.4), (108.1, 3.6, 1.7), m=M_TEAL, bevel=0)
box("Office_wallE3", (0.2, 2.0, 0.9), (108.1, 0.0, 2.95), m=M_TEAL, bevel=0)
box("Office_ceiling", (16, 13, 0.1), (100, 0.5, 3.45), m=mat("Ceiling", (0.92, 0.94, 0.95), rough=0.8), bevel=0)
for i in range(5):
    for j in range(3):
        pn = plane("Office_lightpanel_%d_%d" % (i, j), 1.2, 0.6, (94.5 + 3 * i, -2.5 + 3.5 * j, 3.39), (180, 0, 0),
                   m=mat("LightPanel", (1, 1, 1), emit=(1, 0.98, 0.95), estr=2.0))
# south window wall: mullions only (open to the sky)
for i in range(9):
    box("Office_mullion%d" % i, (0.08, 0.12, 3.4), (92.5 + 1.95 * i, -5.9, 1.7), m=M_ALU, bevel=0.005)
box("Office_sill", (16, 0.3, 0.5), (100, -5.9, 0.25), m=M_WHITE, bevel=0.01)
box("Office_header", (16, 0.3, 0.3), (100, -5.9, 3.25), m=M_WHITE, bevel=0.01)
# glass door (two sliding panels) on the east wall
GLASS = mat("Glass", (0.85, 0.95, 1.0), rough=0.05, alpha=0.18)
door_L = box("Office_doorL", (0.04, 1.0, 2.5), (108.05, -0.5, 1.25), m=GLASS, bevel=0.004)
door_R = box("Office_doorR", (0.04, 1.0, 2.5), (108.05, 0.5, 1.25), m=GLASS, bevel=0.004)
for d_ in (door_L, door_R):
    box(d_.name + "_frame", (0.06, 1.0, 0.06), (0, 0, 1.23), m=M_ALU).parent = d_
lock_led = cyl("Office_lockled", 0.025, 0.01, (107.98, 1.15, 1.4), m=mat("LockLed", (0.1, 0.3, 1), emit=(0.1, 0.4, 1), estr=8), rot=(0, 90, 0), verts=16)
logo_e = plane("Office_echoself", 2.4, 0.6, (107.99, 0.0, 3.0), (90, 0, -90), m=mat_img("EchoselfWhite", ui("echoself_logo_white.png"), 2.0, alpha=True))
logo_e2 = plane("Office_echoself2", 3.2, 0.8, (96.2, 5.89, 2.85), (90, 0, 0), m=mat_img("Echoself", ui("echoself_logo.png"), 1.2, alpha=True))
# screen wall (north wall behind EMP): 6 x 3 monitors
WALL_SCR = []
for i in range(6):
    for j in range(3):
        x = 96.0 + i * 1.02; z = 0.95 + j * 0.62
        b_, s_ = device("Wall_mon_%d_%d" % (i, j), 0.96, 0.56, 0.05, (x, 5.95, z), (90, 0, 0),
                        ui("ad_thumb_%d.png" % ((i + j * 2) % 6)) if (i + j) % 3 else ui("cat_%d.png" % ((i + j) % 6)), strength=1.2)
        WALL_SCR.append((b_, s_))
PORTAL_MON = WALL_SCR[2 * 3 + 1][0]  # i=2, j=1
# the portal monitor shows the same face-mesh screen as the booth monitor
PORTAL_MON.children[0].data.materials[0] = mat_img("SCR_scr_facemesh.png", ui("scr_facemesh.png"), 1.3)
# elevator (north wall, x 104.6): frame + two sliding doors + call light; wall pad at x 103.25
EL = Vector((104.6, 6.0, 0))
box("Elev_frame_top", (1.7, 0.25, 0.25), (EL.x, 5.95, 2.45), m=M_ALU)
box("Elev_frame_l", (0.18, 0.25, 2.45), (EL.x - 0.76, 5.95, 1.225), m=M_ALU)
box("Elev_frame_r", (0.18, 0.25, 2.45), (EL.x + 0.76, 5.95, 1.225), m=M_ALU)
M_STEEL = mat("BrushedSteel", (0.7, 0.72, 0.75), rough=0.32, metal=1.0)
el_dl = box("Elev_doorL", (0.68, 0.04, 2.3), (EL.x - 0.34, 5.86, 1.15), m=M_STEEL, bevel=0.004)
el_dr = box("Elev_doorR", (0.68, 0.04, 2.3), (EL.x + 0.34, 5.86, 1.15), m=M_STEEL, bevel=0.004)
box("Elev_cab_back", (1.6, 0.1, 2.6), (EL.x, 7.7, 1.3), m=mat("CabWall", (0.8, 0.82, 0.85), rough=0.3, metal=0.7))
box("Elev_cab_l", (0.1, 1.8, 2.6), (EL.x - 0.8, 6.85, 1.3), m=M_STEEL); box("Elev_cab_r", (0.1, 1.8, 2.6), (EL.x + 0.8, 6.85, 1.3), m=M_STEEL)
box("Elev_cab_floor", (1.6, 1.8, 0.05), (EL.x, 6.85, 0.0), m=M_STEEL); box("Elev_cab_ceiling", (1.6, 1.8, 0.05), (EL.x, 6.85, 2.6), m=M_WHITE)
point("Elev_cab_light", (EL.x, 6.9, 2.3), 60, col=(1, 0.97, 0.9))
el_ding = cyl("Elev_ding", 0.06, 0.01, (EL.x, 5.82, 2.7), m=mat("DingOff", (0.2, 0.2, 0.2), emit=(1.0, 0.85, 0.3), estr=0.0), rot=(90, 0, 0), verts=24)
PAD = Vector((101.75, 0.9, 1.25))   # two-sided scanner kiosk beside EMP's desk (south face: LEAD, north face: DBL)
box("Kiosk_pillar", (0.26, 0.22, 1.2), (PAD.x, PAD.y, 0.6), m=M_WHITE, bevel=0.02)
box("Kiosk_head", (0.32, 0.12, 0.42), (PAD.x, PAD.y, 1.25), m=M_PLASTIC, bevel=0.02)
pad_states = []; pad_states_n = []
for k, nm in enumerate(("pad_idle", "pad_scan", "pad_bad", "pad_ok")):
    p_ = plane("Pad_S_" + nm, 0.2, 0.26, (PAD.x, PAD.y - 0.062 - 0.0004 * k, PAD.z), (90, 0, 0), m=mat_img("PAD_" + nm, ui(nm + ".png"), 1.6))
    pad_states.append(p_)
    p_ = plane("Pad_N_" + nm, 0.2, 0.26, (PAD.x, PAD.y + 0.062 + 0.0004 * k, PAD.z), (90, 0, 180), m=mat_img("PAD_" + nm, ui(nm + ".png"), 1.6))
    pad_states_n.append(p_)
pad_msg_bad = plane("PadMsg_bad", 0.44, 0.19, (PAD.x, PAD.y - 0.07, 1.72), (90, 0, 0), m=mat_img("PADMSG_bad", ui("pad_msg_invalid.png"), 2.0, alpha=True))
pad_msg_ok = plane("PadMsg_ok", 0.44, 0.19, (PAD.x, PAD.y + 0.07, 1.72), (90, 0, 180), m=mat_img("PADMSG_ok", ui("pad_msg_ok.png"), 2.0, alpha=True))
# EMP's desk (centre), chairs, tablet, monitor, button
DESK = Vector((100.0, 0.0, 0))
ph("metal_office_desk", (DESK.x, DESK.y, 0), 0, 0.95)
DESK_TOP = 0.79 * 0.95
CH_EMP = ph("modern_arm_chair_01", (DESK.x, DESK.y + 0.94, 0), 0, 0.74)  # chair rot 0 faces -Y (backrest on +Y): EMP faces the desk
CH_EMP.scale.x *= 0.86 / 0.74   # wider seat between the armrests for EMP's hips
CH_VIS = ph("modern_arm_chair_01", (DESK.x + 0.15, DESK.y - 0.94, 0), 180, 0.82)  # visitor faces +Y, back against the backrest
emp_mon_b, _ = device("Emp_monitor", 0.62, 0.36, 0.03, (DESK.x - 0.65, DESK.y + 0.15, DESK_TOP + 0.3), (90, 0, 200), ui("emp_mon.png"))
emp_mon_name = screen_states(emp_mon_b, "Emp_monitor_name", 0.62, 0.36, 0.03, [ui("emp_mon.png"), ui("emp_mon_name.png")], [1, 99999])
box("Emp_monitor_stand", (0.06, 0.06, 0.3), (DESK.x - 0.65, DESK.y + 0.18, DESK_TOP + 0.15), m=M_ALU)
ph("stationery_supplies", (DESK.x + 0.7, DESK.y + 0.25, DESK_TOP), 20, 1.0)
ph("office_notepads", (DESK.x - 0.3, DESK.y + 0.3, DESK_TOP), 10, 1.0)
ph("potted_plant_04", (DESK.x + 0.85, DESK.y - 0.2, DESK_TOP), 0, 1.0)
btn = cyl("Desk_button", 0.03, 0.015, (DESK.x + 0.45, DESK.y + 0.35, DESK_TOP + 0.008), m=mat("BtnBlue", (0.05, 0.25, 1.0), emit=(0.1, 0.4, 1), estr=1.5), verts=24)
# tablet: lies flat on the desk; animated in the shots (tilted on a stand when presented)
TAB_W, TAB_H, TAB_D = 0.30, 0.21, 0.008
tablet = box("Tablet", (TAB_W, TAB_H, TAB_D), (DESK.x, DESK.y - 0.12, DESK_TOP + 0.03), m=M_PLASTIC, bevel=0.006)
tablet.rotation_mode = 'XYZ'
TAB_SCR = {}
for nm in ["pitch_0", "pitch_1", "pitch_2", "pitch_3", "contract_0", "contract_1", "contract_2", "contract_3", "contract_4", "licnew_0", "licnew_1", "licnew_2", "emp_mon"]:
    p_ = plane("TabScr_" + nm, TAB_W * 0.94, TAB_H * 0.92, (0, 0, TAB_D / 2 + 0.0006), m=mat_img("SCR_" + nm, ui(nm + ".png"), 1.5))
    p_.parent = tablet; p_.hide_render = True; TAB_SCR[nm] = p_
sig = plane("TabSig", TAB_W * 0.5, TAB_W * 0.5 * 140 / 600, (-0.02, -0.075, TAB_D / 2 + 0.0012), m=mat_img("SIG", ui("signature.png"), 1.6, alpha=True))
sig.parent = tablet; sig.hide_render = True
tab_stand = box("Tablet_stand", (0.12, 0.08, 0.1), (DESK.x, DESK.y - 0.05, DESK_TOP + 0.05), m=M_ALU, bevel=0.01, rot=(20, 0, 0))
# background desks, chairs, plants, shelves, lamps
for k, (x, y, rz) in enumerate(((95.5, -2.8, 0), (104.8, -2.8, 0), (95.5, 2.6, 180))):
    ph("metal_office_desk", (x, y, 0), rz, 0.9)
    ph("modern_arm_chair_01", (x + 0.2, y + (0.85 if rz == 0 else -0.85), 0), rz, 0.9)
    b_, s_ = device("Bg_mon%d" % k, 0.55, 0.32, 0.03, (x - 0.3, y + (0.2 if rz == 0 else -0.2), 0.75 * 0.9 + 0.3), (90, 0, 180 + rz), ui("dash_%d.png" % k))
    box("Bg_mon_stand%d" % k, (0.05, 0.05, 0.3), (x - 0.3, y + (0.23 if rz == 0 else -0.23), 0.75 * 0.9 + 0.15), m=M_ALU)
for k, (x, y, nm, s_) in enumerate(((93.0, 5.3, "potted_plant_01", 1.2), (107.2, 5.3, "pachira_aquatica_01", 1.1), (107.2, -4.9, "potted_plant_01", 1.2),
                                    (93.0, -4.9, "pachira_aquatica_01", 1.0), (101.9, 5.5, "potted_plant_02", 1.0), (98.0, -5.2, "potted_plant_02", 1.0),
                                    (102.5, -5.2, "potted_plant_01", 1.0), (93.0, 0.5, "potted_plant_02", 1.0))):
    ph(nm, (x, y, 0), rnd.uniform(0, 360), s_)
ph("steel_frame_shelves_01", (92.6, 3.4, 0), 90, 1.0)
for k in range(4):
    ph("modern_ceiling_lamp_01", (96 + 3.2 * k, 0.6, 3.4 - 0.95), 0, 1.0)
area("Office_key", (102.5, -3.0, 3.1), (100.0, 0.0, 1.2), 600, size=2.5)
area("Office_fill", (97.0, -2.0, 3.0), (100.0, 0.5, 1.0), 250, size=3.0)
area("Office_back", (100.0, 4.5, 3.2), (100.0, 0.0, 1.2), 250, size=3.0)
area("Office_east", (106.5, 3.0, 3.2), (104.0, 4.5, 1.2), 450, size=2.5)
area("Office_door", (106.0, -2.0, 3.2), (107.0, 0.0, 1.2), 350, size=2.0)
# holo panels (above heads, top third)
panel_red = plane("Panel_notrec", 0.6, 0.22, (0, 0, 0), m=mat_img("PANEL_red", ui("panel_notrec.png"), 2.2, alpha=True))
panel_grn = plane("Panel_verified", 0.6, 0.22, (0, 0, 0), m=mat_img("PANEL_grn", ui("panel_verified.png"), 2.2, alpha=True))
for p_ in (panel_red, panel_grn):
    p_.visible_shadow = False; p_.hide_render = True
ICON = {}
for nm in ("icon_wave", "icon_print", "icon_face", "icon_id"):
    p_ = plane("Holo_" + nm, 0.22, 0.22, (0, 0, -20), (90, 0, 0), m=mat_img("HOLO_" + nm, ui(nm + ".png"), 2.0, alpha=True))
    p_.visible_shadow = False; ICON[nm] = p_

# ================================================================== STREET (200,0)  S3-S7
M_ASPH = mat("Asphalt", (0.22, 0.26, 0.32), rough=0.6)
M_WALK = mat("Sidewalk", (0.78, 0.66, 0.52), rough=0.55)
box("St_road", (80, 14, 0.1), (212, -4.0, -0.06), m=M_ASPH, bevel=0)
box("St_walkN", (80, 3.6, 0.16), (212, 1.8, 0.0), m=M_WALK, bevel=0.02)
box("St_walkS", (80, 3.0, 0.16), (212, -9.0, 0.0), m=M_WALK, bevel=0.02)
STZ = 0.08  # sidewalk top
for i in range(16):
    box("St_lane%d" % i, (2.0, 0.14, 0.005), (180 + i * 5.0, -4.0, 0.0), m=mat("Lane", (0.95, 0.95, 0.9), rough=0.5), bevel=0)
building(181, 3.62, 20, 4, 0, shop={3, 5, 9, 10, 12, 13})
building(241, -10.6, 20, 3, 180)
# billboard on the north facade above the arcade (x 208-213, z 6-9), facing -Y
BB = Vector((210.5, 3.4, 7.8))
box("Billboard_frame", (6.4, 0.25, 3.4), (BB.x, BB.y + 0.12, BB.z), m=mat("BBframe", (0.15, 0.16, 0.18), rough=0.4, metal=0.6))
bb = plane("Billboard", 6.0, 3.0, (BB.x, BB.y - 0.02, BB.z), (90, 0, 0), m=mat_img("SCR_ad_billboard", ui("ad_billboard.png"), 1.25))
for k in range(3):
    pl = point("BB_lamp%d" % k, (BB.x - 2 + 2 * k, BB.y - 1.0, BB.z - 1.9), 60, col=(1, 0.95, 0.85))
# arcade game screen behind the storefront window at x ~ 191+3*... shop bay 5 spans [197,200]? -> place screen in bay 7
ARC = Vector((211.5, 3.85, 1.45))
arc_scr = plane("Arcade_screen", 1.6, 1.2, (ARC.x, ARC.y + 0.15, ARC.z), (90, 0, 0), m=mat_img("SCR_game", ui("game_screen.png"), 1.6))
ph("utility_box_01", (207.0, 3.2, STZ), 180, 1.0)
for k, x in enumerate((196.0, 206.0, 216.0, 226.0, 236.0)):
    ph("street_lamp_01", (x, 0.3, STZ), 180, 1.0)
for k, x in enumerate((201.0, 229.5)):   # the 213.5 tree blocked LEAD in S4/S5 (director note f1049)
    ph("island_tree_02", (x, 0.7, STZ), rnd.uniform(0, 360), 1.15, lod=1)
    box("St_treebed%d" % k, (1.1, 1.1, 0.04), (x, 0.7, STZ + 0.01), m=mat("Soil", (0.25, 0.17, 0.1), rough=0.9), bevel=0.0)
ph("fire_hydrant", (204.3, 0.5, STZ), 0, 1.0)
ph("modular_street_seating", (225.0, 3.0, STZ), 180, 1.0)
for x in (216.6, 223.6):
    ph("planter_box_01", (x, 3.2, STZ), 0, 1.2)
# cafe (x 219-222)
CAFE = Vector((219.6, 1.6, STZ))
ph("outdoor_table_chair_set_01", (CAFE.x, CAFE.y, STZ), 90, 1.0)
ph("outdoor_table_chair_set_01", (CAFE.x + 2.2, CAFE.y + 0.6, STZ), 90, 1.0)
ph("tea_set_01", (CAFE.x + 0.28, CAFE.y - 0.3, STZ + 0.74), 0, 1.0)
cafe_phone, _ = device("Friend_phone", 0.075, 0.155, 0.009, (CAFE.x - 0.08, CAFE.y + 0.0, STZ + 0.74 + 0.05), (-30, 0, 0), ui("phone_assist.png"), strength=1.6)
box("Friend_phone_stand", (0.06, 0.05, 0.05), (CAFE.x - 0.08, CAFE.y + 0.0, STZ + 0.74 + 0.025), m=M_ALU, bevel=0.008)
for k in range(4):
    area("St_fill%d" % k, (200 + 8 * k, -3.0, 4.0), (200 + 8 * k, 2.0, 1.4), 700, size=5, col=(1.0, 0.92, 0.82))

# ================================================================== APARTMENT (300,0)  S8, S10  (window on the south wall)
AP = Vector((300, 0, 0))
M_WOOD = mat("WoodFloor", (0.45, 0.28, 0.16), rough=0.45)
box("Ap_floor", (6, 5, 0.1), (300, 0.2, -0.05), m=M_WOOD, bevel=0)
M_APW = mat("ApWall", hexc("#178F9E"), rough=0.7)
box("Ap_wallN", (6, 0.15, 2.9), (300, 2.75, 1.45), m=M_APW, bevel=0)
box("Ap_wallW", (0.15, 5, 2.9), (297.0, 0.2, 1.45), m=M_APW, bevel=0)
box("Ap_wallE", (0.15, 5, 2.9), (303.0, 0.2, 1.45), m=M_APW, bevel=0)
box("Ap_ceiling", (6, 5, 0.1), (300, 0.2, 2.95), m=mat("ApCeil", (0.9, 0.9, 0.88), rough=0.8), bevel=0)
# south wall with window hole x 299..301, z 0.9..2.2 (built from 4 pieces), plaster outside
M_PL = mat("Plaster", (0.86, 0.8, 0.72), rough=0.8)
box("Ap_wallS_l", (2.0, 0.2, 2.9), (298.0, -2.3, 1.45), m=M_PL, bevel=0); box("Ap_wallS_r", (2.0, 0.2, 2.9), (302.0, -2.3, 1.45), m=M_PL, bevel=0)
box("Ap_wallS_b", (2.0, 0.2, 0.9), (300.0, -2.3, 0.45), m=M_PL, bevel=0); box("Ap_wallS_t", (2.0, 0.2, 0.7), (300.0, -2.3, 2.55), m=M_PL, bevel=0)
for nm_, dims_, loc_ in (("Ap_fac_l", (6.0, 0.1, 6.0), (296.0, -2.45, 3.0)), ("Ap_fac_r", (6.0, 0.1, 6.0), (304.0, -2.45, 3.0)),
                         ("Ap_fac_b", (2.0, 0.1, 0.9), (300.0, -2.45, 0.45)), ("Ap_fac_t", (2.0, 0.1, 3.8), (300.0, -2.45, 4.1))):
    box(nm_, dims_, loc_, m=M_PL, bevel=0)
point("Ap_porch", (300.0, -3.0, 2.6), 60, col=(1.0, 0.75, 0.45), r=0.2)
for k, (dims, loc) in enumerate((((2.1, 0.12, 0.08), (300, -2.48, 2.22)), ((2.1, 0.12, 0.08), (300, -2.48, 0.88)), ((0.08, 0.12, 1.4), (298.98, -2.48, 1.55)), ((0.08, 0.12, 1.4), (301.02, -2.48, 1.55)), ((0.05, 0.1, 1.3), (300, -2.48, 1.55)))):
    box("Ap_winframe%d" % k, dims, loc, m=M_WHITE, bevel=0.005)
SOFA = ph("sofa_02", (300, 1.833, 0), 0, 1.1)   # rot 0 faces -Y (it was 180: LEAD sat on the backrest); depth 0.85 so knees clear the seat front
SOFA.scale.y *= 0.85
ph("throw_pillows_01", (299.3, 2.14, 0.45), 20, 1.0)
ph("modern_coffee_table_01", (300, 1.0, 0), 0, 1.0)
LAP = Vector((300.05, 1.05, 0.39))
lap = ph("classic_laptop", (LAP.x, LAP.y, LAP.z), 180, 1.0)
lap_scr_objs = [c for c in lap.children if "screen" in c.name]
ph("side_table_01", (301.6, 2.2, 0), 0, 1.0)
ph("desk_lamp_arm_01", (301.6, 2.3, 0.55), 200, 0.8)
ph("vintage_electric_kettle", (301.75, 2.05, 0.55), 30, 0.9)
ph("steel_frame_shelves_01", (297.4, 1.7, 0), 90, 1.0)
ph("potted_plant_01", (302.5, -1.6, 0), 0, 1.1)
ph("potted_plant_02", (297.5, -1.6, 0), 0, 1.0)
ph("wall_clock", (300, 2.66, 2.1), 0, 1.0)
for k in range(4):
    ph("potted_plant_04", (297.45, 1.5 + 0.2 * k, 1.07 + 0.5 * (k % 2)), 0, 1.0)
box("Ap_door", (0.06, 0.95, 2.1), (302.92, -0.9, 1.05), m=mat("DoorWood", (0.55, 0.36, 0.2), rough=0.5), bevel=0.01)
box("Ap_doorframe", (0.1, 1.15, 0.1), (302.9, -0.9, 2.15), m=M_WHITE, bevel=0.005)
point("Ap_lamp", (301.4, 2.0, 1.15), 70, col=(1.0, 0.72, 0.42), r=0.15)
point("Ap_lamp2", (297.8, 0.2, 2.3), 90, col=(1.0, 0.78, 0.5), r=0.3)
area("Ap_key", (301.5, -1.0, 2.6), (300.0, 1.8, 1.0), 260, size=1.5, col=(1.0, 0.85, 0.7))
area("Ap_fill", (298.5, -1.2, 2.4), (300.0, 1.8, 1.0), 120, size=2.0, col=(0.7, 0.9, 1.0))
lap_glow = point("Ap_screenglow", (300.05, 1.25, 0.75), 6, col=(0.7, 0.9, 1.0), r=0.2)
# laptop screen content: a screen plane over the PH screen (UI states + result grid built in the shots file)
LAP_SCR = plane("Lap_screen_ui", 0.30, 0.20, (LAP.x, LAP.y + 0.009, LAP.z + 0.24), (90, 0, 180), m=mat_img("SCR_findface_bg", ui("findface_bg.png"), 1.5)); LAP_SCR.scale = (1.5, 1.5, 1.5)   # on the recessed glass (y 1.056, centre z 0.63), behind the bezel plane

# ================================================================== BANK (400,0)  S9a (CCTV clip)
box("Bank_floor", (14, 12, 0.1), (400, 0, -0.05), m=mat("Marble", (0.5, 0.42, 0.36), rough=0.35), bevel=0)
box("Bank_wallN", (14, 0.2, 4.0), (400, 6.0, 2.0), m=M_TEAL2, bevel=0)
box("Bank_wallW", (0.2, 12, 4.0), (393.0, 0, 2.0), m=M_TEAL2, bevel=0)
box("Bank_wallE", (0.2, 12, 4.0), (407.0, 0, 2.0), m=M_TEAL2, bevel=0)
box("Bank_counter", (7.0, 0.8, 1.1), (399.5, 3.6, 0.55), m=mat("CounterWood", (0.42, 0.25, 0.12), rough=0.45), bevel=0.02)
box("Bank_countertop", (7.2, 0.9, 0.06), (399.5, 3.6, 1.13), m=mat("MarbleDark", (0.15, 0.2, 0.22), rough=0.15, coat=0.5), bevel=0.01)
for k in range(4):
    box("Bank_glass%d" % k, (1.6, 0.03, 0.8), (396.8 + 1.8 * k, 3.6, 1.56), m=GLASS, bevel=0.004)
sign_b = plane("Bank_sign", 3.6, 0.7, (399.5, 5.88, 3.0), (90, 0, 0), m=mat("BankSign", (0.1, 0.4, 0.3), emit=(0.9, 1.0, 0.95), estr=0.0))
bank_txt = plane("Bank_sign_txt", 3.4, 0.6, (399.5, 5.86, 3.0), (90, 0, 0), m=mat_img("SIGN_civic", ui("sign_civic.png"), 1.4))
for k, (x, y) in enumerate(((394.0, 5.2), (406.0, 5.2), (394.0, -4.5), (406.0, -4.5))):
    ph("potted_plant_01", (x, y, 0), rnd.uniform(0, 360), 1.2)
for k in range(5):
    cyl("Bank_post%d" % k, 0.04, 1.0, (397.0 + 1.2 * k, 1.6, 0.5), m=M_ALU, verts=16)
    cyl("Bank_rope%d" % k, 0.02, 1.2, (397.6 + 1.2 * k, 1.6, 0.85), m=mat("Rope", (0.7, 0.05, 0.1), rough=0.6), rot=(0, 90, 0), verts=12) if k < 4 else None
ph("security_camera_01", (405.6, -4.6, 3.6), 135, 1.0)
area("Bank_key", (400, -2, 3.8), (400, 2, 1), 900, size=4)
area("Bank_fill", (404, 3, 3.8), (399, 2, 1), 400, size=3)
duffel = cyl("Duffel", 0.12, 0.5, (400, 0, -30), m=mat("DuffelNavy", (0.04, 0.07, 0.2), rough=0.55), rot=(0, 90, 0), verts=24, bevel=0.06)
strap = box("Duffel_strap", (0.04, 0.02, 0.22), (0, 0.0, 0.16), m=M_PLASTIC, bevel=0.005); strap.parent = duffel
for k in range(6):
    box("Cash%d" % k, (0.16, 0.07, 0.03), (398.0 + 0.2 * k, 3.45, 1.18), m=mat("Cash", (0.35, 0.65, 0.35), rough=0.6), bevel=0.004)

# ================================================================== RALLY (500,0)  S9b (phone video)
box("Rally_floor", (30, 24, 0.1), (500, 4, -0.05), m=mat("Plaza", (0.75, 0.68, 0.6), rough=0.6), bevel=0)
building(485, 9.0, 10, 3, 0)
for k, (img, x, y, s_) in enumerate((("sign_vote9", 496.0, 6.0, 1.0), ("sign_cityfirst", 503.5, 6.5, 1.0), ("sign_vote9b", 499.5, 7.5, 1.2), ("sign_cityfirst", 492.0, 5.0, 0.9), ("sign_vote9", 507.0, 5.5, 0.9))):
    cyl("Rally_pole%d" % k, 0.025, 2.2, (x, y, 1.1), m=M_ALU, verts=12)
    plane("Rally_banner%d" % k, 1.6 * s_, 1.0 * s_, (x, y - 0.03, 2.0), (90, 0, 0), m=mat_img("SIGN_" + img, ui(img + ".png"), 0.6, emissive=False))
VSIGN = plane("Victim_sign", 0.9, 0.56, (0, 0, -30), (90, 0, 0), m=mat_img("SIGN_v", ui("sign_vote9.png"), 0.6, emissive=False))
vpole = cyl("Victim_pole", 0.017, 1.3, (0, 0, -30.7), m=mat("PoleWood", (0.55, 0.38, 0.2), rough=0.6), verts=12); vpole.parent = VSIGN
vpole.location = (0, -0.75, 0.0); vpole.rotation_euler = (R_(90), 0, 0)
area("Rally_fill", (500, -6, 5), (500, 3, 1.2), 600, size=6)
