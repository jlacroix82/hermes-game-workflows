# Pipeline acceptance and handoff

Read for runtime checks, CI/export/package evidence and developer delivery. These instructions were moved from the skill entrypoint; load this phase only when relevant.

### 4. Add behavior-based validation

Read [references/build-and-release.md](build-and-release.md) when implementing engine checks, exports, CI or packaging. Select checks from actual failure risks and requested scope; use existing meaningful tests before adding new ones.

For restricted author-context delivery, generated-runner CLI/interpreter, native input-permission, missing-receipt, output-promotion or isolated-browser failures, use [references/runner-diagnostic-replay.md](runner-diagnostic-replay.md). Preflight the actual receiver and retain failures independently of game acceptance.

When implementing an agent-to-engine feedback path, use [references/engine-feedback.md](engine-feedback.md). Verify scene observation, readiness, real input, state assertions, actual runtime capture and errors through the discovered adapter. Test stale-resource/readback and interruption failures where relevant. An editor view or a successful tool response alone cannot accept gameplay.

At minimum for the implemented path, establish that a clean run works, an unchanged rerun skips valid preparation, changing an input or recipe rebuilds the relevant outputs, and a failed stage cannot replace a good result. Check missing dependencies and a path containing spaces when applicable. Compare output hashes and dependency effects, not just successful process exits.

For repeated trials, user feedback or a repaired release, use [references/continuous-feedback.md](continuous-feedback.md). Keep observations, actual repair diffs against their allowed scope, immutable attempts, dependent gates and promotion in one bounded loop. Resume valid accepted stages by identity; a report-write collision must not trigger another accepted engine/export run. The optional bundled feedback recorder tracks these decisions without launching tools or granting acceptance itself.

When improving the skills or their runners, read [references/bounded-evolution.md](bounded-evolution.md). It separates evidence recording from candidate execution, protects independent evaluation and covers the optional toolkit's bounded file-based worker protocol. It does not make that toolkit or any other skill a dependency.

Validate schema/reference errors before engine startup where possible. Runtime fixtures use isolated saves/settings and deterministic seeds when needed; asset processing must not touch live player records, consume gameplay RNG or contact live services. Preserve raw failure evidence; label fixture adaptations and unsupported checks honestly.

Use an actual in-game composition for presentation acceptance and the actual exported package for release acceptance. Compiler success, a screenshot of the source project and a mocked store callback are different forms of evidence.

Consume the project's relevant player-quality contract as acceptance input: required journeys, game-specific invariants, target-device budgets, accessibility/input promises and release blockers. Automate reproducible parts and retain the manual/human/device gates explicitly pending until their evidence exists. A green build must not convert unobserved comprehension or enjoyment into a passed result. Keep a small asset task scoped; it does not require a new whole-game audit.

### 5. Make the path usable by another developer

Document exact commands that were implemented, prerequisites and pinned versions, stage inputs/outputs, where logs/artifacts go, how to recover from failure, and which operations require graphics, devices, signing or external services. Explain the expected fast iteration path and the more expensive release path. Do not advertise a placeholder command as runnable.

Add CI only within the requested scope and available infrastructure. Keep signing secrets out of source and logs; isolate trusted signed-release jobs from untrusted changes. Keep distribution a separate explicitly authorized step. Treat each store's installed-device/services checks as its own acceptance gate.

For a browser/mobile Web target, use [references/web-release.md](web-release.md) for matching engine/templates, platform-adapter identity, readable touch layouts, separate browser storage, hosting transport and real-browser acceptance. These are conditional target requirements, not default settings for every Godot or desktop project.

For embedded services, validate target SDK/plugin dependencies, actual provider/channel configuration and required capability status. Bind diagnostic release IDs to exact native image/debug IDs and matching symbols or source maps. Keep privileged signing, symbol upload and store submission separate from runtime configuration; retain receipts and pending gates. Read [references/service-release.md](service-release.md) for this conditional pipeline path.

Deliver the runner/configuration, relevant tests, command guide and an evidence receipt for what actually ran. The receipt identifies source state including local modifications, toolchain, input/recipe/output hashes, target/options, results, skips and the final artifact. Identify non-bit-reproducible fields such as timestamps or signatures rather than promising identical bytes without proving it.

## Completion and scope

- **Designed:** stage contracts and commands are proposed; no claim of a functioning build path.
- **Implemented, partially verified:** tooling exists; list exactly which engine/export/device checks remain unrun.
- **Verified for a target:** an actual package from this path passed its declared checks. Other platforms and live store behavior remain separate.

If execution is unavailable or prohibited, finish useful source/configuration work and mark the remaining acceptance pending. Do not bypass a suspension with another runner, host or an offscreen launch. Stop retrying when a failure requires missing permission, credentials, hardware or an unstable host; report the concrete next requirement.

Keep the solution proportional: first make one real asset-to-build path dependable, then extend it to the next bottleneck. A general-purpose framework, media generator, cloud backend or store uploader is not automatically part of a game pipeline request.
