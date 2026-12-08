# Browser and phone Web releases

Read when the requested target is a playable Web build. Preserve the existing game and derive a staged platform copy when wrappers/settings need adaptation. Discover the pinned engine's actual Web capabilities and current official target requirements; do not impose this reference's choices on unrelated desktop, mobile-native or other-engine targets.

## Export and source identity

- Verify the actual engine version/binary and obtain its matching official Web export template. Check the archive/hash, selected member and export options before running a guarded import/export. Use the target renderer supported by that pinned version.
- Choose single-thread versus threaded Web exports from the intended browser/device and hosting requirements. For a Godot/iPhone target, a supported non-threaded template can avoid cross-origin-isolation requirements; verify this against the pinned release. Do not disable threading globally or assume one setting supports every engine/browser.
- Stage changes in a new owned copy, preserve native releases and enumerate changed settings, wrapper files and adapters. Compare original gameplay/view/save files by path and hash before claiming they are unchanged. A read-only HUD or lifecycle adapter remains coordinator-authored integration work.
- Keep preset identity unique across retries, fixed template paths verified on the worker, and every export/log/receipt directory created during preflight. Record the exact exported HTML, loader, engine/data payload, worker files and notices that will be served.

## Playable phone presentation and input

Treat logical canvas backing size and displayed CSS size as separate contracts. A fixed logical viewport may preserve an existing native layout but shrink its labels to unreadable text on a phone. Measure the effective displayed dimensions, inspect both supported orientations and provide a readable adaptive HUD or revise the layout when necessary. A responsive canvas alone is not a usable mobile port. Read-only external HUD data must come from current game state; do not simulate outcomes to make it appear playable.

Use the actual input surface supported by the pinned engine. When a Web wrapper translates touch into keyboard/actions, verify the delivered key/action mapping on the exported game; a mock event test cannot accept real Web gameplay. Cover simultaneous movement/action, diagonal input, press/release, pointer cancellation/lost capture, focus changes and app/background transitions. Release held input on blur/hidden/page exit. Pause an active run through the game's supported path when required; returning to the page must not accidentally resume a run the player already paused.

Provide visible loading/progress, failure/retry and exit/back controls. Begin engine/audio startup through the browser's required user gesture. Keep touch targets, safe-area insets, scrolling and game controls usable without mandatory fullscreen. Verify menu, play, loss/win, retry and confirmation screens; labels and availability should match the current state. Avoid mapping a generic Back button to a key that quits the engine from its title screen.

## Persistence and access

For several games on one origin, use a distinct engine user-directory and browser persistence mount/database namespace per game, and ensure the shell's mounted path matches the engine's effective user path. Verify the pinned engine's path semantics rather than assuming a CLI override exists. Test real save/reload with the same browser profile and confirm another game does not overwrite it; a fresh profile or an in-memory scene reload proves a different fact. Explain that browser-local records are separate from desktop records/cloud sync and can be removed when website storage is cleared.

Reuse the authorized Site/project and audience when adding playable routes to an existing gallery. Preserve existing gallery content, access restrictions and same-origin authentication. Do not create public tunnels, bypass tokens, cross-origin workarounds or a broader audience merely to make a game load. Test the actual authenticated route and error behavior; a private deployment response is not proof that the game payload passed the access gate.

## Hosting transport, only when needed

Prefer the engine's ordinary supported export and the host's native compression. Measure the largest file, provider limits, download size, MIME types and caching before adding a transport adapter. If a hosting limit requires a shared compressed engine file, share it only between byte-identical engine payloads, retain raw and compressed hashes and verify exact decompression readback. Keep native originals and editable sources outside the publication payload.

A custom fetch/decompression adapter needs its own small failure suite and real-browser acceptance:

| Case | Required behavior |
|---|---|
| Scope | Intercept only the intended same-origin engine URL and method. Preserve unrelated requests, authentication and relevant request cancellation. |
| Format | Accept the expected gzip or already-decompressed WebAssembly magic; reject HTML login/error responses and malformed/truncated downloads. Avoid double decompression. |
| Response | Return a streaming WebAssembly response with the correct MIME type and truthful decoded-length metadata when supplied. Verify the engine's streaming/fallback path actually starts. |
| Failure | Propagate non-success HTTP responses, network/read/decompression errors and aborted fetch/stream cancellation to a useful retry state. Unsupported decompression must report a real prerequisite. |
| Cache/version | Bind the shared file to the exact engine hash/version; invalidate dependent payloads on change. Do not enable a service worker/PWA cache without testing update, offline and private-access behavior. |

Read back the publication archive against its staged payload: names, sizes, hashes, integrity, required notices and absence of source caches, player profiles or credentials. Bind the deployed commit/archive to that receipt and preserve prior deployments/attempts. Compression success does not prove playability or authentication.

## Acceptance boundaries

Use real exported Web gameplay for the promised interactions, normal save/reload, resize/orientation, input release, lifecycle pause, audio startup and observable errors. Keep a pure wrapper/transport test, desktop-browser gameplay, phone-sized browser layout and physical iPhone acceptance as separate gates. Record the tested browser/OS/viewport and exact payload hashes. Do not report physical touch/device acceptance from synthetic events or an emulated narrow viewport; leave it pending with precise next steps when hardware is unavailable.
