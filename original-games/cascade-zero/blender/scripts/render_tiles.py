#!/usr/bin/env python3
"""Blender headless script to render tile sprites."""
import bpy
import mathutils
import math
import os
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated" / "Sprites" / "Tiles"

# Configuration
RESOLUTION = 512
TILE_TYPES = ["anchor", "bridge", "echo", "fork", "gate", "ghost", "nova", "polar", "prime", "seed", "spring", "vector", "zero"]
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
    cam.data.ortho_scale = 2.0
    cam.location = (0, 0, 5)
    cam.rotation_euler = (0, 0, 0)
    
    # Set as active camera
    bpy.context.scene.camera = cam
    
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

def render_tiles():
    """Render all tile types."""
    # Load the tiles.blend file
    tiles_blend = PROJECT_ROOT / "blender" / "models" / "tiles.blend"
    if not tiles_blend.exists():
        print(f"❌ Tiles blend file not found: {tiles_blend}")
        return False
    
    # Append objects from the blend file
    with bpy.data.libraries.load(str(tiles_blend)) as (data_from, data_to):
        data_to.objects = data_from.objects
    
    # Link objects to scene
    for obj in data_to.objects:
        if obj is not None:
            bpy.context.collection.objects.link(obj)
    
    setup_render()
    
    # Get all tile objects
    tile_objects = {}
    for tile_type in TILE_TYPES:
        obj = bpy.data.objects.get(f"Tile_{tile_type}")
        if obj:
            tile_objects[tile_type] = obj
        else:
            print(f"⚠️  Tile_{tile_type} not found")
    
    if not tile_objects:
        print("❌ No tile objects found in scene")
        return False
    
    # Store original transforms
    original_transforms = {}
    for tile_type, obj in tile_objects.items():
        original_transforms[tile_type] = {
            'location': obj.location.copy(),
            'rotation': obj.rotation_euler.copy(),
            'scale': obj.scale.copy()
        }
    
    try:
        for tile_type, obj in tile_objects.items():
            print(f"🧱 Rendering {tile_type}...")
            
            # Render from top-down (orthographic)
            bpy.context.scene.camera.location = (0, 0, 5)
            bpy.context.scene.camera.rotation_euler = (0, 0, 0)
            bpy.context.scene.camera.data.type = 'ORTHO'
            bpy.context.scene.camera.data.ortho_scale = 2.0
            
            output_path = OUTPUT_DIR / tile_type / "top.png"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            bpy.context.scene.render.filepath = str(output_path)
            bpy.ops.render.render(write_still=True)
            
            pixelate_image(output_path)
            
            # Render from side (north)
            bpy.context.scene.camera.location = (0, -5, 0)
            bpy.context.scene.camera.rotation_euler = (math.radians(90), 0, 0)
            bpy.context.scene.camera.data.type = 'PERSP'
            bpy.context.scene.camera.data.lens = 50
            
            output_path = OUTPUT_DIR / tile_type / "north.png"
            bpy.context.scene.render.filepath = str(output_path)
            bpy.ops.render.render(write_still=True)
            
            pixelate_image(output_path)
            
            # Render from east
            bpy.context.scene.camera.location = (5, 0, 0)
            bpy.context.scene.camera.rotation_euler = (math.radians(90), 0, math.radians(-90))
            output_path = OUTPUT_DIR / tile_type / "east.png"
            bpy.context.scene.render.filepath = str(output_path)
            bpy.ops.render.render(write_still=True)
            
            pixelate_image(output_path)
            
            # Render from south
            bpy.context.scene.camera.location = (0, 5, 0)
            bpy.context.scene.camera.rotation_euler = (math.radians(90), 0, math.radians(180))
            output_path = OUTPUT_DIR / tile_type / "south.png"
            bpy.context.scene.render.filepath = str(output_path)
            bpy.ops.render.render(write_still=True)
            
            pixelate_image(output_path)
            
            # Render from west
            bpy.context.scene.camera.location = (-5, 0, 0)
            bpy.context.scene.camera.rotation_euler = (math.radians(90), 0, math.radians(90))
            output_path = OUTPUT_DIR / tile_type / "west.png"
            bpy.context.scene.render.filepath = str(output_path)
            bpy.ops.render.render(write_still=True)
            
            pixelate_image(output_path)
        
        # Generate JSON metadata
        metadata = {
            "resolution": RESOLUTION,
            "pixels_per_unit": 32,
            "tiles": TILE_TYPES,
            "view_angles": ["top", "north", "east", "south", "west"]
        }
        
        with open(OUTPUT_DIR / "Tiles.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print("✅ Tiles rendered successfully")
        return True
        
    finally:
        # Restore original transforms
        for tile_type, obj in tile_objects.items():
            orig = original_transforms[tile_type]
            obj.location = orig['location']
            obj.rotation_euler = orig['rotation']
            obj.scale = orig['scale']

if __name__ == "__main__":
    try:
        success = render_tiles()
        if success:
            print("🎨 Tile rendering complete")
        else:
            print("❌ Tile rendering failed")
            exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
