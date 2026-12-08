# Pipeline discovery

Read when choosing the first tool/source/asset path and its authorized production capabilities. These instructions were moved from the skill entrypoint; load this phase only when relevant.

## Working model

Use the project's actual dependencies to construct this graph:

```text
Design and content contracts
           |
Editable art / audio / fonts / game data + runtime source
           |
Prepare assets and validate content references
           |
Engine import and game integration
           |
Isolated behavior, presentation and performance checks
           |
Platform export -> package verification -> release candidate
           |
Authorized distribution -> reports and fixes
```

Each stage needs named inputs, a real command or manual operation, declared outputs, an owner, a failure rule and evidence of acceptance. A directory diagram without an executable path through it is a pipeline design, not a working pipeline.

## Tools and discovery

Use the enabled Hermes tools: `search_files` and `read_file` for discovery, `patch` or `write_file` for edits, and `terminal` for verified project commands. Optional vision, browser, media and `delegate_task` tools improve inspection but must actually exist. Resolve supporting files relative to this skill's `SKILL.md`.

When preparing an artifact-only worker that cannot read references, explicitly supply only selected frozen guidance; links alone are not loaded context. Use the [runner diagnostic guide](runner-diagnostic-replay.md) for delivery/readback.

Inspect repository instructions, the working tree, engine/version, import settings, content registries, existing QA/export scripts, licenses and prior release receipts. Preserve useful working automation and the chosen engine. Distinguish production source from a historical prototype and staged test copies.

For a user-selected local model, verify the endpoint/model, usable context and actual tool call before substantial work. Keep fallback and auxiliary routes within that choice, use an isolated profile and bound phases. If `game-dev-workstream` is also available, its local-model guide supplies optional runtime-specific examples; inspect the installed API before adapting them. This skill remains usable without it.

Discover required tools and pin versions that affect outputs; do not invent installed converters, command-line export flags or CI capabilities. Prefer existing project dependencies. For a new pixel-art Godot project, a reasonable starting stack is Godot, Pixelorama, Audacity and Git; verify their availability and suitability instead of forcing them on another engine or art direction.

For automated playtesting, discover the existing CLI, test fixture or engine bridge first. A new MCP server is an optional dependency choice, not a prerequisite or an implied installation request. Advertised tools are not verified capabilities; record the operations actually exercised.

For Blender MCP calls, local image/audio/video tools, or a separate render worker, read [references/local-tools-and-workers.md](local-tools-and-workers.md). It supplies schema-discovered scene/readback/capture calls, the optional [read-only MCP probe](../scripts/blender_mcp_probe.py), local CLI recipes and host/filesystem boundaries. Adapt [templates/tool-worker.example.json](../templates/tool-worker.example.json) to the actual project; examples do not install or connect a server. Prefer Blender for assets that benefit from modeling, animation or prerendering, while retaining the existing 2D workflow where appropriate.

For requested code-authored 3D assets or browser look development intended for Godot, read the optional [Three.js asset-transfer guide](threejs-godot-assets.md). This is a qualified asset route beside Blender, not a JavaScript/shader/gameplay converter. For substantial reference-led art direction, `visualforge` can supply the visual brief and actual target comparison when installed; preserve this pipeline's source, import, package and execution gates independently.

If the selected task needs a missing tool or bridge, read [references/first-use-tool-setup.md](first-use-tool-setup.md). Reuse working tools, inspect the read-only setup plan, and install only needed dependencies within the task's existing authorization. The optional [isolated bridge helper](../scripts/isolated_bridge_setup.py) handles one pinned Python bridge environment; it does not install the application, alter global configuration or prove a live connection. Keep controller, bridge and application interpreter dependencies separate and verify the requested real operation.

Check current execution permissions, resource limits and suspension markers before any engine process. A headless import is still execution. A minimized/offscreen window is still graphical. Building a pipeline does not authorize publishing, paid services, license acceptance or store/account operations.
