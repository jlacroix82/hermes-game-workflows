# Local tools and remote workers

Read for Blender MCP, local media/editor tools, or a separate build/render host. Use the active project's tools and art direction; a 2D game need not acquire a 3D toolchain. Carry an already-authorized task through its existing permissions rather than requesting the same permission again. Tool discovery does not authorize unrelated installs, services or publication.

For the project-native editor bridges and the optional [local connection probe](editor-mcp.md), use the editor connection guide. Blender Lab and the installed community Blender bridge have different setup and tool names. Select the actual implementation in the project inventory.

When an authorized task needs a missing selected dependency, use [first-use-tool-setup.md](first-use-tool-setup.md). It provides a read-only plan and optional isolated pinned-bridge setup. Installation and actual application-operation acceptance remain separate; reuse existing working tools rather than installing this entire inventory.

## One inventory, separate hosts

Extend the project's authoritative pipeline record using [tool-worker.example.json](../templates/tool-worker.example.json); it is an illustrative record, not a dispatcher or a Hermes configuration. Record the controller/Hermes host, model endpoint, application execution host and artifact location separately. A local LLM can coordinate remote tools; its tool-calling and vision capabilities still need validation.

For each required operation record the real executable or MCP server, version, discovered arguments/schema, working directory, permitted source/output roots, timeout/resource owner and acceptance evidence. Keep credentials outside the inventory. Distinguish **missing**, **configured**, **adapter-fixture tested**, and **real application verified**. An advertised tool or installed binary is not a successful production call.

On another worker, resolve paths on that worker. Transfer declared inputs into an owned job directory, verify their hashes, execute there, then fetch only declared outputs and check them independently. Do not reinterpret a Windows controller path as a Linux worker path. Verify architecture, renderer/device and output identity; software rendering on ARM64 is not evidence of GPU acceleration on a different machine.

## Blender through MCP

Discover the enabled Hermes MCP registry and current server schemas. Server-native tool names belong inside MCP calls; Hermes may expose a generated prefix. Do not invent that prefix or call a remembered addon-internal operation.

The third-party [mcp-for-blender server](https://github.com/ahujasid/mcp-for-blender/blob/main/src/blender_mcp/server.py), reviewed at package version 2.2.4, exposes the following useful surface. Verify the installed surface before use:

| Server-native operation | Purpose |
|---|---|
| `get_addon_status` | Check the connected addon |
| `get_scene_info` | Read effective scene information |
| `execute_blender_code` | Execute a finite, scoped Blender script |
| `look` | Obtain visual scene evidence |

These are MCP JSON-RPC **wire examples**, not Hermes terminal commands. A real MCP client must initialize/negotiate the session first and honor the returned schemas:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_addon_status","arguments":{}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_scene_info","arguments":{"limit":10}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"execute_blender_code","arguments":{"code":"import bpy, json\no = bpy.data.objects.get('pipeline_probe_owned_mesh')\nprint(json.dumps({'exists': o is not None, 'type': o.type if o else None, 'location': list(o.location) if o else None}))"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"look","arguments":{"max_size":768}}}
```

The code example only reads a specifically named, job-owned object. It does not create an asset, save the user's scene or accept an export. Request visual calls only within the current graphics scope; an inspection tool can still invoke rendering or change a viewport.

For a **reviewed, already installed** server and matching addon, this is a disabled Hermes configuration example; adapt the executable path before enabling it in the selected profile. The wrapper must execute that pinned server, not install a floating package:

```yaml
mcp_servers:
  blender:
    enabled: false
    command: "/absolute/path/to/owned-blender-mcp-stdio-wrapper"
    env:
      BLENDER_MCP_SAFE_MODE: "1"
      BLENDER_MCP_DISABLE_TELEMETRY: "1"
      BLENDERMCP_NO_UPDATE_CHECK: "1"
    timeout: 60
    connect_timeout: 15
    supports_parallel_tool_calls: false
    tools:
      include: [get_addon_status, get_scene_info, execute_blender_code, look]
```

The [Hermes MCP configuration reference](https://hermes-agent.nousresearch.com/docs/reference/mcp-config-reference) defines these keys. This example exposes no optional online asset/generation service. Merge only the intended entry, retain prior configuration and use a profile-scoped setup where suitable; do not replace the whole configuration file.

For this implementation, run the stdio server **alongside Blender on the worker**: image handling uses temporary files shared by both processes. The addon requires an interactive Blender session; background CLI work is a separate route. Its loopback socket is not an authenticated remote endpoint. A client timeout alone does not cancel Blender work. [Implementation and setup](https://github.com/ahujasid/mcp-for-blender), [safe-mode limits](https://github.com/ahujasid/mcp-for-blender/blob/main/src/blender_mcp/safe_mode.py).

For an authorized SSH worker, configure the MCP client to start `ssh` with an argument array such as:

```text
["-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
 "asset-worker-alias", "/absolute/path/to/owned-blender-mcp-stdio-wrapper"]
