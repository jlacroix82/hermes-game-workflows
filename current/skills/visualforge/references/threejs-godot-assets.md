# Optional procedural assets: Three.js to Godot

Read when a task specifically benefits from code-authored 3D props, small scenes, procedural geometry or browser look development that will be integrated into Godot. This is an optional route beside Blender, existing art tools and direct Godot authoring. Do not replace an established asset workflow or introduce a browser runtime solely because Three.js can draw an appealing prototype.

**Status:** source-only candidate guidance for a private trial. No success, fidelity, performance or local-model efficacy is established by this document. Merge only the lessons supported by the actual trial and its retained failures.

The subsequent private harbor trial has narrow technical evidence and retained author/exporter/fixture failures in [observed-bridge-lessons.md](observed-bridge-lessons.md). Read it when those failure modes apply. Its coordinator-assisted result does not establish production artwork, autonomous model efficacy, gameplay integration or target-device performance.

## Choose what crosses the boundary

Three.js can author an intermediate asset, then its [GLTFExporter](https://threejs.org/docs/pages/GLTFExporter.html) can produce a GLB for [Godot's scene importer](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html). Keep the editable JavaScript/geometry recipe as a source asset; the GLB is a derivative. Preserve the model input, returned source, reviewed repairs and dependency hashes when generation is part of the task.

| Content | Treatment |
|---|---|
| Meshes, hierarchy, qualified PBR materials/textures, transforms and explicit animation clips | Candidate asset transfer through GLB; validate actual exporter/importer support and read back the imported result. |
| JavaScript gameplay, DOM/UI, event handlers, browser state and update loops | Reimplement through the game's Godot scenes/scripts and existing behavior contracts. A GLB does not contain this runtime. |
| Custom Three.js shaders, postprocessing, particles and engine-specific water/lighting | Reauthor in Godot, or bake an appropriate static derivative where that preserves intent. An export must not be reported as shader parity. |
| Collision, physics, navigation and game interactions | Add and verify through the actual Godot integration. A visible prop is not a playable implementation. |

[glTF is an asset specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), not a general JavaScript-to-engine converter. Godot's [JavaScriptBridge](https://docs.godotengine.org/en/stable/classes/class_javascriptbridge.html) is a Web-export feature; it is not a portable Windows, iOS and Android solution for running Three.js inside Godot. Custom shader handling must be checked against the pinned [exporter implementation](https://github.com/mrdoob/three.js/blob/dev/examples/jsm/exporters/GLTFExporter.js), not assumed from a successful file write.

## One representative transfer

Start with one asset composition and a short, frozen contract before authoring. Record recognizable features, proportions, intended display size, units, up/front axes, stable node/material names, local/world transforms, camera framing and required animation samples. Use the project's existing acceptance record. No universal diorama schema, score or new framework is required.

Pin the exact Three.js package and exporter, relevant browser/renderer, Godot version/import options and any actual validator/converter. Record package and output hashes; `THREE.REVISION` alone may not identify the patch release. Serve local pinned dependencies for a private/offline task rather than silently using a floating CDN. Keep the selected model endpoint/model and tool worker separate. An artifact-only worker needs the actual selected guidance, not links it cannot open. Do not switch the user's local model or add an online generation route implicitly.

Declare useful budgets: actual triangles/vertices, meshes/draw calls, materials, texture dimensions/bytes, GLB size, import time, memory and target frame time where relevant. A conservative first transfer can restrict content to ordinary meshes, core opaque PBR and one named transform animation. This is a trial profile, not a requirement for every game. Expand to advanced materials, instancing, skins or compression only when the task benefits and their actual import/fallback is qualified.

Use explicit exporter options: binary GLB, intentional visible-object policy, TRS where animation requires it, a finite texture limit, and the intended `animations` array. The exporter defaults to no animation clips; merely creating an `AnimationClip` does not establish that it was exported. Define clip names, track targets, key times, interpolation, looping intent and rest pose. Keep helpers, browser UI and staging lights out of the asset unless deliberately part of its contract. Own the export transaction: concurrent UI sampling or edits must not alter an in-progress export.

Read back the actual GLB, including geometry/accessor bounds, node transforms, material factors, camera/projection where exported, animation channels/duration and `extensionsUsed`/`extensionsRequired`. Use a pinned local [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) when available and appropriate; record real errors and reviewed warnings. Compare required extensions to the actual Godot importer and registered plugins; [GLTFDocument.get_supported_gltf_extensions()](https://docs.godotengine.org/en/stable/classes/class_gltfdocument.html) exposes the runtime-supported list. Reject unsupported required extensions and inspect optional fallback behavior. Exporter support alone does not establish importer support.

Import into the real target project or an explicitly isolated target fixture. Read actual imported hierarchy, dimensions, transforms, materials and animation. For orthographic cameras, match span/aspect and clipping planes as well as position/target; for perspective cameras, match field of view and aspect. Verify front/up conventions and geometry bounds rather than correcting a mismatch with an undocumented scale or camera change. See [Godot model conventions](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/model_export_considerations.html).

Capture the same asset composition at named animation times in both applications using fixed framing and the recorded lighting/exposure/color-management recipe. Lighting and materials can render differently across engines; glTF transfer is not a promise of pixel equality. Record actual PBR factors and inspect silhouette, proportions, roughness/metalness, color, transparency and normal/shadow behavior. Recreate final game lighting in Godot deliberately. [Three.js color management](https://threejs.org/manual/pages/color-management.html) and [Godot's export considerations](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/model_export_considerations.html) explain why matching numeric inputs alone is insufficient.

For a runtime/release request, continue through the existing in-game integration and actual target package checks. Source/import acceptance does not establish Windows startup, phone performance or store-device support. Measure rendering statistics and frame times on the actual target; a software-rendered browser capture on another host is not GPU/device performance evidence.

## Feedback and bounded operation

Use one coordinator for stateful application work on a shared host. Honor current graphics permissions and suspension markers, private profiles, resource/process limits, deadlines and owned-process cleanup. Browser rendering and offscreen/minimized windows still use graphics resources. Dependencies and tools should follow the existing first-use setup procedure; this adapter neither installs them automatically nor authorizes publishing.

Dispose obsolete geometry, materials, textures, render targets, listeners and contexts through the actual browser lifecycle; removing objects from a scene is insufficient. Pause or stop hidden rendering rather than running an unbounded animation loop. [Three.js disposal guidance](https://threejs.org/manual/pages/how-to-dispose-of-objects.html) and [renderer statistics](https://threejs.org/docs/pages/WebGLRenderer.html) provide the relevant APIs.

Keep failed author responses, compiler/export/import errors, unsupported-feature probes, fixture adaptations and visual rejection evidence. Classify a failure before feeding a narrow repair back to the model: asset source, export options, target importer, lighting/material interpretation, fixture/environment or contract ambiguity. Preserve the original expectations; an author must not change its own oracle to pass. A deliberately rejected ShaderMaterial is expected negative evidence, not successful shader portability.

Report acceptance by stage: source contract checked, actual GLB checked, target import checked, matched renders reviewed, game integration checked and target package/device checked. Leave missing stages pending. Model-generated numerical beauty, realism or similarity scores are not independent visual acceptance. Counts, a green validator, an author reviewing its own output and a successful screenshot call do not establish recognizability, reference fidelity or player quality.
