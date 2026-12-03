import bpy
import mathutils
from math import radians

# Clear existing
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Create Ember body (red panda shape - more rounded, fluffy)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(0, 0, 1.0))
body = bpy.context.active_object
body.name = "Ember_Body"
body.dimensions = (1.0, 1.0, 1.2)

# Create head (rounded, distinctive red panda face shape)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(0, 0, 2.2))
head = bpy.context.active_object
head.name = "Ember_Head"
head.dimensions = (1.2, 1.0, 1.0)

# Create snout (distinctive red panda snout)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(0, 0.5, 2.0))
snout = bpy.context.active_object
snout.name = "Ember_Snout"
snout.dimensions = (0.6, 0.8, 0.6)

# Create ears (red panda ears - rounded, large)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(-0.5, 0, 2.5))
ear_l = bpy.context.active_object
ear_l.name = "Ember_Ear_L"
ear_l.dimensions = (0.6, 0.6, 0.6)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(0.5, 0, 2.5))
ear_r = bpy.context.active_object
ear_r.name = "Ember_Ear_R"
ear_r.dimensions = (0.6, 0.6, 0.6)

# Create tail (distinctive fluffy ringed tail)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(0, -0.8, 1.0))
tail_base = bpy.context.active_object
tail_base.name = "Ember_Tail_Base"
tail_base.dimensions = (0.8, 2.0, 0.8)

# Create tail rings
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0, -1.5, 1.0))
tail_mid = bpy.context.active_object
tail_mid.name = "Ember_Tail_Mid"
tail_mid.dimensions = (0.7, 1.5, 0.7)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(0, -2.0, 1.0))
tail_tip = bpy.context.active_object
tail_tip.name = "Ember_Tail_Tip"
tail_tip.dimensions = (0.6, 1.0, 0.6)

# Create arms (shorter, fluffier)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1.2, 0, 1.6))
arm_l = bpy.context.active_object
arm_l.name = "Ember_Arm_L"
arm_l.dimensions = (0.4, 1.0, 0.4)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.2, 0, 1.6))
arm_r = bpy.context.active_object
arm_r.name = "Ember_Arm_R"
arm_r.dimensions = (0.4, 1.0, 0.4)

# Create legs (shorter, stubby)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.4, 0, 0.6))
leg_l = bpy.context.active_object
leg_l.name = "Ember_Leg_L"
leg_l.dimensions = (0.35, 0.35, 1.1)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.4, 0, 0.6))
leg_r = bpy.context.active_object
leg_r.name = "Ember_Leg_R"
leg_r.dimensions = (0.35, 0.35, 1.1)

# Parent all to body
for obj in [head, snout, ear_l, ear_r, tail_base, tail_mid, tail_tip, arm_l, arm_r, leg_l, leg_r]:
    obj.parent = body

# Create armature for animation
bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
armature = bpy.context.active_object
armature.name = "Ember_Armature"
bpy.context.object.data.name = "Ember_Armature_Data"

# Add bones
edit_bones = armature.data.edit_bones

# Root bone
root = edit_bones.new("Root")
root.head = (0, 0, 0)
root.tail = (0, 0, 0.1)
root.roll = 0

# Body bone
body_bone = edit_bones.new("Body")
body_bone.head = (0, 0, 0.1)
body_bone.tail = (0, 0, 1.2)
body_bone.parent = root

# Head bone
head_bone = edit_bones.new("Head")
head_bone.head = (0, 0, 1.2)
head_bone.tail = (0, 0, 2.2)
head_bone.parent = body_bone

# Snout bone
snout_bone = edit_bones.new("Snout")
snout_bone.head = (0, 0, 2.2)
snout_bone.tail = (0, 0, 2.6)
snout_bone.parent = head_bone

# Ear bones
ear_l_bone = edit_bones.new("Ear_L")
ear_l_bone.head = (-0.4, 0, 2.2)
ear_l_bone.tail = (-0.4, 0, 2.8)
ear_l_bone.parent = head_bone

ear_r_bone = edit_bones.new("Ear_R")
ear_r_bone.head = (0.4, 0, 2.2)
ear_r_bone.tail = (0.4, 0, 2.8)
ear_r_bone.parent = head_bone

# Arm bones
arm_l_bone = edit_bones.new("Arm_L")
arm_l_bone.head = (-0.5, 0, 1.6)
arm_l_bone.tail = (-1.2, 0, 1.6)
arm_l_bone.parent = body_bone

arm_r_bone = edit_bones.new("Arm_R")
arm_r_bone.head = (0.5, 0, 1.6)
arm_r_bone.tail = (1.2, 0, 1.6)
arm_r_bone.parent = body_bone

