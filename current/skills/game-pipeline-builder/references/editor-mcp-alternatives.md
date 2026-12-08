# Alternate editor bridges

These routes were reviewed in pinned upstream sources. Use them when the named implementation is selected for an approved worker and qualified on a scratch copy. Start with the [editor connections guide](editor-mcp.md) for common project, tool and capture checks.

## Godot AI by hi-godot

The reviewed v4.4.2 source requires Godot 4.7+ and documents a Hermes client through `godot-ai attach` over stdio. The attached client and editor use authenticated local connections. Godot MCP Native is a separate implementation with a different tool catalog, connection and probe. Keep the bridge on its application worker, using a disposable Hermes profile and pinned plugin/server pairing. The dock's default client scope is global and configuration can remove existing Godot AI entries from other scopes. If testing, inspect the generated configuration and apply only the needed entry to the scratch profile. Verify telemetry opt-out in the scratch editor/server and keep vision routing disabled unless an approved local backend is configured. [Godot AI setup](https://github.com/hi-godot/godot-ai/blob/fc6cc78265d5a3f560801d7194e844022339f4b8/README.md) · [Client configuration](https://github.com/hi-godot/godot-ai/blob/fc6cc78265d5a3f560801d7194e844022339f4b8/docs/client-configuration.md) · [Telemetry controls](https://github.com/hi-godot/godot-ai/blob/fc6cc78265d5a3f560801d7194e844022339f4b8/docs/TELEMETRY.md)

1. Read the live schemas. Choose the exact editor with `session_activate` when needed, then read `editor_state` and `scene_get_hierarchy`. Match the worker's project path to the selected session and verify editor readiness and the scene. Refuse a different project before sending a write.
2. Start with one allowed scene/property change. If the work benefits from a batch of scene edits, first verify `batch_execute` rollback with a harmless invalid second operation in the scratch scene. Read back all affected state. Use a scene or import revision guard if the operation has one. For an interrupted mutation, inspect state before retrying. For a saved change, check the file diff and reopen it.
3. Match screenshot evidence to the task. Inspect the editor viewport for authoring, or the game's framebuffer after the intended scene becomes visible for gameplay. `project_run` can save edits automatically, so use the supported autosave control when testing an unsaved change. Recheck game readiness and the appropriate editor/game logs. Use the project's own build and gameplay checks for C# compilation and exported acceptance. [Godot AI tools](https://github.com/hi-godot/godot-ai/blob/fc6cc78265d5a3f560801d7194e844022339f4b8/docs/TOOLS.md)

For the private x213 workflow, use [the Godot AI worker qualification](godot-ai-worker.md). It covers the verified release pair, isolated startup, Hermes discovery and the disposable editor project.

## Unity and Unreal

| Bridge | Qualification on the intended worker |
|---|---|
| Ivan Murzak's Unity-MCP | The documented local stdio mode is distinct from the default cloud setup. Confirm the local editor session and edit/play state. Use a minimal scene change, read the console, save and reopen. Check that editor tooling stays outside the shipped player. [Unity-MCP](https://github.com/IvanMurzak/Unity-MCP/blob/57d1c37dec42fd8e6c7058ef47d9871e2f969e5e/README.md) |
| Chong Dashu's Unreal MCP | This experimental bridge pairs a Python MCP server with a C++ editor TCP plugin. Check plugin and Unreal compatibility, the actual listener, attached project and level before allowing edits. Verify any saved actor/material change with an independent level reopen. [Unreal MCP](https://github.com/chongdashu/unreal-mcp/blob/4e5f00da50733190481311e254d16d137a84ef33/README.md) |

Record the selected bridge, version, discovered schemas, verified project and exact operations accepted. Keep source review, direct-client qualification, Hermes/model tool use and actual exported play evidence distinct.
