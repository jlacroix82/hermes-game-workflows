# First-use setup for selected production tools

Read when an authorized implementation needs a production operation whose selected tool, bridge or dependency is missing. Reuse the project's working tools first. A missing Blender bridge does not require installing another art stack, changing the game engine or upgrading the model runtime.

## Select the operation and inspect a plan

Record the actual operation and its worker: for example, create an owned mesh through Blender MCP, save its editable master, export GLB, render a review PNG and import the GLB in the game. Discover existing executables, versions, architecture and the intended application/profile. PATH discovery alone does not prove a tool is globally absent.

Separate the controller/Hermes Python environment, the bridge server environment, and the application interpreter. A package import in one says nothing about the others. Read relevant project execution rules, existing setup scripts and installed dependency metadata before choosing an installation route.

The plan names what will be reused, what is missing, the version/source/hash lock, owned destination, necessary network access, intended configuration change, deadline and real-operation acceptance. The plan itself must not install, download, launch an application or modify configuration. A task that already authorizes isolated setup need not ask the same question again; research or a planning-only request does not grant that authority. System packages, drivers, license acceptance, paid services and unrelated installations remain separate choices when genuinely required.

For an authorized missing dependency, prefer a versioned user-owned environment or project-native dependency mechanism. Preserve existing/manual environments and preferences. Install into a new destination, verify the complete selected dependency set and activate only after acceptance. A failed or interrupted setup must not expose a half-installed environment as working or replace a previously accepted setup. Keep the failure evidence and choose a new versioned name rather than overwriting uncertain files.

## Optional pinned Blender bridge recipe

The bundled [isolated_bridge_setup.py](../scripts/isolated_bridge_setup.py) handles one specific first-use case: a hash-locked **mcp-for-blender 2.2.4** Python bridge in a dedicated environment. It does not install Blender, uv, Python, drivers, GUI services or models; start Blender/server processes; accept licenses; or edit Hermes configuration. Choose another reviewed route when the project needs a different bridge or platform.

The reviewed bridge requires Python 3.10 or later and MCP `>=1.26,<2`. Keep it separate from a Hermes runtime using MCP 2.x. Use the same distribution's bundled addon, `blender_mcp/bundled/addon.py`, rather than pairing a released server with a moving source-tree addon. The reviewed release identities are:

| Item | SHA256 |
|---|---|
| mcp-for-blender 2.2.4 wheel | `c6c3286da735cd44eef43186759da7f19696b0d50991a1b64399280f9744ae14` |
| Matching bundled addon | `8e193a249e2ed1262f3e794ee2254efd8e3d1f0224385245f2b989154c837083` |

