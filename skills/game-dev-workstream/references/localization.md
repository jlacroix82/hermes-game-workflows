# Localization production and acceptance

Use when adding languages, preparing a multilingual release or assessing whether the project can be localized. Target languages and quality claims are product decisions; do not automatically translate every game or assume storefront language equals game-language support.

## Establish the language contract

Track interface, dialogue/subtitles, voice, store copy, screenshots/trailers, help/support and legal text separately by locale. Record the approved source language, terminology/style glossary, named reviewer, supported script/font rights, fallback and current status. Use stable string/content IDs and retain context, speaker and screen references for translators.

Keep translatable strings separate from runtime logic and, where practical, from flattened artwork. Preserve placeholders, formatting tokens, plural/context rules and variable meaning through extraction/import. Do not concatenate grammar-dependent fragments or assume English word order, capitalization, numbers, dates or line lengths apply to every locale.

For changed source strings, mark affected translations stale and identify the dependency chain. Import validation should catch missing/duplicate IDs, broken placeholders, invalid syntax and untranslated accidental hardcoding. Machine-generated text is a candidate until reviewed appropriately; describe its actual review state.

## Test actual language behavior

Use pseudolocalization to expose hardcoded strings, clipping and expansion where supported. It is not proof of CJK glyph coverage, right-to-left shaping or translation quality. Check real representative languages/scripts, fallback fonts, punctuation, mixed-direction numbers, line breaks and UI mirroring where applicable. [Godot's internationalization guide](https://docs.godotengine.org/en/stable/tutorials/i18n/internationalizing_games.html) documents these distinct concerns; use the active engine's actual APIs/settings.

Inspect dense/late screens, long names, tooltips, errors, chosen large text, input prompts, story/title cards and supported devices. Match audio/subtitle identity and timing when voice exists. Keep text readable through reflow/pagination or appropriate layout changes; shrinking away the selected reading size is not successful localization.

Run meaningful player flows in the actual locale, then use qualified language review for semantic/tone claims. Keep linguistic, layout, runtime and physical-device evidence separate. An exported CSV, a pseudolocalization screenshot and a native-language review prove different things.

## Align the storefront and game

Localize the intended marketing surfaces using editable masters and the correct game-locale captures. Verify CTA destinations, platform terminology, prices/dates where relevant and support-language claims. A translated page must not advertise full audio or interface support that the binary lacks. [Steam's localization documentation](https://partner.steamgames.com/doc/store/localization) distinguishes storefront and in-game coverage.

Deliver the locale/surface matrix, glossary/source revision, changed-string report, import checks, in-context captures, review findings and remaining acceptance. Preserve source and translation history so a hotfix can identify exactly what became stale. Do not send content to external translators or services beyond authorized sharing.