```

This is a configuration pattern, not a runnable command until the alias, pinned server and wrapper exist. The wrapper must start the verified stdio server on that worker, keep stdout protocol-only and send diagnostics to stderr. Keep the addon socket private; do not expose it directly to the LAN or internet. Preserve existing SSH configuration and trust records. For the reviewed server, `BLENDER_MCP_DISABLE_TELEMETRY=1`, `BLENDER_MCP_SAFE_MODE=1` and `BLENDERMCP_NO_UPDATE_CHECK=1` select the intended telemetry, validation and update-check behavior; verify support in the installed version and treat code execution as privileged despite validation. Strip unrelated premium/online-service credentials from the inherited environment. Do not auto-activate a new global MCP configuration.

### One asset-to-runtime trace

1. Observe the connected session and `.blend` identity. Use an owned staged scene or the explicitly selected editable master; preserve unrelated open work.
2. Invoke the discovered tools for the specific modeling, material, rigging, animation or scene task. Keep scripts finite and asset-scoped. Serialize stateful calls for one Blender session.
3. Read effective object names, transforms, geometry/material or animation facts relevant to the contract. Save the editable `.blend` and dependencies, then export the declared GLB, image or frames into new staging using the installed Blender API.
4. Read back the actual files: hashes, geometry/animation structure or image dimensions/alpha, and actual visual evidence. Record camera, frame range, renderer/device and export settings where relevant.
5. Import through the actual game's supported path and inspect the asset in context before promotion. A Blender viewport, successful export response and imported game asset are separate acceptance stages.

Use [asset-contracts.md](asset-contracts.md) for source preservation and promotion. Do not silently replace MCP with a CLI path and report MCP as tested. Bounded Blender CLI rendering can be a useful independently verified route, but its arguments, scene/script and cleanup must be recorded as such.

## Other local tools

Prefer existing project-native editors and verified CLI/API paths. Discover availability/version/help before selecting arguments; never invent an editor automation API. The following arrays illustrate real command shapes, not installed-path promises:

| Need | Call shape and evidence |
|---|---|
| Godot imports, checks and exports | Call the project's verified guarded runner with the chosen project, private profile, deadline and graphical opt-in when applicable. Record its actual argv; this bundle supplies no universal Godot launch command. |
| Video/audio inspection | `["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", "clip.mp4"]`; verify expected streams/duration and decode the media when needed. |
| Video decode check | `["ffmpeg", "-v", "error", "-i", "clip.mp4", "-f", "null", "-"]`; inspect process and diagnostic results. This does not establish artistic or listening quality. |
| Vector derivative | If installed `inkscape --help` confirms these options: `["inkscape", "master.svg", "--export-type=png", "--export-filename=stage/title.png", "--export-width=1600"]`. Verify actual dimensions/alpha and inspect the composition. |
| Pixel/layered art or audio editing | Discover the installed Pixelorama, Aseprite, Krita, GIMP, Audacity or other project-selected editor's supported API/CLI. Retain editable masters; use a manual operation when automation is unavailable. |
| Source/validation/packaging | Existing Git, Python and native project scripts, with real tool versions, literal argument arrays and declared output ownership. |

One owner schedules heavy work on each host; honor stricter repository engine serialization. Bound CPU/GPU jobs, identify owned process trees and retain diagnostics on cancellation. A remote worker is not a way to bypass a suspended host or execution restriction.

## Optional probe and acceptance

The bundled [blender_mcp_probe.py](../scripts/blender_mcp_probe.py) uses already installed MCP Python SDK and `jsonschema` packages and an explicitly supplied stdio server specification. It does not install dependencies. Run only when connecting to that configured server is authorized:

```text
python scripts/blender_mcp_probe.py --server-spec /path/to/server.json --out /path/to/new-probe-evidence --timeout 30
```

Resolve the script from this skill's folder. Server JSON requires `command` (an existing executable) and `args` (string array), with optional `cwd` (existing controller-side directory) and `env` (string map); unknown keys are rejected. For example, `{"command":"/absolute/path/to/already-installed-server","args":[],"env":{"BLENDER_MCP_DISABLE_TELEMETRY":"1"}}` is an illustrative shape, not an installed connection. Do not substitute an auto-install package launcher. The default probe discovers tools and calls status/scene inspection only; it does not launch Blender, create a scene, render or save. Its absence/error must remain a failed or pending connection, never a synthetic success.

Without Blender, SDK transport fixtures can verify discovery, schema/error handling, output collisions and timeout propagation. They cannot accept Blender modeling, rendering, export or a worker GPU. For a real integration, retain one actual observation → scoped edit → effective readback → save/export → transferred-file readback → game-import trace. Test a disconnected bridge or failed job without promoting partial output. Preserve source/master/manual files and earlier accepted artifacts, and report exactly which operations and hosts remain pending.
