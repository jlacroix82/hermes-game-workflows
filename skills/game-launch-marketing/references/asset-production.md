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

## Keep iteration bounded and reviewable

For an unresolved creative choice, state what the alternatives must demonstrate and the budget appropriate to the task: time, paid generations, model/tool calls or another actual constraint. Record actual usage, rejected variants and the concrete reason for another attempt. Stop when the accepted direction passes its gate, the allowance is reached, or an unavailable tool/source blocks meaningful progress. Do not use repeated generation as a substitute for a missing art-direction decision.

Hand a reviewer the changed asset IDs, intended improvement, source/build/rights identities, recipe or edit project, rendered comparisons at their real size, actual checks, remaining limitations and the decision requested. A fresh reviewer should be able to assess the changed media without inheriting the entire production conversation. Creative judgment and audience response remain separate from technical export validation.
