---
name: character-motion-design
description: Design, build and evaluate rigged 3D characters, video motion capture and animation retargeting for games, including clip cleanup, locomotion, traversal, collision and camera behavior.
metadata:
  version: "1.0.1-private.1"
  category: "games"
  tags: "3d, characters, modeling, rigging, animation, motion-capture, locomotion, traversal"
---
# Character motion design

Develop game character motion for interactive movement and authored performance.
Use franchise references to identify observable qualities such as quick direction
changes, deliberate stopping, reach, contact and camera framing.
Do not infer proprietary implementations or promise comparable production scope
from a small controller, purchased clip pack or a motion-matching node.

## Start with a motion brief

Inspect the actual project, character/rig, engine version, input scheme and target
hardware. Preserve existing controls, model identity and working animation
systems. Establish character dimensions, movement goals, camera modes, animation
coverage, allowed interaction heights and the evidence needed. Use the selected
parts of [the motion contract](templates/motion-contract.example.json); example
values are a starting experiment, not universal settings or an asset inspection.
For a standalone animation, scope the brief to action, rig, timing, contacts,
camera and destination. Add controller and traversal work when the action
depends on gameplay input or collision.

Distinguish free locomotion, aiming/strafe, crouch, air/landing, committed
traversal, interaction and incapacitation when relevant. Give each state one
owner for body translation and rotation, a collision policy, entry conditions,
exit/interrupt rules and an animation handoff. Scale the state set to the game.

## Load the relevant production phase

| Need | Guidance |
|---|---|
| Model anatomy, deformation, source rig, export, retargeting and clip coverage | [Model, rig and clips](references/model-rig-and-clips.md) |
| Animate from video, run a capture worker or clean up captured motion | [Video motion capture for games](references/video-motion-capture.md) |
| Input, camera, locomotion, root motion, motion matching, IK, traversal and handoffs | [Locomotion and traversal](references/locomotion-and-traversal.md) |
| Godot implementation, source inspection tools and acceptance fixtures | [Godot implementation and evaluation](references/godot-implementation.md) |

For original modeling, use actual available Blender/MCP or DCC tools. Keep the
editable model/control rig, actions and export recipe. Verify the worker, file
paths and tool schema before operations; missing tools do not imply installation
or license acceptance. The `game-pipeline-builder` skill has optional Blender/MCP
and guarded worker guidance. `visualforge` supplies art direction and real target
capture review; neither is required for a simple motion diagnosis.

## Build one representative movement slice

For controllable movement and traversal work, begin with a calibrated rig and
a small playable test space containing the surfaces needed by the brief.
Establish acceleration, stopping, turning, camera-relative analog input,
collision, slope behavior and jump/landing before
expanding the motion library. Use proxy geometry to isolate mechanics and label
it as a proxy. Add the actual exported character early enough to expose stride,
proportion, rest-pose and contact problems.

Choose a blend/state baseline or an existing proven motion system. Add starts,
stops, pivots and directional coverage where play exposes a gap. Consider motion
matching when animation coverage, trajectory/pose data, search cost and debugging
support justify it. Extracted root motion is displacement, not free permission
to move through collision. Resolve it once through the selected movement owner.

For traversal, validate approach, reach, obstacle dimensions, swept body path and
landing/head clearance before committing. Store surface-relative anchors for
moving targets, bound warping to supported clips, and handle blocked targets or
interruptions. Animation or IK cannot make an invalid destination safe.

## Evaluate the actual integration

For a standalone clip, review baked playback on the imported rig at the
target camera. Add input and movement checks when the brief includes playable motion.

Inspect the exported model under locomotion and extreme required poses, including
blends and at least several gait loops. Check foot sliding, knee/elbow behavior,
capsule/mesh separation, root-motion drift and contact release. Exercise rapid
reversals, slopes, stairs, ledge boundaries, collisions, moving surfaces and camera
occlusion according to scope. Use keyboard and actual gamepad/device input for
claims about those controls. Headless input injection proves a fixture path only.

Record input-to-motion latency, speed/stop distance, turn response and contact
error against the brief. Compare matched captures at target scale and frame
rates. Metrics explain defects; they do not replace visual review or player feel.
Automatic rig inventories do not approve deformation, retargeting or animation.

Honor current host permissions and suspension markers for every DCC/engine job.
Serialize heavy workers, isolate synthetic profiles, enforce finite timeouts and
close owned processes. Keep JAL-NEWLEGO suspended in the current workspace; use
the approved off-host runner. A new skill or preset does not authorize a launch.

Deliver the requested design or implementation with editable sources, skeleton
and clip contracts, controller/animation interfaces, test-space inputs, exact
receipts and unresolved gates. Separate static inventory, import, mechanical
fixtures, animated/rendered review, target-device input and human feel. A request
for advice does not authorize rebuilding the game, acquiring assets or publishing.

## Replay verification

For playable motion, use deterministic replay with a fixed clock and recorded input. Compare three launches for contact events, lock state and final transform within a stated tolerance. Inspect rendered motion separately.

## Video motion review

During steering reviews, measure maximum adjacent pose change, position overshoot and time to settle after a reversal. Record the camera separately. Exercise an interrupted turn then reset every stateful filter, pose and camera offset. Choose thresholds from the game's movement scale and actual input timing. Ship bank limits are not general humanoid animation targets.

## Pier 07 integration checks

For a compact procedural rig, test two known motion inputs against one joint map. Compare exported joint names and rotation channel data, then check bone count and clip names in the imported scene. Inspect actual playback for sliding or detached parts. State the supported axes and skeleton. See the Pier 07 courier and assets_check.py in game-pipeline-builder.
