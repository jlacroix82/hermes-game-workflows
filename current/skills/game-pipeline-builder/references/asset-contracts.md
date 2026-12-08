# Asset and content contracts

Read for conversion, asset registries or content preparation. These contracts should produce small, actionable validation errors before expensive imports.

## Sources, recipes and runtime identity

Give each gameplay/content item a stable ID independent of its display name and filesystem path. Renaming artwork must not silently rename a save key. Validate unique IDs, required fields, enum/range rules and references to other items; reject collisions and dangling references. Version schemas and define a migration when persisted IDs or semantics change. A pipeline may validate saves using fixtures; it must not rewrite a player's real saves as a side effect.

Keep these distinct in the project's existing layout:

| Material | Role | Preservation |
|---|---|---|
| Editable master | Original sprite project, layered art, multitrack audio, font/license or authored data | Source of truth; retain provenance and revision |
| Recipe | Transform parameters and runtime contract | Version with source; affects cache identity |
| Prepared runtime asset | Sprite sheet, streamable audio, texture, compiled content | Validated derivative; rebuild or track as documented |
| Engine import cache | Engine/tool/target-specific import products | Disposable only if regeneration is proven |
| Release artifact/receipt | Delivered package and evidence | Preserve as a historical result, outside routine clean operations |

Where the engine recursively scans a project, exclude non-runtime masters, raw captures, archives and evidence using its supported import/export rules; verify that a clean import/export still resolves every declared runtime dependency.

For every generated runtime asset, record its source(s), recipe, dependencies, output path, transformation/tool versions, applicable license/attribution and acceptance rules. The runner computes source/output hashes; do not use invented hashes to fill a manifest. A reference to a source file is not a substitute for having that master or permission to use it.

When named mesh/material roles drive gameplay or runtime effects, include their meaning in the asset contract and registration. A material reserved for a connected path must identify that path's geometry, not decorative housing that happens to share its color. Check the required and forbidden geometry regions using actual transformed vertices; valid syntax, named objects and a visible mesh do not establish semantic correctness. Preserve these role identities through the serialized derivative and target import, then bind the selected reviewed asset to the runtime consumer's lookup. Registry presence alone does not prove that the game loaded the intended revision. Reuse the project's existing registry and checks; this needs no universal asset schema.

Validate the geometry semantics promised by the contract, not one author's choice of API default. For Three.js full draw ranges, start zero with either Infinity or the exact index count (the position count for nonindexed geometry) can represent all triangles. Qualify those cases and reject partial, offset or excessive ranges independently; do not reject a valid finite full range merely because an earlier fixture expected Infinity. Preserve the raw asset and original rejection when correcting that gate, then revalidate the same serialized geometry.

Recipes are deterministic preparation instructions. Keep creative approvals distinct: a nearest-neighbor export may be reproducible and still look wrong. Changing a crop, pivot, font, gain or timing can materially alter presentation and needs the relevant review.

## Per-medium rules

| Medium | Contract worth recording | Acceptance |
|---|---|---|
| Pixel sprites | Canvas/frame sizes, trim/crop policy, palette if approved, filtering, transparency, pivot/feet line, scale | Frames align in-game; no edge bleed, floating pixels or changing character scale |
| Animation | Frame order, durations, loop policy, shared anchors and events | Stable silhouette/acting; no drift; events fire once as intended |
| Environment/UI | Slice margins, intended display sizes, safe bounds, tiling seams and background treatment | Works in actual layouts and supported aspect ratios/text scales |
| Audio | Editable source, export codec, sample rate/channel intent, gain, loop points, bus/event mapping | Audition processed sound in mix; no clipping, clicks, broken loop or mute bypass |
| Fonts | Source/license, supported glyphs, fallback, sizes/roles, import options and numeric style | Test real small reading copy, headings, numbers and localization; no lost glyphs or baseline/overflow regressions |
| Game data | Stable IDs, schema, ranges, cross references, localization keys | Duplicate/broken references fail with file, item and field context |

