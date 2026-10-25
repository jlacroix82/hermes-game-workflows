# Embedded diagnostics and store services

Use when selecting, implementing or auditing crash reporting, store SDKs, identity, cloud saves, achievements, entitlements or release-service tooling. Select the services required by this game and its distribution promise; do not add a backend, advertising, purchases or cross-store identity merely because a provider offers them.

## Separate the three integration surfaces

| Surface | What belongs here | Evidence needed |
|---|---|---|
| Runtime | Engine plugin/native library, initialization, callbacks, provider adapters, local fallback and player settings | Actual exported app behavior, dependency/ABI compatibility and lifecycle/failure handling |
| Provider configuration | Application/service IDs, feature definitions, access, test users, cloud paths/containers, products and environments | Configuration inspected in the correct provider project; account and feature gates established |
| Release operations | Signed export, store upload/test channel, release identification, symbols/source maps, disclosures and support intake | Exact artifact, matching debug information, accepted upload/configuration and real target/service checks |

A package can compile while the service is unconfigured. A portal can be configured while the exported plugin is missing. An event can arrive while native crashes remain uncaptured or unsymbolicated. Give each surface its own status.

Use [../templates/integration-matrix.md](../templates/integration-matrix.md) in the current project tracker to record intended services, dependencies, public identifiers, missing accounts/hardware and actual acceptance. Keep the engine, SDK/plugin and native dependency versions pinned per target. Inspect current official provider/plugin documentation rather than generating API names or copying another game's IDs.

## Choose the smallest useful stack

- **Diagnostics:** one primary cross-platform issue destination if useful, complemented by store/OS diagnostics. Read [crash-reporting.md](crash-reporting.md) before selecting coverage or adding instrumentation.
- **Distribution and platform identity:** only adapters for claimed stores. Read [store-services.md](store-services.md) for provider boundaries and setup/testing distinctions.
- **Player continuity:** local saves first where the game supports offline play, plus the approved provider-specific sync domain. Account, current journey, lifetime facts, settings and remote acknowledgements have separate ownership.
- **Achievements/stats/leaderboards:** map approved game events to stable provider IDs. A leaderboard or cross-player authority is a separate design/security need, not an automatic extension of local statistics.
- **Entitlements, DLC or purchases:** only when the actual product needs them; include restore, revocation, duplicate processing and store test-flow acceptance.
- **Optional further systems:** analytics, remote configuration, multiplayer, user-generated content, anti-cheat and live operations require a stated product need and their own acceptance. Do not install a collection of SDKs as a substitute for that decision.

## Embed real integrations behind a small boundary

Inventory existing bridges before adding new ones. Use the supported engine integration when available and compatible; assess its maintainer, license, supported engine versions, target architectures, release activity and required permissions. A wrapper around guessed native methods is a scaffold, not an SDK integration. A custom event transport is not equivalent to a native crash handler.

Keep gameplay insulated through small capability-specific adapters or the existing architecture: reporting, identity, save transport, achievements and entitlements need not share a universal framework. Report unavailable/disabled capabilities explicitly. Define behavior for missing configuration, failed initialization, signed-out state, offline state, timeout and shutdown. Required capabilities fail the relevant acceptance gate; optional ones degrade according to the documented game policy.

Initialize only the intended provider for the target/distribution channel. Retain local facts when remote acknowledgement fails. Do not block the game loop on network requests, reopen sign-in dialogs continuously, or put gameplay commits in decorative SDK callbacks. Use bounded retries/queues and distinguish retryable failures from permanent configuration or authorization failures.

Correlate asynchronous work with the active provider/account/session and cancel or discard stale responses after an account change. A save or achievement callback from the previous account must not update the new account's state. Implement duplicate-safe settlement/outbox behavior around actual provider semantics; do not assume every provider exposes the same idempotency API.

Check packaging as well as source: native plugin/library presence, architecture, load order, dependencies, exported settings and startup/shutdown on the actual target. Keep a mock/test adapter useful for isolated checks, but ensure a production build cannot silently select it and report the service as live.

## Configuration and data boundaries

Separate public routing/application identifiers from privileged credentials. A Sentry public DSN can belong in the client; symbol-upload/API tokens, signing keys and service-account credentials cannot. Some identifiers still reveal private prerelease project information; do not publish them unnecessarily. Use secure local/CI secret mechanisms, not chat or a distributed configuration file, for secrets.

Use distinct development/test/production routing where the provider offers it. Verify rather than assume which features have a true sandbox. Keep developer test events out of production triage where practical; identify them clearly when a provider shares an environment. Test accounts, consent/settings and reset policies need explicit ownership.

Inspect SDK defaults, transitive dependencies, transmitted payloads, automatic startup and caches. Implement the project's selected privacy/consent and retention behavior, and prepare accurate store disclosures from actual behavior. Do not copy a vendor's marketing description into a claim that the game collects no personal data. Follow current provider rules for the target market/product before submission; this skill supplies no blanket legal or certification approval.

## Real acceptance and handoff

Exercise available capabilities with isolated accounts/profiles and the actual exported/signed build: initialization, missing configuration, offline/failure, sign-in cancellation, account switch, suspend/reopen, shutdown and duplicate callbacks. Then verify backend receipt/replication or entitlement state, not just a success callback. Include the second device where restoration/sync is promised.

Only carry out authorized account operations, external transmissions, uploads, distribution or destructive service tests. A request for a plan permits an implementation plan; a request to implement locally does not by itself authorize sending real player data or publishing a release. Honor prior authorization for the specific destination/action without asking again. Deliberate native crash/hang tests require separate safe execution planning and applicable host permission; never crash a shared production process to prove reporting.

Use precise status: designed; source implemented; compiled for named target; exact package checked; provider configured; event received/symbolicated; real account/device service accepted. Record pending gates, affected features and exact owner prerequisites. Do not collapse these into a single "integrated" checkbox.
