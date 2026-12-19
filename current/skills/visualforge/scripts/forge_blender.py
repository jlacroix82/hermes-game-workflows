"""Blender-side normalization for an unrigged OBJ. Preserve significant parts."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

source, folder, budget, threshold, height = sys.argv[sys.argv.index("--")+1:]
folder = Path(folder)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=source)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=.000001)
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
parts = sorted(bpy.context.scene.objects,key=lambda obj:len(obj.data.polygons),reverse=True)
sizes = [len(obj.data.polygons) for obj in parts]
print("Island sizes",sizes[:30],flush=True)
for obj in parts[1:]:
    if len(obj.data.polygons) < int(threshold):
        bpy.data.objects.remove(obj,do_unlink=True)
parts = list(bpy.context.scene.objects)
ratio = min(1., int(budget)/sum(len(obj.data.polygons) for obj in parts))
for obj in parts:
    bpy.context.view_layer.objects.active = obj
    if ratio < 1 and len(obj.data.polygons)>100:
        modifier = obj.modifiers.new("Budget","DECIMATE")
        modifier.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    for poly in obj.data.polygons:
        poly.use_smooth=True
bpy.context.view_layer.update()
points = [obj.matrix_world @ Vector(v) for obj in parts for v in obj.bound_box]
low,high = [Vector([fn(p[i] for p in points) for i in range(3)]) for fn in (min,max)]
pivot=(low+high)*.5
pivot.z=low.z
factor=float(height)/(high.z-low.z)
for obj in parts:
    obj.location=(obj.location-pivot)*factor
    obj.scale*=factor
bpy.ops.export_scene.gltf(filepath=str(folder/"prop.glb"),export_apply=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/"prop.glb"))
triangles=sum(len(obj.data.polygons) for obj in bpy.context.scene.objects if obj.type=="MESH")
if triangles<1 or triangles>int(budget):
    raise ValueError(f"Export has {triangles} triangles for budget {budget}")
(folder/"geometry.json").write_text(json.dumps(dict(islands=sizes,kept=len(parts),triangles=triangles)))
