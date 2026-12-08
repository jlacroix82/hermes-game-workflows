# Locomotion and traversal design

This reference translates public animation and character-control techniques into implementation decisions. Assassin's Creed and GTA may describe desired qualities such as weight, continuity and responsive steering; their names do not establish which algorithms or proprietary code a project uses. Vendor facts below link to primary sources. **Recommended defaults** are design proposals to tune and measure, not vendor guarantees. Verify APIs against the project's installed engine version; the documentation links can advance over time.

## Give movement one owner

Godot's `CharacterBody3D` is a script-controlled body with wall and slope handling. Extracted `AnimationTree` root-motion deltas can feed character movement through collision-aware functions. Root motion therefore does not require moving the visible skeleton independently of its collider. [CharacterBody3D](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html), [root motion](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html#root-motion)

**Recommended default:** let a motor own collision, grounding, gravity and the final transform. Let an animation controller request displacement or facing, with an explicit authority policy per state: code-driven locomotion, animation-driven committed action, or physics-driven ragdoll. Record which system supplies horizontal movement, vertical movement and rotation independently. Convert root-motion deltas to the motor's coordinate space and timestep deliberately; avoid double-applying root translation and ordinary velocity.

Give each state entry conditions, permitted steering, interruption rules, exit velocity and a safe fallback. Update animation from the motor's resulting speed and grounding, alongside desired input. A blocked character should not continue visually sprinting because input remains held. Preserve a clear distinction between physical velocity and visual mesh offsets.

## Input and camera form part of the controller

`Input.get_vector()` limits vector magnitude and applies a circular dead zone, supporting analog movement without faster diagonals. Godot's spring arm sweeps a shape and retracts its camera around geometry; the documentation discourages its ray-only fallback for camera collision. [Input](https://docs.godotengine.org/en/stable/classes/class_input.html#class-input-method-get-vector), [spring-arm camera](https://docs.godotengine.org/en/stable/tutorials/3d/spring_arm.html)

**Recommended defaults:** preserve stick magnitude, project camera-relative intent onto the movement plane, and separate travel-facing from strafe/aim-facing. Tune acceleration, braking, reversal and turn response independently. Expose sensitivity, invert-Y and pitch limits. Keep camera yaw separate from body rotation; avoid forcing the body to follow every camera adjustment. Use bounded camera smoothing and collision recovery, and test whether the avatar or destination becomes obscured in corners, stairs and tight interiors. Buffer short action presses only within a documented time window and clear stale buffered actions on interruption or UI capture.

## Choose animation complexity from available coverage

Godot `AnimationTree` provides blend spaces, nested state machines, filtered layers and immediate, synchronized or end-of-animation transitions. Its animation-node resources can be shared, so runtime controls should normally use per-instance tree parameters. [AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html)

**Recommended baseline:** blend speed and local direction within locomotion; use explicit states for starts, stops, pivots, airborne motion and committed actions. Plan contact-compatible transitions and upper-body layers. A short transition can still pop; a long transition can hide response. Inspect both pose continuity and the time until intended movement begins.

Motion matching selects animation poses from a database using query features such as pose and trajectory. Epic's sample combines it with capsule-driven movement, while explicitly describing its traversal gameplay as a simple animation example. The technique still depends on suitable animation coverage: Epic warns that query weights cannot reliably compensate for a movement model whose speeds differ from its data. [Motion Matching](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine), [Game Animation Sample](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine)

**Recommendation:** adopt motion matching when data, tooling and profiling support it. Compare it with a strong blend-space baseline before accepting added memory, preprocessing and search costs. Keep gameplay eligibility separate from pose selection.

## Detect a traversable action before playing it

`ShapeCast3D` sweeps a volume and can test immediate overlaps, at greater cost than a ray. Motion warping adjusts root motion within authored windows toward named targets; Epic's mantle example aligns a window with hand contact. These are detection and alignment building blocks, not a complete traversal policy. [ShapeCast3D](https://docs.godotengine.org/en/stable/classes/class_shapecast3d.html), [Motion Warping](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-warping-in-unreal-engine)

**Recommended sequence:** filter candidates by input intent and approach direction; measure obstacle height/depth and surface normals; then check takeoff, whole-body passage, headroom and destination support with the actual collision dimensions. Reject obstructed landings. Select a clip whose supported height, distance and entry-speed envelope covers the result. Visualize probes and rejection reasons.

Represent a committed interaction with an action ID, source object, contact anchors, destination, allowed warp range and cancellation policy. Store anchors relative to moving objects and refresh their world transforms. Revalidate clearance and object validity during the action. If an anchor disappears, motion exceeds limits or clearance closes, transition to a defined fall, stop or recovery state. Release IK contacts, restore collision rules and consume or discard buffered input explicitly. Never teleport to an occupied endpoint merely to finish an animation.

## Respect phase and contact limits

Orientation and stride warping can adapt facing and stride to movement. Ubisoft's Assassin's Creed foot-IK presentation describes predictive solving to preserve authored detail and avoid undesirable reactive motion. [Pose Warping](https://dev.epicgames.com/documentation/en-us/unreal-engine/pose-warping-in-unreal-engine), [Ubisoft foot IK](https://gdcvault.com/play/1023316/Fitting-the-World-A-Biomechanical)

**Recommended defaults:** annotate foot/hand contact phases; align comparable phases when transitioning; blend contact weights rather than snapping targets. Bound reach, pelvis correction, stride scaling and orientation twist. Release contacts during flight, invalid support, teleport or ragdoll. Maintain support-relative anchors on moving surfaces. IK should correct residual placement; excessive corrections indicate unsuitable animation, motor speed or traversal geometry.

## Death and ragdoll are authority transitions

Godot supports whole or partial physical-bone simulation and warns that character-capsule collisions can interfere with ragdolls. Simulated bones incur cost and require appropriate joint limits. [Godot ragdoll system](https://docs.godotengine.org/en/stable/tutorials/physics/ragdoll_system.html)

**Recommended handoff:** stop motor/action ownership, release contact constraints, initialize physics from the current pose, transfer appropriate motion, and deliberately configure capsule/bone collision. Death should suppress further traversal and input. Recovery requires a supported pose, clear space for the capsule and get-up motion, and a controlled handoff back to the motor. Test repeated death, interruption during traversal, slopes and moving supports.

## Measure acceptance

Set project-specific thresholds before testing. Record input-to-motion latency in milliseconds; stopping distance and planted-contact drift in meters; transition discontinuity in position/angle; traversal false accepts/rejects; capsule penetration; and camera occlusion/recovery. Report animation, physics and probe CPU time plus memory and frame-time percentiles.

Use an obstacle matrix covering starts, reversals, slopes, stairs, edges, low ceilings, moving supports, blocked destinations and interrupted actions. Exercise keyboard and analog input at several frame rates. Preserve source/asset versions, tuning, captures and failed cases. Static design review establishes no runtime acceptance; execute only on an authorized runner under the project's launch policy.
