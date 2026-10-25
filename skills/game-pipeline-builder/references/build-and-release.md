# Build, validation and release automation

Read when the pipeline crosses into engine execution, regression, packaging or CI. Commands must come from the actual installed engine/toolchain and project; this guide deliberately does not supply imaginary universal build commands.

## Fast iteration and release paths

Separate the cheap, frequent path from the expensive acceptance path:

| Path | Typical stages | Evidence boundary |
|---|---|---|
| Content edit | Schema/references, relevant preparation, targeted import/check | Changed content accepted within tested scope |
| Gameplay change | Relevant rules/state tests, isolated runtime checks, impacted UI | Behavior accepted; no package claim |
| Presentation change | Relevant preparation/import, visual/audio capture, size/layout or mix review | Actual composition or audible mix inspected |
| Release candidate | Frozen source state, required regression, target export, exact-package checks, archive readback | Specific package accepted on identified environment |
| Store/device acceptance | Signed install, suspend/resume, input/audio, services, offline/reconnect and restore/conflicts | Real tested device/provider behavior only |

Use the same implementation for local and CI stages where practical. A CI wrapper should invoke those tasks rather than reimplement their logic. Cache is an acceleration, never a prerequisite for a correct clean build.

Import applicable quality gates from the game team's current acceptance record. Keep required failures and pending manual/device/human checks visible in the release summary even if the automated jobs are green. Define game-specific state/sequence invariants and retain reproducible failures with initial state, seed, rules/build version and action trace. A sampling sweep is scoped evidence, not proof of every random combination or human enjoyment.

## Engine execution and failure handling

One coordinator owns engine/game processes on a shared host. Apply repository guards, explicit graphical opt-in where required, isolated profiles and automatic timeouts. Keep temp directories, saves and preferences separate from real player data. Verify that imports/exports do not silently open the editor or leave a child engine running. On cancellation or timeout, terminate only the owned process tree and retain diagnostic output.

When jobs wait for a shared worker, bound and report queue wait separately from execution. Fit both within the caller's deadline and leave time to record results or a checkpoint. A lock wait or interrupted runner remains a pending/failed attempt, not evidence that the requested engine check ran.

Before starting expensive work, reserve a new owned attempt directory and create/validate every declared parent directory for logs, profiles, exports, receipts and archive outputs. Validate free space and output collisions then; discovering an absent receipt parent after a successful export is a runner defect. Patch structured export settings by identity: find the intended preset, reject duplicate names/IDs and update only owned settings instead of appending another preset on every retry.

Do not broadly kill processes by image name or close the user's editor. Do not bypass a suspended launch by invoking an export directly, using another test wrapper or opening the game in a browser. Offscreen rendering still uses graphics hardware; headless work still uses CPU/memory/storage.

Write stage result, exit code, duration, command/options with secrets redacted, log path and outputs. Propagate failures to the overall result. Permit retries only for a concrete transient cause and a bounded count; report deterministic failures rather than looping. An optional missing SDK may skip an optional target if reported, but the overall result must not imply that target passed.

Write receipts at stage boundaries, with input/tool/configuration identities and declared output hashes. Resume only when that stage's dependencies still match and every required output reads back intact. A later summary, archive-path collision or publication failure does not invalidate an unchanged accepted export. Repair that downstream stage in a fresh attempt and bind its receipt to the retained artifact. A changed source, preset, template or platform adapter invalidates the stages that consume it and their dependent acceptance. See [continuous-feedback.md](continuous-feedback.md) for the scoped repair and promotion protocol.

For an automated engine feedback path, apply [engine-feedback.md](engine-feedback.md): establish runtime/session identity, readiness, real player input, state assertions, capture and session diagnostics. Prove failure propagation and relevant reload/interruption behavior before relying on the adapter. Its observations do not replace the coordinator's launch guards or independent exact-package checks.

## Meaningful pipeline checks

For the stages implemented, exercise the relevant cases:

