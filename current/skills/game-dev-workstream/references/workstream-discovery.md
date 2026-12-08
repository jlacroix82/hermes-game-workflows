# Workstream discovery

Read for project/tool discovery and optional production capabilities. These instructions were moved from the skill entrypoint; load this phase only when relevant.

## When to Use

- Develop or assess a game concept, prototype, mechanic, production milestone or release.
- Improve game artwork, UI, typography, audio, animation, accessibility or performance.
- Fix gameplay, persistence, progression or platform integration problems.
- Prepare game testing, a private beta, a release candidate or a launch handoff.
- Plan feasible production, localization, marketing handoffs, submission readiness or ongoing support.
- For an explanation or evaluation request, deliver that explanation or evaluation; do not infer permission to implement, install or publish.

## Prerequisites

Use the tools actually enabled in Hermes. Use `search_files` and `read_file` to inspect the project, `patch` or `write_file` for authorized edits, and `terminal` for the project's verified commands. Use web, browser, vision, media or delegation tools only when available and useful. A missing image/audio generator does not prevent source inspection or implementation with existing assets.

In an artifact-only phase without reference-reading tools, selected guidance must be explicitly supplied by the coordinator; links alone are not loaded context. Use the [handoff guide](agent-feedback-and-evals.md) when preparing that phase.

Locate the active repository, engine/version, project entry point, target platforms and local execution policy. Preserve the current engine and established tools unless changing them is part of the task. Planning does not require a local engine; exported, device and store acceptance require their actual runtimes.

When the user selects a local development model, read [references/local-model-development.md](local-model-development.md). Verify the actual inference route, served context and model/tool capability separately from the Hermes host and render worker; keep the selected routing and bounded phase evidence explicit.

For asset work, discover the configured Blender MCP bridge and relevant local editors/converters rather than approximating an available production tool. Query the real MCP schemas, observe the current document, perform the authorized operation in owned staging, then read back effective properties and outputs. Keep the LLM/controller host separate from the application/render worker and its filesystem. Use `game-pipeline-builder`'s local-tools procedure when available; this skill still works independently through the project's verified tools. Missing tools are a concrete capability gap, not permission to claim a rendered result.

For substantial reference-led visual improvement, use `visualforge` when available to define observable fidelity criteria, retain editable masters and compare actual target captures through a bounded review loop. It is optional: this skill's presentation guidance still applies without it. Keep gameplay, readability and current execution permissions as acceptance inputs; a visual score or isolated render does not accept the integrated result.

When implementation needs a missing selected tool, reuse the project's dependency setup or the optional pipeline skill's first-use setup route. Inspect a read-only plan first, then perform only the authorized, isolated installation needed for the task. Preserve existing environments and application profiles. Installing a bridge library does not establish dependencies inside the application's own interpreter or accept its actual asset operation.
