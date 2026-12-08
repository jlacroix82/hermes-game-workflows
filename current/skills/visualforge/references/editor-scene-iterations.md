# Editor scene iterations

Use an editor capture to answer one visible design question per round. Record
the camera position and lens, output size, exposure, and stable scene state
in the existing visual brief. Save the editable scene or asset after each
accepted round and keep the capture of the last accepted version.

| Original brief | First pass | Compare at the target size |
|---|---|---|
| Breakwater signal station | Stage a low-poly signal tower on a slate shelf, a small keeper's hut and a dock extending over dark water. Use one warm lamp as the destination. | Does the destination read from the approach and does its lit state remain evident at thumbnail size? Keep tower silhouette and camera fixed when tuning the beacon. |
| Harbor relay court | Block out a compact arena with sloped embankments, two colored relay gates and a neutral ball. Add a deterministic exhibition mode and retain the player's input route. | Observe a rally, a score and a reset. Keep the ball and score clear against the field. Check the actual game loop and input separately from the editor view. |
| Dune reeds | Make a reusable clump with visible stem bends, varied heights and a windward lean. Keep the root pivot at ground level and save a reusable scene or prefab. | Check single-clump silhouette and three placements from a fixed game camera. Preserve a clear player's path and verify scale after export and import. |

Workflow ideas are adapted from the [Unsloth engine examples](https://unsloth.ai/docs/basics/mcp/mcp-engines).
Use original meshes and scene composition for the selected game. For the
connection and project verification path, load the editor connection guide
in `game-pipeline-builder`.

Before tuning a second property, confirm the first is visible in the intended
target render. Examples include a clear path after regrouping foliage, a
readable highlight after adjusting a lamp, or tone separation after changing
fog. Keep the camera fixed when the change is unrelated to its framing and keep
the before and after captures attached to the actual source revisions. Inspect
the composed capture rather than relying on a successful scene command.