1. A clean preparation/build path using declared inputs and tools, with outputs kept in isolation.
2. An unchanged rerun: valid preparation work is skipped and package provenance stays correct.
3. One input, dependency or recipe change: the right derivatives rebuild; unrelated preparation remains reusable.
4. Missing, deleted or corrupted inputs/outputs: clear failure or regeneration, no stale success.
5. Failure/cancellation midway: previous accepted outputs and releases remain intact; logs and ownership are accurate.
6. Paths with spaces, explicit output roots and missing tools: useful diagnostics and no accidental source writes.
7. Relevant game behavior: deterministic fixtures where useful, preserved save/stat semantics and no accidental live-service calls.

Do not add tests that merely assert that a task name appears in source. Measure effects: files produced, hashes/dependencies changed, bad data rejected, previous outputs preserved and actual runtime behavior. Record unrun cases instead of fabricating receipts.

Where reproducibility matters, run the same relevant stage from clean inputs and compare outputs. Engine exports/signatures may contain timestamps or other nondeterministic fields; document the source of variation. Traceable provenance and bit-identical output are separate claims.

## Platform and signing boundaries

Represent targets independently: desktop binaries, browser builds and mobile/store packages have distinct import/export settings, packaging, runtime dependencies and testing needs. Discover current requirements from official engine/provider documentation before implementing target-specific automation. A desktop build does not prove touch input, browser audio startup, mobile lifecycle or store cloud saves work.

Identify the running engine from its actual version output and binary hash, not a folder name. Acquire export templates/plugins matching that pinned release and architecture from the project's verified official source; record expected and observed hashes, archive integrity and the selected template member. An installed full engine does not imply export templates exist. A development package, an official template and a project's exported payload remain separate inputs. Browser-specific choices and hosting checks are in [web-release.md](web-release.md).

Separate ordinary unsigned/test exports from trusted signed releases. Obtain required app/depot/package IDs from the owner or existing verified project configuration; do not guess permanent identities. Keep private keys, passwords, service credentials and signing tokens outside version control and output/logs. Do not request secrets in chat. Ensure untrusted CI changes cannot read release secrets or publish artifacts.

Leave unavailable platforms explicitly pending with exact prerequisites: account/ID, supported host/toolchain, signing setup, hardware and live test. A generic bridge compiling is not evidence that store authentication, achievements, purchases or a second-device restore succeeded.

## Exact-package acceptance

Record the source revision and relevant local changes, dependency/tool versions, configuration, target/options, asset/recipe hashes, test results, skips, final output files and SHA-256 hashes. Preserve the source snapshot or equivalent manifest needed to reproduce dirty-tree builds; a commit SHA alone does not identify uncommitted content.

Check the exported executable/data, required runtime files, notices/licenses and configuration for that artifact. If startup is authorized, run the actual exported package with private profiles and a timeout; project-source tests alone cannot establish package startup. Describe the tested renderer, OS and scope.

Package from a controlled staging directory. Read the completed archive back: verify expected entries, per-entry size/hash against staging, integrity/CRC, safe relative names and absence of secrets, personal saves, caches and accidental source media. Hash the final archive and retain a receipt. Distribution links must point to this artifact, not a similarly named earlier ZIP. Avoid self-referential hashes: write the final archive hash in an external receipt; an included manifest can hash the payload files. Include required companion documents, or label source-project-only commands and references explicitly so a standalone player is not sent to absent files.

Use new versioned output locations. Leave earlier delivered packages, failed attempts and their receipts intact. A smaller runtime package should come from measured derivation/packaging choices, not erasing source masters or evidence. Publishing or uploading is a separate action requiring the user's authorization for the destination and contents.

Retain the exact-package gate separately from downstream archive and publication gates. Package/export acceptance must bind to the same files actually distributed; reusing a receipt from another candidate, a source test or a similarly named prior archive is a failure. Recheck hashes after transfers and read the deployed payload back where the hosting interface permits; distinguish a successful deployment response from observed playable routes and device acceptance.
