# Post-launch support, recovery and project handoff

Use for launch readiness, maintenance planning, incidents or transferring responsibility. Match support promises to the actual game/team; do not invent a live-service roadmap, uptime contract or recurring automation.

## Operate a report-to-fix path

Establish the monitored support destination, responsible owner, useful report fields and escalation criteria. Separate defect reports, access/purchase issues, feedback and community moderation where relevant. Make known issues and supported versions/languages understandable. Do not collect unnecessary personal data or imply reports are actively watched when no owner exists.

Preserve build/platform/profile context and a safe reproduction. Triage by player harm and recovery, not just event volume: a single reproducible progress-loss report may outweigh many cosmetic warnings. Deduplicate while retaining different affected versions/accounts/conditions. Use the diagnostics guide's real coverage limits; silent monitoring does not prove an unaffected population.

Prepare a correction in isolation, test affected and preservation paths, create a new candidate and update its symbols/configuration/receipts. Verify the distributed update and version-specific support notes. Confirm that an error-report dashboard groups the new build correctly and that a resolved issue has actual retest evidence.

## Rehearse recovery and backups

Identify the authoritative source, editable media, dependency/toolchain records, signing/credential custody, service configuration, save schemas and release archives. Define recoverable backups appropriate to the project, without copying secrets into general repository exports.

A backup is useful when it can be restored. Rehearse an authorized isolated source/build reconstruction or save recovery, verify contents and meaningful behavior, and record missing dependencies. Preserve newer/unknown-field records and reset generations according to the save contract. Do not test restoration by replacing the owner's live working tree or player profile.

For an incident, preserve evidence before remediation, define affected scope, use a bounded safe fix and verify recovery. Avoid repeated destabilizing reproductions or broad destructive cleanup. Rollout pause, client rollback, save recovery and server restoration are different actions with different constraints.

## Maintain dependencies and service commitments

Track dependency/SDK versions, supported platform requirements, known incompatibilities and expiring operational prerequisites in the existing project record. Prioritize changes with demonstrated risk or required platform compatibility; do not auto-upgrade every dependency or introduce a new service because it is fashionable. Re-run the relevant package/account/device gates after material SDK changes.

If the product depends on an online backend, paid infrastructure, user-generated content or remote configuration, define the owner, failure behavior and operational obligations for those actual systems. Discuss any end-of-service and data/export decisions before promising permanence. An offline game does not need a server, moderation organization or cross-store account system by default.

## Hand off an operable project

Provide current design decisions, architecture/entry points, source and editable masters, actual build/check commands, pinned tools/dependencies, content/translation registries, private rights/credential custody instructions, accepted artifacts/debug information, outstanding defects and support ownership. Keep secrets in their secure system and reference access procedures rather than embedding values.

Include an environment and provenance manifest so a future developer can identify the compiler/engine, dependencies and source that produced a release. The [Library of Congress software/game preservation guidance](https://www.loc.gov/preservation/resources/rfs/software-videogames.html) illustrates why source, distribution artifacts and environment/context records are distinct preservation materials; it is not a requirement to publish proprietary source or credentials.

Deliver the restore/handoff evidence, remaining access gaps, current supported scope and next accountable action. A polished README or copied ZIP alone does not establish that another person can build, diagnose and maintain the game.
