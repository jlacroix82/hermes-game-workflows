# Reference fidelity and actual target review

Read for a substantial reference-led visual revision, an asset family, camera/proportion dispute or animation comparison. Use the relevant parts; a one-line alignment fix does not require a new art bible.

## Make the reference useful

Record each reference's source or supplied-file identity, intended role and permitted use. An inspiration board, an approved editable asset, a prior build and a photograph of a real object carry different expectations. Preserve originals and identify any crop, resize or annotation in a comparison. If the original is unavailable, document that gap; do not claim that a recreation is a recovered file.

Translate the request into observable goals before changing the source. Useful axes include:

| Axis | Observable comparison |
|---|---|
| Camera and composition | Perspective/orthographic projection, angle, framing, horizon, subject occupancy and foreground/background layers |
| Silhouette and proportions | Recognizable outline, major part ratios, character age/costume, hull/roof/prop shape, anchors and ground/water contact |
| Detail and style | Pixel/stroke density, large-to-small forms, edge treatment and consistency with nearby assets at player size |
| Palette and materials | Dominant colors, value separation, roughness/metal response, transparency and readability against the actual scene |
| Lighting | Direction, shadow softness/contact, exposure, color management and legible focal hierarchy |
| Motion | Key pose, timing, loop seam, rotation path, weight/contact and continuity of identity/geography |
| UI and type | Real shaped lines, baseline, density, contrast, safe bounds, focus/selection and meaningful reading size |

Specify what may differ because the game has its own art direction. Do not confuse reference fidelity with literal duplication or photorealism. Keep criteria tied to the user's intended result, including explicit preferences over past project conventions. When a goal is subjective, describe a visible distinction and a reviewable candidate rather than inventing an automatic threshold.

## Capture the comparison actually being judged

Use existing approved runtime capture tools where possible. Record the precise source/build/package identity, scene/state, camera/projection, viewport/scale, relevant lighting/color settings, locale and animation time. Use isolated synthetic profiles when needed and label showcase setup truthfully. Honor current execution permissions and use one owner, deadlines and owned-process cleanup.

Wait for an observable rendered state and inspect the captured image. Initialization state can precede the first complete frame. A title saying “won” in a sidecar is not proof that the PNG displays a win; a source change is not proof that an imported texture or layout refreshed. Keep loading/splash, stale-resource, occlusion and clipping failures in the record.

For interactive boards and overlays, inspect the promised affordances in actual playing, selected and terminal states at each supported viewport. A selected index is not a visible selection marker; a correctly placed label rectangle can still wrap a completion message into vertical letters. Check the player's reading order, the visible selected object, text shaping/wrapping, and separation of overlays from the board and controls. Functional input and rectangle checks remain useful, but accept these presentation repairs from fresh rendered frames at player size. Keep a reviewed model patch, its coordinator application and any separate input/layout corrections individually attributable; a local visual pass does not establish commercial-art quality or general skill effectiveness.

For a fixed-frame comparison, match camera/projection, aspect and crop before judging object proportions. An angle or framing difference can make the same object appear wrong. If comparison requires reprojection, record it as a derived diagnostic; retain raw images and do not use a transformed reference to hide a real camera failure. Inspect the actual player-size frame as well as an enlarged crop when useful.

For 3D transfer, compare world dimensions/transforms and geometry/material/animation facts independently of the screenshot. Cameras, light energies and PBR values do not render identically in every engine. Use matched scene recipes to isolate differences, then recreate final target materials/lighting deliberately. Keep format validation, import fidelity, rendering quality and gameplay integration separate.

For an animation, compare named key times plus the transition/loop where the defect occurs. A single correct pose cannot accept a changing silhouette, drifting face or an unnatural motion arc. Capture an actual clip/playback when motion is the deliverable; a storyboard or sequence plan is not a rendered video. Check reduced motion and whether effects obscure the player's next decision.

## Compare without self-grading

Present the reviewer with the intended criteria and actual raw reference/candidate artifacts, not just the author's explanation of success. If practical, use neutral candidate IDs and a reviewer that did not author the candidate. Independence is a property of the review phase and evidence access, not merely a new file name. An unconnected reviewer without image access is not a pixel reviewer.

For each material finding record: criterion, exact region/time, observed difference, user impact, confidence, and a proposed narrow correction or owner decision. Mark uncertainty when the view, source or intended direction is missing. Use statuses such as pass, needs revision, not observed or owner choice; do not collapse all axes into an unsupported beauty score.

Measurements are useful when their meaning is explicit. Object dimensions and anchor ratios can diagnose proportion drift; shaped text bounds can reveal clipping; image dimensions and alpha can detect invalid exports; timing traces can locate a missed animation event. None establishes art quality by itself. Pixel-difference or perceptual-similarity values depend on camera, color, alignment and algorithm; use them only for a defined calibrated purpose with reviewed examples. They are not generic scores for “realism” or “professional quality.”

For automated text/board separation, derive the excluded visible-ink region from the actual font metrics, shaped/wrapped lines, vertical alignment and effective Control geometry. Empty label padding is not rendered text, and an invented fixed header height can falsely reject clear geometry. If the required layout facts are unavailable, mark that comparison unqualified instead of guessing a pass/fail threshold. Retain the original failure, calibrate against known clear and real-overlap negative cases, then replay unchanged source expectations and inspect actual pixels; repairing that measurement is coordinator fixture work, not model-authored framing improvement.

If no independent reviewer is available, a clearly labeled author review can still expose concrete defects. Preserve the independence gate as pending instead of relabeling that review independent. The owner can accept a creative choice, but do not invent that acceptance from silence or elapsed time.

## A bounded feedback trace

For substantial reference matching, inspect the reference pixels before changing render source and group different surfaces such as gameplay, UI and promotional composites. Use [the capture measurement helper](../scripts/measure_capture.py) on authorized images at matched scale where luminance, saturation, edge density or color distribution will answer a specific question. A similar metric does not establish a similar composition. Check the distinct asset count and source resolution when choosing between tuning the current scene and producing a new asset library. If expected detail is missing, verify the asset lookup and draw path before revising the visual design. For fixed-camera sprite production, use the [authored sprite reference](authored-sprite-library.md) for camera-facing detail and a consistent pixels-per-world-unit scale.

Retain the selected references/brief, authored candidate, source diff, actual capture, review and decision for each attempt. Classify why it failed: art direction, source geometry/art, crop/anchor, animation, converter/import, target material/light, stale capture, layout/state or missing capability. A fixture repair must not be counted as an art improvement without new actual output evidence.

Use a narrow repair contract describing allowed source changes and visible goals. Keep the independent expectations frozen for that comparison. If the request itself was ambiguous, record a prospective clarification and reevaluate a new candidate; preserve the original ambiguity/failure rather than rewriting the earlier result. Carry useful manual corrections back into the editable source/recipe so a rebuild does not erase them.

Stop at the declared allowance, an accepted result or a concrete blocker. Deliver a useful partially verified result when appropriate: source edits, comparison plan and the precise capture/tool/creative decision still required. Never keep generating indefinitely in pursuit of an unmeasurable score.
