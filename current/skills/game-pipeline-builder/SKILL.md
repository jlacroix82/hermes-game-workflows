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

Default for every playable project: add a fixed-input regression to the
normal verification path. Follow [replay trials](references/replay-trials.md)
and run scripts/check_trace.py across three independent process logs after
checking exit status, engine errors and semantic assertions. For generator
work also verify deterministic consumption of a frozen asset manifest.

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
| Deterministic replay, procedural seeds, module boundaries, voxel or CI qualification | [Replay trials](references/replay-trials.md) |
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

## Replay verification

Use scripts/replay_gate.py with a Godot project, tick count and exported pack. Require deterministic replay of real inputs in both builds. Check a deliberately broken input against the fixture separately. A successful exit can hide parse errors. Keep authoritative board cells separate from tween positions and test restart mid-animation.

## Aurora Relay verification

For single-script Godot trials run scripts/repair_record.py PROJECT NEW_RECORD LOG --author Hermes and add --parent PREVIOUS_RECORD on a repair. It records hashes of main.gd, main.tscn, project.godot, replay.gd and GLBs under assets, then rejects changes to those controls or a no-op. Keep the fixture independently protected. This comparison is scoped to those paths. Preserve diagnostics before retrying. Run imports, replay_gate.py, a spatial check and rendered capture separately. For a lane runner, assert the safe ring and both hazards cross the player plane together. Validate reset spacing, reject a deliberately wrong input and compare gameplay with the exact exported pack. Exercise audio separately when using a dummy driver.

## Rendered feedback loop

Treat material warnings about ignored or remapped properties as visual failures, even if gameplay traces match. Check exact source and pack separately. Exercise reset immediately after steering and compare full ship and camera transforms against the ready pose. Reconfirm that exhaust remains behind the model during play. Reject mismatched frame sets and preserve prior results when tool budgets expire.

## Video motion review

Capture the original and exported candidate with identical timestamps, inputs, renderer, dimensions and starting state. Pair a CSV row with each post-draw frame. Compare exact state keys using VisualForge motion_review.py, then verify reset, gate alignment, turn reversal and settling separately. Keep unmodified source clips. Label any retimed comparison segment. Record audio exclusions and do not convert a fixed-step capture rate into a performance claim.

## Autonomous replay review

Freeze an independent replay outside the writable project before the first acceptance run. Require an active viewport camera, instantiated imported models, correct pickup counts, protected and exposed contact, terminal states and reset. Exercise at least one deliberately wrong input sequence that must fail a named checkpoint. Run check-only on each script after every repair. Send deduplicated errors with nearby source lines back to the author. For shutdown leaks, collect verbose leaked classes and numbered allocation sites. Look for nodes constructed twice and overwritten before parenting. A passing final tick alone cannot clear a leak.

Assert ability onset, countdown, expiry and later reactivation independently of the win. Keep a single-activation control for late damage. If an input ends inside a hazard, inspect the contact interval before authorizing a code repair. Diff the entire replay when shifting a timestamp so similarly numbered events stay fixed. Rerun both sides against the same revised fixture.

Run scripts/check_patch.py SNAPSHOT EDITED on each intended changed GDScript before import. It flags unchanged or empty writes and large deletions for review. It is a heuristic for autonomous repairs. Compare the project inventory too, especially nested duplicate project folders. Preserve rejected diffs outside the build. On a failed check, resume from a private known snapshot and send only the diagnostic and original acceptance criteria to a fresh session. Tool success and the author's summary are insufficient.

Use scripts/viewport_labels.gd with a fixed-size test viewport after layout settles. Call violations(active_hud, viewport_rect) on ready, play, win and loss. Check clipping and actual text separately in the recording. For moving indicators sample their distance from the target, progression through the ability cycle and rendered contrast. A position or alpha update alone does not establish visibility.

## Scheduled encounters and visual parity

For timed gates check the tick before, at and after each arrival, including the first and last. Resolve one event against the player's lane at the scheduled tick. Derive visible positions from that clock, including the first spawn when the loop increments before spawning. Remove expired objects in every lane. Include an intentional miss in a winning route, a fatal route, restart and a mid-run reset. Corrupt one input to verify the oracle rejects it.

Fail on runtime drawing diagnostics even when all state rows match. In Godot 4 check float remainder with fmod, ThemeDB.fallback_font when no theme exists, dictionary keys on first draw, and duplicate functions after patches. Inspect actual event frames for missing or early signals, stale hazards and misleading perfect-run text. A matching score trace alone cannot catch these defects.

## Pier 07 integration checks

Use [Pier 07](scripts/pier07/README.md) for a bounded Linux GPU integration check. Run from the agent environment as well as a shell. Isolate Blender from inherited Python paths, inspect actual exported channels, then check the engine import, runtime log, browser console and relay stderr. Preserve failure receipts even when a later attempt passes.
