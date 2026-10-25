---
name: game-pipeline-builder
description: Build repeatable game asset and release pipelines.
metadata:
  version: "1.9.0"
  category: "games"
  tags: "games, pipeline, assets, automation, builds"
---
# Game pipeline builder

Design and implement the repeatable production path from editable source material to a verified, distributable game. Use for creating, repairing or extending asset preparation, content validation, build tooling and release automation. For a request to explain or design a pipeline, deliver the explanation or design; implement only when requested. Ordinary feature development does not require rebuilding the pipeline.

## Working model

Use the project's actual dependencies to construct this graph:

```text
Design and content contracts
           |
Editable art / audio / fonts / game data + runtime source
           |
Prepare assets and validate content references
           |
Engine import and game integration
           |
Isolated behavior, presentation and performance checks
           |
Platform export -> package verification -> release candidate
           |
Authorized distribution -> reports and fixes
```

Each stage needs named inputs, a real command or manual operation, declared outputs, an owner, a failure rule and evidence of acceptance. A directory diagram without an executable path through it is a pipeline design, not a working pipeline.

## Tools and discovery

Use the enabled Hermes tools: `search_files` and `read_file` for discovery, `patch` or `write_file` for edits, and `terminal` for verified project commands. Optional vision, browser, media and `delegate_task` tools improve inspection but must actually exist. Resolve supporting files relative to this skill's `SKILL.md`.

Inspect repository instructions, the working tree, engine/version, import settings, content registries, existing QA/export scripts, licenses and prior release receipts. Preserve useful working automation and the chosen engine. Distinguish production source from a historical prototype and staged test copies.

For a user-selected local model, verify the endpoint/model, usable context and actual tool call before substantial work. Keep fallback and auxiliary routes within that choice, use an isolated profile and bound phases. If `game-dev-workstream` is also available, its local-model guide supplies optional runtime-specific examples; inspect the installed API before adapting them. This skill remains usable without it.

Discover required tools and pin versions that affect outputs; do not invent installed converters, command-line export flags or CI capabilities. Prefer existing project dependencies. For a new pixel-art Godot project, a reasonable starting stack is Godot, Pixelorama, Audacity and Git; verify their availability and suitability instead of forcing them on another engine or art direction.

For automated playtesting, discover the existing CLI, test fixture or engine bridge first. A new MCP server is an optional dependency choice, not a prerequisite or an implied installation request. Advertised tools are not verified capabilities; record the operations actually exercised.

For Blender MCP calls, local image/audio/video tools, or a separate render worker, read [references/local-tools-and-workers.md](references/local-tools-and-workers.md). It supplies schema-discovered scene/readback/capture calls, the optional [read-only MCP probe](scripts/blender_mcp_probe.py), local CLI recipes and host/filesystem boundaries. Adapt [templates/tool-worker.example.json](templates/tool-worker.example.json) to the actual project; examples do not install or connect a server. Prefer Blender for assets that benefit from modeling, animation or prerendering, while retaining the existing 2D workflow where appropriate.

If the selected task needs a missing tool or bridge, read [references/first-use-tool-setup.md](references/first-use-tool-setup.md). Reuse working tools, inspect the read-only setup plan, and install only needed dependencies within the task's existing authorization. The optional [isolated bridge helper](scripts/isolated_bridge_setup.py) handles one pinned Python bridge environment; it does not install the application, alter global configuration or prove a live connection. Keep controller, bridge and application interpreter dependencies separate and verify the requested real operation.

Check current execution permissions, resource limits and suspension markers before any engine process. A headless import is still execution. A minimized/offscreen window is still graphical. Building a pipeline does not authorize publishing, paid services, license acceptance or store/account operations.

## Procedure

### 1. Choose the first useful path

Establish the target game, output platforms, bottleneck and requested scope. Identify which stages are manual, scripted, verified or missing. Ask only for decisions that materially change the implementation; continue independent inspection while waiting.

Start with one representative asset or content item carried through one target build. For new art direction, approve an example at actual gameplay size before producing a batch. Include the relevant composition: an animated character with its environment, or a ship with water, lighting and impact effects. Do not optimize a conversion until its result preserves the approved presentation.

Adapt [templates/pipeline-plan.md](templates/pipeline-plan.md) to the existing project documentation when a durable plan is needed. Keep one authoritative command inventory and stage record rather than parallel competing trackers. An approved plan is not proof of execution.

### 2. Define source and output contracts

Read [references/asset-contracts.md](references/asset-contracts.md) when handling art, animation, audio, fonts or content conversion. Define stable content IDs, editable master locations, provenance/license records, transformations, runtime destinations and validation rules. Use [templates/asset-recipe.example.json](templates/asset-recipe.example.json) as a conceptual example, not an installed runner or universal schema.

For store/press/social derivatives or capture tooling, use [references/marketing-derivatives.md](references/marketing-derivatives.md). Keep creative masters, raw footage, target-spec/locale recipes and reviewed outputs distinct; technical export success is not proof of accurate gameplay or an accepted marketing composition.

For asset-family comparison or repeatable screen/locale/resolution captures, read [references/presentation-capture.md](references/presentation-capture.md). Test related assets together at their intended display scale; keep raw runtime evidence distinguishable from review layouts and promotional edits.

Keep editable masters distinct from derived runtime assets, engine caches and release artifacts. Adapt the existing directory structure rather than relocating the project just for uniformity. Generated assets may be tracked or rebuilt; document the project's choice. Do not treat an original as disposable because a PNG, OGG or compressed copy exists.

### 3. Implement the smallest repeatable runner

Use the project's language/tooling or a small portable script with explicit configuration. Build a dependency graph rather than a long shell transcript. Add tasks only as actual stages become necessary. Typical capabilities are content validation, asset preparation, engine import, scoped checks, export and packaging; their command names are project-specific.