# Leg bones
leg_l_bone = edit_bones.new("Leg_L")
leg_l_bone.head = (-0.35, 0, 0.6)
leg_l_bone.tail = (-0.35, 0, -0.5)
leg_l_bone.parent = body_bone

leg_r_bone = edit_bones.new("Leg_R")
leg_r_bone.head = (0.35, 0, 0.6)
leg_r_bone.tail = (0.35, 0, -0.5)
leg_r_bone.parent = body_bone

# Tail bones
tail_bone_1 = edit_bones.new("Tail_1")
tail_bone_1.head = (0, 0, 1.0)
tail_bone_1.tail = (0, -1.5, 1.0)
tail_bone_1.parent = body_bone

tail_bone_2 = edit_bones.new("Tail_2")
tail_bone_2.head = (0, -1.5, 1.0)
tail_bone_2.tail = (0, -2.0, 1.0)
tail_bone_2.parent = tail_bone_1

# Switch to pose mode
bpy.ops.object.mode_set(mode='OBJECT')

# Parent meshes to armature (automatic weights)
for obj in [body, head, snout, ear_l, ear_r, tail_base, tail_mid, tail_tip, arm_l, arm_r, leg_l, leg_r]:
    obj.select_set(True)
armature.select_set(True)
bpy.context.view_layer.objects.active = armature
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Create materials with proper red panda colors
# Red panda colors: rust red, cream/white, black, dark brown
body_mat = bpy.data.materials.new(name="Ember_Body_Material")
body_mat.use_nodes = True
nodes = body_mat.node_tree.nodes
links = body_mat.node_tree.links
nodes.clear()
output = nodes.new(type='ShaderNodeOutputMaterial')
bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
# Rust red/orange color for body
bsdf.inputs['Base Color'].default_value = (0.8, 0.4, 0.2, 1.0)  # Rust red
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Cream/white for face/muzzle
face_mat = bpy.data.materials.new(name="Ember_Face_Material")
face_mat.use_nodes = True
nodes = face_mat.node_tree.nodes
links = face_mat.node_tree.links
nodes.clear()
output = nodes.new(type='ShaderNodeOutputMaterial')
bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
# Cream/white
bsdf.inputs['Base Color'].default_value = (0.95, 0.9, 0.8, 1.0)
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Dark brown/black for legs, ears, tail rings
dark_mat = bpy.data.materials.new(name="Ember_Dark_Material")
dark_mat.use_nodes = True
nodes = dark_mat.node_tree.nodes
links = dark_mat.node_tree.links
nodes.clear()
output = nodes.new(type='ShaderNodeOutputMaterial')
bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
# Dark brown
bsdf.inputs['Base Color'].default_value = (0.2, 0.1, 0.1, 1.0)
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Tail rings (alternating)
tail_ring_mat = bpy.data.materials.new(name="Ember_Tail_Ring_Material")
tail_ring_mat.use_nodes = True
nodes = tail_ring_mat.node_tree.nodes
links = tail_ring_mat.node_tree.links
nodes.clear()
output = nodes.new(type='ShaderNodeOutputMaterial')
bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
# Light cream for tail rings
bsdf.inputs['Base Color'].default_value = (0.9, 0.85, 0.8, 1.0)
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Assign materials to meshes
if body.data.materials:
    body.data.materials[0] = body_mat
else:
    body.data.materials.append(body_mat)

if head.data.materials:
    head.data.materials[0] = face_mat
else:
    head.data.materials.append(face_mat)

if snout.data.materials:
    snout.data.materials[0] = face_mat
else:
    snout.data.materials.append(face_mat)

# Ears - dark
for ear in [ear_l, ear_r]:
    if ear.data.materials:
        ear.data.materials[0] = dark_mat
    else:
        ear.data.materials.append(dark_mat)

# Tail - alternating rings
if tail_base.data.materials:
    tail_base.data.materials[0] = tail_ring_mat
else:
    tail_base.data.materials.append(tail_ring_mat)

if tail_mid.data.materials:
    tail_mid.data.materials[0] = tail_ring_mat
else:
    tail_mid.data.materials.append(tail_ring_mat)

if tail_tip.data.materials:
    tail_tip.data.materials[0] = tail_ring_mat
else:
    tail_tip.data.materials.append(tail_ring_mat)

# Arms/legs - dark
for limb in [arm_l, arm_r, leg_l, leg_r]:
    if limb.data.materials:
        limb.data.materials[0] = dark_mat
    else:
        limb.data.materials.append(dark_mat)

# Create armature action data for animations
bpy.context.scene.render.fps = 12

# Save blend file
bpy.ops.wm.save_as_mainfile(filepath="/home/robin/OneDrive/sync/University and such/LoSoRe/original-games/cascade-zero/blender/models/ember.blend")
print("✅ Ember model created with proper red panda design")
