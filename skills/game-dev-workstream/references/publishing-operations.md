# Publishing, rights and launch readiness

Use for submission preparation, commercial release, a demo/event milestone or a launch audit. Store requirements change; verify current primary documentation for the actual product, territories, account, distribution route and event edition. Record requirements separately from internal recommendations. This is a preparation workflow, not blanket legal or certification approval.

## Keep approvals on the critical path

Maintain a submission matrix for product identity, accounts/roles, ratings/content survey, privacy/data/SDK disclosures, rights/notices, required metadata/assets, feature/language claims, signed artifacts, review state, test distribution and release control. Track metadata and build checks independently where the selected provider requires them, without assuming every store has separate reviews. Determine whether approval triggers automatic publication or waits for a manual/scheduled action, and establish the owner's intended release mode before submission. A pending required gate must remain pending even if the code is complete.

For dated obligations, record the source link, checked date, actual deadline/time zone, owner, dependencies and contingency. Refresh volatile review timings, waiting periods, price/discount restrictions, demo-event eligibility and release controls before committing a public date. Do not hard-code one storefront's rules into every platform.

Use [Steam's review process](https://partner.steamgames.com/doc/store/review_process), the actual [Apple submission workflow](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review/), [Google Play publishing controls](https://support.google.com/googleplay/android-developer/answer/9859654?hl=en), and the selected [Microsoft Store submission route](https://learn.microsoft.com/en-us/windows/apps/publish/get-started). Verify first-release versus update behavior; an approval or managed-publishing feature does not imply the same release controls everywhere.

For example, Steam has distinct page/build sequencing; Apple exposes release-mode choices; Google Play managed-publishing availability differs for first availability; Microsoft submission defaults depend on the route/options. Verify the chosen controls in the actual account before treating an approved product as safely held for launch. Do not promise that all providers wait for a final manual button.

## Establish rights, credits and truthful disclosures

Inventory engine/native dependencies, artwork, fonts, audio/music, video, translations, contractor work, branding and other shipped/promotional material. Retain source/provenance, actual terms/permission, applicable distribution and marketing/streaming use, attribution/credits and unresolved restrictions. Treat ambiguous rights as a concrete owner dependency; do not infer ownership from file possession or label all free/generated assets commercially cleared.

Build notices/credits from the actual dependency and asset inventory, verify they are accessible in the distributed product, and include required companion notices. [Godot's license guidance](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html) is an engine-specific starting point; the game also needs its own third-party review. Keep private contracts and signing material out of public press kits/archives.

Complete content/age-rating and privacy/AI/SDK declarations from actual shipped content and behavior, including dormant or conditional content when the relevant platform requires it. For example, inspect the current [Steam Content Survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) rather than answering from a simplified trailer. Store acceptance does not resolve every independent license or rights question.

Reassess affected ratings, privacy/AI declarations, notices and claims when content, SDKs, data behavior or permissions change. Keep the declaration tied to its actual submitted version; prior approval does not prove a materially changed release is still accurately described.

## Specify demo versus full-game behavior

Decide whether a demo serves comprehension testing, discovery, an event or purchase evaluation, then define its start, representative content, stopping point, CTA, feedback route and update/support owner. Verify demo app/package identity, dependencies and its own store/feature requirements. Scope demo language/input/cloud/achievement claims to what that artifact actually includes.

Choose the distribution route per store before building a generic demo plan. [Apple App Review Guideline 2.2](https://developer.apple.com/app-store/review/guidelines/) directs demo, beta and trial versions to TestFlight rather than an ordinary App Store submission. A Steam-style public demo app is therefore not a universal mobile release pattern; verify the allowed product/testing route for the actual submission.

Choose save/profile separation and demo-to-full transfer explicitly. Test new/old demo saves, full-game saves, reset, uninstall/reinstall, account/cloud behavior and repeated completion as relevant. Prevent a demo from overwriting full progress or granting irreversible full-game rewards by accident. Transfer only through a versioned, tested contract; never assume a shared filename is safe.

Link event readiness to an accepted artifact, eligibility and current deadlines, accurate page/media, a support contact and a disable/hotfix plan. [Steam demo documentation](https://partner.steamgames.com/doc/store/application/demos) and [Next Fest guidance](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest) describe platform choices; an attractive trailer alone cannot pass the playable-demo gate.

## Prepare the launch operation

Assign owners and checkpoints for final candidate/symbols, server/service readiness if used, prices/territories, approved metadata, support and known issues, announcement/media drafts, release controls and post-release readback. Identify exact artifact/branch/test-track destinations. Work backward from dependencies rather than announcing a date to make the plan look complete.

Prepare an incident decision: pause new distribution where supported, communicate accurate known issues, preserve affected saves/diagnostics and ship a compatible forward fix. Halting distribution does not downgrade installed copies. Where restoring an earlier binary is supported, it does not automatically reverse save, schema or server changes. A binary downgrade needs proven save/schema compatibility and platform support; never make it the default recovery recipe.

Keep distribution containment separate from repair of already modified saves/server state. Steam build/branch selection, [Apple version-update recovery](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version), [Google rollout halting](https://support.google.com/googleplay/android-developer/answer/6346149?hl=en) and [Microsoft gradual rollout](https://learn.microsoft.com/en-us/windows/apps/publish/gradual-package-rollout) have different effects. Apple requires a new version rather than directly restoring an earlier one; rollout halting on other platforms does not downgrade existing installations. Check current update/full-rollout/first-release eligibility and retain a tested forward-recovery path.

Publication, spending, key distribution, tester/press messages, permanent portal changes and irreversible release actions require authorization for the actual scope. Finish local drafts, artifacts and reviewable settings first. Respect existing specific authorization instead of repeatedly asking for it; do not infer external actions merely from research or asset preparation.

Deliver a ready/pending/failed matrix with evidence, exact owner actions and dependencies. A release handoff must let the owner see what is approved, what is playable, what is publishable and what has actually gone live.
