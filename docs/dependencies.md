# Dependencies and reproducibility

The toolkit's core Python runtime uses the standard library. The optional live adapter uses the selected existing Hermes environment and HTTPX. The test extra pins HTTPX 0.28.1 for real mock-transport redirect and proxy regressions, without making network requests. Its distribution builder uses setuptools and wheel; those are build tools and are not copied into the skill folders. The bundled reference game has original GDScript, geometry and Godot's built-in UI resources, with no downloaded art, fonts, music, SDKs or plugins.

External applications remain optional, separately installed tools. Godot, Hermes, Blender, media encoders, model providers and store SDKs retain their own licenses, security updates and hardware requirements. A pinned tool lock is not permission to accept its legal terms or configure an account. Source instructions do not establish that a particular local installation works.

The Blender MCP bootstrap includes a versioned, hash-pinned dependency recipe and a capability probe. Keep dependency changes separate from changes to the game's recipes; rerun real connection, operation, cancellation and readback checks after upgrading either side. No third-party server binary is embedded here.

For reproducible evidence, record the toolkit/skill tree, evaluator/contract hashes, actual commands, selected engine/model/tool versions, budgets, inputs and exact artifact hashes. Report model-provider usage as returned; do not infer token totals or training costs from an absent field. Private runtime profiles and raw provider logs belong outside the distributable source tree.

GitHub Actions are pinned to verified full commit IDs, with dependency-update configuration. The checked-in workflow is a proposed automation until it runs on the actual repository. A local success must never be presented as a completed hosted CI matrix.

Before publishing, choose this repository's license and review the rights in any additional contributed/generated assets. Do not assume the [Hermes](https://github.com/NousResearch/hermes-agent) or [Godot](https://godotengine.org/license/) licenses automatically license this independently authored toolkit. Games exported with Godot must carry the appropriate engine and third-party notices; see the engine's current [license compliance guidance](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html).
