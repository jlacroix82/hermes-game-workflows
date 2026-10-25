# Store integrations and release services

Read for claimed store features and their actual SDK/configuration/device gates. This is a provider map, not an assertion that every game needs every service. Recheck current official requirements for the engine, packaging, account and target before compiling or submitting.

## Capability map

| Provider | Runtime/service choices | Portal and release choices | Separate acceptance |
|---|---|---|---|
| Steam | Steamworks identity/lifecycle, stats/achievements, selected Steam Cloud mode, Steam Input/overlay and entitlements where relevant | App/depot/package/branch setup, launch options, SteamPipe build/depot mapping and tester access | Real Steam-client launch, account-specific features, offline/reconnect, cloud restore/conflicts and target OS/input checks |
| Microsoft Store / Xbox ecosystem | Appropriate Windows Store licensing/purchase APIs; Xbox services only when the title has the relevant access/configuration and uses a supported integration | Partner Center product identity, distribution/package model and signing; Xbox title/service/sandbox configuration is a separate track | Actual intended package/distribution, license/entitlement state, and authorized Xbox accounts/sandbox/device behavior for each promised service |
| Apple iOS | Appropriate Game Center features, selected iCloud save technology, StoreKit only for actual purchases | App Store Connect app and bundle identity, Apple team/capabilities/provisioning, Game Center definitions, iCloud container/environment, TestFlight and signed submission | Signed installed iOS build, real service accounts/devices, lifecycle, save restore/conflicts, and StoreKit test flow where applicable |
| Google Play | Play Games identity/achievements/leaderboards, selected cloud save provider, Play Billing only for actual purchases | Play Console application/package and signing configuration, PGS linked app/project/credentials/testers, feature definitions, internal testing and release track | Play-distributed signed build, actual signing certificate identity, service account access, physical-device lifecycle, save restore/conflicts and billing test flow where applicable |

Keep store distribution, identity, save transport, achievements and purchases separate. Shipping through a store does not automatically enable its gaming services or synchronize arbitrary game files. A general Windows Store listing does not itself establish Xbox services access or a console release. An Android build working locally does not prove its Play-installed signing/authentication configuration.

## Accounts, IDs and hardware handoff

Request only prerequisites for the selected features and report exact remaining items. Distinguish public identifiers from secrets; private signing material belongs in the owner's trusted local/CI setup.

| Target | Public/configuration identifiers to establish | Owner/account and test environment | Build/test prerequisites |
|---|---|---|---|
| Steam | App ID, required depot IDs, package/branch/launch mapping, achievement/stat API names, cloud file rules or API selection | Approved Steamworks partner access and app permissions, test licenses/accounts | Matching SDK/plugin, chosen OS toolchains and real Steam-client tests; second device if cloud restoration is claimed |
| Microsoft | Store/product/package identity and selected distribution model; Xbox Title ID, SCID, MSA App ID and Sandbox ID as required by an approved integration | Partner Center product access, signing/distribution setup; separate authorized Xbox services/partner/test account access as required | Supported Windows/package tooling; supported GDK/other SDK integration and authorized test environment for the chosen Xbox features |
| Apple iOS | Team ID, bundle/App ID, numeric App Store Connect app identity, Game Center achievement/leaderboard IDs, selected iCloud container/environment, product IDs if purchases exist | Apple developer/App Store Connect roles, capabilities/provisioning, relevant test accounts and TestFlight access | Supported Apple build/signing toolchain on an authorized compatible Mac/build host and physical iOS devices; second-device saves where claimed |
| Google Play | Permanent package/application ID, PGS game/project/application identifiers as required, linked credentials/certificate fingerprints, feature/product IDs | Verified Play Console access, linked services configuration, authorized testers/accounts and testing track | Matching Android SDK/toolchain/plugin, secure signing setup and physical Android devices; use the actual Play app-signing certificate for the distributed build's auth configuration |

Do not invent permanent application IDs, create paid accounts, accept terms, reveal keys or publish definitions/builds as a side effect of a local integration task. Missing onboarding does not prevent useful adapters, local behavior, configuration validation and mocks; it does prevent claiming real service acceptance.

Keep account/tester emails, device UDIDs and access details in an appropriate private setup record rather than a public identifier manifest. Steam development AppID helper files must not accidentally ship in uploaded depots; validate the actual client launch path. Google Play track membership, PGS testing access and Billing license-test access are separate; track membership alone does not make purchases free.

## Identity and lifecycle

Keep current service identity separate from device settings and local game profile identity. Handle declined/unavailable authentication according to the game's offline/online promise. Cancel stale callbacks after logout/account switch; do not upload account A's local records to account B. Include resume, suspension, overlay focus, client shutdown and network restoration in real target tests.

Do not use a store user identifier or access token as an unreviewed universal cross-store account system. Confirm within-store versus cross-store saves explicitly. If cross-store continuity is desired, identity, backend, data ownership and recovery become a separate approved project.

## Cloud saves

