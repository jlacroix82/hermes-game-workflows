# Crash, error and diagnostic reporting

Read before selecting or embedding a reporting backend. Choose coverage from the game, engine/version, script language, exported targets and actual SDK capabilities. Recheck the pinned SDK's documentation when implementing; a capability available on one platform may be absent on another.

## Specify what is being reported

| Signal | Capture boundary | What does not prove it |
|---|---|---|
| Handled game/rule error | Explicit error event with safe context | An event reaching HTTP ingestion does not prove automatic script/native capture |
| Unhandled script/managed exception | Engine/language integration and release-mode stacks | Merely printing a line or receiving one manual test message |
| Native engine/plugin crash | Target-specific handler, runtime integration, dump/stack and matching symbols | A custom JSON sender or the presence of a plugin in source |
| Hang/ANR | Documented platform watchdog/store diagnostics or suitable supported instrumentation | An unclean-exit marker, generic timeout or crash count |
| Forced termination/resource kill | OS evidence plus qualified session context when available | Assuming every missing clean-shutdown flag means a crash |
| Performance regression | Relevant frame/startup/operation/resource measurements | Crash-free sessions or average FPS alone |

Maintain a capability matrix by provider, target, engine and script language. Include gaps such as unsupported web/native coverage, missing release script stacks, hang detection or custom-built-engine symbols. Keep a sanitized local support/export path when a remote service is unavailable or disabled.

## Supported SDK selection

