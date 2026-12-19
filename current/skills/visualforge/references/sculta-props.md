# Sculta for dimensioned props

Consider Sculta (formerly Forma) for parts driven by dimensions such as railings,
doors, machinery and modular fixtures. Preserve the editable recipe and pin the
tool version. Specify units, axes, origin, dimensions, contact points and intended
clearances. Use strict geometry evaluation and inspect named parts, clearances
and CPU previews before exporting the complete assembly to GLB.

Qualify one prop in the target engine. Check scale, orientation, pivot, materials,
collision and appearance at gameplay size. Keep rigged or textured masters in
their existing DCC workflow. Check the supported round-trip fields before
reprocessing a GLB with textures, skins or animation. Treat the GPL-licensed
tool as an authoring dependency and review its terms before distributing it.

On x213, Sculta WASM 0.4.6 processed the saved Forma hockey-goal recipe with 23
named parts and 1,344 triangles. Two fresh instances returned identical outputs.
The PNGs matched the Forma 0.4.5 trial, while the GLB hash changed. The trial
covered geometry export and CPU previews. Target-engine import is a separate check.

[Upstream format reference](https://github.com/wrong-nebula/sculta/blob/c2d1aa94b5be42c4445678d0114efd30eaaed51a/docs/reference/language-and-formats.md)
## Matching a photographic reference in Godot

Keep the reference outside the render project. Preserve the source GLB and recipe.
Verify units and up axis before welding split vertices in Blender. Work on a
copy, preserve sharp edges and material seams, and set the merge distance below
the smallest intended gap. Bevel highlight edges at physical scale. Model parts
that change silhouette or parallax (curved glass, knurling, fasteners).

Export applied modifiers and metallic/roughness materials. Import into a clean
Godot project. Record the actual engine version, driver, camera pose, field of
view, near plane and viewport. Capture the imported materials under a sky and
key light, then the same framing with any custom shader. Compare crops of
edges, reflections, contact shadows and surface wear against the reference.
Move the camera and prop independently to catch sliding world-space textures.
Use object coordinates for portable wear. Check a second lighting setup before
accepting the asset. Track draw calls and file growth from repeated details.

In the camera trial, a procedural iris and window reflection improved the
studio view. These effects depend on the shader. List such dependencies beside
the GLB and label simulated lighting. Software renders establish appearance
only. Measure frame time separately on target hardware.

### GPU close-up review on Linux

Run a graphical capture under a bounded virtual display when available.
For example, use `timeout 45 xvfb-run -a godot --rendering-driver vulkan --audio-driver Dummy --script macro.gd`
from the imported project. Save stdout and stderr. Confirm the version,
Forward+ and physical adapter in the log for every capture. On x213 this
selected NVIDIA GB10 with Godot 4.8. Headless import alone proves no rendering.

For a macro shot, vary the grain by material and check highlights across
bevels. Cell edges with a fine secondary grain read better on leather than
coarse mottling. Keep aperture marks dark on brass. Put the far focus
transition behind the subject so it softens the tabletop without obscuring
the dials. Capture the opposite angle to check reflection movement and text.
Compare the raw frames with the reference at native size. Keep reference
files outside the runnable package. Document view-dependent approximations
such as procedural reflections, painted shadows and simulated iris blades.
An unshaded studio shader needs a separate relighting and moving-object
review before reuse in gameplay. Check color space when changing renderers.

### Relighting a small product

Keep the camera and model fixed. Use lit spatial materials with metallic and
roughness inputs, local vertex coordinates for grain, and a sky containing
bright window panes. Rotate the sky as well as moving the key for a second
studio setup. Inspect the reflected panes on curved glass and the direction
of cast shadows. To isolate a fault, change only one light per capture.

In the 148 mm camera study, the first setup washed out the brass. ACES
exposure 0.52, ambient energy 0.32, a 0.05–3 m camera range and 0.85 m
directional shadow range improved the result together. Retune for scene
scale. Review bright bevels for clipping, inspect contact at the base and
check glass at grazing angles. A procedural aperture still lacks physical
depth. Keep that limitation in the asset handoff.

### Recessed optics and workshop lighting

For a close-up, copy shared mesh data before Boolean cuts in Blender.
Open the barrel through every overlapping solid, then model a dark backing,
spaced blades, baffle rings and a separate curved transparent cover. Disable
shadow casting on the cover and exclude it from the opaque voxel bake.
Inspect opposite angles for iris parallax, hidden faces and reflections.
Transparency alone does not simulate optical refraction.

Use sparse directional scratches across several angles with local roughness
variation. Check for blown bevels. Ground secondary objects on the bench
and keep them outside the sharp focus region. Keep the reference outside
the scene. For a fixed still, bake static opaque geometry into a tight
VoxelGI volume and capture the same pose with the volume disabled. Keep
sky, direct light, focus and exposure fixed for that pair.

In the GB10 trial a 128-cubed bake at energy 1.35 washed out brass and
0.28 obscured the aperture. At 0.55 the bench contact improved while
reflections softened. Recheck each material under both conditions.
The capture script bakes at startup for iteration. Save the bake separately
and profile the target before shipping.

### Macro finish and optical controls

For a rounded leather wrap, map the grain by distance along the front,
corner arc and side in local space. Inspect the transition from both sides.
Warp the cell positions slightly and use the gap between the two nearest
cells for pores. Vary roughness with grain. Excess normal strength makes
the leather sparkle. Check the seam at the back before a full turntable.

On the camera, a 10-degree key light, reduced window intensity and rougher
brass bevels softened the clipped strip. Lower specular on black internal
rings stopped them reflecting white bands. Keep distant props slightly
defocused and check that their silhouettes stay clear of the subject.

For a curved cover over opaque geometry, project a refracted view ray back
to screen UVs. Compare against zero travel at the identical pose and lighting.
The GB10 test used index 1.51 and 6 mm effective travel. Inspect the iris,
rim and opposite angle for sampling outside the lens. Screen color excludes
hidden surfaces and cannot model a full optical stack. Keep any simulated
window reflection separate from the refraction claim. Test a moving camera
and screen boundaries before using the shader in gameplay.

### Choose a delivery tier

| Tier | Deliverable | Evidence |
| --- | --- | --- |
| Gameplay | Distance-appropriate meshes, shared materials and grouped repeated parts | Profile a representative level with the expected instance count, movement and target device. Check silhouette at play size. |
| Hero | Detailed close-up with physical recesses and controlled texture scale | Inspect opposite angles, relighting, seams, text and glass. Measure frame time and memory in the actual engine. |
| Studio | High-sample offline still with approved composition | Record renderer, samples, noise, color transform and render time. Label marketing imagery separately from gameplay. |

### Repeatable camera benchmark

Freeze a source asset and a photographic target outside the runtime project.
Run the private camera benchmark from its unpacked directory with
`bash benchmark/replay.sh` on a compatible Linux GPU host. Keep the original
receipt and work from a fresh copy. Compare the reference, Cycles and Godot
in that order. Record the benchmark archive version alongside the results.

1. Verify scan hashes and physical repeat size. Inspect normal and roughness
   maps before assigning them. A metal plate scan stamped raised tread onto
   polished brass in both engines. Use a seeded fine roughness map for
   brushed wear. Scale leather against a known dimension such as dial width.
2. Export one GLB with UVs and embedded maps. Reimport the exported file
   for the offline render. Match the vertical FOV, axis conversion, framing,
   image size and HDR panorama. Check the triangle count and hashes.
3. Separate shared export flaws from engine differences. Check reflection
   direction, contact shadows, alpha, specular clipping and ambient occlusion.
   Shared HDR input does not guarantee equal sky orientation or irradiance.
   Review visual crops. Channel averages and clipping are diagnostics only.
4. Log offline samples, wall time and process peak RSS. For real time, record
   physical GPU, driver, warmup, median and p95 frame intervals, draw calls,
   process peak RSS and renderer memory. Do not sum shared-memory counters.
   Treat static presentation cadence separately from isolated GPU timing.
5. Preserve the failed pass. Repeat each benchmark after changing materials
   or camera. Keep specialized engine shaders in a separate beauty pass.

