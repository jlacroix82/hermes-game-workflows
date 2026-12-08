---
name: game-dev-workstream
description: Develop and verify games through repeatable milestones.
metadata:
  version: "1.9.7-private.22"
  category: "games"
  tags: "games, development, production, quality"
---
# Game development workstream

Turn a game-development request into a playable, reviewable result with evidence appropriate to the change. Support existing projects and new games; keep the requested scope instead of restarting the whole production pipeline for each fix.

## Start from the actual project

Read current instructions, owner decisions, working-tree changes, engine/version and relevant source/package evidence. Preserve approved rules, saves/lifetime history, unknown save fields, artwork identity and unrelated edits. Separate approved intent from current implementation; do not rewrite an expectation to fit a failing result. A request to explain or evaluate authorizes that work, not unrelated implementation, installation or publication; do not ask again for authorization already granted.

For work that spans sessions, quote the relevant original request in the existing task record and carry that excerpt into the handoff. Include later owner decisions, the current build and evidence so the next session can start with the same acceptance criteria.

Use only enabled tools and verified commands. For substantial tool discovery, asset/MCP work or missing dependencies, read [workstream discovery](references/workstream-discovery.md). Preserve the selected model/provider and distinguish inference, controller, application worker and artifact paths. No fallback route, global install or external mutation is implied.

## Load the relevant phase

Read only the selected guidance, not the whole catalog:

| Task | Guidance |
|---|---|
| Milestone planning, ownership, approved design or broad workflow audit | [Milestone planning](references/milestone-planning.md); its workstream table routes production, localization, publishing, services and support |
| Set up or run a game's local studio, track evidence through a milestone, or recover a project | Load `game-pipeline-builder` and its local studio operations guide |
| Core loop, playable blockout, or balance | [Design](references/design.md) |
| Focused review of difficulty, loot odds, or input feedback | Load `game-design-review` for a testable design decision and optional calculations |
| Code, progress preservation or platform behavior | [Reliability/platforms](references/reliability-platforms.md); [services](references/services-integration.md) when needed |
| Art, UI, type, audio or animation | [Presentation](references/presentation.md); optional `visualforge` for substantial reference-led work |
| Rigged 3D characters, third-person movement or traversal | Load `character-motion-design` for model/rig/clip, motor, camera and contact contracts |
| Regression, builds, player quality or delivery | [Milestone acceptance](references/milestone-acceptance.md), then the relevant validation/player-quality guide it links |
| Local-model authoring, handoffs or observed failures | [Local-model development](references/local-model-development.md), [agent feedback](references/agent-feedback-and-evals.md); [Godot replay](references/godot-diagnostic-replay.md) for its named failures |
| Godot-specific API or compiler help | Load `game-pipeline-builder` and its selected Godot tools guide; preserve the project's language and authorized runner |
| A local model editing or reviewing a running editor scene | Load `game-pipeline-builder` and its editor connections guide. Confirm the project, make one bounded change, and verify what was saved. Use `visualforge` for matched camera captures. |
| Phone/browser play | [Mobile Web](references/mobile-web.md) |
| Shared task decisions, consequential design choices, delegated work or readiness/completion review | [Studio coordination](references/studio-coordination.md) |
| Session/project transfer | [Project handoff](references/project-handoff.md) |

For a restricted author phase, a link is not delivered context: have the coordinator supply selected frozen references and literal interfaces, excluding protected evaluator answers. When all four workflow skills are explicitly requested, load their actual current native entrypoints and record loaded IDs/tree; do not infer loading from a task label. Use a bounded combined-request budget and an exact-parent protected-code gate for scoped repairs; `game-pipeline-builder` provides optional guard integration when available.

## Implement and accept the requested change

Give delegated work explicit file ownership and one integrating coordinator. Choose proportional time/call/retry limits and preserve raw failed attempts. Use actual feedback to change a hypothesis; no endless improvement loop or implicit scheduler. Keep previews pure and player actions single-commit. Do not hide presentation defects by shrinking approved portraits or reading sizes.

Honor the current host policy and suspension markers before any engine, import, export, browser-game or graphical operation. Headless/offscreen work still consumes resources. Use only authorized hosts, serialize engine/game processes, isolate synthetic profiles, enforce timeouts and close only owned processes. A suspended local host is not resumed by another wrapper, VM/container or an old permission record.

Validate behavior through the appropriate actual flow and inspect real rendered/audio outputs for perceptual claims. Distinguish game, fixture, runner and missing-capability failures. Keep source-ready, exact-package verification, real device/provider acceptance and human enjoyment separate; unperformed gates remain pending. A later skill revision or coordinator repair does not retroactively accept an earlier model result. Deliver the requested usable artifact, its exact evidence and the next concrete unresolved gate; preserve prior releases, sources and recovery records.
