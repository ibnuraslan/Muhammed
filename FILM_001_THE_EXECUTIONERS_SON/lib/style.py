"""Studio look: painted cel shading on characters, ink lines, painterly post (Kuwahara + bloom), grading."""
import math
import bpy
from look import toon, flat

FACE_AOV = "face_mask"   # shader AOV written by face materials (lib/mh_face.py): no painterly filter there


def setup_look(sc, test=False, ink=True, line=1.3):
    sc.render.engine = "BLENDER_EEVEE"
    vt = [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items]
    sc.view_settings.view_transform = "AgX" if "AgX" in vt else "Filmic"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    if ink:
        sc.render.use_freestyle = True
        sc.render.line_thickness_mode = "ABSOLUTE"
        sc.render.line_thickness = line
        vl = sc.view_layers[0]
        vl.use_freestyle = True
        ls = vl.freestyle_settings.linesets[0] if vl.freestyle_settings.linesets else vl.freestyle_settings.linesets.new("Ink")
        ls.select_silhouette = ls.select_border = ls.select_crease = True
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("InkStyle")
        ls.linestyle.color = (0.10, 0.04, 0.03)
        ls.linestyle.thickness = 1.0
        ls.linestyle.alpha = 0.9
        vl.freestyle_settings.crease_angle = math.radians(140)
    # ---- painterly post: Kuwahara (paint strokes) + soft bloom glow
    try:
        if hasattr(sc, "compositing_node_group"):
            tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
            sc.compositing_node_group = tree
            gi = tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput")
            out_in = out.inputs[0]
        else:
            sc.use_nodes = True
            tree = sc.node_tree
            tree.nodes.clear()
            out = tree.nodes.new("CompositorNodeComposite")
            out_in = out.inputs[0]
        for vl_ in sc.view_layers:
            if FACE_AOV not in vl_.aovs:
                a_ = vl_.aovs.add()
                a_.name = FACE_AOV
                a_.type = "VALUE"
        rl = tree.nodes.new("CompositorNodeRLayers")
        kuw = tree.nodes.new("CompositorNodeKuwahara")
        for nm, v in (("variation", "ANISOTROPIC"),):
            if hasattr(kuw, nm):
                setattr(kuw, nm, v)
        for sock_name, v in (("Size", 4 if not test else 2), ("Uniformity", 4), ("Sharpness", 0.6), ("Eccentricity", 1.0)):
            if sock_name in kuw.inputs:
                kuw.inputs[sock_name].default_value = v
        if hasattr(kuw, "size"):
            kuw.size = 4 if not test else 2
        glare = tree.nodes.new("CompositorNodeGlare")
        for nm, v in (("glare_type", "BLOOM"), ("quality", "MEDIUM"), ("threshold", 0.75), ("size", 8), ("mix", -0.75)):
            if hasattr(glare, nm):
                try:
                    setattr(glare, nm, v)
                except Exception:
                    pass
        for sock_name, v in (("Threshold", 0.75), ("Strength", 0.35), ("Size", 0.6)):
            if sock_name in glare.inputs:
                try:
                    glare.inputs[sock_name].default_value = v
                except Exception:
                    pass
        if "Type" in glare.inputs:
            try:
                glare.inputs["Type"].default_value = "Bloom"
            except Exception as ex2:
                print("glare type", ex2)
        tree.links.new(rl.outputs["Image"], kuw.inputs[0])
        kuw_out = kuw.outputs[0]
        # faces (MakeHuman heads, eyes, teeth - lib/mh_face.py) write the shader AOV FACE_AOV = 1 and skip the
        # Kuwahara paint filter: it smears eyes, lids and lip lines into mush
        try:
            if FACE_AOV in rl.outputs:
                mx = tree.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                tree.links.new(rl.outputs[FACE_AOV], mx.inputs["Factor"])
                tree.links.new(kuw_out, mx.inputs["A"])
                tree.links.new(rl.outputs["Image"], mx.inputs["B"])
                kuw_out = mx.outputs["Result"]
        except Exception as ex3:
            print("face mask skipped", ex3)
        tree.links.new(kuw_out, glare.inputs[0])
        tree.links.new(glare.outputs[0], out_in)
        print("COMPOSITOR OK", [i.name for i in kuw.inputs], [i.name for i in glare.inputs])
    except Exception as ex:
        print("COMPOSITOR FAILED", ex)



