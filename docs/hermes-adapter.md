# Optional live Hermes candidate worker

The core toolkit and deterministic examples need no model. This optional worker
uses an **already installed, explicitly selected Hermes Python environment** to
author one assigned artifact through a custom model endpoint. It does not
execute that artifact, install tools, launch an engine or establish game quality.
Independent evaluation follows generation.

## Prepare reviewed inputs

Start from [the disabled example config](../evals/protocol/hermes-config.example.json).
Replace every schematic path and identity; setting `allow_model_calls: true`
means you have authorized this selected model service and trusted SDK on this
host. Do not set it merely to run offline fixtures.

| Field | Contract |
|---|---|
| `python_executable` | Absolute interpreter that actually runs the worker. It must match the current interpreter after resolution. Use the existing Hermes environment; this adapter installs nothing. |
| `hermes_source` / `dispatcher_sha256` | Explicit local source and reviewed SHA-256 of its actual `run_agent.py`. The constructor and universal dispatcher capabilities are inspected; unknown APIs fail closed. This is not a hash of the whole dependency environment. |
| `skill_root` / `skill_tree_sha256` | Reviewed directory containing the three complete native skill folders and its canonical `skill_tree_identity()` hash. They are copied into a new private profile and preloaded with Hermes' native skill loader. Only immediate `.pyc`/`.pyo` children of `__pycache__` are excluded from identity, after path validation. |
| `task_file` / `task_sha256` | Complete **public** wire contract and illustrative examples, plus their frozen file hash. [Game development](../evals/tasks/game-development.md) is one supported example. Changes between generations require a new reviewed configuration. |
| `base_url` / `model` | Explicit approved custom endpoint and exact served model ID. Query credentials and automatic model fallback are refused. Verify the service and context; no cloud route is substituted. |
| `context_length` | A previously verified usable context, including skill instructions, task, current artifact and output reserve. The example number is not a claim about your server. |
| `request_overrides` | `{}` by default. The only optional shape is `{"extra_body":{"chat_template_kwargs":{"thinking":false}}}` with a real boolean; `true` is also accepted. Use it only if that serving template documents this flag. |

The actual application SDK remains an optional external dependency. Pin/review
its environment separately when reproducibility or a stronger trust boundary
requires it. Source hash and signature probes do not audit all imported code.

To calculate input pins, run this snippet in an environment containing the
reviewed toolkit, replacing the three paths. It reads files without importing
Hermes or calling a model. Copy each printed identity into the corresponding
configuration field; an ordinary directory hash is not the canonical skill pin.

```python
from hashlib import sha256
from pathlib import Path
from game_workflows.hermes_worker import skill_tree_identity

skills = Path("/absolute/reviewed/selected-skills")
task = Path("/absolute/reviewed/public-task.md")
dispatcher = Path("/absolute/reviewed/hermes-source/run_agent.py")
print("skill_tree_sha256:", skill_tree_identity(skills))
print("task_sha256:", sha256(task.read_bytes()).hexdigest())
print("dispatcher_sha256:", sha256(dispatcher.read_bytes()).hexdigest())
```

## Credentials

For a keyless endpoint the worker supplies a non-secret client placeholder. An
authenticated service can use an optional pinned loader:

```json
{"credential_loader":{"file":"/absolute/private/credential_loader.py","function":"access","sha256":"reviewed-file-sha256"}}
```

The named function must return a nonempty string, or a tuple whose first item is
that string. The trusted loader runs in the original host credential context
before environment isolation. Keep its file outside candidates and public
archives. The key is passed in memory; it is never written to the private
profile/config, prompt, result or audit. Loader/SDK console and logging output
are suppressed, and bytecode writes are disabled. Do not put a token in this
JSON, an environment-copy file or a public example. The loader is executable
trusted Python, not an access control mechanism.

## One generation and its limits

