# Playable browser ports and phone input

Use when a game is being exported for browser play or adapted for touch. Keep the game's established rules and native source separate from the platform shell. This guide supplies acceptance decisions; it does not depend on another skill, a particular hosting service or an installed engine adapter.

## Establish a real browser target

Discover the pinned engine version, browser export support and target browser/device. Use version-matched templates and primary engine documentation or source for uncertain runtime APIs. Verify startup through the exported entry page before claiming browser support. A native package, screenshot gallery or second implementation of the rules is not the requested playable port.

Preserve original native sources and releases. Keep browser settings, input/lifecycle adapters and evidence in owned staging, with exact source/dependency identities. Attribute platform/runner assistance separately from the game author's work. A port should expose supported actions, not inject wins, fabricate records or silently make outcomes easier for a demo.

For Godot only, confirm the actual pinned release's Compatibility/WebGL requirements, template names and thread support. Single-threaded exports can avoid isolation-header requirements on compatible targets, but their successful startup still needs browser evidence. Confirm input event targets and available JavaScript interfaces in that release; do not invent a public input API. If dispatching keyboard events, exercise them through the real canvas and game handler, not only a mocked event listener.

## Make controls follow real state

Inventory the game's advertised actions and phase transitions first. Map touch controls to the original command path, and derive labels, enabled states and HUD values from actual read-only game state. A duplicate JavaScript rules model will drift. Poll only the small visible state needed at a bounded rate, or subscribe to maintained events; avoid repeated heavy snapshots. Keep rapidly changing counters out of repetitive screen-reader announcements.

Use phase-specific actions: Begin, Pause/Resume, Retry after loss and End Day are distinct contracts even when they share a physical key. Test title, active play, pause, confirmation, win/loss and retry separately. A Retry label attached to a key that only works after loss is misleading during play. An Escape mapping that safely opens a confirmation during play may quit from the title screen; expose it only in the appropriate state. Cancel remains a distinct safe action.

Explain unusual mechanics in the control copy. For coupled or opposing movement, state which pieces move in which directions and what a blocked input does; verify whether it consumes a move. Do not describe every motion as ordinary one-piece movement. Ability copy must match actual replenishment and costs: releasing an ability is not passive recharge unless the game implements it. Show actionable resource costs and the real rejection feedback for unavailable actions.

For held inputs, support pointer capture, pointer cancellation, lost capture and release outside the button. Release all owned actions on blur, page hide and visibility loss. Track input ownership/reference counts when several fingers or controls share one action so releasing one does not cancel a still-held action. Exercise diagonal movement, simultaneous movement plus ability, independent release and interrupted gestures through the actual exported game.

## Keep the game readable at phone scale

Measure both the canvas backing resolution and its CSS display size. A large logical viewport can preserve native layout while producing unreadable text when shrunk to a narrow phone. Inspect the composed page in portrait and landscape, with safe areas, browser chrome, long feedback and all visible controls. Do not accept a screenshot solely because nothing geometrically overlaps.

Choose a responsive in-game layout, a readable external HUD backed by real state, or another deliberate presentation that fits the game. Do not replace all labels with tiny scaled text or fake state outside the canvas. Verify critical numbers, action costs, results and errors can be read at the intended physical size. Keep touch targets and spacing usable without depending on fullscreen; recommend landscape only if it is actually the supported experience. State unsupported orientations honestly.

## Handle lifecycle and storage deliberately

Backgrounding a real-time game must not leave movement or abilities held. Pause only an actively playing run, using its existing pause transition. Returning to the page must not automatically resume a game the player had already paused; require an explicit resume where appropriate. Verify pause/resume in both directions and visibility interruption while already paused. Turn-based games may need only input release and state preservation rather than an invented pause phase.

Use the user gesture required by the target browser to start audio/runtime work, with a visible loading, failure and retry path. Keep ownership clear: an expired login, failed download or unsupported runtime is not a game loss. Avoid introducing stale service-worker caches unless offline support is intended and version invalidation is verified.

Give different games/projects distinct browser persistence namespaces at the engine's actual storage boundary. Verify write, reload and cross-game isolation; do not assume a distinct URL automatically isolates a shared-origin virtual filesystem. For Godot, verify the release's custom user-directory and exported persistence-path behavior together. Preserve native save formats and existing player records. Describe browser-local records accurately; private browsing, cleared site data and separate browsers may not retain or share them. Do not call this cloud synchronization.

## Deliver and verify the exact hosted game

Read back the final archive and hosted files; check entry paths, engine scripts, data package, required notices and fetch failures. If distribution requires compression or a shared engine binary, verify decompression restores the exact original bytes and correct runtime MIME handling. Keep authentication and audience unchanged unless the user authorizes a change. Do not turn an access failure into a public bypass.

Accept each game through its ordinary entry and touch controls, an observable gameplay result, loss/retry or cancellation where relevant, and a saved-record reload. Check input release/lifecycle and readable feedback in the actual hosted build. Serialize resource-heavy game/browser runs under the host's policy; opening three playable tabs simultaneously can invalidate performance and stability observations.

Distinguish export/format validation, desktop-browser gameplay, touch-event simulation, a narrow desktop viewport and a physical iPhone/Android session. Only the last establishes that particular device/browser behavior; a desktop width is not a physical-device check. Record remaining device, audio and performance gates explicitly. Keep failed attempts and original artifacts so a wrapper, game, runtime or host regression can be identified without guessing.
