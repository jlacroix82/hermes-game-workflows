# Godot implementation and evaluation

These implementation notes complement the modeling and movement references.
Use the project's pinned engine and existing controller before introducing a new
one. Current source examples target Godot 4; API availability, renderer, physics
backend and target exports remain project-specific.

## Movement, visual model and camera

A useful starting hierarchy is a `CharacterBody3D` with a capsule, an independent
visual-model child, an animation graph and a camera rig. Keep the model import
and animation sources replaceable beneath that visual adapter. The capsule
owns collision; skeleton hips, visual facing and camera pitch are distinct.
Godot's [CharacterBody3D](https://docs.godotengine.org/en/stable/classes/class_characterbody3d.html)
provides script-driven movement, slope/wall handling and moving-platform support.
It does not implement parkour, automatic stair stepping or an animation library.

The optional [reference motor](../assets/godot/reference_motor_3d.gd) is a small
code-driven baseline. Copy it into an owned project or adapt the existing motor;
do not attach two motors to the same character. It takes:

    set_intent(movement: Vector2, camera_forward: Vector3,
               jump_pressed: bool = false, sprint: bool = false,
               strafe: bool = false)

`movement.y < 0` means forward, matching `Input.get_vector(left, right, forward,
back)`. Supply `-camera.global_basis.z` as the world camera heading. It preserves
analog magnitude, limits diagonal speed, projects the camera heading onto the
ground plane, and retains the last heading when looking nearly vertically.
Godot's [input-vector function](https://docs.godotengine.org/en/stable/classes/class_input.html#class-input-method-get-vector)
has circular dead-zone handling; actual action names and dead zones belong to
the project. Pass a false jump value between distinct press events.

The body advances once in `_physics_process`. `velocity` is meters per second;
`move_and_slide()` already uses the physics timestep. The example adds bounded
acceleration, braking, air steering, gravity, jump buffering and coyote time.
Its optional visual yaw adapter distinguishes a model facing +Z from a camera
facing -Z. The contract's values are example tuning, not a finished movement
style. The script does not create a camera, poll devices, animate a skeleton,
step stairs, traverse, warp, perform IK, network or ragdoll.

`motion_snapshot()` separates requested movement from actual collision-resolved
travel. For animation on moving platforms, use floor-relative motion rather
than interpreting platform transport as a walking gait. Project the appropriate
velocity into the character's locomotion basis before driving directional blends.
Inspect climbing slopes and external pushes too; world speed alone does not
establish which clip/contact phase is appropriate.

For camera occlusion, use a shape-aware
[SpringArm3D](https://docs.godotengine.org/en/stable/tutorials/3d/spring_arm.html)
or the existing project camera solver. Exclude the player's collider, choose
collision layers deliberately, test thin walls/near-plane clipping, and provide
pitch limits, sensitivity/inversion, shoulder/facing modes and comfort settings.

## Animation and root motion

Keep gameplay state and animation evaluation separate. An `AnimationTree` can
blend and transition imported `AnimationPlayer` clips; update per-character
parameters rather than changing shared animation resources. Select an animation
callback mode/order compatible with the motor's physics update. Root-motion
position is a displacement for a sampled interval. Convert it from the declared
root/model basis to the character's movement basis, resolve collisions once and
avoid applying both the skeleton's uncancelled root and the motor translation.
Track requested versus actual displacement, especially when blocked. For blended
rotation deltas, use the engine's quaternion/basis facilities and the actual
root-motion reference orientation rather than guessed Euler component sums.
[Godot AnimationTree and root motion](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html#root-motion)

Godot supplies the animation/movement building blocks. Epic's motion-matching
and warping tools are references for concepts; they are not native Godot APIs
to invent in GDScript. Select a verified compatible addon or implement a scoped
system only when needed. Validate any new IK/modifier class against the installed
engine before using it. Match the imported rest pose and root track first.

## Inspect a trusted imported character

The optional [character inspector](../scripts/inspect_character.py) inventories
an already imported scene through the pipeline skill's guarded headless runner:

    python scripts/inspect_character.py --project ABSOLUTE_PROJECT_COPY \
      --scene res://characters/Actor.tscn --godot-tools ABSOLUTE_GODOT_TOOLS_DIR \
      --trusted-project

Resolve the actual `game-pipeline-builder` skill directory with native skill
discovery; its `scripts/godot` directory supplies `_godotx.py`. Select the approved
runner configuration described by its `references/godot-tools.md`. This is an
explicit companion dependency for this optional inspector, not a requirement
for character design or an instruction to install missing tools. The inspector
does not run an import. Use the project's authorized import path first for GLB.

It loads and instantiates trusted resources and reports skeleton hierarchy/rest
transforms (including full rest-basis columns), clip metadata and local mesh bounds/bind counts, with engine identity and
retained logs. Initialization can execute code; this is not a sandbox. Local
mesh-resource bounds do not establish world height, posed bounds or reach.
No skin-weight, deformation, playback, contact, visual or retargeting acceptance
is inferred. Limits and incomplete/failed inventories remain explicit.

For an isolated mechanics check, copy the reference motor and
[motor fixture](../assets/godot/motor_fixture.gd) into a fresh project. The fixture
expects `res://reference_motor_3d.gd` and accepts `60` or `120` as a user argument;
it makes its own capsule/floor/wall course, reports named assertions and exits.
Run it only through the approved guarded script runner, with an external timeout.
The [synthetic character fixture](../assets/godot/make_character_fixture.gd)
creates an original four-bone rigid primitive with two arbitrary test animations
for inspector qualification. Its optional `--glb` performs an export/parse
roundtrip. It is a diagnostic proxy, not a deforming humanoid or animation pack.

## A proportionate acceptance course

Use the parts needed by the actual brief, with a fixed case budget and private
synthetic data. Record source/import identities, physics tick rate and backend,
render frame rate, inputs, camera, character dimensions and model/clip revisions.

| Layer | Observe | Useful negative case |
|---|---|---|
| Source/import | Skeleton map/rest, root ownership, clip names/duration/loops, dimensions | Missing or wrongly mapped bone, wrong scale/root track |
| Mechanics | Analog/diagonal response, acceleration/braking, camera-relative direction, collisions, jump/landing | Wall, ceiling, invalid landing, consumed coyote/buffer window |
| Animation/contact | Starts/stops/pivots, root drift, feet/hands, pose/velocity loop seams | Speed mismatch, interruption, unsupported warp envelope |
| Environment | Slopes, stair policy, ledges, moving platforms, narrow clearances | Target moves/is destroyed, blocked body sweep or headroom |
| Camera/device | Collision, framing, aim/strafe, actual keyboard/gamepad/device input | Near-vertical view, occlusion, rapid reversal, focus loss |
| Delivery | Exact imported/exported package and reload, original sources and receipts | Missing dependency or changed asset/recipe identity |

Evaluate matching simulated time at several physics ticks and real render rates;
they are separate variables. The included motor can be checked headlessly for
mechanics. That does not render frames or establish input latency, camera comfort,
deformation, motion quality or human enjoyment. Finish those gates with actual
animated target captures and play sessions when authorized. Do not relabel a
procedural capsule/synthetic skeleton as an authored production character.