Select the actual technology per provider: for example Steam Auto-Cloud versus API control, a suitable iCloud/CloudKit approach, Play Games Saved Games or another approved provider, or an eligible Xbox save integration. Avoid two transports independently writing the same path. Verify the chosen feature's access, storage model, lifecycle, quotas and conflict tokens in current documentation.

For Apple, GameKit saved games use iCloud prerequisites and do not provide automatic synchronization of arbitrary game files. Verify container/entitlements, iCloud account/Drive requirements and conflict handling for the chosen implementation. If CloudKit is selected, development/production schema deployment is distinct from copying records and from StoreKit testing.

Define ownership, schema/version compatibility, atomic local writes, cloud revision/conflict handling, reset generations, and recovery before syncing. Keep authoritative local lifetime facts and independent branches intact; neither "newest device clock wins" nor blindly unioning every field is a sufficient conflict policy. Device-only preferences and diagnostics need not follow the voyage across devices.

Acceptance needs same-account second-device restore, existing progress, offline divergent branches, reconnect, interrupted/full-storage writes, account switch, incompatible/newer saves and intended reset/new-game behavior. Inspect actual remote state and final local facts; a mocked callback or one device reopening is insufficient. Adapt merge semantics to the game's records and actual provider rather than assuming every service behaves identically.

## Achievements, stats and optional leaderboards

Use stable logical game-event IDs with provider mappings. Store earned local facts and pending acknowledgements separately so reconnect/retry is duplicate-safe. Read/initialize provider state where its API requires it before submitting updates; verify visibility and persistence after restart. Do not fabricate previously unrecorded achievement history or grant awards on previews.

Test hidden/incremental requirements, repeated callbacks, offline earning, existing unlocks, changed account and the actual provider UI where relevant. Sandbox/reset options differ. In particular, do not assume every Game Center feature shares StoreKit's purchase sandbox; isolate test accounts and inspect the feature's documented environment before altering records.

Only add leaderboards when the design needs them. Decide score authority, score validation, reset/season policy and abuse handling before treating client-reported totals as trusted competitive results.

## Entitlements, purchases and optional DLC

For a premium game, establish the actual ownership/license and offline policy without adding an in-game shop by default. Where purchases exist, use the provider's supported APIs and documented verification approach; never embed server credentials in the client. Distinguish platform checkout acknowledgement, verified entitlement, fulfilled content and durable local state.

Exercise cancellation, pending/deferred purchase, duplicate/replayed transaction, interrupted fulfilment, restore, refund/revocation, account change and offline behavior as relevant. Use the actual provider's test/sandbox configuration and supported signed/distributed test build. Grant content exactly once under the chosen transaction model; a fake success callback is not purchase acceptance.

## Release operations and completion

Keep privileged upload/signing automation separate from runtime code. Store release tooling includes artifact/identity validation, private debug-symbol handling, dependency/license notices, accurate data/feature disclosures, listing assets and test-track/branch routing. Runtime SDK configuration does not finish the storefront or submission review.

Treat initial upload, rollout/release, tester invitations and permanent portal changes as distinct authorized actions. Prepare local artifacts and reviewable configuration first; use existing authorization when the user has specified destination and contents. Retain exact receipts for the signed/exported build and provider acceptance, with pending hardware/account gates named.

## Primary sources for implementation-time verification

- [Steamworks SDK integration](https://partner.steamgames.com/doc/sdk/api), [Steam Cloud](https://partner.steamgames.com/doc/features/cloud), [stats and achievements](https://partner.steamgames.com/doc/features/achievements), and [SteamPipe uploads](https://partner.steamgames.com/doc/sdk/uploading).
- [Microsoft Store publishing setup](https://learn.microsoft.com/en-us/windows/apps/publish/get-started), [Windows StoreContext](https://learn.microsoft.com/en-us/uwp/api/windows.services.store.storecontext), and the chosen Xbox service's access/configuration documentation. Verify the intended route rather than treating GDK availability as platform approval.
- [Microsoft public GDK boundaries](https://github.com/microsoft/GDK), [Store app identity](https://learn.microsoft.com/en-us/windows/apps/publish/view-app-identity-details), and [Xbox service configuration identifiers](https://learn.microsoft.com/en-us/gaming/xbox-live/test-release/portal-config/live-service-config-ids-mp) for exact access/identity handoff.
- [Apple Game Center](https://developer.apple.com/game-center/), [CloudKit](https://developer.apple.com/icloud/cloudkit/), [StoreKit testing](https://developer.apple.com/documentation/storekit/testing-in-app-purchases-with-sandbox), and [TestFlight](https://developer.apple.com/testflight/). These services have distinct environments and capabilities.
- [Game Center testing environments](https://developer.apple.com/help/app-store-connect/configure-game-center/overview-of-testing-game-center) and [GameKit iCloud saved games](https://developer.apple.com/documentation/gamekit/saving-the-player-s-game-data-to-an-icloud-account) for the relevant account/environment boundaries.
- [Play Games setup](https://developer.android.com/games/pgs/console/setup), [Play Games Saved Games](https://developers.google.com/games/services/common/concepts/savedgames), [Play app signing](https://developer.android.com/studio/publish/app-signing), and [Play Billing testing](https://developer.android.com/google/play/billing/test).
