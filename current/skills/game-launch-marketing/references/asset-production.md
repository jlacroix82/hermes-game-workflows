# Marketing asset production

Read for actual brand/key-art, image/video, social or press-kit creation. Pick the relevant deliverables; do not create every format for every request. Preparation, rendered review, publication and audience response are separate stages.

## Build a small source system

Retain a coherent logo/logotype, key-art composition, approved palette/type treatments and editable layers appropriate to the game. Identify the permitted use of artwork, fonts, music, voices and third-party marks in marketing as well as in the game. Keep text editable for localized exports; preserve logotype variants and transparency deliberately.

Make representative thumbnail, wide and portrait compositions before batching. The title/silhouette/central hook should remain understandable at the actual placement size. Crops may need rearranged source layers or a distinct composition rather than a smaller full image surrounded by empty space.

Track each derivative's master revision, crop/reframing recipe, target/locale, current specification URL/check date, dimensions/content rules, rights and reviewer. Use content/recipe/tool identities for incremental exports where useful. Do not overwrite the approved master with a platform crop.

### Review related artwork as a family

When producing a cast, icon set, props or animation family, use approved references and shared scale, palette, framing and timing constraints. Prefer reusable source pieces or modular variants when they fit the actual art direction; a generator, rig or sprite editor is optional. Preserve each approved master and record which variants derive from it.

Render a comparison sheet with named asset IDs at actual gameplay/thumbnail size and, when useful, an enlarged diagnostic view. Compare silhouette, proportions, baseline/anchor alignment, pixel density or stroke weight, contrast, cropping and motion timing in a representative game composition. A large isolated portrait can look convincing while its in-game crop is poor. Review the family again after integration; a visually consistent contact sheet does not prove that atlas import, animation settings or runtime placement are correct.

## Keep surface roles separate

| Surface | Production result | Acceptance |
|---|---|---|
| Logo/key art/capsules | Editable composition and target-specific branding/art variants | Small-size readability, intended contrast/crop and exact allowed text/content |
| Gameplay screenshots | Real current game frames with build, scene and capture provenance | Representative player experience, accurate locale/UI and target slot compliance |
| Store/library/event art | Surface-specific layouts and localized text if permitted/needed | Correct asset role, safe areas and no prohibited content inherited from another surface |
| Trailer/gameplay clip | Raw captures, shot list, edit project, audio/subtitle sources, review cut and export | Clear actions/hook, honest sequencing, playable encode and actual audio/mute/subtitle review |
| Social/announcement variants | Deliberately reframed clips/images and approved copy/CTA | Channel-native size/content rules, legible overlays and correct links |
| Press/creator kit | Factsheet, copy, screenshots, logos/key art, trailer access and approved contact/permissions | Usable downloads, accurate facts, clear rights, intelligible filenames and no private access material |

### Screenshots and capture sessions

Plan a small evidence set: the main decision, distinctive mechanic, outcome/feedback, progression or variety and another representative game state. Select scenes because they explain the product, not merely because they are visually busy. Use an isolated profile/capture fixture, record exact build/settings/locale and retain raw files.

For repeated sessions, adapt [../templates/capture-matrix.example.json](../templates/capture-matrix.example.json) or the project's existing capture manifest. Use stable shot IDs and explicit rows for the selected screen/state, locale and viewport; choose coverage by purpose and risk instead of blindly multiplying every combination. Include long-text/glyph-sensitive locales and narrow or dense layouts where the product supports them. Record the package/build identity, readiness condition, replay/fixture or input trace and expected visible proof. Wait for observable readiness instead of relying only on a fixed delay. A synthetic showcase profile is capture setup, not evidence of naturally earned progression.

Keep raw captures separate from accepted selections. Produce a labeled screen/locale/resolution sheet and inspect it for overflow, missing glyphs, cut-off UI, stale artwork, cursor/debug overlays, unrepresentative states and private data. Mark each row captured, content-reviewed, selected or pending with its reason and evidence path. Reuse genuinely reviewed captures for appropriate QA and marketing purposes with their original build/locale provenance; a QA screenshot is not automatically a store-approved image, and a promotional crop cannot replace the raw QA evidence.

