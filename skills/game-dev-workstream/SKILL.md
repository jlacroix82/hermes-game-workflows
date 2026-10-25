---
name: game-dev-workstream
description: Develop and verify games through repeatable milestones.
metadata:
  version: "1.9.0"
  category: "games"
  tags: "games, development, production, quality"
---
# Game development workstream

Turn a game-development request into a playable, reviewable result with evidence appropriate to the change. Support existing projects and new games; keep the requested scope instead of restarting the whole production pipeline for each fix.

## When to Use

- Develop or assess a game concept, prototype, mechanic, production milestone or release.
- Improve game artwork, UI, typography, audio, animation, accessibility or performance.
- Fix gameplay, persistence, progression or platform integration problems.
- Prepare game testing, a private beta, a release candidate or a launch handoff.
- Plan feasible production, localization, marketing handoffs, submission readiness or ongoing support.
- For an explanation or evaluation request, deliver that explanation or evaluation; do not infer permission to implement, install or publish.

## Prerequisites

Use the tools actually enabled in Hermes. Use `search_files` and `read_file` to inspect the project, `patch` or `write_file` for authorized edits, and `terminal` for the project's verified commands. Use web, browser, vision, media or delegation tools only when available and useful. A missing image/audio generator does not prevent source inspection or implementation with existing assets.

Locate the active repository, engine/version, project entry point, target platforms and local execution policy. Preserve the current engine and established tools unless changing them is part of the task. Planning does not require a local engine; exported, device and store acceptance require their actual runtimes.

When the user selects a local development model, read [references/local-model-development.md](references/local-model-development.md). Verify the actual inference route, served context and model/tool capability separately from the Hermes host and render worker; keep the selected routing and bounded phase evidence explicit.

For asset work, discover the configured Blender MCP bridge and relevant local editors/converters rather than approximating an available production tool. Query the real MCP schemas, observe the current document, perform the authorized operation in owned staging, then read back effective properties and outputs. Keep the LLM/controller host separate from the application/render worker and its filesystem. Use `game-pipeline-builder`'s local-tools procedure when available; this skill still works independently through the project's verified tools. Missing tools are a concrete capability gap, not permission to claim a rendered result.

When implementation needs a missing selected tool, reuse the project's dependency setup or the optional pipeline skill's first-use setup route. Inspect a read-only plan first, then perform only the authorized, isolated installation needed for the task. Preserve existing environments and application profiles. Installing a bridge library does not establish dependencies inside the application's own interpreter or accept its actual asset operation.

## Procedure

### 1. Establish the current milestone

Read project instructions, current design decisions, recent defects and the latest relevant verification evidence. Check the working tree before editing. Separate implemented source, packaged builds and real device/store acceptance.

Identify the requested outcome, what must remain intact, unresolved decisions and the smallest useful acceptance gate. Ask only for missing information that changes the work materially; continue independent work while waiting. Do not require approval already granted in the conversation.

Separate approved intent from descriptions of the current implementation. Reference the owner's decisions and acceptance criteria before editing; do not rewrite them to make an implementation or failing test appear correct. Record deliberate design changes separately, including their authorization.

Use the project's existing roadmap or tracker. When a durable workstream record is missing and the task spans sessions, adapt [templates/workstream.md](templates/workstream.md) in the repository's established documentation location. Do not create a second competing tracker.

### 2. Select the relevant workstream

Load only the guide needed for the current work. This skill owns execution, integration and evidence; the guides supply task-specific decision rules.

| Workstream | Guide | Reviewable result |
|---|---|---|
| Concept, core loop, prototype and balance | [references/design.md](references/design.md) | Distinct player decision, playable experiment and observed tradeoffs |
| Artwork, UI, typography, audio and animation | [references/presentation.md](references/presentation.md) | In-game examples, asset provenance and readable, coherent presentation |
| Gameplay code, saves, statistics and platform services | [references/reliability-platforms.md](references/reliability-platforms.md) | Bounded behavior, preserved progress and honest service status |
| Regression, performance, builds, beta and launch | [references/validation-release.md](references/validation-release.md) | Verified artifact, scoped evidence and actionable next gates |
| Whole-game quality, player feel and release confidence | [references/player-quality.md](references/player-quality.md) | Impact-ranked findings, complete player journeys and explicit evidence gates |
| Embedded diagnostics, store SDKs and service/release tooling | [references/services-integration.md](references/services-integration.md) | Real capability coverage, provider/account setup and target-specific acceptance |
| Feasibility, milestone scope and content throughput | [references/production-planning.md](references/production-planning.md) | Representative production evidence, dependencies, risks and viable scope |
| Localization production | [references/localization.md](references/localization.md) | Versioned strings, locale/surface coverage and actual linguistic/layout acceptance |
| Publishing, rights, demo and release operations | [references/publishing-operations.md](references/publishing-operations.md) | Evidence-backed submission/rights matrix and an executable launch handoff |
| Support, recovery and project transfer | [references/support-handoff.md](references/support-handoff.md) | Owned report-to-fix path, restore evidence and usable project custody |
| Engine feedback, agent handoffs and workflow evaluation | [references/agent-feedback-and-evals.md](references/agent-feedback-and-evals.md) | Observed runtime behavior, bounded collaboration and comparable behavioral evidence |
| Phone controls and playable browser ports | [references/mobile-web.md](references/mobile-web.md) | Actual game input, readable mobile presentation, browser persistence and scoped device evidence |

