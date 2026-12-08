# Milestone validation and continuity

Read for behavior/presentation validation, evidence delivery and session continuity. These instructions were moved from the skill entrypoint; load this phase only when relevant.

### 5. Validate the changed behavior

Run checks appropriate to the change. Read failures before changing production code: distinguish a game defect, stale fixture, environment failure and an unsupported capability. Correct obsolete test assumptions without removing the behavior or preservation gates they were meant to protect.

For Godot compiler, whole-save ownership, pre-ready API/configuration, mixed pointer-input or rendered-layout failures, use [references/godot-diagnostic-replay.md](godot-diagnostic-replay.md). For restricted author-context delivery or repair-scope/contract ambiguity, use [references/agent-feedback-and-evals.md](agent-feedback-and-evals.md). These routes preserve separate source, actual input and rendered-view gates.

Use isolated profiles and staged projects when tests can modify saves or settings. Honor the repository's current graphics policy, explicit permissions and suspension markers. A minimized or offscreen GPU window is still a graphical run; headless execution still consumes resources. Bound automated runs and clean up only owned processes.

Once relevant checks pass, broaden or repeat them only when new changes, failures or unresolved concerns justify it. A broad request for full regression requires a coverage matrix and explicit skips; one successful import or font test is not a full-game regression.

For randomized or stateful systems, define invariants and keep the seed, initial state, rules/build identity and action sequence for failures. Use risk-based combination/sequence coverage and report its limits. Automated fixtures and agent self-play find defects; they do not prove unfamiliar-player understanding, pacing, fairness or enjoyment.

Use actual captures for visual changes and audition playable audio for sound changes when the tools allow it. If visual/audio/device inspection is unavailable, state the limit and provide the artifact that needs review. Do not invent a perceptual result from a filename or static assertion.

When changing the workflow or agent tooling itself, use the feedback guide's small held-out behavioral trial. Skill-format validation and one successful game task do not establish a generally reliable Godot workflow.

For ongoing refinement, close the feedback guide's evidence-to-lesson loop after a meaningful player-flow failure or acceptance result. Promote a supported, reusable lesson into the narrowest guide and its relevant regression; retain project-specific tuning in the project. Continuing improvement means bounded work within the active request, not an unattended scheduler or an endless retry loop.

### 6. Deliver the result and preserve continuity

Provide the changed behavior, a usable preview/build when requested, validation performed and material remaining gates. Update the existing design/defect/release record when the change alters an ongoing decision or delivered behavior.

Maintain distinct labels:

- **Source-ready:** implemented in the working project, with completed checks identified and unrun engine/device checks explicitly pending. An unlaunched prototype is not a verified playable build.
- **Package-verified:** the actual distributed artifact and startup were checked.
- **Device/store-accepted:** the signed installed build and real provider behavior were checked.

Do not imply a newer source change is already in an older download. Preserve older packages, original assets, source freezes, failed-attempt receipts and recovery archives needed to reproduce decisions. Avoid deleting ignored output merely because it is untracked.

## Pitfalls

- A feature list does not establish a fun core decision or a distinctive game.
- A universal pixel grid, font or art conversion can destroy an approved visual direction. Project-specific presentation choices belong in that project.
- Shrinking portraits or reading text until a new font fits can hide a layout regression.
- Lossless optimization must not discard lifetime facts, unknown save fields, original media or recovery branches to produce a smaller number.
- Mocked cloud callbacks do not prove another device received a save. A compiled SDK bridge is not store certification.
- A delivered log event is not proof of native crash capture or readable symbols. Track runtime code, provider configuration and release-service operations separately.
- New content and extra platforms increase verification/support work; add them to solve an approved need rather than filling a roadmap.

## Verification

Before declaring completion, check that:

1. The delivered result matches this request and the owner's latest choices.
2. Preservation requirements have relevant evidence, especially for saves and existing player progress.
3. Visual/audio claims come from actual inspection or are clearly identified as pending.
4. Test evidence identifies the source/package and its scope; failures, adaptations and capability skips remain accurate.
5. The user can reach the promised artifact, and any required accounts/devices/decisions are named precisely.
6. For whole-game/milestone acceptance, high-impact defects and declared player-quality gates have an explicit disposition; human or device evidence still pending is not presented as passed.

For a project handoff or work spanning sessions, use [references/project-handoff.md](project-handoff.md) to preserve the actual project's decisions and evidence. A historical snapshot cannot override its current instructions or establish today's acceptance.
