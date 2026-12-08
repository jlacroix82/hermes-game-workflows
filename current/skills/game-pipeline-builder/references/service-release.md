# Embedded-service release pipeline

Read when the game embeds reporting/store SDKs or the release task includes their configuration, debug information or provider upload. It is independent of the other skill; use the game's existing integration matrix if present.

## Inputs and build identity

Inventory the game/engine/SDK/native dependency versions, target architecture, signing/package identity, service environment and distribution channel. Separate public client routing/IDs from privileged upload, signing and service-account credentials. Pin supported dependencies and check actual exported plugin/library presence, not merely repository imports.

Record required and optional features with separate implementation, configuration and real acceptance states. Missing optional configuration may remain disabled if that matches the product; a required feature still pending prevents acceptance of that promised scope. Mock callbacks, symbol upload success and a provider portal checkbox establish different facts.

## Stages to add when applicable

| Stage | Acceptance |
|---|---|
| Validate target configuration | Correct store/provider identity, environment, architecture, enabled capabilities and no accidentally selected mocks; actionable diagnostics for missing prerequisites |
| Compile/export and sign | Pinned native dependencies and plugin settings included in the exact target artifact; secrets absent from client/resources/logs |
| Collect debug information | Exact application, engine and extension symbols/maps with matching native debug identifiers; manifest points to the same output build |
| Upload symbols/maps, if authorized | Trusted credential scope, accepted file identities and usable symbolication evidence; preserve a private receipt |
| Package verification | Readback excludes signing/API secrets, personal data and unintended debug/source bundles; correct artifact and channel identity retained |
| Signed installed acceptance | Real startup, SDK initialization, script/native/reporting coverage as actually tested, account/lifecycle/service behavior and claimed second-device restoration |
| Upload/distribute, if authorized | Correct branch/test track/store destination; upload receipt separate from release/rollout acceptance |

Collect matching debug artifacts before stripping/packaging. Include only target-relevant formats: PDB, dSYM, native debug files, Android mappings or browser source maps as applicable. Engine and third-party extension symbols may need separate acquisition; a release string cannot repair an image/debug-ID mismatch. Preserve private symbols/source information with controlled access instead of bundling everything into a public ZIP.

Do not post test events, upload symbols, submit builds, change portal settings or invite testers without authorization for those external actions. Existing specific authorization remains valid; do not repeat confirmation unnecessarily. Do not run a crash/hang fixture as an incidental import/export check. Respect all host guards and isolated-profile/time-limit requirements.

CI should expose expected provider/SDK absence as a named skip or failure according to the required scope, never turn it into an overall cross-platform pass. Trusted release jobs may use securely supplied credentials; untrusted change jobs must not access them. A local compile-only job needs no production event upload or store mutation.

## Evidence and quality gates

The release receipt should identify the exact executable/package hash, source/toolchain, public channel/provider configuration, SDK capabilities by target, debug artifact hashes/IDs, upload acceptance and actual backend/device evidence. Redact privileged secrets and avoid publishing private event/account references.

Distinguish: SDK packaged; initializes; handled event delivered; release script error captured; native crash captured and symbolicated; hang/ANR evidence; store authentication; cloud restore; achievement/entitlement acceptance. Keep unrun tests pending. A manual message, clean exit, archive checksum or compiled bridge cannot stand in for a different gate.

Retain failure receipts, old release debug information and the game-compatible recovery/hotfix path. Confirm that a new release is attributed to its own build and that optional reporting failure does not violate the game's documented offline/lifecycle behavior.
