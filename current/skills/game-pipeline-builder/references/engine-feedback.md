# Engine feedback adapter contract

Read when implementing or repairing automated engine interaction. This is a portable capability contract, not an installed runner, command syntax or recommendation to install a particular plugin. Use the project's existing test CLI, fixture, inspector bridge or editor API when adequate; add a dependency only within the user's scope and after checking engine-version compatibility, maintenance and permissions.

## Discover the real surface

Record the adapter and engine versions, connection boundary, supported targets and actual commands/API calls. Map capabilities to concrete evidence or mark them unavailable.

Verify uncertain engine methods against the pinned version's primary API documentation or scoped read-only reflection, including the actual class, static/instance form and signature. Do not infer a filesystem helper or license-attribution method from its name or a neighboring class. Reflection such as a ClassDB method query can establish availability; it does not establish that the method was used correctly. Reading documentation or writing a probe grants no engine-launch permission: execute reflection only through an already authorized, bounded runner. Prefer bounded, structured state queries to screenshots for rules assertions; retain real runtime captures for visual acceptance. A screenshot of the editor cannot substitute for a captured game viewport.

| Capability | Contract and acceptance evidence |
|---|---|
| Observe | Identify the running build/source state, session, scene and relevant node/state values. A response from a previous session must not satisfy this run. |
| Wait until ready | Use a project-defined signal or condition with a deadline, such as the intended scene and enabled controls. A fixed delay may aid capture timing but does not establish readiness. |
| Act | Deliver input through the same input/action path as the player where possible; verify focus/target and subsequent state. Direct state mutation may arrange a labeled fixture, but cannot prove the player's interaction works. |
| Wait/assert | Evaluate a named condition over actual runtime state, with bounded polling or signals, useful expected/observed values and failure propagation. Completion of a click call does not mean the game accepted it. |
| Capture | Capture the intended runtime viewport after the named state is reached. Record scene, build, profile, locale, viewport/display settings and capture timing. Handle unavailable graphics as pending. |
| Diagnose | Collect startup/import/runtime errors and logs for this session, including asynchronous failures after an action. Define which diagnostics fail the check rather than trusting exit code alone. |
| Write/read back | After an authorized property/resource edit, read the effective engine value, not just the file written. Trigger the project's supported reload/reimport path and verify a resource-specific visual or state change. |
| Restart/persist | When save or settings behavior matters, make a real change through gameplay, stop normally, reopen with the same isolated profile and assert the recovered state. A fresh profile or in-memory reload cannot prove persistence. |

Use semantic controls or stable test identifiers where available. Keep a coordinate-based fallback tied to the tested viewport and target bounds; do not silently reuse coordinates after a layout change. Make any privileged evaluation/property-write capability explicit and narrowly used. The adapter must not widen filesystem access, expose an unauthenticated remote-control port or override the host's launch policy.

Engine-dispatched input can verify the game's input path, including press/release, held-key echoes and focused-control handling. Label that evidence accurately: synthetic engine events do not verify physical keyboard, mouse, controller or touch hardware, OS focus or device drivers. Retain the relevant physical-device gate separately.

## One acceptance trace

For a representative journey, retain: source/package identity, adapter version, isolated initial state, ready condition, ordered input actions, expected/observed assertions, runtime capture references, diagnostic results and final process/session status. Use existing fixtures and the game's semantic actions. An abbreviated illustrative trace is **observe scene -> wait for enabled control -> send player action -> wait for result -> assert state -> capture viewport -> inspect errors**; substitute actual project calls before advertising it as executable.

The engine adapter supplies observations and interactions. The outer runner/coordinator still owns launch authorization, private profiles, process trees, deadlines and cleanup. If an adapter injects an autoload, rewrites project settings or creates test resources, identify those owned changes and restore only what it owns without overwriting concurrent/manual edits. Keep a pre-run snapshot or hash for the relevant settings. A bridge disconnect must not leave a game process running indefinitely.

For a platform wrapper or injected bridge, preserve the original project and hash all original gameplay, view and persistence sources before and after staging. List added adapters and changed settings separately. Claim unchanged gameplay sources only for compared files; wrapper input, lifecycle handling or a read-only HUD are still authored platform changes with their own tests. Keep both the staged source identity and exported payload identity in the acceptance record.

Source-project interaction and exact-package acceptance remain separate. If the bridge works only in the editor, label that limitation and use an appropriate exported-game fixture for package verification. Never claim device/store acceptance from a desktop editor session.

Verify the pinned full/editor engine and export templates separately: command-line project, scene or script path overrides supported by the full engine may be disabled in a template. Full-engine tests against an exact exported PCK verify that content through the full engine; they do not verify the exported template's ordinary entry path. Keep those tests, actual template startup and normal shutdown, and native player journeys as separate gates. Run the real payload from an isolated working directory containing only its declared package files, recording binary/PCK identities so a neighboring source project cannot silently supply a dependency.

## Failure probes for a newly implemented path

Choose probes that exercise the implemented surface; record unsupported probes as pending. Run them only within the existing execution permissions and bounds.

| Probe | Required observation |
|---|---|
| Deliberately false assertion | The scenario and overall run fail with the actual observed value; a tool success response cannot mask the failed condition. |
| Wrong scene / never-ready condition | A deadline expires with scene/state evidence, without continuing input into an unknown screen. |
| Stale resource | Change a known fixture value or visible resource marker, perform the supported reload/import, and verify the new effective value/capture. Also check restart when hot reload is unsupported; document that boundary. |
| Invalid resource/import/UID reference | In an owned throwaway fixture, introduce a representative broken reference. Import/startup diagnostics reject it with a useful location; no previous cached asset is reported as a fresh pass. |
| Interruption / bridge disconnect | Cancel or time out an owned run. Verify owned descendants exit, temporary injections/settings are recovered and prior outputs/manual files survive. Preserve interrupted diagnostics. |
| Restart persistence | A normal stop/start with the same private profile retains the intended save/settings value; a deliberately different profile remains isolated. |

Do not corrupt the production project to create a negative fixture or relabel a failed probe after adapting it. Preserve before/after identities and explain fixture changes. Add a small maintained regression scenario only for a demonstrated or material risk; do not build a universal automation framework for a single asset correction.