Source/package identities are recipe inputs, not proof that an application operation works. Review a newer release explicitly; do not silently float the version after an installation failure. Primary implementation: [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), [release package](https://pypi.org/project/mcp-for-blender/2.2.4/).

Prepare a requirements lock with exact pins and SHA256 hashes for all transitive dependencies, suitable for the worker's platform and Python. The observed recipe also includes `jsonschema==4.26.0` for the optional probe. Existing uv's `pip compile --generate-hashes` is one preparation route; compilation and download are execution outside the read-only plan. This helper accepts plain exact pins and hash continuations, not requirements directives, URLs, editable installs or environment markers. Do not remove markers from another platform's lock to force installation.

The [reviewed target-specific lock](../scripts/locks/blender-mcp-2.2.4-cpython312-linux-aarch64.txt) records a CPython 3.12 Linux ARM64 recipe. Its SHA256 is `343cdb18002bdf1ae9c37172b1e69b9ec0907cdc9f317ff4ea59e085a224fd8a`; the public copy removes only the original workstation-path comment. Review the target and transitive dependencies before reusing it elsewhere; the recipe does not establish cross-platform or live-application acceptance.

Create a request JSON using the actual discovered absolute paths. The following is a schema illustration; supply the lock's reviewed digest before execution:

```json
{
  "schema_version": 1,
  "owned_root": "/owned/job/tool environments",
  "environment_name": "blender-mcp-2.2.4-r1",
  "uv_executable": "/existing/path/to/uv",
  "python_executable": "/existing/path/to/python3.12",
  "requirements_lock": "/owned/job/reviewed-requirements.txt",
  "requirements_sha256": "<reviewed lock SHA256>",
  "addon_resource": "blender_mcp/bundled/addon.py",
  "addon_sha256": "8e193a249e2ed1262f3e794ee2254efd8e3d1f0224385245f2b989154c837083"
}
```

Resolve the helper from this skill's folder. Use argument arrays, or quote literal paths containing spaces in the terminal:

```text
python scripts/isolated_bridge_setup.py plan --request /owned/job/request.json
python scripts/isolated_bridge_setup.py apply --request /owned/job/request.json --timeout 300
python scripts/isolated_bridge_setup.py verify --request /owned/job/request.json --timeout 60
```

`plan` reads only: no directory creation, subprocesses or downloads. `apply` creates one versioned venv in place, uses hash-required uv sync, imports MCP/JSON-schema libraries and checks installed package names, versions, file hashes, matching addon and entry-point metadata. An accepted receipt is created only after those checks pass. Venvs are not moved after installation because their scripts contain absolute paths. An installation receipt is **package acceptance**, not live Blender acceptance.

An unchanged `apply` or `verify` is offline: it uses only the environment's Python with bytecode writes disabled and compares the recorded package inventory, runtime, lock and addon identities. It does not run uv or access an index. Changed/manual/incomplete/unrecognized destinations are preserved and refused; select a new environment name after reviewing the failure. No global configuration is activated.

The setup deadline bounds child processes and cleans its owned process tree on timeout. A hard host interruption can leave `.setup.lock`; inspect owned processes and partial files before removing that marker. There is no stale-lock auto-removal. Retain raw failed-attempt evidence rather than relabeling a later repair as an initial pass.

If an interruption or output/cleanup error makes the outcome uncertain, inspect the receipt and use `verify`. An accepted receipt may already exist; do not clobber or reinstall an uncertain destination.

## Connect the actual application and accept the operation

Use a private Blender profile/factory scene for a trial, preserving the user's normal preferences and open work. The reviewed addon requires an interactive session; `--background` is a separate CLI route. Use the host's approved, bounded launch supervisor. A virtual display or minimized window remains application execution; record software versus hardware rendering accurately.

Run the stdio bridge beside Blender on the same worker because screenshots depend on shared temporary files. Keep its addon socket loopback-only. Set `BLENDER_MCP_SAFE_MODE=1`, `BLENDER_MCP_DISABLE_TELEMETRY=1`, and `BLENDERMCP_NO_UPDATE_CHECK=1` for the reviewed integration. Limit inherited environment values to the needed operation and remove unrelated online-generation/premium credentials. Safe mode is validation, not a sandbox. A client timeout does not cancel application work; the process owner still needs an outer deadline and cleanup.

Discover live MCP schemas, then verify status/scene observation, an owned scoped edit, effective object readback, editable save, declared export/render, actual visual evidence, and file hashes. Carry the asset through the game's real supported import path when runtime integration is part of the task. See [local-tools-and-workers.md](local-tools-and-workers.md) for calls and controller/worker boundaries. A CLI render cannot be reported as an MCP operation that was never exercised.

Verify that the agent's actual tool registry contains the connection. A programmatic `AIAgent` harness may require the installed runtime's explicit discovery/registration API before construction; configuration alone is not registration evidence. Inspect the current Hermes API instead of assuming a CLI startup path runs in an embedded agent. Use real copied skill folders under the selected profile; symlinks outside its trusted skills tree can trigger security warnings.

Tool descriptions can summarize property groups that are not accepted literal argument values. Discover schemas, handle a returned validation error with the concrete supported values, and preserve the failed call. Keep finite Blender readback in printed return data and write evidence through controller file tools; safe mode rejects `open()`. Verify saved datablocks and exported geometry after an API correction rather than assuming a successful earlier edit completed the entire operation.

Check application dependencies at the point of use. A connected bridge can edit a scene while the application's own interpreter still lacks a dependency needed for GLB export. Installing that dependency into the bridge venv will not repair the application interpreter. Discover the application's version/ABI, exact error and compatible dependency first, isolate any required repair, then repeat the actual export. Do not install NumPy or another package merely because a past export needed it.

For other local tools, use the same selected-operation approach: reuse installed FFmpeg/FFprobe, Godot or editors; install only a needed missing capability with the platform's appropriate mechanism; verify the real encode/decode/import/export. Do not install every tool named by the workflow.

## Evidence and portability limits

Keep separate receipts for the read-only plan, install/reuse acceptance, failed/interrupted setup preservation, configuration merge, actual application operation, transferred artifacts, runtime import and model/tool use. Verify the configured profile after a change without printing credentials. Actual Hermes execution, a raw MCP client, SDK fixtures and source-format validation establish different boundaries.

Label a model-generated call ledger as a summary rather than human-authored or raw protocol evidence. Preserve the controller's original call logs and bind any review correction to before/after hashes. A final handoff should report subsequent process cleanup and independent acceptance separately from the model's earlier in-session status.

A cloud-backed model on an ARM64 worker does not prove local LLM inference, GPU acceleration, Windows/macOS setup or another machine's application/driver compatibility. Record the actual host, model/provider, versions, renderer and pending targets. Leave all owned application/bridge processes closed after a bounded trial; preserve earlier packages, masters, manual files and configuration.