A feature may cross workstreams. Choose their order from dependencies: establish behavior, create a representative result, integrate it, then verify it. Start marketing preparation once the hook and representative presentation are credible; do not wait for every feature to be finished.

For a full workflow audit, assess concept/market evidence, feasible scope, content production, gameplay/quality, localization, rights/submission, marketing assets, services, release operations and maintenance. Record current coverage, concrete gap, impact, implementation scope and acceptance; adapt [templates/lifecycle-audit.md](templates/lifecycle-audit.md) if the current tracker lacks that record. Use the available `game-launch-marketing` skill for substantial marketing asset/campaign production; if absent, still prepare the product/claims brief, required asset inventory and publishing handoff without pretending detailed media production is complete. No other skill is a mandatory dependency.

Identify feature-triggered work beyond this baseline: multiplayer/shared servers, user-generated content/chat/mods, competitive score authority, real purchases/subscriptions, live generation, unusual hardware or console certification can require specialized design, security, moderation and device/service acceptance. Scope those tracks when the actual game needs them; do not either install them by default or claim they are covered because a general guide exists.

For broad requests such as "make the game solid," evaluate the intended player experience as well as technical correctness. Establish audience/session/support promises, assess complete journeys, and rank concrete harms before proposing fixes. Use the player-quality guide's neutral human-playtest protocol when comprehension or enjoyment is in question. A narrow correction keeps its own relevant acceptance scope.

### 3. Plan work that can be reviewed

For a substantial change, state concrete defects or opportunities, priorities, implementation boundaries and acceptance checks before implementation. Keep a small correction lightweight. For exploratory choices, produce concrete alternatives before asking the owner to select one.

Treat a clear selection of an offered implementation option as authorization for that option within the existing task. It does not authorize an unrelated release, installation, account operation or publication.

If `delegate_task` is available and parallel work helps, give independent agents explicit file ownership and deliverables. Delegate research, content audits, asset work and independent review. One coordinating owner integrates changes and serializes engine/game processes on a shared host. Do not have several agents editing the same file or launching engines concurrently.

For substantial agent work, use the feedback guide to choose a proportional time/tool/retry budget and compact handoff. Extra agents are optional; preserve the approved intent, exact changed source, raw evidence and a stopping condition across any handoff.

### 4. Implement within the approved design

Preserve rules, player records, artwork identity, platform choices and user decisions outside the requested change. Keep tuning/content data separate from reusable rules where practical. Build on the existing architecture rather than adding an abstraction for every variation.

Keep previews pure: opening a card, displaying a score or hovering a choice must not consume RNG, charges, money or progression. Validate costs and state before committing player actions; apply successful actions once.

For presentation changes, evaluate the actual game composition. A successful asset export, attractive isolated image or source edit is not proof that the result fits the game. Honor explicit owner direction over historical project guidance that it supersedes.

Match engine API advice to the actual engine version and verify changed scene/resource imports before relying on runtime results. Use the feedback guide when an editor, runtime or agent bridge is involved; available tools and observed results determine capability claims.

### 5. Validate the changed behavior

Run checks appropriate to the change. Read failures before changing production code: distinguish a game defect, stale fixture, environment failure and an unsupported capability. Correct obsolete test assumptions without removing the behavior or preservation gates they were meant to protect.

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

For a project handoff or work spanning sessions, use [references/project-handoff.md](references/project-handoff.md) to preserve the actual project's decisions and evidence. A historical snapshot cannot override its current instructions or establish today's acceptance.
