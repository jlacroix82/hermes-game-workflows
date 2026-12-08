# Pipeline construction

Read for stage/source contracts and the smallest repeatable runner. These instructions were moved from the skill entrypoint; load this phase only when relevant.

## Procedure

### 1. Choose the first useful path

Establish the target game, output platforms, bottleneck and requested scope. Identify which stages are manual, scripted, verified or missing. Ask only for decisions that materially change the implementation; continue independent inspection while waiting.

Start with one representative asset or content item carried through one target build. For new art direction, approve an example at actual gameplay size before producing a batch. Include the relevant composition: an animated character with its environment, or a ship with water, lighting and impact effects. Do not optimize a conversion until its result preserves the approved presentation.

Adapt [templates/pipeline-plan.md](../templates/pipeline-plan.md) to the existing project documentation when a durable plan is needed. Keep one authoritative command inventory and stage record rather than parallel competing trackers. An approved plan is not proof of execution.

### 2. Define source and output contracts

Read [references/asset-contracts.md](asset-contracts.md) when handling art, animation, audio, fonts or content conversion. Define stable content IDs, editable master locations, provenance/license records, transformations, runtime destinations and validation rules. Use [templates/asset-recipe.example.json](../templates/asset-recipe.example.json) as a conceptual example, not an installed runner or universal schema.

For store/press/social derivatives or capture tooling, use [references/marketing-derivatives.md](marketing-derivatives.md). Keep creative masters, raw footage, target-spec/locale recipes and reviewed outputs distinct; technical export success is not proof of accurate gameplay or an accepted marketing composition.

For asset-family comparison or repeatable screen/locale/resolution captures, read [references/presentation-capture.md](presentation-capture.md). Test related assets together at their intended display scale; keep raw runtime evidence distinguishable from review layouts and promotional edits.

Keep editable masters distinct from derived runtime assets, engine caches and release artifacts. Adapt the existing directory structure rather than relocating the project just for uniformity. Generated assets may be tracked or rebuilt; document the project's choice. Do not treat an original as disposable because a PNG, OGG or compressed copy exists.

### 3. Implement the smallest repeatable runner

Use the project's language/tooling or a small portable script with explicit configuration. Build a dependency graph rather than a long shell transcript. Add tasks only as actual stages become necessary. Typical capabilities are content validation, asset preparation, engine import, scoped checks, export and packaging; their command names are project-specific.

Provide clear arguments for project root, target, staging/output directory and check scope. A plan/list mode should reveal intended work without imports, conversion, deletion or release writes. Use argument arrays and platform-appropriate process APIs; support paths containing spaces. Return a failure code on failure and preserve stage logs and the last known-good result.

Cache derived outputs by input content, dependencies, recipe, target and relevant tool versions/options. Check output hashes/existence on a cache hit; timestamps alone are insufficient. Detect removed or renamed inputs without deleting unrelated files. Make an explicit clean run available without destroying originals, recovery files or earlier releases.

Generate into an owned staging directory. Validate before promoting output. Preserve unexpected output changes that may be manual edits before replacing them, and resolve their source/recipe ownership. Use atomic replacement where supported; for a multi-file stage, promote a complete validated directory or use a rollback-safe transaction so failure cannot expose half a new asset set. Do not overwrite release evidence in place.

Assign independent file ownership if delegating. One coordinator owns engine launches and release assembly on a shared host. Use timeouts, private profiles and bounded resource use, and clean up only owned processes. Do not launch several engines to accelerate a shared-host pipeline.
