# Gameplay reliability, saves, records and stores

Use when changing rules/state, saves, player records, cloud transport, achievements, reporting or platform adapters.

## Protect the authoritative facts

Identify which systems own current gameplay, permanent progression, lifetime statistics, device settings, diagnostics and external acknowledgements. Keep optional measurements separate from gameplay authority and the gameplay RNG.

Before a persistence change, establish isolated fixtures for fresh, existing, large-history, damaged and newer/unknown-field profiles as applicable. Preserve recoverable originals and validate complete round trips. Do not test against the player's live save directory.

Verify preservation recursively, including nested unknown/extension fields, identities and collision behavior. A file that still loads is not sufficient evidence. If a newer representation cannot be written safely, preserve the original and expose that limitation instead of rewriting it lossily.

Define preservation at the real serialization boundary: compare decoded values and nested structure, allowing only documented numeric representation changes. Do not coerce unknown fields into known counter types, round fractional values or discard extension data to satisfy a fixture. Validate known fields against their own type, range, enum and cross-field rules. Distinguish malformed syntax, parseable-but-invalid known state and an unsupported newer schema; retain original bytes before the contract's repair, rejection or recovery.

Treat a successful action or settlement as a transaction: validate prerequisites, persist the intended outcome, and make retries duplicate-safe. Inspection and rejected actions must not grant awards or mutate statistics. Migration must not fabricate unavailable historical details.

For reset, recovery and conflicting branches, preserve the inspected evidence before replacement. Do not automatically union independent reset generations or select a winner merely by a wall-clock timestamp. Define failure/retry states that leave local progress usable.

## Optimize from measured evidence

Measure startup, preview, save/load, large history and relevant frame-time behavior before choosing an optimization. Report the actual fixture/device and improvement, including adverse results. Lifetime CPU time is not instantaneous CPU utilization.

Use caching, batching, deduplication or coalescing only with explicit invalidation/durability rules. Preserve every retained record and its identity. Fail clearly on resource limits instead of silently truncating data. Preserve original media fidelity when the task requests lossless size reduction.

## Platform integration

For embedding SDKs or selecting store/diagnostic services, read [services-integration.md](services-integration.md) and its relevant reporting/provider guide. It separates runtime code, provider configuration and release operations, with a concrete setup/capability matrix. Keep this guide's preservation and state-ownership rules as the underlying authority.

Use separate provider adapters and configuration for accounts, cloud, achievements and application lifecycle. Verify current requirements in primary provider documentation before compiling/submitting. Keep services disabled when real configuration is missing; implement independently useful local work while account setup is pending.

Confirm the intended save-sync domain. When the owner chooses within-store sync, do not introduce cross-store identity/accounts or a custom backend. Keep device comfort/reporting preferences separate from cloud journeys unless explicitly designed otherwise.

Maintain a provider matrix containing:

- Public app/product/package identifiers and achievement mappings still required.
- Native dependency/build/signing requirements and the trusted host that handles them.
- Account onboarding, sandbox/tester access and physical test devices required.
- What has been compiled, mocked, packaged and accepted on real devices.

Use secure local configuration for signing keys, service tokens and credentials; request public IDs and certificate fingerprints through normal project handoff. Do not ask the owner to paste private keys into chat.

A native library compilation or callback is not proof of cloud replication. Real acceptance needs the signed installed app, same-account restoration on a second device, account isolation, offline conflicts, interrupted/full-storage writes, suspend/reopen and duplicate-free awards. Keep provider budgets and conflict tokens specific to the actual provider.

## Reporting and player comfort

Use [crash-reporting.md](crash-reporting.md) for script/native/hang coverage, symbol/release mapping, bounded delivery and real diagnostic acceptance. A manual event delivered through a custom transport must not be presented as automatic crash reporting.

Preserve a local support path when a remote reporting provider is disabled or unavailable. Inspect actual SDK/transport payloads before making privacy claims. Separate optional error reporting, beta observations and lifetime records; respect the project's selected consent and retention policy.

Retain release/build identity and useful sanitized context. Distinguish script errors, unclean exits, hangs and confirmed native crashes; do not claim one from evidence of another. Native crashes, symbolication and physical-device diagnosis require their own appropriate acceptance.

Keep text size, controls, volume, motion and other comfort preferences persistent and usable through real UI flows. Larger text must not be canceled by automatic font shrinking.

## Deliver

Report preserved-data evidence, affected state transitions, failure/retry behavior and the actual provider status. Give the owner an exact list of missing public identifiers, account actions, hardware and decisions. Distinguish prepared code from live certification.
