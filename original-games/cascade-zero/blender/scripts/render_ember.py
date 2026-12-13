#!/usr/bin/env python3
"""Blender headless script to render Ember character animations."""
import bpy
import mathutils
import math
import os
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated" / "Sprites" / "Ember"

# Configuration
RESOLUTION = 512
FRAMES_PER_ANIM = {
    "idle": 4,
    "walk": 8,
    "jump": 4,
    "push": 6,
    "phase": 3
}
DIRECTIONS = ["down", "downright", "right", "upright", "up", "upleft", "left", "downleft"]
# APOC palette - 32 colors optimized for pixel art
PALETTE = [
    (0, 0, 0), (255, 255, 255), (180, 50, 50), (255, 180, 50),
    (255, 255, 50), (100, 255, 100), (50, 255, 200), (50, 180, 255),
    (150, 100, 255), (255, 100, 150), (120, 120, 120), (180, 180, 180),
    (100, 100, 100), (60, 60, 60), (30, 30, 30), (255, 120, 120),
    (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0),
    (255, 0, 255), (0, 255, 255), (180, 100, 50), (100, 180, 50),
    (50, 100, 180), (180, 50, 100), (100, 50, 180), (180, 100, 180),
    (75, 75, 75), (150, 150, 150), (225, 225, 225), (50, 50, 50)
]

