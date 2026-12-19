# Small asset trials

## Joint asset pipeline

Use scripts/forge.py with the Python environment containing Cube 0.5.
Set SCULTA to the verified Sculta CLI, CUBE_CONFIG to the YAML using a local
CLIP folder and CUBE_WEIGHTS to the two safetensors. Set HF_HUB_OFFLINE=1.
Blender must be on PATH. Example from a scratch workspace:

    python /path/to/forge.py "A penguin" ice.sculta run01 --faces 9000 --height 0.85

Use a fresh directory. Inspect the logged island sizes before opting into
--island-limit. To retry a finishing failure, pass --source with the preserved
Cube OBJ. The module uses metres and the prop is bottom-centered. Stage
only module.glb and prop.glb in the game after checking scale and orientation.
Retain the recipe, config, logs, geometry and manifest outside the export.
Inspect actual Godot renders, design materials for readability and replay
with the frozen outputs. Generation time and mesh hashes can vary.

## Sprites

Use an approved representative diffuse with transparency. With an existing
Laigter Qt 6 CLI, create an empty destination and run
`laigter --no-gui -d sprite.png -n -c -p --occlusion -l out`.
Keep a timeout even if outputs appear. The x213 offscreen GUI attempt
wrote files but hung. Two explicit CLI runs returned zero and repeated hashes.
Validate dimensions, variation, channel convention and opacity. Preserve
the source alpha as coverage. On the 64 px sample the diffuse had 4,064
nontransparent pixels while the maps had 4,096. In Godot use the source
for diffuse and inspect normal and specular in a CanvasTexture with a moving
light. Review flipped Y, edge halos, compression and readability at game size.
Treat height and occlusion as separate data. Avoid darkening baked art twice.

## Procedural placement

Compare identical seeds and requested item counts. Scope Python and NumPy
RNG state, restore it on errors and freeze other RNGs separately. Use a
padded bounding box per asset, reject intersections and report underfill
after a bounded number of attempts. Verify the final footprints after rotation
and inspect navigability. Infinigen FixedSeed and BBox worked in isolation on
Linux ARM64. Its pinned bpy 4.2.0 lacked a matching wheel. Check native
availability before promising complete procedural scenes.

## Local text to mesh

Start with a known editable prop and a brief describing its distinguishing
shapes. Record model and checkpoint revision, precision, prompt, generation
settings, available memory, load time, generation time and decoder fallback.
Keep model cache and licensed weights outside game packages. Run large
models one at a time. A failed GPU allocation is a failed attempt even when
a later retry succeeds. Never restart unrelated inference jobs for space.

For LLaMA-Mesh, preserve the original response, parse the OBJ block,
check termination and validate vertex references before triangulation.
For Cube 3D, log conditioning and whether cleanup or decimation was enabled.
Render all candidates in neutral material at matched scale and orientation.
Inspect front and rear views before promoting a mesh. Check finite bounds,
zero-area faces, disconnected parts, normals, winding, open seams and
target-engine import. Measure topology per intended part before welding.
Touching pieces in a good assembly can fail a whole-mesh watertight test.
Inspect UVs, collision and moving-part separation independently. Select
Sculta or authored Blender geometry when dimensions or editable parts matter.
One prompt supports a decision about that asset only.

### Cube camera trial on x213

Cube v0.5 was useful for a static concept. Its Warp 1.20.1 path rejected
max_verts and fell back to CPU marching cubes. Verify final nonempty output
and decoder logs before attributing GPU throughput. Preserve the source OBJ.
In Blender, weld coincident points on a copy, sort loose islands by face
count and inspect detached pieces before deleting any. On this camera only,
remove a floating 24-face fragment and decimate the largest 284,130-face
island to the 8,824-triangle baseline. Recheck bounds, winding, degenerates,
silhouette and imported triangle count. The result was one closed mesh.
The matched Sculta assembly retained 106 mesh instances. Reject a single
fused mesh for independently moving controls unless rebuilt and tested.
The raw LLaMA-Mesh candidate imported but had torn faces and failed review.
