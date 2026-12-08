# 2D asset production

Use for directional sprites, frame animation, modular gear, terrain sets and
lit 2D props. Choose one representative asset and show it at the target
camera before expanding a family. Record the approved source in the
[visual brief](../templates/visual-brief.md).

## Keep the family consistent

- Record camera angle, pixels per unit or reference character height, ground
  line, filtering, edge treatment and the approved palette or paint reference.
  Use the project's actual style. Define traits for each subject family when
  characters, creatures, props and terrain need different treatments.
- Build only the orientations and poses required by the game. Compare the
  directions together at a common ground line and scale. Keep hands, faces,
  held objects and asymmetric clothing coherent. Inspect flipped art before
  using it in the opposite direction. Qualify one complete direction first.
- Register frames against stable landmarks such as the torso and support point.
  Give tall, crouched, lunging and airborne poses room in a common logical
  canvas. Store crop offsets separately so trimming preserves those positions.
  Where camera or animation motion is intentional, review it against the brief.
- Keep unprocessed frames and the selected source. Preview alpha or palette
  cleanup on the actual background at gameplay size. Check separately for
  matte fringes and for lost accents, including translucent effects and thin
  props. Repair the failed direction or frame when the tool can preserve the
  rest of the approved asset. [Directional animation notes](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/docs/SLICE29_CHARACTER_DIRECTIONAL_ANIMATION_REPORT.md)
  · [Matting and effects notes](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/docs/SLICE27_MATTING_SCALE_VFX_OKLAB_REPORT.md)

## Review how the asset behaves

For a loop, check consecutive cycles at final speed and step through the wrap.
Distinguish a deliberate hold from a repeated endpoint or reversed frames. In
a one-shot, review the entry, intended accent and return or interrupt pose.
Check planted feet, props and contact shadows. For a layered rig, test draw
order, equipment swaps and attachment/release at the intended poses.

For terrain, preview a small map with straight runs, inside and outside corners,
isolated islands and narrow connections. Check seams at the target zoom and
collision at slopes or ledges when relevant. For lighting, move an actual light
over one material variant under the intended renderer. Inspect normal direction,
shape, edge halos and registration against the diffuse frame. Confirm that
lighting changes add readability at the target scale.
[World kits](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/docs/SLICE28_WORLD_KITS_REPORT.md)
· [Godot 2D lighting](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html#normal-and-specular-maps)

## Use GameAssetStudio when it fits

GameAssetStudio is an optional backend for prepared or generated 2D assets.
Discover the connected MCP tools and the ready operations on the chosen worker.
An existing sheet can go through CPU preparation when generation is unavailable.
Use the requested project's identity and the exact asset/job ID throughout.
On a shared worker, distinguish waiting, running and failed jobs. Use finite
waits and act only on your own authorized jobs. Qualify generation, cleanup,
packing and target import as separate steps. Keep license and provenance for
the selected models and sources, including audio where used.
[Studio capabilities and licenses](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/README.md)
· [MCP reference](https://github.com/JaySpiffy/GameAssetStudio/blob/f9044f5586c9be73a1bb3dd6e0b6d11d9705c01c/studio_mcp/README.md)

For timing, atlas data, terrain masks and staged promotion, use the
`game-pipeline-builder` skill's 2D asset packs guide. Use the existing source and
review tools when they already meet the brief.

