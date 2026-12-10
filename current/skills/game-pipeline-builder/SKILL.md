---
name: game-pipeline-builder
description: Build repeatable game asset and release pipelines.
metadata:
  version: "1.9.8-private.1"
  category: "games"
  tags: "games, pipeline, assets, automation, builds"
---
# Game pipeline builder

Design and implement the repeatable production path from editable source material to a verified, distributable game. Use for creating, repairing or extending asset preparation, content validation, build tooling and release automation. For a request to explain or design a pipeline, deliver the explanation or design; implement only when requested. Ordinary feature development does not require rebuilding the pipeline.

## Preserve the working path

Inspect current instructions, engine/tool versions, dirty-tree changes, existing commands, source/asset ownership and accepted receipts. Reuse working dependencies and project conventions. Keep editable masters, derived assets, caches and releases distinct. Missing tools do not authorize installation, license acceptance, a model switch, paid services or publication. Verify actual available capabilities rather than advertising a bridge/import as a completed production operation.

A stage names its inputs and identities, actual operation, owned outputs, acceptance gate and failure/recovery rule. Use a small dependency graph, contained staging and content/configuration/tool identities; validate readback before atomic promotion. An accepted upstream output should survive a later report/archive failure. Preserve manual edits, failed attempts and previous releases.

## Choose the necessary route

| Work | Read |
|---|---|
| Tool discovery, source layout or first asset-to-build path | [Pipeline discovery](references/pipeline-discovery.md) |
| Local studio setup, milestone status, input-bound results, asset intake or recovery | [Local studio operations](references/local-studio.md) |
| Source/output contracts, recipes, runner/cache design | [Pipeline construction](references/pipeline-construction.md); [asset contracts](references/asset-contracts.md) as needed |
| 3D asset replacement, terrain, physics/navigation, skeletal playback or glTF optimization | [3D pipeline decisions](references/3d-pipeline-options.md) |
| Klad sprite export, atlas repacking or animation exchange | [Klad sprite exchange](references/asset-contracts.md#klad-sprite-exchange) |
| 2D sprite/tile packs, animation timing and cues, material maps or incremental asset sync | [2D asset packs](references/2d-asset-packs.md) |
| Rigged 3D character assets, retargeting and movement integration | Load `character-motion-design`; retain source/export/import identities and existing worker guards |
| Engine/CI/package checks and developer handoff | [Pipeline acceptance](references/pipeline-acceptance.md), [build/release](references/build-and-release.md) |
| Release package hygiene, patch comparison or protection review | [Release audit](references/release-audit.md) |
| Local tools, Blender MCP or another render worker | [Tools/workers](references/local-tools-and-workers.md); [first-use setup](references/first-use-tool-setup.md) only for a missing selected dependency |
| Native editor MCP for Godot, Blender, Unity, Unreal, Figma or Roblox | [Editor connections and verification](references/editor-mcp.md). Discover the live tools and confirm the active project before a scene change. |
| Three.js assets intended for Godot | [Three.js bridge](references/threejs-godot-assets.md); target gameplay/shaders still need engine implementation |
| Parallel write ownership and bounded dependency plans | [Studio planning](references/studio-planning.md) |
| Model request context or a protected repair | [Authoring guards](references/authoring-guards.md) |
| Repeated failures, recovery or skill evaluation | [Continuous feedback](references/continuous-feedback.md), [bounded evolution](references/bounded-evolution.md); [runner diagnosis](references/runner-diagnostic-replay.md) for its named boundaries |
| Runtime observation or matched captures | [Engine feedback](references/engine-feedback.md), [presentation capture](references/presentation-capture.md) |
| Godot API lookup, project inspection, compilation or structured scene edits | [Selected Godot tools](references/godot-tools.md) |
| Web, services or marketing derivatives | [Web](references/web-release.md), [services](references/service-release.md), [marketing](references/marketing-derivatives.md) for the selected target |

## Bound authoring and execution

Use enabled tools and inspect their actual schemas. In a tool-free author phase, the coordinator supplies only selected frozen guidance/interfaces; links alone are not loaded context. If all four workflow skills were requested, load the actual current native entrypoints and retain IDs/tree and authorship. Companion skills are optional for ordinary standalone use.

For model authoring, bind the selected read-set to the exact request envelope and effective served context; fail closed on overflow, changed references, unavailable exact accounting or context mismatch. For a narrow repair, require the exact parent, finite editable regions and unchanged protected bytes before accepting its scope. The optional `context_budget.py` and `protected_patch.py` integration is detailed in the guard reference; structural checks do not accept behavior or grant execution permission.

Check current host policy and suspension before any engine/import/export/browser-game operation. Do not bypass suspension through a new wrapper, offscreen launch, local VM/container or unapproved host. One coordinator serializes stateful/heavy application work with bounded waits/timeouts, private synthetic profiles and owned-process cleanup. Use approved off-host execution when local work is source-only.

## Deliver evidence appropriate to the claim

Exercise the actual implemented path, including identity-based reuse/invalidation and safe failure recovery where relevant. Use the exact exported package for package claims, real target/provider behavior for service/device claims, and inspected output for visual/audio claims. Keep pending gates and non-bit-reproducible fields explicit. A passing recorder, source checker or engine import is not whole-game acceptance.

When a task has a shared review record, attach each check to its criterion and record the observed outcome, execution host, source or package identity and input method. An engine fixture, a real game flow and an exported package are distinct targets. A repair gets its own result alongside the failed attempt.

Deliver only implemented commands, prerequisites, stage identities, logs/outputs and recovery instructions. State designed, partially verified or verified for the named target. Skill/helper updates require new scoped evidence; earlier game results do not prove their efficacy. Distribution, signing, symbols and store submission remain separately authorized operations.
