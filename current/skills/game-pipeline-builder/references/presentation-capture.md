# Asset-family review and repeatable runtime captures

Read for batch presentation work, UI/localization checks or gameplay capture recipes. These procedures produce reviewable evidence; they do not replace creative approval, human readability review or target-device testing.

## Review related assets as a family

Choose a representative family based on the actual change: a character cast, ship fleet, icon vocabulary, animation set, font roles or related screens. Compare approved masters and new candidates at their intended gameplay scale, on the relevant background and alongside one another. Include shared anchors such as feet/waterline, crop/pivot, silhouette size, palette/light direction, edge treatment and animation timing where applicable.

Keep the approved reference revision and stable asset IDs in the review record. For generated candidates, use approved reference sheets or reusable component/rig systems when they improve consistency; generator choice is upstream and requires its own authorization. A reproducible conversion recipe does not itself establish stylistic consistency.

Useful evidence includes a labeled contact sheet and actual in-game frames. Label a composite explicitly as a review layout and retain its source images. A review layout made from masters cannot be reported as a runtime capture. For animation, inspect playback and selected frames at game speed; one still frame cannot reveal drift, incorrect events or unreadable motion. Record approval or named remaining defects before batch promotion.

## Define a capture matrix from supported promises

Use the project's actual screens/states, supported locales, viewport/aspect ratios, text scales and input modes. Select a small risk-based matrix for an iteration; use the required release matrix for acceptance. Include long translated strings, non-Latin/fallback glyphs, mixed headings/numbers, dense inventories and controller/touch focus where those are supported. Do not add unsupported locales or devices just to fill a grid.

For each case, declare:

- Stable case ID, screen/state and intended observation or assertion.
- Exact source or package identity, adapter/engine versions and isolated fixture/profile.
- State setup with seed and action trace where relevant, ready condition and capture milestone.
- Locale, viewport versus physical window size, text scale, input mode and relevant render/UI settings.
- Actual runtime capture method, raw output location, review derivative recipe and acceptance status.

Use [../templates/capture-recipe.example.json](../templates/capture-recipe.example.json) only as a conceptual record to adapt. It has no bundled executor; replace its project-specific selectors and values with real verified capabilities before implementing a command.

Read back effective client/window and viewport sizes after startup; launcher arguments are requests, not observations. Check that initialization does not overwrite a supported requested size. If window resizing is supported, resize a live session through the normal window path and verify composition, input mapping and gameplay/selection continuity at the new dimensions. Recompute coordinate targets after resizing; a crop or fresh launch at another size does not establish dynamic resize handling.

Exercise player input for interaction checks. Directly staged state is acceptable for a labeled layout fixture, but does not prove the player can reach that state. Restore locale/settings by reopening the private profile or through the project's supported settings path; do not change the user's live preferences.

## Demo recording (fidelity)

Re-record the actual build in its real window, not a staged/headless capture:

- Pages/games/extensions: visible headed Chromium window on the real GPU, driven by scripted input sent to that window only (never a background tab or off-screen canvas).
- Godot games: own window, recorded with Godot's movie writer (`--write-movie`).
- C++ games and Qt apps: record the real window.
- Sound is captured inside the program — a Web Audio tap in the page, Godot's own mixer — so a video marked "with sound" carries the game's real audio. A build with no sound tab made no sound in the recorded play; do not claim sound you cannot hear.
- Every recorded frame must be attributable to the exact build (engine version, commit, flags). Keep raw captures immutable under a run identity; store contact sheets/crops separately with pointers to the raw files and declared transforms. Hash files after capture.
- A Session panel listing the model's own tool calls from its transcript (with a filter) is the honest provenance for an agent-made build.

## Compare and reuse evidence honestly

Automate dimensions, missing glyph/error signals, text bounds and image comparisons when the game exposes dependable signals. Use screenshots to assess wrapping, baseline alignment, scale, contrast and composition. Image diffs require compatible build/render settings and reviewed baselines; do not refresh a baseline merely to make an unexpected result pass. A zero diff is not proof of legibility or good art.

Keep raw captures immutable under a run identity. Store contact sheets, crops, annotations or marketing derivatives separately with pointers to the raw files and declared transforms. Hash actual files after capture; a recipe with no generated files remains designed, not captured. Report missing combinations and unreviewed images explicitly.

Capture provenance may support both QA and marketing: reuse a real frame only when it truthfully represents the stated build and satisfies the destination's current requirements. Keep synthetic QA content, debug overlays and staged achievements identifiable; do not silently turn those into evidence of naturally earned progression or ordinary gameplay. Capture automation does not authorize publication.
