# Milestone planning and implementation

Read when selecting a milestone, workstream, owner boundary or implementation plan. These instructions were moved from the skill entrypoint; load this phase only when relevant.

## Procedure

### 1. Establish the current milestone

Read project instructions, current design decisions, recent defects and the latest relevant verification evidence. Check the working tree before editing. Separate implemented source, packaged builds and real device/store acceptance.

Identify the requested outcome, what must remain intact, unresolved decisions and the smallest useful acceptance gate. Ask only for missing information that changes the work materially; continue independent work while waiting. Do not require approval already granted in the conversation.

Separate approved intent from descriptions of the current implementation. Reference the owner's decisions and acceptance criteria before editing; do not rewrite them to make an implementation or failing test appear correct. Record deliberate design changes separately, including their authorization.

Use the project's existing roadmap or tracker. When a durable workstream record is missing and the task spans sessions, adapt [templates/workstream.md](../templates/workstream.md) in the repository's established documentation location. Do not create a second competing tracker.

### 2. Select the relevant workstream

Load only the guide needed for the current work. This skill owns execution, integration and evidence; the guides supply task-specific decision rules.

| Workstream | Guide | Reviewable result |
|---|---|---|
| Concept, core loop, prototype and balance | [references/design.md](design.md) | Distinct player decision, playable experiment and observed tradeoffs |
| Artwork, UI, typography, audio and animation | [references/presentation.md](presentation.md) | In-game examples, asset provenance and readable, coherent presentation |
| Gameplay code, saves, statistics and platform services | [references/reliability-platforms.md](reliability-platforms.md) | Bounded behavior, preserved progress and honest service status |
| Regression, performance, builds, beta and launch | [references/validation-release.md](validation-release.md) | Verified artifact, scoped evidence and actionable next gates |
| Whole-game quality, player feel and release confidence | [references/player-quality.md](player-quality.md) | Impact-ranked findings, complete player journeys and explicit evidence gates |
| Embedded diagnostics, store SDKs and service/release tooling | [references/services-integration.md](services-integration.md) | Real capability coverage, provider/account setup and target-specific acceptance |
| Feasibility, milestone scope and content throughput | [references/production-planning.md](production-planning.md) | Representative production evidence, dependencies, risks and viable scope |
| Localization production | [references/localization.md](localization.md) | Versioned strings, locale/surface coverage and actual linguistic/layout acceptance |
| Publishing, rights, demo and release operations | [references/publishing-operations.md](publishing-operations.md) | Evidence-backed submission/rights matrix and an executable launch handoff |
| Support, recovery and project transfer | [references/support-handoff.md](support-handoff.md) | Owned report-to-fix path, restore evidence and usable project custody |
| Engine feedback, agent handoffs and workflow evaluation | [references/agent-feedback-and-evals.md](agent-feedback-and-evals.md) | Observed runtime behavior, bounded collaboration and comparable behavioral evidence |
| Phone controls and playable browser ports | [references/mobile-web.md](mobile-web.md) | Actual game input, readable mobile presentation, browser persistence and scoped device evidence |

A feature may cross workstreams. Choose their order from dependencies: establish behavior, create a representative result, integrate it, then verify it. Start marketing preparation once the hook and representative presentation are credible; do not wait for every feature to be finished.

For a full workflow audit, assess concept/market evidence, feasible scope, content production, gameplay/quality, localization, rights/submission, marketing assets, services, release operations and maintenance. Record current coverage, concrete gap, impact, implementation scope and acceptance; adapt [templates/lifecycle-audit.md](../templates/lifecycle-audit.md) if the current tracker lacks that record. Use the available `game-launch-marketing` skill for substantial marketing asset/campaign production; if absent, still prepare the product/claims brief, required asset inventory and publishing handoff without pretending detailed media production is complete. No other skill is a mandatory dependency.

Identify feature-triggered work beyond this baseline: multiplayer/shared servers, user-generated content/chat/mods, competitive score authority, real purchases/subscriptions, live generation, unusual hardware or console certification can require specialized design, security, moderation and device/service acceptance. Scope those tracks when the actual game needs them; do not either install them by default or claim they are covered because a general guide exists.

For broad requests such as "make the game solid," evaluate the intended player experience as well as technical correctness. Establish audience/session/support promises, assess complete journeys, and rank concrete harms before proposing fixes. Use the player-quality guide's neutral human-playtest protocol when comprehension or enjoyment is in question. A narrow correction keeps its own relevant acceptance scope.

### 3. Plan work that can be reviewed

For a substantial change, state concrete defects or opportunities, priorities, implementation boundaries and acceptance checks before implementation. Keep a small correction lightweight. For exploratory choices, produce concrete alternatives before asking the owner to select one.

Treat a clear selection of an offered implementation option as authorization for that option within the existing task. It does not authorize an unrelated release, installation, account operation or publication.

If `delegate_task` is available and parallel work helps, give independent agents explicit file ownership and deliverables. Delegate research, content audits, asset work and independent review. One coordinating owner integrates changes and serializes engine/game processes on a shared host. Do not have several agents editing the same file or launching engines concurrently.

For substantial agent work, use the feedback guide to choose a proportional time/tool/retry budget and compact handoff. Extra agents are optional; preserve the approved intent, exact changed source, raw evidence and a stopping condition across any handoff.

For cross-discipline work, [studio coordination](studio-coordination.md) adds decision/write/review ownership, bounded consultation and contract-impact propagation. Use the existing tracker and relevant evidence; a smaller process never turns an unperformed gate into approval.

### 4. Implement within the approved design

Preserve rules, player records, artwork identity, platform choices and user decisions outside the requested change. Keep tuning/content data separate from reusable rules where practical. Build on the existing architecture rather than adding an abstraction for every variation.

Keep previews pure: opening a card, displaying a score or hovering a choice must not consume RNG, charges, money or progression. Validate costs and state before committing player actions; apply successful actions once.

For presentation changes, evaluate the actual game composition. A successful asset export, attractive isolated image or source edit is not proof that the result fits the game. Honor explicit owner direction over historical project guidance that it supersedes.

Match engine API advice to the actual engine version and verify changed scene/resource imports before relying on runtime results. Use the feedback guide when an editor, runtime or agent bridge is involved; available tools and observed results determine capability claims.
