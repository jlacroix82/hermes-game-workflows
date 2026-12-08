# Editable pixel art and animation with Klad

Use this optional route for an editable pixel-art master, a precise sprite revision or a family of animated sprites. Reuse the project's existing editor when it already meets the task. Klad's CLI can expose named layers, frame exposures, pixel readback, transactions, PNGs and Godot animation exports. Confirm the available version and command help before using an operation. Native MCP integration was planned in the reviewed v0.2.0 documentation.

## Give the author a usable edit surface

Start from the current drawing and the player's intended display size. Identify the canvas, palette, target layer, frame or clip, and the visible change. For a precise patch, include Klad's row-and-column labeled pixel readback or a decoded list of occupied coordinates. State the coordinate origin and edit bounds. On four small local-model tasks, an unlabeled grid yielded misplaced edits, while labeled readback and explicit coordinates improved the results. Larger drawings and freeform art need their own review.

Check whether a cel is independent or linked. Editing the source cel changes its exposures. Unlink when the requested change belongs to a single frame, then verify that the unlink retained the original appearance. Klad's rejection of a direct write into a linked cel identifies the source cel.

For a restricted edit, validate the proposed operations before applying them. Check the layer, frame, allowed colors and edited coordinates against the approved scope. Use explicit cells for a tiny patch. The tested JSON rectangle representation uses position and size, which differs from an opposite-corner interpretation. An edit can pass scope validation and still draw the wrong result.

## Judge the exported pixels

Keep a copy of the master outside the candidate edit. Render the changed frame and compare the actual pixels at native size, then inspect a scaled view if helpful. Check the protected layers, intended changed region and palette separately. A previously unused swatch may acquire a stable palette ID on first use, so establish the baseline after preparing the palette when checking an exact source diff.

Klad's pixel diagnostics flag places to inspect. A single bright pixel can be a deliberate eye or highlight. Treat the report as evidence for review and retain meaningful details. For a model repair, provide the observed diff or rendered crop and the original criteria. Keep the rejected attempt with the corrected result.

## Build a family and preserve its animation

Use a representative actor and clip before producing the family. Retain the generator recipe, seed when applicable, editable `.klad` master and converter version. Keep scale, foot pivot and palette relationships stable across directions. Distinguish frame references from distinct images when reporting the size of the animation library.

For Godot, the tested native export produces texture pages, `SpriteFrames` and an `AnimatedSprite2D` scene. Verify clip names, frame order, per-frame holds, fps, loop flags, logical size, trim, origin and filtering through the imported resource. For an acting or motion claim, inspect rendered playback at player size. The targeted headless checks also used frame-change, loop and finish signals to catch broken playback.

After a scoped edit or atlas repack, verify intended pixel changes, stable scene/resource identities and valid texture references. A first engine import can add texture UIDs to regenerated resource text. Judge those fields by identity and behavior. For stale page cleanup, compare the explicit prior and new output manifests inside the owned export folder.

Klad v0.2.0's native `.aseprite` export was observed to flatten clip-specific fps to the document fps. A private exporter patch preserved pixels, per-frame milliseconds and all 80 clip tags across four actors and 576 frames, and passed held-frame checks. It accepted overlapping clips at the same rate and rejected incompatible overlapping rates before replacing the output. Verify the installed exporter revision against that qualified build before relying on the fix. Native Godot export and generic PNG plus JSON atlas also preserved the tested clip timing. Qualify the selected format with independent timing and pixel readback for the task.

## Tool and asset rights

The reviewed app is source-available under its published terms. Its file-format and CLI documentation, agent skills and client crate carry MIT terms. The app terms permit sharing drawings, and specify paid licences for company use at the stated revenue threshold. Retain the exact applicable terms with tool acquisition and the assets' own provenance. A generated-art request supplies no authority to redistribute the editor or change the project's existing publishing permissions. [Klad licence](https://github.com/klad-app/klad/blob/v0.2.0/LICENSE) · [CLI and file format](https://klad.studio/docs/reference/cli)
