# Release package audit

Use for a release candidate or update when the task includes package inspection,
patch integrity or protection. Identify the actual platform, engine, build,
distribution channel and whether the game has a server or update service.
Inspect the files that will be shipped, including loose files and store-specific
staging. Keep the original build, prior release and player data intact.

## Package and update checks

- Compare the new package with the prior verified release by path and hash.
  Report added, changed and removed files, size changes and unexpected private
  files. Review source maps, debug symbols, development menus, credentials,
  signing keys, environment files and repository metadata against the release
  and crash-reporting needs. Retain matching symbols privately when needed.
  Treat heuristic secret detections as leads, redact values, and inspect
  false positives before altering files.
- When a patch channel exists, verify its transport and origin authentication
  against the actual update architecture. A checksum stored beside a modified
  package does not establish authenticity. For signed artifacts, keep private
  keys outside the package, bind verification to an independently trusted key,
  and test changed, missing and extra files with disposable copies.
- A static scan or an exit code establishes only the checks actually performed.
  Keep evidence for the shipped artifact distinct from configuration, source
  tests and runtime acceptance. Record coverage gaps and unobserved outcomes.

## Optional Game Release Guard

Game Release Guard can provide a read-only audit and an offline patch comparison
when available. Discover the actual version and supported engine/profile on the
worker. Provide an explicit offline or online profile when project facts are
known. Inspect reported signals and skipped checks instead of treating detection
as proof of architecture. Example commands, for owned builds:

```sh
grg audit /path/to/project --build /path/to/release --profile offline
grg patch-check /path/to/new-release --baseline /path/to/previous-release
```

Retain reports privately and use a disposable staging copy for any requested
modifications. Protection, encryption, obfuscation, stripping and store-wrapper
work change the release: first inspect the exact operation and existing user
authorization. Preserve version-matched symbols, original binaries and a tested
rollback. Evaluate save compatibility, reflection, plugins, patching and
performance against the resulting build.

For Godot PCK encryption, verify exact engine/export-template and key
compatibility, selection filters and loose-file coverage using the relevant
version's documentation. Verify behavior in a real package before claiming
protection. For a Steam wrapper, retain the original binary and check the
actual upload, signing order and installed test-branch behavior.

Source reviewed at commit
[8039846](https://github.com/huangzhuzhu75-bit/game-release-guard/tree/80398463b27e01c1f01057d9a1f31f3a9de42673).
Its documented coverage varies by engine and version. Review its license,
third-party dependencies and current documentation before using its tools.