Clean unrelated desktop/private data and debug overlays, but preserve the actual player experience and follow the slot's editing rules. A prepared showcase state must remain achievable in the claimed product. Do not pass generated concept art, cinematic frames or manipulated mechanics off as gameplay screenshots.

Current [Steam graphical rules](https://partner.steamgames.com/doc/store/assets/rules) distinguish capsules from other art roles, and its [store asset specifications](https://partner.steamgames.com/doc/store/assets/standard) require actual gameplay screenshot material. Fetch the current slot/template details when exporting; do not transfer those restrictions blindly to another provider.

### Trailer production

Start from the actual marketing objective and proof: establish what the player does, demonstrate the differentiator, show representative variation/outcomes and end with the permitted next action. Use a deliberate shot order; avoid hiding the gameplay behind an unrelated cinematic or branding sequence. Do not impose a universal duration or exact-second hook rule.

For a decision-heavy game, include a continuous gameplay moment that connects one player decision, its feedback and the resulting state. Keep the HUD cues that explain the result visible at the intended viewing size. Label development footage with its actual stage.

Record source clip/build/scene/time ranges and any special capture setup. Preserve raw footage and the edit timeline. Check for unreadable UI, spoiled key content, inconsistent old/new artwork, misleading cuts, repeated empty shots, dropped frames and excessive motion. Critical information should survive muted playback through visuals or appropriate captions.

If a reusable timeline/export recipe is practical, describe supported trims, ordering, transitions, overlays, subtitles, audio and reframing with explicit source identities. Validate the actual editor/exporter capabilities before promising them; a single-clip trim recipe is not a multitrack editable project. Reject unsupported fields with a useful explanation. Keep creative edits deliberate, reuse accepted material for declared variants, and preserve earlier exports. Validate both fresh-output generation and replay from the handed-off sources/recipe when reproducibility is part of the deliverable.

Use music/effects/voice with actual promotional and distribution rights. Review peaks, clipping, transitions and full mixed playback, then inspect encoded variants, subtitle timing and poster frames. A waveform check does not prove the mix is good. Reframe short/vertical variants around the mechanic; do not simply remove the sides.

[Valve's trailer guidance](https://partner.steamgames.com/doc/store/trailer) recommends a gameplay-led first trailer and describes its generated microtrailer behavior. These are reasons to inspect the selected first video and its representative footage, not to mandate the same edit on every channel. Verify current codec, resolution, caption and upload requirements for each target.

### Press and creator package

Include the actual game title, concise pitch, genre/core actions, development/release status, supported platforms/languages, approved price/date or explicit unannounced state, developer facts, approved public contact, full-resolution media and useful logo variants. Identify who may use the materials and any embargo/restrictions. Keep keys, internal contacts, private builds and credential material in a separate authorized handoff.

If creator/streaming/monetization permission is offered, obtain the rights owner's wording and check third-party music restrictions; do not promise rights the team does not own. [Rami Ismail's presskit()](https://dopresskit.com/) is a first-party reference for making relevant information/media easy to access; no particular generator is required.

Test the kit as an outsider: links work, downloads open, names identify contents, facts match the current product and media are usable without repeated basic requests. A press kit being prepared does not authorize emailing it or distributing access keys.

Verify control and outcome descriptions against the actual accepted input paths,
including focus defaults, confirmations and when a result is committed. A stale
configuration string can disagree with a correctly working game. Correct the
factsheet and player instructions as well as the game when needed. For a
documentation-only package revision, preserve the prior archives, identify the
coordinator's copy changes and verify that binary, content and gameplay-source
bytes remain identical; do not require a new engine run solely to change prose.

## Review platform and locale derivatives

Use current provider templates instead of memorized dimensions. Key starting points are [Steam asset roles](https://partner.steamgames.com/doc/store/assets), [Apple previews/screenshots](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/), [Google Play preview assets](https://support.google.com/googleplay/android-developer/answer/9866151?hl=en), and [Microsoft submission images/trailers](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images). Requirements depend on the actual route/device/surface; distinguish mandatory rules from recommended promotional eligibility.

Create a contact sheet or equivalent in-context previews across sizes/locales and inspect actual exported files. Recheck text, glyphs, local terminology, screenshot locale, contrast and crop; keep unsupported-language claims out of the page. Store the approved export alongside provenance and review evidence, not just a final ZIP with no editable source.

For static SVG review in a browser with website JavaScript deliberately disabled, an observation that awaits document-side `Image.onload` or timer callbacks can remain unresolved even after HTML capture checks pass. Preserve the script policy and immutable source assets. Inspect SVG structure synchronously, then verify referenced image decode in a separate owned HTML image context by polling completion and positive intrinsic dimensions from the driver. Bound that probe with the driver's monotonic clock and remaining outer deadline rather than relying on a page timer to stop it; choose the limit for the actual task. Journal the stage before a potentially blocking observation so a timeout identifies the unfinished gate. Keep structure, resource decode, actual capture and visual review separate; neither an earlier HTML pass nor successful image loading accepts the SVG's appearance. This is a conditional diagnostic, not a rule to disable scripts or replace every image-loading path.

## Keep iteration bounded and reviewable

For an unresolved creative choice, state what the alternatives must demonstrate and the budget appropriate to the task: time, paid generations, model/tool calls or another actual constraint. Record actual usage, rejected variants and the concrete reason for another attempt. Stop when the accepted direction passes its gate, the allowance is reached, or an unavailable tool/source blocks meaningful progress. Do not use repeated generation as a substitute for a missing art-direction decision.

Hand a reviewer the changed asset IDs, intended improvement, source/build/rights identities, recipe or edit project, rendered comparisons at their real size, actual checks, remaining limitations and the decision requested. A fresh reviewer should be able to assess the changed media without inheriting the entire production conversation. Creative judgment and audience response remain separate from technical export validation.

## Reconcile capture-backed facts

When controls or feature claims disagree, derive the new fact record from the accepted source and actual captured behavior. A keyboard action or prose label does not prove an on-screen button exists; do not invent GUI inputs to make a brief look complete. Retain a mistaken supplied fact/brief and its earlier draft as a factual failure, record the coordinator's explicit correction, and give the author the new literal facts in a new task. Keep protected gameplay answers out of marketing prompts.

Check each occurrence of a gameplay fact across descriptions, features, controls and captions, including both its cost and its availability conditions. A cost-free action is not necessarily available in every phase; “free any time” can contradict a control enabled only during play. Validate the assigned structured-copy schema, required fields/counts and per-field length limits before formatting or rendering, using that task's counting rules. A length/schema pass still needs the semantic check; do not hide an overlong or inaccurate field by shrinking its typography. After a bounded author/repair allowance is exhausted, retain both drafts and their findings. Any authorized coordinator copy correction is a separately attributed derivative, not a retroactive successful model response.

When repairing assigned structured copy, freeze already valid fields and change only the violated schema fields unless a separate factual correction is authorized. Before formatting or rendering, run the task's exact local validator on the final Unicode payload for its code-point and word counts, unique IDs and complete schema; use its actual counting rules rather than manually estimated or normalized prose counts. In a tool-free author phase, the coordinator performs this check before acceptance; the author must not claim it ran. If the declared repair allowance is exhausted, retain every raw draft, rejection and actual call count, stop automatic model calls, and label any authorized coordinator fallback as a separate derivative. A successful fallback does not convert the failed model attempts into successful authorship.

Keep shortcut ownership, GUI Button activation and world-pointer delivery distinct when verifying control facts. A direct handler probe can diagnose one callback while leaving real GUI propagation untested, and a harmless same-target repeat can conceal a duplicate action on another target. Base platform/control copy on the actual accepted ordinary-input journey; an executable header, method-level test or another platform's run does not support a target-runtime claim. Record corrected fixture/runner assumptions separately from model-authored gameplay or marketing improvements.

Review actual post-render game frames and all promised controls before calling the visual gate passed. A ready/phase record can precede the first game frame; exclude splash/loading views and check occluded gameplay, clipped overlays and actual parent geometry. Compare displayed title/HUD records after reload with the accepted restored snapshot. A source-scope pass or successful input/state test does not accept the rendered view; retain and recapture visual failures after a scoped repair. Bind captures to observed before/after state and the exact source/package, rather than deriving phase from filenames. Distinguish model-authored draft copy/plans from coordinator-authored facts, reviewed derivatives, capture/export tools and rendered layouts. Source, export, desktop-browser runtime, physical-device acceptance, copy/art approval and publication remain separate; a private gallery or a repaired derivative does not demonstrate a general improvement in original model authorship.