Use the [evolution candidate request/result contract](evolution.md). The worker
accepts exactly `schema_version`, `generation`, `source_dir`, `artifact` and
`training_feedback`. Feedback contains only case IDs, boolean checks and finite
metrics; hidden answers, arbitrary extra fields and evaluation files are not
accepted as feedback.

It creates a fresh `HERMES_HOME` before SDK import, with only the selected native
skills and explicit model configuration. It does not copy the user's auth
database, environment, MCP configuration or sessions. Compression, fallback,
memory, background review, trajectories and checkpoints are disabled.

The worker invokes one conversation with at most two iterations, 8,192 output
tokens and a 240-second cooperative agent budget. The outer experiment must
still supply an automatic process timeout and cleanup; the SDK budget is not a
CPU, GPU or memory quota. Existing project execution restrictions still apply.

All tool schemas are removed from the instance and its universal execution
dispatcher is replaced with a refusal. HTTPX **each-hop** auditing rejects a
different scheme/host/effective port/model or nonempty advertised tools/functions,
including redirected requests. It also covers cleanup requests. This audits
HTTPX within the reviewed SDK. Standard environment/system proxy discovery is
disabled with `trust_env=False`; explicit proxy/mount settings are refused.
Custom transports remain trusted SDK code to review. This is not an OS sandbox or proof that arbitrary
code cannot use another transport. Unknown SDK/HTTPX capabilities fail closed.

The model receives only native skill instructions, the public task, the current
artifact and sanitized training feedback. It must return complete code as one
strict code fence or raw code. Python artifacts must parse before being written;
parsing does not make them safe to execute. The worker checks frozen inputs,
atomically replaces only the assigned ordinary contained artifact and emits the
strict candidate result. Other source writes invalidate the attempt. Its audit
contains counts, hashes, elapsed time and error types, not prompts, credentials,
request headers, complete bodies or endpoint details. Private profiles are
retained as attempt artifacts and must not be published automatically.

## Integrate without widening the engine's argv protocol

The command-line adapter takes `REQUEST RESULT CONFIG`, but the evolution engine
deliberately permits two request/result arguments only. Use a reviewed thin
wrapper that freezes the adapter **and** configuration before import. This
illustration is not executable until its paths/hashes have been replaced:

```python
from pathlib import Path
import hashlib, importlib.util, sys
adapter = Path("/absolute/reviewed/hermes_worker.py")
config = Path("/absolute/private/hermes-config.json")
for path, expected in [(adapter, "reviewed-adapter-sha256"), (config, "reviewed-config-sha256")]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit("Frozen adapter/config mismatch")
spec = importlib.util.spec_from_file_location("trusted_hermes_worker", adapter)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
raise SystemExit(module.main([sys.argv[1], sys.argv[2], str(config)]))
```

Freeze this wrapper as the experiment's candidate worker. Use the selected
current Python, `-I`, `-B`, `{worker}`, `{request}`, `{result}` in its argv; no
shell, `-c` or extra engine argument is needed. Set a sufficient outer timeout
without silently increasing the experiment's declared generation/time budget.
Use one process per invocation: importing Hermes first would capture the wrong
profile and is refused.

## Evidence status

Offline fake-SDK/transport tests exercise contract rejection, contained writes,
native skill preload, credential/noise handling, empty schemas, dispatcher
refusal, route/model checks, redirects and failed-candidate preservation. They
do not establish live SDK compatibility, model capability or game quality.

A live acceptance receipt must identify exact SDK/skills/config/task/artifact
hashes, approved model route, bounded generation outcome, independent evaluation,
failures/interventions and remaining engine/player/device gates. Never promote a
skill because this adapter returned parseable code or because the author graded
its own answer favorably.

This worker authors the assigned artifact **using** pinned accepted skills. The
included live repair path changes game/protocol code; it does not itself measure
or evolve skill quality. For a `SKILL.md` experiment, the independent evaluator
must load the candidate bundle and run matched actual model tasks. Metadata,
keywords and parseable code alone cannot establish a better skill.
