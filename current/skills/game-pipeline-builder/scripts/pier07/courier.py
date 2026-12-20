#!/usr/bin/env python3
# courier.py - Stylized chunky orange/ivory biped robot with walk cycle
import bpy
import sys
import json
import math

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for item in block:
            block.remove(item)

def make_material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = color
    node.inputs["Metallic"].default_value = metallic
    node.inputs["Roughness"].default_value = roughness
    return mat

def add_box(name, location, scale, material):
    # Use size=2 cube and apply transforms immediately to avoid parent transform stacking issues
    bpy.ops.mesh.primitive_cube_add(size=2, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (scale[0]/2.0, scale[1]/2.0, scale[2]/2.0)

    # Apply location, rotation, scale to mesh BEFORE adding modifiers or parenting
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Parent every mesh directly to CourierRoot with identity offset
    courier_root = bpy.data.objects['CourierRoot']
    obj.parent = courier_root
    obj.matrix_parent_inverse.identity()

    obj.data.materials.append(material)
    return obj

def main(argv=None):
    if argv is None:
        argv = sys.argv

    # Parse optional JSON animation data after --
    anim_keys = [
        [1, 20.0, -20.0, -15.0, 15.0],
        [6, 15.0, -15.0, -10.0, 10.0],
        [12, 0.0, 0.0, 0.0, 0.0],
        [18, -15.0, 15.0, 10.0, -10.0],
        [24, -20.0, 20.0, 15.0, -15.0]
    ]

    idx = argv.index('--') if '--' in argv else len(argv)
    if len(argv) > idx + 1:
        try:
            extra = json.loads(' '.join(argv[idx+1:]))
            if isinstance(extra, list):
                anim_keys = extra
        except ValueError:
            raise

    # Clear scene on startup
    clear_scene()

    # Materials
    orange = make_material("Orange", (0.9, 0.4, 0.1, 1), 0.3, 0.4)
    ivory = make_material("Ivory", (0.95, 0.9, 0.85, 1), 0.2, 0.3)
    visor_mat = make_material("VisorDark", (0.05, 0.05, 0.05, 1), 0.9, 0.2)
    cyan = make_material("CyanEyes", (0.1, 0.8, 0.9, 1), 0.0, 0.1)

    # Create armature root at z=0 facing -Y (origin) and enter edit mode for bone editing
    arm_data = bpy.data.armatures.new("CourierArmature")
    arm_obj = bpy.data.objects.new("CourierRoot", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj

    # Select armature and enter EDIT mode before adding bones to fix RuntimeError: Armature not in edit mode
    bpy.ops.object.select_all(action='DESELECT')
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')

    # Add bones along +Z
    bone_root = arm_data.edit_bones.new("root")
    bone_root.head = (0, 0, 0)
    bone_root.tail = (0, 0, 0.5)

    bone_torso = arm_data.edit_bones.new("torso")
    bone_torso.head = (0, 0, 0.5)
    bone_torso.tail = (0, 0, 1.4)
    bone_torso.parent = bone_root

    bone_head = arm_data.edit_bones.new("head")
    bone_head.head = (0, 0, 1.4)
    bone_head.tail = (0, 0, 2.2)
    bone_head.parent = bone_torso

    bone_l_arm = arm_data.edit_bones.new("l_upperarm")
    bone_l_arm.head = (-0.4, 0, 1.2)
    bone_l_arm.tail = (-0.7, 0, 0.8)
    bone_l_arm.parent = bone_torso

    bone_r_arm = arm_data.edit_bones.new("r_upperarm")
    bone_r_arm.head = (0.4, 0, 1.2)
    bone_r_arm.tail = (0.7, 0, 0.8)
    bone_r_arm.parent = bone_torso

    bone_l_leg = arm_data.edit_bones.new("l_thigh")
    bone_l_leg.head = (-0.2, 0, 0.5)
    bone_l_leg.tail = (-0.2, 0, 0)
    bone_l_leg.parent = bone_root

    bone_r_leg = arm_data.edit_bones.new("r_thigh")
    bone_r_leg.head = (0.2, 0, 0.5)
    bone_r_leg.tail = (0.2, 0, 0)
    bone_r_leg.parent = bone_root

    bpy.ops.object.mode_set(mode='OBJECT')

    # Body parts using box meshes attached to armature via vertex groups
    torso_mesh = add_box("Torso", (0, 0, 0.95), (0.7, 0.5, 0.9), orange)
    head_mesh = add_box("Head", (0, 0, 1.8), (0.6, 0.5, 0.6), ivory)
    visor_mesh = add_box("Visor", (0, -0.3, 1.9), (0.5, 0.2, 0.3), visor_mat)

    l_eye = add_box("LEye", (-0.16, -0.4, 2.0), (0.12, 0.1, 0.16), cyan)
    r_eye = add_box("REye", (0.16, -0.4, 2.0), (0.12, 0.1, 0.16), cyan)

    pelvis_mesh = add_box("Pelvis", (0, 0, 0.25), (0.6, 0.4, 0.5), orange)

    l_thigh_mesh = add_box("LThigh", (-0.2, 0, 0.25), (0.2, 0.2, 0.6), ivory)
    r_thigh_mesh = add_box("RThigh", (0.2, 0, 0.25), (0.2, 0.2, 0.6), ivory)

    # Feet center z=.2 as required
    l_boot = add_box("LBoot", (-0.2, 0, 0.2), (0.24, 0.3, 0.4), orange)
    r_boot = add_box("RBoot", (0.2, 0, 0.2), (0.24, 0.3, 0.4), orange)

    l_shoulder = add_box("LShoulder", (-0.46, 0, 1.2), (0.3, 0.3, 0.3), ivory)
    r_shoulder = add_box("RShoulder", (0.46, 0, 1.2), (0.3, 0.3, 0.3), ivory)

    l_upper = add_box("LUpperArm", (-0.48, 0, 0.9), (0.16, 0.16, 0.4), orange)
    r_upper = add_box("RUpperArm", (0.48, 0, 0.9), (0.16, 0.16, 0.4), orange)

    # Bind meshes to bones with rigid vertex groups
    def bind_to_bone(mesh_obj, bone_name):
        vg = mesh_obj.vertex_groups.new(name=bone_name)
        vg.add(list(range(len(mesh_obj.data.vertices))), 1.0, 'ADD')
        mod = mesh_obj.modifiers.new("Armature", 'ARMATURE')
        mod.object = arm_obj

    bind_to_bone(torso_mesh, "torso")
    bind_to_bone(head_mesh, "head")
    bind_to_bone(visor_mesh, "head")
    bind_to_bone(l_eye, "head")
    bind_to_bone(r_eye, "head")
    bind_to_bone(pelvis_mesh, "root")
    bind_to_bone(l_thigh_mesh, "l_thigh")
    bind_to_bone(r_thigh_mesh, "r_thigh")
    bind_to_bone(l_boot, "l_thigh")
    bind_to_bone(r_boot, "r_thigh")
    bind_to_bone(l_shoulder, "l_upperarm")
    bind_to_bone(r_shoulder, "r_upperarm")
    bind_to_bone(l_upper, "l_upperarm")
    bind_to_bone(r_upper, "r_upperarm")

    # Set up animation keyframes at 24 fps using pose.bones rotation_euler around X
    bpy.context.scene.frame_start = 1
    bpy.context.scene.render.fps = 24

    for frame, la, ra, ll, rl in anim_keys:
        bpy.context.scene.frame_set(frame)

        # Left arm opposing right leg (cross-body swing)
        l_arm_pose = arm_obj.pose.bones["l_upperarm"]
        l_arm_pose.rotation_mode = 'XYZ'
        l_arm_pose.rotation_euler.x = math.radians(la)
        l_arm_pose.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

        # Right arm opposing left leg
        r_arm_pose = arm_obj.pose.bones["r_upperarm"]
        r_arm_pose.rotation_mode = 'XYZ'
        r_arm_pose.rotation_euler.x = math.radians(ra)
        r_arm_pose.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

        # Left leg forward when right arm back (opposing pattern)
        l_leg_pose = arm_obj.pose.bones["l_thigh"]
        l_leg_pose.rotation_mode = 'XYZ'
        l_leg_pose.rotation_euler.x = math.radians(ll)
        l_leg_pose.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

        # Right leg opposite phase
        r_leg_pose = arm_obj.pose.bones["r_thigh"]
        r_leg_pose.rotation_mode = 'XYZ'
        r_leg_pose.rotation_euler.x = math.radians(rl)
        r_leg_pose.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)

    # Make default final key same as first for seamless loop with reverse pose at frame 12
    # Insert matching keyframes at the last frame of the cycle
    last_frame = max(k[0] for k in anim_keys)
    first_la, first_ra, first_ll, first_rl = anim_keys[0][1:]

    bpy.context.scene.frame_set(last_frame)
    for bone_name in ["l_upperarm", "r_upperarm", "l_thigh", "r_thigh"]:
        pose_bone = arm_obj.pose.bones[bone_name]
        idx_map = {"l_upperarm": 0, "r_upperarm": 1, "l_thigh": 2, "r_thigh": 3}
        values = [first_la, first_ra, first_ll, first_rl]
        pose_bone.rotation_euler.x = math.radians(values[idx_map[bone_name]])
        pose_bone.keyframe_insert(data_path="rotation_euler", index=0, frame=last_frame)

    # Set scene.frame_end to last key for proper playback loop
    bpy.context.scene.frame_end = last_frame

    # Export animated GLB using bpy.ops.export_scene.gltf
    output_path = os.path.abspath('courier.glb')
    bpy.ops.export_scene.gltf(
        filepath=output_path,
        export_format='GLB',
        use_selection=False,
        export_animations=True,
        export_apply=False,
        export_yup=True,
        export_current_frame=False
    )

    print(f"Exported: {output_path}")

if __name__ == "__main__":
    import os
    main()