Preserve transparency and edge RGB behavior deliberately. Sprite-sheet padding/extrusion should prevent neighboring frames bleeding; do not cover edge defects by shrinking every portrait. Shared logical anchors are preferable to per-frame offsets that hide a registration problem.

Avoid universal downscaling, recoloring or re-encoding. Keep lossless masters. For a size optimization, compare the runtime result and measured size/loading/memory; do not count deleted recovery/source material as a runtime improvement. Batch processing follows a representative accepted result.

Generative art/audio, if authorized, is an upstream creative source. Preserve candidate provenance and the approved master; import the selected derivative. Do not regenerate approved assets during every build or assume a generator is deterministic.

For a related asset batch, retain the approved family reference and compare candidates together at gameplay scale before promotion. Use [presentation-capture.md](presentation-capture.md) for family/contact-sheet review and runtime capture provenance; matching file dimensions alone does not establish matching proportions or style.

## Klad sprite exchange

When Klad is the selected editor, retain the editable `.klad` master and any recipe beside the source revision. Record the actual converter version and declared clips, including frame order, holds, fps, loop policy, logical frame size, trim, origin, and filtering. A clip can reuse a drawing for multiple exposures, so count both frame references and distinct images when size or variety matters.

Klad v0.2.0's native `.aseprite` file export flattened clip-specific fps to the document rate in the tested round trips. A private patched exporter preserved all 576 tested frame images and their millisecond timing, 80 clip tags, and held frames. Equal-rate overlapping clips passed. Incompatible overlapping rates failed before overwriting the output. Bind that acceptance to the installed exporter revision. Native Godot export and generic PNG plus JSON atlas also preserved the tested clip timing. Qualify the desired format using independent frame durations and pixel comparisons.

Reconstruct atlas frames from their actual regions and trim margins, then compare them with the expected source render. Check the imported `SpriteFrames` timing and instantiate the exported scene for runtime claims. Exercise at least the relevant loop or completion behavior for the change. An exact exported PNG comparison and runtime playback answer different acceptance questions.

For incremental export or repacking, validate the new texture references and scene/resource identities. The first Godot import can add texture UIDs to a later resource export. Compare the relevant identities and expected dependency changes instead of assuming every resource byte must stay identical. Reconcile obsolete pages and sidecars against the prior owned-output manifest within the verified export root.

If the model authors a pixel patch, validate its proposed layer, frame, palette and coordinate bounds before applying it. A scope pass still needs the actual pixel or motion check. A linked cel requires a deliberate choice between editing its shared source and unlinking for a frame-local change.

## Incremental preparation

A useful cache identity includes:

```text
hash(source bytes + dependency bytes + normalized recipe
     + converter version + relevant options + target profile)
```

Include referenced palettes, shared animation timing, audio presets and importer rules where they affect output. Pin the relevant converter/export behavior. Hash only semantic configuration where possible; timestamps, absolute workstation paths and log filenames should not cause needless rebuilds.

On a cache hit, verify outputs still exist and match the recorded hashes. A mismatch may be a manual edit, not corruption. Establish ownership and preserve an unexpected divergent file before replacement; move intended edits into the master or recipe so rebuilding retains them. Quarantine unregistered files rather than assuming they are generated. Regenerate known disposable corruption from verified sources. If an input was removed, invalidate its owned outputs and fail unresolved content references. Limit pruning to an explicit ownership manifest under a verified output root; do not glob-delete everything in a directory containing mixed authored/generated files. Verify resolved paths before recursive cleanup and reject an output root that aliases a source/release root.

Prepare to a new staging path; validate dimensions/frames/format/size/ranges there, then promote the complete stage. Persist cache/ownership records only after successful promotion. On failure keep the previous runtime output and enough diagnostics to reproduce the error. Never report a stale prior output as freshly accepted.

## Example of a useful first slice

For an animated ship, retain its editable sprite master, define a stable ID and waterline/pivot, export named frames, validate transparency/durations, import using the project's pixel-art settings, and inspect bobbing/water contact and hit effects at gameplay size. This one slice tests art, data, runtime, timing and presentation together before scaling to every vessel.