Prefer the provider's supported engine integration when it meets the project's actual version/target requirements. For Godot, inspect the current [first-party Sentry Godot SDK](https://github.com/getsentry/sentry-godot) and its linked official documentation before installing; confirm GDScript versus .NET, architecture, native dependencies and exported platform behavior. Do not assume a generic Godot plugin or C# package covers every script/native/runtime combination.

For Godot release exports, verify release stack collection explicitly. The official SDK's setup guidance identifies engine settings needed for useful script backtraces; editor stacks alone are insufficient. For applicable Godot versions, inspect the GDScript "Always Track Call Stacks" setting and measure its release overhead. Pin the compatible SDK/engine combination and read matching versioned API documentation rather than silently upgrading the game or copying unreleased options from a development branch.

Avoid parallel automatic reporters capturing the same exception unless intentional deduplication and ownership are defined. Store diagnostics can complement a primary reporter, especially for OS/resource/lifecycle issues; they remain separate datasets with their own collection/sampling/consent limits.

## Useful events with controlled data

Include enough context to act: game/release/build identity, distribution channel, environment, OS/architecture, relevant engine/SDK version, scene or feature, event category and a bounded recent action trace. Use stable low-cardinality grouping fields and compact contexts; do not create one issue for every seed, username or save hash. Record safe seed/rules/state summaries only where needed and permitted.

Inspect actual payloads, attachments, native dumps, automatic logs, user feedback and SDK caches. Scrub secrets, account tokens, absolute user paths, unnecessary usernames/contact details, unrelated file content and raw saves. Native dumps can contain memory; a callback that scrubs ordinary structured events may not process every native attachment. Verify client and backend controls for the chosen target before claiming sensitive information cannot be sent.

Review default log attachments and device information, plus any screenshots, source context, variables or scene-tree snapshots. A "send default PII" switch does not sanitize arbitrary strings printed by the game. Test harmless private-value canaries across the actual event/attachment/cache paths. Distinguish removal before transmission from server-side removal before storage; a server scrubber does not mean the data never left the device. Consult the pinned SDK's [Godot data collection](https://docs.sentry.io/platforms/godot/data-management/data-collected/) and [filtering](https://docs.sentry.io/platforms/godot/configuration/filtering/) guidance.

Keep diagnostics, voluntary product analytics and authoritative lifetime progression separate. Do not automatically attach a player's entire history just because it exists. Set the selected enablement/consent behavior, log/attachment limits and retention policy; inspect whether initialization sends data before the setting can be applied. Honor a disabled preference across scene changes and restarts.

Use [../templates/diagnostics-contract.example.json](../templates/diagnostics-contract.example.json) as a planning example, not SDK-ready settings. Translate approved choices into the actual integration; missing values and declared capabilities remain unverified until tested.

## Nonblocking and bounded operation

Report off the game loop using the supported SDK/transport. Bound local queues, disk use, event rates, retries and flush time. Respect provider throttling and use backoff. Reporting failures must not recursively report themselves indefinitely or corrupt player records. Distinguish intentionally dropped diagnostic events from gameplay facts that must be retained.

Give a native SDK its own documented cache/database directory rather than pointing it at saves or other application data. Some native SDKs manage or clean that directory themselves. Test opt-out/deletion behavior for queued events so previously cached reports do not unexpectedly transmit after the player disables collection. Queue ownership must not leak one account's data into another account's context.

Keep development/test routing explicit. Do not embed upload/auth tokens, switch production routing silently or send synthetic errors to real projects without authorization. Public DSNs route events; they are not the credentials used to upload symbols or administer the project.

## Symbol and release pipeline

Bind the shipped release/build identity to matching engine, extension and application debug information. Determine the target's actual needs: Windows PDBs, Apple dSYMs, Linux/native debug files, Android native symbols and Java/Kotlin obfuscation mappings, or browser source maps where applicable. Not every artifact applies to every game. For Godot Android specifics, consult [Godot's native-crash diagnosis guide](https://docs.godotengine.org/en/stable/tutorials/platform/android/resolving_crashes_on_android.html).

Collect debug information from the exact build before stripping/packaging, preserve hashes and native debug identifiers, and store it privately with appropriate source access. An extension's symbols do not symbolize the engine or another third-party native library. A custom engine needs its own corresponding debug information. Release names help attribution; native image/debug IDs must also match.

Use authorized CI credentials for any provider upload. Confirm files are accepted and usable; a successful upload command alone is not a readable stack. Record symbol/mapping status per target in the release receipt and keep a known diagnostic event linked privately to its accepted release. Do not ship signing secrets, API tokens, private symbols or source bundles in the friends/public archive by accident.

## Verification ladder

1. Inspect defaults/configuration and test serialization/scrubbing with harmless local fixtures; confirm excluded fields and bounded queues without transmitting real data.
2. When external transmission is authorized, send a clearly labeled harmless handled event from an isolated test build/project and verify project, release, environment and readable context in the backend.
3. Verify the release-mode script/managed-error path using an isolated supported test mechanism; confirm actual backtraces and grouping. This is separate from native crash coverage.
4. Verify native capture/symbolication only with a documented controlled fixture on a permitted disposable process/device. Set timeouts, isolated profiles and a stop condition; do not reproduce a freeze repeatedly on an unstable host. If not run, mark native coverage pending.
5. Check offline/reconnect, rate limiting, service failure, disabled collection, queued-data handling and startup/shutdown overhead. Remote reporting failure must follow the documented game policy.
6. Rehearse report -> triage -> reproduction -> fix -> accepted package. Confirm build routing and symbols again for the final signed/exported artifact; test evidence from another package is not enough.

Use real store/OS reports as supporting evidence: [Apple crash diagnostics](https://developer.apple.com/documentation/xcode/acquiring-crash-reports-and-diagnostic-logs), [Android vitals](https://developer.android.com/topic/performance/vitals), and the relevant [Microsoft Store health report](https://learn.microsoft.com/en-us/windows/apps/publish/analyze-app-performance/health-report). Confirm their availability for the actual packaging/distribution model; no store dashboard captures every arbitrary standalone build. Preserve exact Apple archives/dSYMs and provide the corresponding Android symbols for the distributed version. Official Godot templates may have downloadable symbols; custom templates require their own exact build's debug information. Do not require an engine rebuild when matching official symbols already exist.

## Report honestly

Distinguish SDK present, initialized, event delivered, script error captured, native crash captured, symbolicated, and hang/ANR observed. Name the actual platform/build and remaining gaps. A session with no report is not automatically crash-free: coverage, connectivity, consent, sampling and force-kill behavior affect observability. Define any health metric's numerator, denominator and exclusions before using it as a release gate.
