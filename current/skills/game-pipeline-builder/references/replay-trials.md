# Replay trials

For agent repairs, freeze engine build, content hash, starting save, seed,
input map, frame clock and the expected state changes. Preserve the failing
trace. Rerun a minimal failing sequence before broadening coverage.

* Record one plain line per tick with TRACE, zero-based index and stable
  state fields separated by spaces. Include visible effects and hidden
  state such as control locks. Assert expected transitions in the game
  fixture so identical no-ops fail. On x213 a start signal followed by
  mapped mouse presses and releases at 12/13 and 44/45 worked on process
  frames at fixed 60 Hz. The earlier physics-frame assertion missed the
  transition. Match the clock to the actual consumer, including pause.
* Compare independent launches with
  `python scripts/check_trace.py 90 first.log second.log third.log`.
  Check process status and stderr separately. On mismatch, preserve the
  first divergent input and both states. Pixel and human review remain
  separate. Only parallelize isolated profiles on authorized hosts.
* For scatter, scope and restore every RNG. Reserve the full footprint,
  check bounds, clearance, occupancy and reachability. Cap retries and
  fail on underfill. Compare matched seed sets with unconstrained placement.
* For tile solvers, test zero options explicitly and counts around 63/64/65
  and 127/128/129. A full final word needs an all-ones mask. Cross-check
  enumeration, count, empty, entropy, adjacency and rollback. Local edge
  consistency alone cannot establish that a level is playable.
* For native voxels, pin the binding revision with the extension, inspect
  architecture selectors and test cold editor import, warm import, headless
  runtime, packaged runtime and shutdown separately. Modify and restore a
  known field and compare triangle count and geometry digest. Preserve any
  abort even if later runs succeed.
  On x213, Godot 4.8 with voxel 5c13111 and godot-cpp b4ce22a aborted
  three fresh imports after scanning. In three disposable copies, staging
  only the previously discovered .godot/extension_list.cfg before first
  import gave clean exits. The file contained exactly
  `res://addons/zylann.voxel/voxel.gdextension`. Treat this as a version-specific
  diagnostic. Keep the true cold test, validate the library path and
  architecture first, and never replace an existing project's extension list.
* For CI, match templates to the engine and verify the runner architecture.
  Build twice from the same inputs, compare executable and payload separately,
  boot each copy with isolated saves and scan logs even on zero exit. Inspect
  ownership of instantiated nodes kept outside the scene tree. Local recipe
  tests cannot certify a hosted job or deployment.
