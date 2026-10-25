# Validation, beta, packaging and launch

Use for focused checks, a full regression, performance work, a distributable build, beta preparation or launch operations.

## Scope the acceptance

Match coverage to the change. For full regression, inventory gameplay/rules, transactions, saves/migration/history, progression, story transitions, UI/input, audio, graphics, performance and each claimed platform. State cases that need real hardware/accounts rather than pretending headless coverage proves them.

Use the project's pinned engine/templates and maintained test/build commands. Discover them with `read_file` and `search_files`; execute verified commands through `terminal` with explicit working directory and bounded runtime. Do not invent a standard build command or upgrade dependencies to make one error disappear.

Serialize engine/game processes on a shared host and use isolated projects/profiles. Respect current host authorization and execution suspension. Enforce timeouts and close owned processes; do not terminate unrelated editors or games.

Record the source/build identity, fixture scope, invocation, results and cleanup. Preserve failures and explain corrected fixture assumptions. A renamed failed report is not a pass.

## Behavior and presentation

Exercise actual user flows: onboarding, selection/cancellation, purchases, loss/retry, rewards, chapter/endgame transitions and reopening. Use deterministic fixtures where useful, but distinguish assisted runs from normal difficulty or balance evidence.

Once the first integrated scene exists, validate the actual entry scene and its imported scripts early through the authorized pinned-engine path. Model/save tests can pass without loading a broken menu, undefined key constant or entry-only dependency. Separate an import/compile pass from ordinary startup and player interaction; none substitutes for the next.

Exercise the controls the game actually documents in their relevant states, including both directions of pause/resume and loss/retry where supported. Enter/Space or their platform equivalents must activate the focused choice; navigating to a destructive choice must not activate it, and a documented safe Cancel default must preserve the live state. Verify the observed result after each input. Do not replace a failing advertised key with an alternate working control and call that key accepted; retain the failure and any explicitly authorized contract correction.

Review actual native/browser game screens for visual changes at supported sizes. Include dense rosters, long names/descriptions, modals, title/story cards, inventories, large text and focus states as relevant. Physical audio/controllers/phones and OS DPI require their real devices when claimed.

For a playable phone/browser delivery, apply [mobile-web.md](mobile-web.md): a downloadable export, static gallery, narrow desktop viewport and real phone session are different evidence. Validate the actual hosted entry path, input, readable HUD, lifecycle and persistence without replacing the native game with a separate imitation.

Profile the changed paths with representative saves. Measure rather than infer frame pacing, startup, storage, memory or responsiveness. A frame cap bounds rendering work but does not prove every interaction is fast. Smaller archives do not prove reduced runtime memory.

For milestone/full-game acceptance, apply the relevant gates in [player-quality.md](player-quality.md): complete journeys and failure recovery, interaction timing, progression/economy, content consistency, randomized sequences, claimed access paths and sustained target-device behavior. Define justified budgets and report the observed scope. Passing automated checks leaves human judgments pending until observed.

## Freeze and verify the candidate

Keep working source separate from accepted downloads. Create a fresh candidate directory and bind its build ID to source, rules, dependency/media versions and package hashes. Retain prior releases and necessary symbols privately.

Check the exported executable/data files, required notices and resources. Perform appropriate exact-package tests and actual exported startup/shutdown. Read back the final archive, not merely the export directory; verify its entries and playable extraction instructions. Native signed-store acceptance remains distinct from a standalone executable boot. Follow the player-facing instructions from a fresh extraction and verify that their working directories, commands and local links match the files actually shipped.

A source-ready feature is not in an older ZIP until it is deliberately packaged and accepted. Never publish a visual asset, web build, store upload or public sharing link beyond the requested authorization. When the owner has already authorized the specific publication/destination, finish it without asking the same question again.

## Private beta and launch

Use unfamiliar players to identify concrete friction: the first decision, tutorial comprehension, risk/cost recognition, loss explanation and willingness to replay. Tie observations to build/rules versions; separate anecdotes, assisted test runs and measured cohorts.

Follow [playtesting.md](playtesting.md) for neutral tasks, assistance recording, evidence versus interpretation and retesting without learning effects. A guided tutorial win is separate from an unassisted next decision. Maintain impact-ranked release blockers and explicit dispositions for deferred issues; do not hide failed required gates behind an overall green test count.

Prepare accurate store copy and representative screenshots/trailers. Only advertise supported languages, devices and accepted services. Keep future features out of current promises. Use references to understand positioning without copying their distinctive assets or claiming unverified parity.

Treat marketing production as a real parallel deliverable: approved positioning/claims, capture source/build, editable logo/key-art/video masters, platform/locale exports, store previews, press/creator materials and their rights. Use the marketing-production skill if available; distinguish prepared assets from accepted storefront metadata and published/readback-verified pages. A build-ready gate does not pass submission/marketing automatically.

Use [publishing-operations.md](publishing-operations.md) for rights/disclosures, review sequencing, demo/full save compatibility and release controls. Use [localization.md](localization.md) for actual multilingual production and [support-handoff.md](support-handoff.md) for incident ownership, restore/hotfix rehearsal and operational transfer.

Establish a monitored support destination, a defect queue and a report-to-fix rehearsal. Verify migration/recovery and a private hotfix before public promotion. A binary downgrade can damage newer saves unless read/write compatibility is proved; otherwise prefer a forward recovery fix.

## Deliver

Give the user the requested preview/download, build identity, brief changes, meaningful validation and material limits. For a release handoff, adapt [../templates/release-receipt.md](../templates/release-receipt.md) into the project's existing format. Keep source-ready, package-verified and device/store-accepted claims separate.
