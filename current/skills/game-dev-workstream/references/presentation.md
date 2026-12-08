# Artwork, interface, sound and motion

Use for visual direction, asset production, UI/typography, sound or animation changes.

## Inspect before producing

Find the approved references, original assets, current screen layouts and prior accepted decisions. View an image asset before editing that asset, and inspect available captures or an authorized running screen for layout work. Distinguish an inspiration image, generated concept, editable source, runtime derivative and actual in-engine capture.

When an authorized code/layout correction can be grounded in source but current visual inspection is unavailable or restricted, make the scoped source correction and leave visual acceptance explicitly pending. Do not invent a capture or bypass execution restrictions to obtain one. A new creative direction still needs a reviewable visual candidate before an artistic choice can be accepted.

Use available image/audio/vision tools or established project editors. Prefer editing code/vector/layout directly when that is the source of the problem. Do not invent tool availability or replace a detailed approved drawing with primitive placeholders as a finished result.

Preserve originals. Record source revision, crop, aspect ratio, sampling and relevant anchors. Describe generated media and assembled editing layers truthfully. Repeatedly filtering a derivative is not a substitute for correcting the source.

## Make a representative composition

For a new direction, show a real gameplay screen and a dense UI state, not just a standalone mood image. For a narrow defect, reproduce its state and show the corrected region in context. Keep owner identity, character ages/costumes, prop ownership and scene geography stable.

For game UI, measure the player area, supported viewports, interaction bounds and text size choices. When a fixed single-window composition is required, use bounded panels and overlays instead of page overflow. Keep focus, disabled/selected states and keyboard/controller/touch behavior functional.

Inspect control bounds against the gameplay board, moving actors, markers, status text and feedback, not only against other controls. A non-overlapping button matrix can still hide a required board cell or actor. Capture an ordinary state where content reaches the risky edge at both the normal and smaller supported viewport; geometry checks alone do not establish visual acceptance.

Compare the visible score, actor positions and terminal screen with the recorded gameplay state. A capture filename or sidecar saying won cannot establish that the frame displays a win. Exercise keyboard-only changes as well as mouse input: a missing redraw request can leave a correct model behind a stale screen. Correct the real rendering path and recapture the new package instead of reclassifying the old frame.

## Typography

Compare typefaces in actual game layouts with identical content and representative sizes. Separate display headings from dense rules, dialogue, names, buttons and numbers when that improves the result; choose the pairing for this game rather than declaring a universal font.

For an audition-only request, change candidate fonts in an isolated temporary copy, not the production project. Deliver the comparisons and verify that production assignments remain intact. Apply a selected option only within the scope the owner chose; a project snapshot must not silently add other heading categories.

Measure actual shaped lines, visible line count, font metrics, wrapping and reading-space changes. With explicit newlines, measure each rendered line instead of treating the whole string as one horizontal line. Check manual wrapping, long names, larger text settings, numerals beside capitals and chapter/title cards.

Do not disguise incompatibility by shrinking portraits, lowering the owner's chosen reading size or discarding text. Reflow the layout where necessary. Preserve available authored text through clear pagination or a legitimate inspect action. Distinguish visual judgment from measured human reading-speed or accessibility certification.

## Audio

Map each sound/music cue to its real trigger and mixer bus before replacing it. Provide labeled auditions with a short trigger description, then integrate the selected cue within the task's authorization. Test master/music/effects controls against actual playback and crossfade/tail behavior.

Check loudness, clipping, transients and the mixed scene, not just the isolated file. Avoid making a cannon more powerful solely by increasing its level. Keep original sources, licenses and revisions. If physical listening is unavailable, deliver playable auditions and mark mixed-output approval pending.

## Motion

Anchor hulls, gunports, impact points, props and character poses to their artwork. Derive ship buoyancy/roll/contact foam from a coherent water surface; do not animate unrelated land or text with the water. Hits should communicate strength, damage and recovery without obscuring the next decision.

Keep gameplay clocks, RNG and damage separate from decorative animation. Verify reduced motion and quality/performance choices. Use stable authored pose/cel sources for recurring characters when generated motion cannot preserve identity.

## Demo recording

Re-record the build in its real window — never a staged or headless capture:

- Pages/games/extensions: visible headed Chromium on the real GPU, scripted input to that window only.
- Godot: own window + Godot movie writer. C++/Qt: record the real window.
- Sound is captured inside the program (Web Audio tap in the page, Godot's mixer). A record without program-side sound capture is silent even if the game plays audio.
- Every frame attributable to the exact build (engine/commit/flags). Keep raw captures immutable under a run identity; hash files after capture.

## Deliver

Provide in-context captures or a short playable preview, before/after comparisons where useful, the asset/source provenance and the actual inspection scope. An exported PNG or successful engine launch is not artistic acceptance. Ask for an unresolved creative choice only after making the alternatives concrete.