Provide clear arguments for project root, target, staging/output directory and check scope. A plan/list mode should reveal intended work without imports, conversion, deletion or release writes. Use argument arrays and platform-appropriate process APIs; support paths containing spaces. Return a failure code on failure and preserve stage logs and the last known-good result.

Cache derived outputs by input content, dependencies, recipe, target and relevant tool versions/options. Check output hashes/existence on a cache hit; timestamps alone are insufficient. Detect removed or renamed inputs without deleting unrelated files. Make an explicit clean run available without destroying originals, recovery files or earlier releases.

Generate into an owned staging directory. Validate before promoting output. Preserve unexpected output changes that may be manual edits before replacing them, and resolve their source/recipe ownership. Use atomic replacement where supported; for a multi-file stage, promote a complete validated directory or use a rollback-safe transaction so failure cannot expose half a new asset set. Do not overwrite release evidence in place.

Assign independent file ownership if delegating. One coordinator owns engine launches and release assembly on a shared host. Use timeouts, private profiles and bounded resource use, and clean up only owned processes. Do not launch several engines to accelerate a shared-host pipeline.

### 4. Add behavior-based validation

Read [references/build-and-release.md](references/build-and-release.md) when implementing engine checks, exports, CI or packaging. Select checks from actual failure risks and requested scope; use existing meaningful tests before adding new ones.

When implementing an agent-to-engine feedback path, use [references/engine-feedback.md](references/engine-feedback.md). Verify scene observation, readiness, real input, state assertions, actual runtime capture and errors through the discovered adapter. Test stale-resource/readback and interruption failures where relevant. An editor view or a successful tool response alone cannot accept gameplay.

At minimum for the implemented path, establish that a clean run works, an unchanged rerun skips valid preparation, changing an input or recipe rebuilds the relevant outputs, and a failed stage cannot replace a good result. Check missing dependencies and a path containing spaces when applicable. Compare output hashes and dependency effects, not just successful process exits.

For repeated trials, user feedback or a repaired release, use [references/continuous-feedback.md](references/continuous-feedback.md). Keep observations, scoped fixes, immutable attempts, dependent gates and promotion in one bounded loop. Resume valid accepted stages by identity; a report-write collision must not trigger another accepted engine/export run. The optional bundled feedback recorder tracks these decisions without launching tools or granting acceptance itself.

When improving the skills or their runners, read [references/bounded-evolution.md](references/bounded-evolution.md). It separates evidence recording from candidate execution, protects independent evaluation and covers the optional toolkit's bounded file-based worker protocol. It does not make that toolkit or any other skill a dependency.

Validate schema/reference errors before engine startup where possible. Runtime fixtures use isolated saves/settings and deterministic seeds when needed; asset processing must not touch live player records, consume gameplay RNG or contact live services. Preserve raw failure evidence; label fixture adaptations and unsupported checks honestly.

Use an actual in-game composition for presentation acceptance and the actual exported package for release acceptance. Compiler success, a screenshot of the source project and a mocked store callback are different forms of evidence.

Consume the project's relevant player-quality contract as acceptance input: required journeys, game-specific invariants, target-device budgets, accessibility/input promises and release blockers. Automate reproducible parts and retain the manual/human/device gates explicitly pending until their evidence exists. A green build must not convert unobserved comprehension or enjoyment into a passed result. Keep a small asset task scoped; it does not require a new whole-game audit.

### 5. Make the path usable by another developer

Document exact commands that were implemented, prerequisites and pinned versions, stage inputs/outputs, where logs/artifacts go, how to recover from failure, and which operations require graphics, devices, signing or external services. Explain the expected fast iteration path and the more expensive release path. Do not advertise a placeholder command as runnable.

Add CI only within the requested scope and available infrastructure. Keep signing secrets out of source and logs; isolate trusted signed-release jobs from untrusted changes. Keep distribution a separate explicitly authorized step. Treat each store's installed-device/services checks as its own acceptance gate.

For a browser/mobile Web target, use [references/web-release.md](references/web-release.md) for matching engine/templates, platform-adapter identity, readable touch layouts, separate browser storage, hosting transport and real-browser acceptance. These are conditional target requirements, not default settings for every Godot or desktop project.

For embedded services, validate target SDK/plugin dependencies, actual provider/channel configuration and required capability status. Bind diagnostic release IDs to exact native image/debug IDs and matching symbols or source maps. Keep privileged signing, symbol upload and store submission separate from runtime configuration; retain receipts and pending gates. Read [references/service-release.md](references/service-release.md) for this conditional pipeline path.

Deliver the runner/configuration, relevant tests, command guide and an evidence receipt for what actually ran. The receipt identifies source state including local modifications, toolchain, input/recipe/output hashes, target/options, results, skips and the final artifact. Identify non-bit-reproducible fields such as timestamps or signatures rather than promising identical bytes without proving it.

## Completion and scope

- **Designed:** stage contracts and commands are proposed; no claim of a functioning build path.
- **Implemented, partially verified:** tooling exists; list exactly which engine/export/device checks remain unrun.
- **Verified for a target:** an actual package from this path passed its declared checks. Other platforms and live store behavior remain separate.

If execution is unavailable or prohibited, finish useful source/configuration work and mark the remaining acceptance pending. Do not bypass a suspension with another runner, host or an offscreen launch. Stop retrying when a failure requires missing permission, credentials, hardware or an unstable host; report the concrete next requirement.

Keep the solution proportional: first make one real asset-to-build path dependable, then extend it to the next bottleneck. A general-purpose framework, media generator, cloud backend or store uploader is not automatically part of a game pipeline request.
