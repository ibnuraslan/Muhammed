"""MPFB (MakeHuman Plugin for Blender) helpers: install once per process, build humans from a spec."""
import os
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ZIP = os.path.join(ROOT, ".cache", "mpfb.zip")
_ready = False


def ensure_mpfb():
    """Install MPFB if needed and make sure it is enabled (a factory reset disables add-ons)."""
    global _ready
    if _ready:
        return
    import addon_utils
    mod = "bl_ext.user_default.mpfb"
    if not any(m.__name__ == mod for m in addon_utils.modules()):
        bpy.ops.extensions.package_install_files(filepath=_ZIP, repo="user_default", enable_on_install=True)
    addon_utils.enable(mod, default_set=True)
    _ready = True


def _svc():
    ensure_mpfb()
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    return HumanService, TargetService, LocationService


def target_path(name):
    """'head/head-square' -> full path of the bundled target file."""
    _, _, LS = _svc()
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(LS.__file__ if hasattr(LS, "__file__") else __file__))))
    import bl_ext.user_default.mpfb as m
    return os.path.join(os.path.dirname(m.__file__), "data", "targets", name + ".target.gz")


def build_human(name, macro, targets=None, rig="default"):
    """macro: MPFB macro dict (gender/age/muscle/weight/height/proportions/race...).
    targets: {"chin/chin-width-incr": 0.4, ...}. Returns the base mesh (with armature parent if rig)."""
    HS, TS, _ = _svc()
    md = TS.get_default_macro_info_dict()
    for k, v in macro.items():
        if k == "race":
            md["race"].update(v)
        else:
            md[k] = v
    body = HS.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                           feet_on_ground=True, scale=0.1, macro_detail_dict=md)
    body.name = name
    for t, w in (targets or {}).items():
        TS.load_target(body, target_path(t), weight=w, name=t.split("/")[-1])
    rig_obj = None
    if rig:
        rig_obj = HS.add_builtin_rig(body, rig, import_weights=True)
        if rig_obj:
            rig_obj.name = name + "_rig"
    return body, rig_obj


def data_dir():
    return "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data"


def equip(body, skin=None, eyes="brown", eyebrows=None, eyelashes="eyelashes02", hair=None, teeth=True, tongue=True):
    """Fit CC0 MakeHuman system assets (skin, eyes, brows, lashes, hair, teeth, tongue) to a body."""
    HS, _, _ = _svc()
    D = data_dir()
    out = {}
    if skin:
        HS.set_character_skin(os.path.join(D, "skins", skin, skin + ".mhmat"), body, skin_type="ENHANCED_SSS")
    out["eyes"] = HS.add_mhclo_asset(os.path.join(D, "eyes", "high-poly", "high-poly.mhclo"), body, asset_type="Eyes",
                                     material_type="MAKESKIN",
                                     alternative_materials=None)
    if eyes and out["eyes"]:
        try:
            from bl_ext.user_default.mpfb.services.materialservice import MaterialService
            MaterialService.delete_all_materials(out["eyes"])
            HS_mat = os.path.join(D, "eyes", "materials", eyes + ".mhmat")
            from bl_ext.user_default.mpfb.entities.material.makeskinmaterial import MakeSkinMaterial
            m = MakeSkinMaterial()
            m.populate_from_mhmat(HS_mat)
            bm = MaterialService.create_empty_material("eyes_" + eyes, out["eyes"])
            m.apply_node_tree(bm)
        except Exception as ex:
            print("eye material fallback:", ex)
    if eyebrows:
        out["eyebrows"] = HS.add_mhclo_asset(os.path.join(D, "eyebrows", eyebrows, eyebrows + ".mhclo"), body, asset_type="Eyebrows")
    if eyelashes:
        out["eyelashes"] = HS.add_mhclo_asset(os.path.join(D, "eyelashes", eyelashes, eyelashes + ".mhclo"), body, asset_type="Eyelashes")
    if teeth:
        out["teeth"] = HS.add_mhclo_asset(os.path.join(D, "teeth", "teeth_base", "teeth_base.mhclo"), body, asset_type="Teeth")
    if tongue:
        out["tongue"] = HS.add_mhclo_asset(os.path.join(D, "tongue", "tongue01", "tongue01.mhclo"), body, asset_type="Tongue")
    if hair:
        out["hair"] = HS.add_mhclo_asset(os.path.join(D, "hair", hair, hair + ".mhclo"), body, asset_type="Hair")
    return out