def setup_render():
    """Configure Blender render settings for pixel art."""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = RESOLUTION
    scene.render.resolution_y = RESOLUTION
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = True
    scene.render.use_persistent_data = True
    scene.render.fps = 30
    
    # Camera setup - orthographic for clean 2D
    cam = bpy.data.objects.get("Camera")
    if not cam:
        cam_data = bpy.data.cameras.new("Camera")
        cam = bpy.data.objects.new("Camera", cam_data)
        bpy.context.collection.objects.link(cam)
    
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2.5
    cam.location = (0, -5, 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    
    # Lighting - 3-point lighting for clean pixel art
    for obj in bpy.data.objects:
        if obj.type == 'LIGHT':
            bpy.data.objects.remove(obj, do_unlink=True)
    
    # Key light
    key_light = bpy.data.lights.new(name="Key", type='SUN')
    key_light.energy = 2.5
    key_light.angle = math.radians(5)
    key_obj = bpy.data.objects.new("Key", key_light)
    bpy.context.collection.objects.link(key_obj)
    key_obj.location = (3, -3, 8)
    key_obj.rotation_euler = (math.radians(45), 0, math.radians(-30))
    
    # Fill light
    fill_light = bpy.data.lights.new(name="Fill", type='SUN')
    fill_light.energy = 1.0
    fill_light.angle = math.radians(10)
    fill_obj = bpy.data.objects.new("Fill", fill_light)
    bpy.context.collection.objects.link(fill_obj)
    fill_obj.location = (-2, 2, 6)
    fill_obj.rotation_euler = (math.radians(30), 0, math.radians(150))
    
    # Rim light
    rim_light = bpy.data.lights.new(name="Rim", type='SUN')
    rim_light.energy = 0.8
    rim_light.angle = math.radians(3)
    rim_obj = bpy.data.objects.new("Rim", rim_light)
    bpy.context.collection.objects.link(rim_obj)
    rim_obj.location = (0, 5, 4)
    rim_obj.rotation_euler = (math.radians(-10), 0, math.radians(90))
    
    # World background
    bpy.data.worlds["World"].use_nodes = True
    world_nodes = bpy.data.worlds["World"].node_tree.nodes
    world_nodes.clear()
    bg = world_nodes.new(type='ShaderNodeBackground')
    bg.inputs[0].default_value = (0.1, 0.1, 0.1, 1)
    world_nodes.new(type='ShaderNodeOutputWorld')
    world_links = bpy.data.worlds["World"].node_tree.links
    world_links.new(bg.outputs[0], world_nodes["World Output"].inputs[0])

def pixelate_image(img_path, size=32):
    """Convert high-res render to pixel art with palette quantization using Blender."""
    # Load the rendered image
    img = bpy.data.images.load(str(img_path))
    
    # Create a new image for the pixelated version
    pixel_img = bpy.data.images.new(name=f"{img.name}_pixel", width=size, height=size, alpha=True)
    
    # Copy pixels with nearest neighbor scaling
    for y in range(size):
        for x in range(size):
            # Calculate source coordinates (nearest neighbor)
            src_x = int(x * img.size[0] / size)
            src_y = int(y * img.size[1] / size)
            
            # Get source pixel
            src_idx = (src_y * img.size[0] + src_x) * 4
            if src_idx < len(img.pixels):
                r, g, b, a = img.pixels[src_idx:src_idx+4]
            else:
                r, g, b, a = 0, 0, 0, 1
            
            # Quantize to palette (find closest color)
            min_dist = float('inf')
            closest_color = (0, 0, 0)
            for pr, pg, pb in PALETTE:
                dist = (r - pr/255)**2 + (g - pg/255)**2 + (b - pb/255)**2
                if dist < min_dist:
                    min_dist = dist
                    closest_color = (pr, pg, pb)
            
            # Set destination pixel
            dst_idx = (y * size + x) * 4
            pixel_img.pixels[dst_idx] = closest_color[0]/255
            pixel_img.pixels[dst_idx+1] = closest_color[1]/255
            pixel_img.pixels[dst_idx+2] = closest_color[2]/255
            pixel_img.pixels[dst_idx+3] = a
    
    # Save the pixelated image
    pixel_img.save_render(str(img_path))
    
    # Clean up
    bpy.data.images.remove(img)
    bpy.data.images.remove(pixel_img)
    
    return True

def render_ember_animation():
    """Render all Ember animations."""
    # Load the ember.blend file
    ember_blend = PROJECT_ROOT / "blender" / "models" / "ember.blend"
    if not ember_blend.exists():
        print(f"❌ Ember blend file not found: {ember_blend}")
        return False
    
    # Append objects from the blend file
    with bpy.data.libraries.load(str(ember_blend)) as (data_from, data_to):
        data_to.objects = data_from.objects
    
    # Link objects to scene
    for obj in data_to.objects:
        if obj is not None:
            bpy.context.collection.objects.link(obj)
    
    setup_render()
    
    # Find the main body object or use armature as root
    ember = bpy.data.objects.get("Ember") or bpy.data.objects.get("Ember_Body")
    armature = bpy.data.objects.get("Ember_Armature")
    
    if not ember:
        # Try to find the main body from parts
        body_parts = [obj for obj in bpy.data.objects if obj.name.startswith("Ember_") and obj.type == 'MESH']
        if body_parts:
            # Use the first body part as reference, or create an empty
            ember = body_parts[0]
            # Create an empty to serve as the root object for rotation
            empty = bpy.data.objects.new("Ember_Root", None)
            bpy.context.collection.objects.link(empty)
            for obj in body_parts:
                obj.parent = empty
            ember = empty
    
    if not ember or not armature:
        print("❌ Ember or Armature not found in scene")
        return False
    
    original_ember_rot = ember.rotation_euler.copy()
    original_armature_rot = {}
    if armature.pose.bones:
        for bone in armature.pose.bones:
            original_armature_rot[bone.name] = bone.rotation_euler.copy()
    
    try:
        for anim_name, frame_count in FRAMES_PER_ANIM.items():
            print(f"🎬 Rendering {anim_name} ({frame_count} frames)...")
            
            for dir_idx, direction in enumerate(DIRECTIONS):
                angle = dir_idx * math.radians(45)
                ember.rotation_euler.z = angle
                
                for frame in range(frame_count):
                    bpy.context.scene.frame_set(frame + 1)
                    
                    if armature.pose.bones:
                        if anim_name == "idle":
                            t = frame / frame_count * math.pi * 2
                            if "spine" in armature.pose.bones:
                                armature.pose.bones["spine"].rotation_euler.x = math.sin(t) * 0.05
                        
                        elif anim_name == "walk":
                            t = frame / frame_count * 2 * math.pi
                            if "leg.L" in armature.pose.bones:
                                armature.pose.bones["leg.L"].rotation_euler.z = math.sin(t) * 0.5
                            if "leg.R" in armature.pose.bones:
                                armature.pose.bones["leg.R"].rotation_euler.z = math.sin(t + math.pi) * 0.5
                            if "arm.L" in armature.pose.bones:
                                armature.pose.bones["arm.L"].rotation_euler.z = math.sin(t + math.pi/2) * 0.3
                            if "arm.R" in armature.pose.bones:
                                armature.pose.bones["arm.R"].rotation_euler.z = math.sin(t - math.pi/2) * 0.3
                        
                        elif anim_name == "jump":
                            t = frame / frame_count
                            if "spine" in armature.pose.bones:
                                armature.pose.bones["spine"].rotation_euler.y = math.sin(t * math.pi) * 0.3
                            if "leg.L" in armature.pose.bones:
                                armature.pose.bones["leg.L"].rotation_euler.z = math.sin(t * math.pi) * 0.4
                            if "leg.R" in armature.pose.bones:
                                armature.pose.bones["leg.R"].rotation_euler.z = math.sin(t * math.pi) * 0.4
                        
                        elif anim_name == "push":
                            t = frame / frame_count
                            if "arm.R" in armature.pose.bones:
                                armature.pose.bones["arm.R"].rotation_euler.z = math.sin(t * math.pi * 2) * 0.8
                            if "spine" in armature.pose.bones:
                                armature.pose.bones["spine"].rotation_euler.z = math.sin(t * math.pi * 2) * 0.3
                        
                        elif anim_name == "phase":
                            t = frame / frame_count
                            if "spine" in armature.pose.bones:
                                armature.pose.bones["spine"].rotation_euler.x = math.sin(t * math.pi * 4) * 0.1
                    
                    output_path = OUTPUT_DIR / anim_name / direction / f"frame_{frame:03d}.png"
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    bpy.context.scene.render.filepath = str(output_path)
                    bpy.ops.render.render(write_still=True)
                    
                    pixelate_image(output_path)
        
        metadata = {
            "resolution": RESOLUTION,
            "pixels_per_unit": 32,
            "animations": {
                "idle": {"frames": 4, "fps": 4, "loop": True},
                "walk": {"frames": 8, "fps": 8, "loop": True},
                "jump": {"frames": 4, "fps": 12, "loop": False},
                "push": {"frames": 6, "fps": 10, "loop": False},
                "phase": {"frames": 3, "fps": 15, "loop": False}
            },
            "directions": DIRECTIONS,
            "palette": [list(rgb) for rgb in PALETTE]
        }
        
        with open(OUTPUT_DIR / "Ember.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print("✅ Ember animations rendered successfully")
        return True
        
    finally:
        ember.rotation_euler = original_ember_rot
        if armature.pose.bones:
            for bone_name, rot in original_armature_rot.items():
                if bone_name in armature.pose.bones:
                    armature.pose.bones[bone_name].rotation_euler = rot

if __name__ == "__main__":
    try:
        success = render_ember_animation()
        if success:
            print("🎨 Ember rendering complete")
        else:
            print("❌ Ember rendering failed")
            exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        exit(1)
