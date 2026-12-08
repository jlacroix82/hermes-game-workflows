# Model, rig and clip contract

Use this reference when preparing editable humanoid assets for third-person movement in Blender and Godot. It specifies an asset workflow; reading it does not establish that any model was created, rigged, imported or tested. Pin the actual Blender, exporter and Godot versions before choosing settings. Sources were checked on 2026-11-25; `stable` documentation can change.

## Coordinates, scale and hierarchy

**Source facts.** glTF uses meters, a right-handed Y-up coordinate system and +Z asset front. Godot's humanoid reference also faces +Z, whereas built-in types such as Camera3D use -Z forward. These conventions coexist; they are not interchangeable. [glTF specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units), [Godot Transform3D](https://docs.godotengine.org/en/stable/classes/class_transform3d.html)

**Recommended contract.** Record height, forward axis, ground plane and export conversion. Include a one-meter calibration object and asymmetric forward marker in a disposable inspection scene. Confirm orientation after import instead of adding unexplained 180-degree corrections. Apply intended object rotation/scale before skin binding; treat later transform changes as a migration requiring deformation and animation checks.

Use one explicit trajectory `Root` near ground level, with `Hips` and the body chains beneath it. Keep pelvis bob on hips, separate from locomotion travel. Preserve required socket, attachment and trajectory bones even when filtering control bones. Record parent relationships, rest transforms and skeleton version/hash.

## Editable source and deformation

**Source facts.** Blender recognizes consistent left/right naming markers for symmetry tools. Its normalization tools maintain relative skin influences. Bake Action evaluates final motion from keyframes, drivers, curve modifiers and constraints; Visual Keying records the resulting transforms. [Bone naming](https://docs.blender.org/manual/en/4.5/animation/armatures/bones/editing/naming.html), [Weight workflow](https://docs.blender.org/manual/en/4.5/sculpt_paint/weight_paint/introduction.html#normalized-weight-workflow), [Bake Action](https://docs.blender.org/manual/en/4.5/editors/nla/editing/strip.html#bake-action)

**Recommended checks.** Preserve an editable `.blend` with mesh topology, UVs, weights, bind/rest data, controls and original actions. Bake to a separate export action or rig. Inspect shoulder elevation, squat, crouch twist, long stride, ankle/toe flexion and hand grip. Check unweighted vertices, accidental distant influences, clothing separation and joint collapse. Choose topology and an influence budget against deformation and target hardware; automatic weights and a neutral-pose screenshot are insufficient acceptance.

## GLB export and Godot retargeting

**Source facts.** Blender's exporter provides different action/NLA modes. Slotted actions changed default merging behavior from Blender 4.4 onward. Godot requires compatible bone rests as well as names for animation sharing. Its humanoid reference uses a T-pose and prescribed joint axes; importer corrections include node transforms, position normalization and rest-axis fixes, with accessory and silhouette caveats. [Blender glTF exporter](https://docs.blender.org/manual/sr/4.5/addons/import_export/scene_gltf2.html), [Godot retargeting](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html)

**Recommended checks.** Save an explicit export recipe: selected objects, animation mode, action allowlist, frame ranges, sampling, pose reset and required bones. Verify exported clip count/names, dependencies, bind pose, root hierarchy and transforms. Check that unkeyed bones do not inherit the previous action's pose. Keep generated GLB separate from authored source.

Map bones through `BoneMap` and the selected profile; inspect missing, duplicate and incorrect-parent warnings. Compare reference poses before and after fixes. Do not enable track removal blindly when accessories animate. Check scale-normalized retargeting on short/tall bodies and differing leg proportions. Preserve import settings and inspect a fresh reimport on an authorized runner; successful parsing alone does not prove correct retargeting.

## Suggested clip matrix

This is a starting recommendation, expanded only by gameplay requirements. Variants should cover both support feet where transitions depend on contact phase.

| Family | Initial coverage | Review focus |
| --- | --- | --- |
| Idle | Neutral, alert; crouch if supported | Breathing, balance, transition entry |
| Travel | Walk, jog, sprint forward | Nominal speed, stride, repeat seam |
| Direction | Backward and lateral travel when required | Facing versus travel direction |
| Start/stop | Walk/jog starts and controlled stops | Acceleration, braking, support foot |
| Turn | Left/right 45, 90 and 180-degree pivots | Yaw ownership, planted-foot stability |
| Air | Takeoff, fall, soft/hard landing | Vertical ownership, impact, interruption |
| Context | Stairs, vault, climb, reach only as needed | Terrain/object alignment, exit recovery |

For every clip record source, duration, sample rate, loop status, nominal speed, root displacement/yaw, contact intervals and allowed transitions. Maintain semantic names across exports. This matrix describes coverage, not a promised likeness to any named commercial game's implementation.

## Root motion, contacts and continuity

**Source facts.** Godot can cancel the selected root track visually and expose blended position/rotation deltas for movement integration. Skeleton modifiers run after animation mixing and can implement IK or constraints. [AnimationTree root motion](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html#root-motion), [SkeletonModifier3D](https://docs.godotengine.org/en/stable/classes/class_skeletonmodifier3d.html)

**Recommended checks.** Declare whether code or animation supplies translation and yaw in each state. Avoid double displacement. Compare requested animation travel with collision-resolved body travel. For in-place clips, match controller speed to stride distance divided by cycle duration. Preserve useful trajectory data even when supplying an in-place derivative.

Author heel-strike, stance and toe-off metadata. Apply terrain/contact correction after base blending, with bounded pelvis correction and leg extension. Release planted-foot locks before swing. Measure foot displacement during stance and penetration on slopes, stairs and uneven ground. Verify APIs against the pinned Godot version before selecting an IK solver.

Check three repeated cycles plus blends and interruptions. Match seam pose, velocity and gait phase; preserve net root travel. Verify imported duration and loop mode explicitly. Do not automatically delete an endpoint: doing so can shorten the clip or change interpolation.

## Timing, provenance and acceptance

**Source facts.** glTF animation time is measured in seconds. Godot recommends matching import baking FPS to the DCC baseline; interpolation usually limits the benefit above 30 Hz, while denser sampling increases memory/file cost. [glTF animation timing](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#animations), [Godot import FPS](https://docs.godotengine.org/en/stable/classes/class_resourceimporterscene.html#class-resourceimporterscene-property-animation-fps)

**Recommended contract.** Start ordinary locomotion at 30 Hz; retain higher sampling where measured fast-motion error justifies it. Rendering FPS is independent. Record frame range, FPS/base and duration to detect retiming.

Retain author/provider, original URL, acquisition date, license evidence, source hashes, tool versions and derivative history. Distinguish permission to use from ownership. Keep separate receipts for static conformance, authorized import, deformation/contact review and playable movement acceptance. Honor the host execution policy; this reference grants no permission to launch Blender, Godot or the game.
