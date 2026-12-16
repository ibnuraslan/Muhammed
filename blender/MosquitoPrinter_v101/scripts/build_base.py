"""Scene settings, world gradient, grade, and the LAB set (metres, real scale).
Lab: bench along the back wall (y=+1.9), microscope left (x=-0.55), printer right (x=+0.55)."""
import bpy, math, os
from mathutils import Vector
from common import *

FRAME_END = 2928


def scene_settings():
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps = 60; r.fps_base = 1
    sc.frame_start, sc.frame_end = 1, FRAME_END
    r.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = 96; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 6
    cy.transparent_max_bounces = 8; cy.caustics_reflective = False; cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    r.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = 0.0
    r.image_settings.file_format = 'PNG'
    r.compositor_device = 'CPU'
    r.compositor_denoise_device = 'CPU'


def world():
    """Camera rays see the client's sky-blue radial gradient (#5CCFF5 centre -> #0E8FCF edge, screen space).
    Other rays see a soft bright sky-blue for fill."""
    w = bpy.data.worlds.new("C26_SkyGradient"); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new("ShaderNodeOutputWorld")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Window"], sep.inputs[0])
    # centre (0.5, 0.58), aspect-correct x
    dx = N.new("ShaderNodeMath"); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = 0.5; L.new(sep.outputs[0], dx.inputs[0])
    dxa = N.new("ShaderNodeMath"); dxa.operation = 'MULTIPLY'; dxa.inputs[1].default_value = 0.5625; L.new(dx.outputs[0], dxa.inputs[0])
    dy = N.new("ShaderNodeMath"); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = 0.58; L.new(sep.outputs[1], dy.inputs[0])
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(dxa.outputs[0], cmb.inputs[0]); L.new(dy.outputs[0], cmb.inputs[1])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); L.new(ln.outputs["Value"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = srgb("#5CCFF5")
    e[1].position = 0.62; e[1].color = srgb("#0E8FCF")
    ramp.color_ramp.interpolation = 'EASE'
    bg_cam = N.new("ShaderNodeBackground"); bg_cam.inputs[1].default_value = 1.0
    L.new(ramp.outputs[0], bg_cam.inputs[0])
    bg_lit = N.new("ShaderNodeBackground"); bg_lit.inputs[0].default_value = srgb("#EEF2F2"); bg_lit.inputs[1].default_value = 0.7
    lp = N.new("ShaderNodeLightPath")
    mix = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L.new(bg_lit.outputs[0], mix.inputs[1]); L.new(bg_cam.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])


def grade():
    """Post grade: saturation x1.35 + gentle S-curve + soft bloom (STYLE_BIBLE section 3)."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("C26_Grade", "CompositorNodeTree")
    sc.compositing_node_group = ng
    N = ng.nodes; L = ng.links
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = N.new("CompositorNodeRLayers")
    hs = N.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = 1.35
    L.new(rl.outputs["Image"], hs.inputs["Image"])
    cv = N.new("CompositorNodeCurveRGB")
    c = cv.mapping.curves[3]
    c.points[0].location = (0, 0); c.points[1].location = (1, 1)
    c.points.new(0.25, 0.19); c.points.new(0.75, 0.82)
    cv.mapping.update()
    L.new(hs.outputs["Image"], cv.inputs["Image"])
    last = cv.outputs["Image"]
    try:
        gl = N.new("CompositorNodeGlare")
        for k, v in (("Type", 'Bloom'), ("Quality", 'Medium')):
            if k in gl.inputs:
                try: gl.inputs[k].default_value = v
                except Exception: pass
        if hasattr(gl, "glare_type"):
            gl.glare_type = 'BLOOM'
        for k, v in (("Threshold", 1.2), ("Strength", 0.25), ("Size", 0.5)):
            if k in gl.inputs:
                gl.inputs[k].default_value = v
        L.new(last, gl.inputs["Image"]); last = gl.outputs["Image"]
    except Exception as ex:
        print("GLARE skipped", ex)
    go = N.new("NodeGroupOutput")
    L.new(last, go.inputs[0])


def lab():
    c = coll("LAB")
    texd = os.path.join(ASSETS, "ph")
    # room: floor, back wall, side walls, ceiling (open toward -y for the camera)
    wall_m = pbr_mat("LabWall", os.path.join(texd, "painted_plaster_wall", "textures"), "painted_plaster_wall", 0.6,
                     tint=srgb("#3FB7C4"), rough_mul=0.9)
    floor_m = pbr_mat("LabFloor", os.path.join(texd, "floor_tiles_06", "textures"), "floor_tiles_06", 0.5,
                      tint=srgb("#CFE6EE"), rough_mul=0.6)
    def plane(name, size, loc, rot, m):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
        o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
        bpy.ops.object.transform_apply(scale=True)
        assign(o, m); link(o, c); return o
    plane("Floor", (8, 8), (0, 0, 0), (0, 0, 0), floor_m)
    plane("WallBack", (8, 3.2), (0, 2.45, 1.6), (math.radians(90), 0, 0), wall_m)
    plane("WallLeft", (8, 3.2), (-2.6, 0, 1.6), (math.radians(90), 0, math.radians(90)), wall_m)
    plane("WallRight", (8, 3.2), (2.6, 0, 1.6), (math.radians(90), 0, math.radians(-90)), wall_m)
    ceil_m = mat("LabCeiling", srgb("#E8F4F8"), rough=0.8)
    plane("Ceiling", (8, 8), (0, 0, 3.2), (math.radians(180), 0, 0), ceil_m)
    # ceiling light panels (practicals) + matching area lights
    pan_m = mat("LightPanel", (1, 1, 1, 1), emit=(1.0, 0.97, 0.92, 1), emit_str=6.0)
    for i, x in enumerate((-1.0, 1.0)):
        p = plane(f"CeilPanel{i}", (1.2, 0.5), (x, 0.9, 3.19), (math.radians(180), 0, 0), pan_m)
        ld = bpy.data.lights.new(f"CeilArea{i}", 'AREA'); ld.energy = 260; ld.size = 1.2; ld.size_y = 0.5; ld.shape = 'RECTANGLE'
        ld.color = (1.0, 0.95, 0.88)
        lo = bpy.data.objects.new(f"CeilArea{i}", ld); lo.location = (x, 0.9, 3.15); c.objects.link(lo)
    # face key from the wall side (characters face the bench), soft and warm-neutral
    fk = bpy.data.lights.new("FaceKey", 'AREA'); fk.energy = 120; fk.size = 1.4; fk.color = (1.0, 0.95, 0.9)
    fo = bpy.data.objects.new("FaceKey", fk); fo.location = (0.15, 2.30, 2.35); c.objects.link(fo)
    fo.rotation_euler = (Vector((0.15, 1.20, 1.55)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    # bench
    bench, bm = import_glb(os.path.join(ASSETS, "glb", "labbench.glb"), "Bench", c, size=2.62, axis=0,
                           loc=(0, 1.95, 0), rotz=0.0)
    # wall poster-free; a second low cabinet line is not needed (no side gags)
    return bench


def key_light():
    c = coll("LIGHTS")
    sun = bpy.data.lights.new("KeySun", 'SUN'); sun.energy = 3.2; sun.angle = math.radians(3); sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("KeySun", sun); so.rotation_euler = (math.radians(52), 0, math.radians(-35)); c.objects.link(so)
    return so


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene_settings(); world(); grade(); lab(); key_light()
