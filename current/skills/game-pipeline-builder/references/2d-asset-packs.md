# 2D asset packs

Use for sprite/animation exchange, terrain variants, 2D material maps,
animation cues or incremental imports. Apply the general
[asset contracts](asset-contracts.md) to the chosen target and format.

## Use one timing source

- Resolve frame order, duration, loop/hold intent and event times from one
  authority. Keep integer ticks with their rate or explicit timestamps. If an
  incoming asset carries both millisecond and relative-duration fields, compare
  them under the declared rate and resolve disagreements against the source
  timeline before export. Compare each target export back to absolute times
  within its rounding or sample precision.
- For frame trimming, retain the logical canvas, pivot, crop rectangle and
  placement margins. Reconstruct representative frames from the **exported**
  slices and compare them against the source, including deliberate empty frames
  and thin alpha. Check diagonal as well as straight-edge sampling when the
  filtering or scale makes it relevant. Measure actual runtime memory and
  timing when claiming savings.
- When retiming a clip, use the same time mapping for animation markers and
  associated sound. If audio comes from the source video, compare the actual
  event onset with the intended visual frame and verify the final loop boundary.
  Check one real playback and any relevant interruption or speed change.
  [AtlasTexture](https://docs.godotengine.org/en/stable/classes/class_atlastexture.html)
  · [Timeline export source](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/studio_runtime/animation_timeline.py)

A pinned GameAssetStudio fixture at 12 fps deliberately supplied both 125 ms
and a relative duration of 2 on the same frame. Its Aseprite export used
125 ms and its Godot export used about 166.7 ms. A fixture with one declared
duration per frame preserved the intended timing, with the expected
millisecond rounding for Aseprite. Godot headless readback confirmed all four
clean frame times and logical frame sizes. Carry this check across any new
export format with multiple timing representations.
[Duration resolution source](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/studio_runtime/export_formats.py)

## Treat terrain and material channels as structured data

- For an eight-neighbor blob set, gate each diagonal by its two adjoining
  edges. In a full set this reduces 256 raw neighborhoods to 47 canonical
  masks. Verify the mask-to-cell mapping and representative map placement.
  Compare edge pixels under target filtering and exercise gameplay collision
  where the terrain pack carries it. Use the topology the game actually needs.
- For a material family, keep diffuse, normal, specular/roughness and emissive
  maps aligned to the same region, trim and canvas. Use the chosen renderer's
  normal handedness and data-texture settings. Check a known light movement
  and the unlit appearance on the target before batch conversion.
  [Blob mask source](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/studio_runtime/world_kit.py)
  · [Godot 2D light and material setup](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html#normal-and-specular-maps)

## Promote a pack through the actual importer

Read back the pack's paths, references, dimensions and timing in a staging
directory before promotion. A vendor validator covers its declared checks.
Use a representative import into the pinned target engine to verify clip
names, ordinals, logical frame size, duration and selected material/terrain
semantics. Keep headless readback and graphical quality review as separate
evidence.

When using incremental sync, verify the selected project and owned paths.
Compare incoming bytes against the manifest before promotion. Preserve valid
existing importer UIDs and reconcile sidecar differences against the declared
settings. Exercise a repeat sync, one asset revision and a failed transfer in a
disposable target when implementing sync. Keep manual edits and the previous
complete pack recoverable.
[GameAssetStudio sync source](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/integrations/godot4/addons/game_asset_studio_sync/studio_sync_dock.gd)

