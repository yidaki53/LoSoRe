import bpy
bpy.ops.wm.open_mainfile(filepath='/home/robin/OneDrive/sync/University and such/LoSoRe/original-games/cascade-zero/blender/models/ember.blend')
print("Objects in scene:")
for obj in bpy.data.objects:
    if obj.type in ('MESH', 'ARMATURE', 'EMPTY'):
        print(f"  {obj.name} (type: {obj.type})")
