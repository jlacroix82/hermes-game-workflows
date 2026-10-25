# Triad Lab

A deliberately small, original, code-only Godot 4 example. It contains no
third-party artwork, private project history, plugins, network requests or
store integrations. It demonstrates three rules experiments sharing a lifetime
record and explicit title/playing/paused/won/lost transitions.

Open `project.godot` in a compatible Godot 4 editor and run the scene when local
graphics are authorized. The interface tells you each mode's controls. This is
an evaluation example, not a marketed game or a commercial-quality art sample.
The action mode is a small contact-event/input exercise, not an autonomous
combat or difficulty benchmark. The management chart is deliberately schematic.

During play, puzzle/action arrows and the action's Space/P controls are routed
before focused GUI buttons. Tab/Shift-Tab still selects buttons and Enter
activates the focused button. On title/paused/result screens, ordinary GUI
navigation keeps priority. Releasing movement, pausing or switching focus clears
held motion; resuming does not restore a previously held direction.
The live progress label shows puzzle moves, action collection/time or the
management contract/day. Buttons are disabled when their action is unavailable
in the current mode/phase; paused action offers **Resume action**.

## Live input gate

The headless rules driver does not test scene focus or GUI event routing. A
native scene check must separately exercise these ordinary-input paths:

1. Click **Begin / Retry** in puzzle mode, then click the enabled **Reset puzzle**
   button to retain GUI focus during play. Press Right twice; both pieces reach
   the green goals instead of changing GUI focus.
2. In action mode, click **Begin / Retry**, press/release Right and confirm the
   marker moves then stops. At the center, three Space presses must advance the
   live counter 1/3, 2/3, 3/3 and complete without adding extra runs.
3. Hold a direction, pause, release while paused, then resume explicitly. Motion
   stays stopped until a fresh direction press. Repeat with application focus
   loss, including loss while already paused; returning never auto-resumes.
4. Use Tab/Shift-Tab and Enter to operate mode/action buttons. On title/paused
   screens, arrows still navigate GUI focus. Enter must not be intercepted as a
   new-game command before the focused button handles it.

Retain the exact source identity, input/capture evidence and runtime diagnostics.
This checklist is a required test plan for the interface claim, not a statement
that a native graphical run has already passed.

The live UI and headless evaluator both call `rules.gd`. The optional headless
gate runs six fixed game cases, actual disk save/reload, and recovery from a
synthetic torn final journal line. The evaluator does not open this scene.
The journal preserves old lines and unknown fields. Production use needs a
bounded compaction/backup policy, corrupt-known-field migration, sync conflicts
and target-device tests; this example does not claim those are complete.

The independent Python protocol reference lives in `evals/reference_candidate.py`.
It is intentionally separate from the protected expected assertions: matching
two implementations alone would not establish correctness. See
`../../docs/evaluations.md` for the no-engine quick demo, mutation checks,
candidate protocol and explicit optional Godot gate.
