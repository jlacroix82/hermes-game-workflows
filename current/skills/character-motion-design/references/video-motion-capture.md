# Video motion capture for games

Use when a project needs animation from footage or has a captured take to clean
up and retarget. RGB MoCap is one local capture backend. Use the project's
approved backend and keep this workflow for editing, export and acceptance.

## Pick a take that earns its place

Start with the motion brief and actual target rig. Choose a short take and
identify the game action, start and end poses, camera, timing, contacts and
root-motion owner. Use [Model, rig and clips](model-rig-and-clips.md) for the
export contract and clip naming.

| Use | First representative take | Review in the target |
|---|---|---|
| Player or NPC locomotion | Walk cycle or start, stop and turn | Stride matches movement speed, contacts survive blends, cyclic takes loop cleanly |
| Dialogue, emote or cutscene | A seated gesture or expressive reaction | Silhouette and timing read at shot scale, hips stay anchored to the seat |
| Traversal or interaction | Step up, reach for a handle, or pick up an object | The reach, support and release match the real prop or environment anchor |
| Stylized characters or sprite renders | A readable action with clear anticipation and follow-through | Retargeted proportions and contact poses work at the final camera and frame rate |

For a first capture, use one performer and a fixed camera with the whole body,
hands, feet and relevant prop in view. Leave a little room before and after the
action. Record the actual frame rate and trim. A synchronized second view can
help when occlusion breaks the single-camera take and the chosen backend
supports it. Preserve the original take when comparing another view or model.

## Pick a worker and model stack

Check tool availability, architecture, GPU/runtime and approved execution
before choosing how to run. Hermes can coordinate on one host while a second
worker runs capture and returns the take, export and evidence. For RGB MoCap
GEM-X, the documented route is an NVIDIA Windows worker. The experimental
Linux profile targets x86-64 and supports a subset of the Windows workflows.
An ARM64 coordinator can use a compatible worker for this backend.
[Linux support](https://github.com/toyxyz/toyxyz_RGBMocap/blob/21fca4556a3b6b2d525001a4e51efcb1bca31124/docs/LINUX.md)
· [GEM-X setup](https://github.com/toyxyz/toyxyz_RGBMocap/blob/90f5a4fee34d6a8a6099113f22020f4a92ddeaaf/docs/models/GEMX.md)

Record the exact capture tool revision and the model weights, detector, body
assets, footage and performer permissions, and target rig rights for the intended
release. RGB MoCap's app is MIT. Its optional models and bundled rigs have
separate terms, including research-use-only paths. For commercial evaluation,
the fixed-camera game-dev profile is one candidate using GEM-X, native SOMA-X
and a pinned LibreYOLOX-S detector. Confirm the actual components used. Keep
private source footage and the capture runtime with production assets, and
export the approved baked animation for the game.
[Third-party notices](https://github.com/toyxyz/toyxyz_RGBMocap/blob/90f5a4fee34d6a8a6099113f22020f4a92ddeaaf/THIRD_PARTY_NOTICES.md)
· [Game-dev profile](https://github.com/SyncDownGames/rgb-mocap-for-game-dev/tree/92a74464e269422c4c54820f29a41e8c5b70c5c1)

If inputs or a compatible capture worker are missing, prepare the motion brief
and target rig, or proceed with usable project-owned reference clips or keyframes
when the brief permits. State which part of capture remains unverified.

## Reconstruct, correct and retarget

1. Reconstruct the trimmed take and compare the raw pose to the footage. Look
   for identity switches, limb flips, scale drift, foot/hand occlusion and
   incorrect floor alignment. Save the take and raw result before correction.
2. Review the inferred contact intervals. Lock a foot or hand for its actual
   support interval. Preserve intentional slides and releases. Use a measured
   surface or a manually placed anchor when a flat-ground estimate is wrong.
   Compare raw and corrected playback, especially around fast direction changes.
3. Map the source skeleton to a copy of the actual target rig. Check rest-pose
   axes, scale, forward direction, joint limits, root/hips and accessory bones.
   Constrain held props, hands and reachable surfaces on the target rig when
   needed. Give each prop an explicit attachment and release in the game.
   Resolve collision through the nominated game movement system where relevant.
4. Bake the cleaned motion into an editable animation action, then export in
   the target engine's accepted format. For Godot, a baked Blender export to
   GLB gives a reviewable asset. Retain the intended frames and actions in
   the game export. Include a leading reference pose only when the importer
   requires it. Follow the existing engine and DCC workflow for other targets.
   [Godot 3D imports](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html)
   · [Godot retargeting](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html)

### RGB MoCap CLI example

Use an already configured, authorized Windows worker. This example checks and
runs an installed GEM-X profile on a single-person, fixed-camera clip. Paths
refer to the worker. Use a fresh project and output path for each pilot. Review
the chosen model's output and correct the take if needed before exporting.

~~~powershell
.\RGBMoCapCLI.cmd check --model gemx --json
.\RGBMoCapCLI.cmd reconstruct "D:\capture\reach.mp4" --model gemx --project "D:\capture\reach-pilot" --start 0 --end 6 --json
.\RGBMoCapCLI.cmd project inspect "D:\capture\reach-pilot" --model gemx --json
.\RGBMoCapCLI.cmd export "D:\capture\reach-pilot" --model gemx --format fbx --output "D:\capture\reach-source.fbx" --json
~~~

Require a successful result before sending a downstream job. The CLI uses a
30 fps reconstruction workflow. Inspect the actual sample rate and output
selection. The source FBX in this example still needs target-rig transfer and
engine acceptance. Use the reviewed take and format for the intended export.
[CLI reference](https://github.com/toyxyz/toyxyz_RGBMocap/blob/90f5a4fee34d6a8a6099113f22020f4a92ddeaaf/docs/CLI.md)

## Accept the exported take

Review the raw, corrected and target-rig results at matching frames when a
defect is ambiguous. Check the baked export on the imported rig at game
camera and playback speed. Measure contact drift, root displacement or blend
continuity where the action depends on them. Use project-specific tolerances.
For an interaction, verify approach and release in the actual scene. For
controlled movement, verify transitions, collision and the nominated root
owner. Use [Locomotion and traversal](locomotion-and-traversal.md) and
[Godot implementation and evaluation](godot-implementation.md) when relevant.

Keep the footage reference and rights record, tool/model provenance, raw and
cleaned take, rig mapping, export hash and test evidence in the existing
motion-contract handoff. Record exactly which stages ran. A correct import,
good still frame and tested playable movement each establish different results.

