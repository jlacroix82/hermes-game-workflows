# Editor connections and verification

Use this route when the task needs a model to inspect or edit a live content
application. Hermes can coordinate an application on an approved worker while
inference stays on the selected local model service. Record the three locations
in the existing [tool and worker inventory](local-tools-and-workers.md).

## Select the actual application

Verify names and versions against the installed application's source and tool
discovery. Treat the example endpoints as starting points for local setup.

| Application | Connection | First observation |
|---|---|---|
| Godot | Godot MCP Native in an owned project. Its HTTP example is `http://127.0.0.1:9080/mcp`. | Read project identity and the selected scene tree. Use the installed server's exact schemas or the reviewed `gdmcp` CLI. [Godot MCP Native](https://github.com/yurineko73/Godot-MCP-Native) |
| Blender | Choose the Blender Lab extension and its companion server on a supported Blender version, or the existing pinned community stdio bridge. The Lab add-on bridge uses port 9876 in the guide. | Confirm the application session and scene before the first edit. Use the [Blender workflow](local-tools-and-workers.md#blender-through-mcp) for the pinned community route. [Blender Lab](https://www.blender.org/lab/mcp-server/) |
| Unity | Verify the project's MCP for Unity package and HTTP address. The guide uses port 8080. | Confirm a named editor instance and project before editing. A responding MCP server can exist while the Unity editor is disconnected. [MCP for Unity](https://github.com/CoplayDev/unity-mcp) |
| Unreal | Detect Epic's Unreal MCP plugin in the selected editor and confirm its enabled toolsets. The guide uses port 8000. | Read project and level, then select only the needed scene, primitive or material tools. [Unreal MCP](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor) |
| Figma | Use the enabled desktop Dev Mode server for the selected file. The guide uses port 3845. | Inspect the specific frame, styles and asset references for implementation in the target engine. [Figma desktop server](https://developers.figma.com/docs/figma-mcp-server/local-server-installation/) |
| Roblox Studio | Use the supported Studio MCP launcher from the local application. | Identify the selected place and its scene tree. Use the launcher transport supplied by Studio. [Roblox Studio MCP](https://create.roblox.com/docs/studio/mcp) |

The [Unsloth engine guide](https://unsloth.ai/docs/basics/mcp/mcp-engines)
describes its own enable and connection flow. Reuse its discovery and visual
iteration patterns with the current Hermes profile. Follow the current host
authorization for every editor, including headless and offscreen runs. Keep a
new local engine bridge private to its application worker. Use the approved
remote job path to reach the worker and run the client alongside the editor.
Reuse the exact pinned engine, shared lock, and disposable project and profile
required by the current worker.

Verify the actual address the bridge listens on. The Godot MCP Native 1.0.8
test used a scratch-project copy with its HTTP listener explicitly bound to
loopback. A loopback URL in the client only controls the client destination.
That add-on can register a runtime-probe autoload during setup. Check the
project settings diff before moving any editor project into production or
packaging it. The sample scene review uses a clean project with no bridge.

If the selected editor uses Godot AI, Ivan Murzak's Unity-MCP, or Chong Dashu's
Unreal MCP, use [the alternate bridge notes](editor-mcp-alternatives.md).
Record the exact implementation and connected editor instance in the receipt.

## Prove the connection

Use the real installed SDK and the server's advertised tool names. The
[editor probe](../scripts/editor_mcp_probe.py) checks an existing loopback
Streamable HTTP server. Use an already installed MCP Python SDK with the
Streamable HTTP client and `jsonschema` for the Godot project read.

```text
python scripts/editor_mcp_probe.py --url http://127.0.0.1:9080/mcp --expect-tool get_scene_tree --godot-project /absolute/worker/project
```

Run from the actual skill directory and replace the example values. Use
`--bearer-env VARIABLE` when the selected local endpoint requires a token.
The receipt includes the tool names and schema hash. A Godot project check
compares the engine-reported directory with the requested project. A generic
connection check verifies tool discovery. For Blender's community bridge,
use the existing stdio probe. Keep the [Hermes profile example](../templates/godot-native-mcp.example.yaml)
disabled until its endpoint and allowed tools have been verified for that
profile. It enables four scene and project reads and suppresses the extra
resource and prompt utilities. [Hermes MCP configuration](https://hermes-agent.nousresearch.com/docs/reference/mcp-config-reference)

## Edit, save and review

1. Record the project and scene, editable source identity and independent
   acceptance criteria. Confirm the intended scene is active after the editor
   finishes loading, even when tool discovery succeeds during startup.
   For a visual change, fix the camera, viewport,
   renderer, relevant time and lighting conditions. Capture the opening state.
2. Load only the schemas for the task. Use ordinary scene, property and
   resource tools before a code-capable operation. Give the selected model a
   small operation budget and a stop condition. Ask it to inspect effective
   scene state if a call or session is interrupted. Use a scene or revision
   precondition where the installed tool exposes one. If there are multiple
   attached editors, select the intended session explicitly and read it back
   before allowing edits. Repeat that check after a reconnect.
3. Apply one coherent change and read the resulting engine state. Save the
   intended source or prefab and verify the actual file and dependencies.
   Recover an uncertain save by reading disk and editor state before retrying.
4. Capture the same view, inspect it at final display size, and check the
   named criterion. Capture after the target scene is visible and check a
   recognizable scene region after any splash or transition. For a reusable
   asset, verify the exported geometry or media and the real game import.

Record a named model tool-call test when evaluating model capability. The
receipt should include the served model, offered schemas, actual tool name and
arguments, observed result and whether any additional action was attempted.
A direct client test qualifies the application connection. Use an actual model
call to qualify the model's selection and use of that tool. When qualifying
Hermes registration, use its launcher-selected runtime. `hermes
--print-runtime-command` identifies that runtime on x213. The adjacent
development venv can have a different MCP SDK and different transport support.
Use the existing
[engine feedback](engine-feedback.md) and [capture](presentation-capture.md)
guides for player journeys and visual acceptance.
