# Bounded recursive improvement

`game-workflows evolve --spec experiment.json --output experiments` runs a finite
baseline → candidate repair → independent evaluation → selection loop. It is an
experiment coordinator, not a promise of game quality or an infinite agent. A
candidate becomes an internal proposal only after measured improvement without a
regression. Publishing, installation, provider changes and releases remain
separate authorized actions.

## What is measured

Every baseline and candidate uses the same frozen case IDs, seeds, case budgets,
configuration, evaluator script and declared metrics. Cases have separate
`training` and `heldout` splits. Only training checks and metrics enter a repair
worker's feedback. Heldout results remain in evaluation evidence and must not be
copied into later repair prompts or expected-answer training material. Rotate a
heldout set before it becomes familiar; changing it creates a new experiment.

Each evaluator must run actual checks against the assigned source. The engine
requires typed boolean checks and finite numeric metrics, not prose such as
"all tests passed." It binds results to the case, full source-tree hash and exact
artifact hash. It rejects changed/missing check contracts, any fatal failure, any
previously passing check that now fails, and a decrease in any declared metric
on any case. An improvement must exceed zero and meet at least one declared
`min_delta` averaged across the complete case set. A flat, invalid, timed-out or
regressing candidate leaves the selected baseline intact.

The deterministic fixtures verify these mechanics. They do **not** establish
that an LLM, skill, game or marketing asset is better. A claim about skill
effectiveness needs paired real-model trials with the same provider/model,
sampling configuration, token/time budgets, tools, case set and seeds, reported
including failures and uncertainty. Player-facing quality still requires actual
gameplay, visual/audio review and playtest feedback. Store/device acceptance and
commercial clearance remain separate evidence states.

## Trust and host scope

This executes **trusted local Python commands with the current user's
permissions**. It is not a security sandbox. The explicit
`allow_local_commands: true` is a declaration that the operator has reviewed and
authorized both scripts for this host. The engine does not make arbitrary
generated code safe to execute.

Only the current absolute Python executable, an ordinary frozen entry file and
the exact request/result arguments are supported. Optional interpreter flags are
`-I`, `-B` and `-u`. Shells, `-c`, `-m`, unrecognized flags and additional command
arguments fail closed. Wrap an authorized Hermes or other runtime invocation in
a reviewed Python adapter. That adapter must explicitly opt into any network
service and must not silently fall back to cloud models, change permissions,
modify provider configuration or install SDKs. Model/provider identity and
sampling settings belong in the experiment configuration and actual receipts.

Each worker receives a private working directory, home, config/data and temporary
paths. Only a small system-path environment allowlist is inherited; tokens and
provider variables are not copied. This is hygiene, not filesystem/network
isolation: a trusted adapter can still deliberately read files or use network
access. Do not put secrets in requests, configuration, stdout or result JSON.
Audited adapters must redact diagnostics themselves. Unknown generated workers
need an external sandbox/container or human review before this runner is used.

Workers are serialized within each attempt. Run one coordinator per host; separate
invocations are not protected by a global host lock. Each worker has an automatic
wall-clock timeout, a combined stdout/stderr limit, and a separate JSON result
size limit (each uses `max_output_bytes`); there is also a whole-attempt wall-clock deadline and a
generation cap. This does not impose CPU, memory, disk or GPU quotas. Windows
workers are created suspended, assigned to a kill-on-close Job Object and then
resumed, owning their child processes. POSIX workers run in a new process group,
which is terminated on completion or timeout. Trusted POSIX workers must not
daemonize, detach sessions or escape that group. Unsupported cleanup setup fails
closed. A graphical game or engine must additionally follow its host's existing
launch policy; this coordinator never grants GPU authorization.

## Spec schema, version 1

Paths are relative to the spec file or absolute. Replace the Python path with
the **same executable** that runs the coordinator (`sys.executable`). The source
must be an ordinary directory with no symbolic links. The artifact is an existing
contained relative file. Every ordinary file is copied and hashed, including
hidden files. Select a small dedicated experimental tree without credentials,
repository metadata or production profiles. Use synthetic fixtures or explicitly
authorized copies for saves, preserving the originals. Output must be outside source.

An optional [live Hermes adapter](hermes-adapter.md) can author the assigned
artifact using pinned skills and a selected model. It does not replace the
independent evaluator or establish that the skills themselves are better.

```json
{
  "schema_version": 1,
  "allow_local_commands": true,
  "source_dir": "candidate-source",
  "artifact": "skill.md",
  "contract_file": "contract.json",
  "evaluator": {
    "file": "evaluate.py",
    "command": ["/absolute/python", "-I", "-B", "{worker}", "{request}", "{result}"]
  },
  "candidate": {
    "file": "repair.py",
    "command": ["/absolute/python", "-I", "-B", "{worker}", "{request}", "{result}"]
  },
  "limits": {
    "max_generations": 3,
    "max_elapsed_seconds": 300,
    "worker_timeout_seconds": 30,
    "max_output_bytes": 1000000
  }
}
```

Contract:

```json
{
  "schema_version": 1,
  "cases": [
    {"id": "training-route", "split": "training", "seed": 7, "budget": 100},
    {"id": "heldout-route", "split": "heldout", "seed": 91, "budget": 100}
  ],
  "required_checks": ["saves-preserved", "actual-gameplay"],
  "metrics": {"quality": {"direction": "max", "min_delta": 1}},
  "config": {"provider": "declared-local-model", "sampling": "record-exact-settings"}
}
```

At least one case per split and one metric are required. Seeds are integers;
case budgets and time limits are positive. `budget` is passed unchanged to the
evaluator, whose receipt must measure/enforce its meaning (tokens, simulated
steps or another declared unit). The coordinator enforces time/generation/log
limits itself. It cannot verify an adapter's claimed token accounting. Unknown
fields, duplicate JSON keys, non-finite numbers and booleans used as numbers are
rejected. `max_generations` is 1–100 and `max_output_bytes` is 1,024–100,000,000.

## Worker protocol

The coordinator writes an immutable input request path and an initially absent
result path, substitutes `{worker}`, `{request}`, `{result}` as separate argv
elements, then waits for a zero exit and strict JSON. Evaluators must be read
only with respect to source; temporary products belong in the worker's private
working directory. Writes to the evaluated tree invalidate that run.

Evaluator request:

```json
{
  "schema_version": 1,
  "source_dir": "/owned/attempt/generation-002/source",
  "artifact": "skill.md",
  "identity": {"source_sha256": "sha256", "artifact_sha256": "sha256", "file_count": 3},
  "case": {"id": "training-route", "split": "training", "seed": 7, "budget": 100},
  "config": {"provider": "declared-local-model", "sampling": "record-exact-settings"}
}
```

Exact evaluator response (additional fields are rejected):

```json
{
  "schema_version": 1,
  "case_id": "training-route",
  "source_sha256": "actual-sha256",
  "artifact_sha256": "actual-sha256",
  "checks": [
    {"id": "saves-preserved", "passed": true, "fatal": true},
    {"id": "actual-gameplay", "passed": true, "fatal": true}
  ],
  "metrics": {"quality": 75}
}
```

Candidate request contains only `schema_version`, `generation`, assigned
`source_dir`, `artifact`, and `training_feedback`. Each feedback item has
`case_id`, actual `checks` and `metrics`. The source is a fresh copy of the last
accepted selection, never the installed original. The candidate must repair
only this designated source and return exactly:

```json
{
  "schema_version": 1,
  "status": "complete",
  "source_dir": "/owned/attempt/generation-002/source",
  "artifact": "skill.md"
}
```

The coordinator never provides a heldout path, expected answer or result to that
request. This is process separation, **not secrecy from a malicious local
worker**; all scripts run with the same filesystem user. Keep genuinely secret
oracles on a separately controlled evaluator service if that threat matters.

## Checkpoints, promotion and rollback

Each invocation gets a timestamp/UUID attempt directory. Initial source,
semantic spec, contract, evaluator and repair-entry hashes are frozen. Original
inputs are checked before/after evaluation and before proposal promotion. Each
generation retains requests, results, process cleanup receipts, logs and explicit
accepted/rejected reasons. Previous attempts are never overwritten.

`proposal.json` points to the exact selected source/artifact inside that attempt.
It is written atomically, read back, and restored to its prior value if readback
fails. `previous-proposal.json` supports `rollback_proposal(attempt)` with identity
verification. These pointers do not alter a global skill installation, game
release, oracle, goal, permission or provider. External promotion requires a
separate deliberate action and its own package readback.

To resume, add `"resume_from": "attempt-<existing-name>"` to the spec and use the
same output root. This one field is excluded from semantic spec identity. Other
spec, contract, worker or original-source changes invalidate the checkpoint.
Resume verifies the checkpoint's content digest, receipt/evaluation hashes,
selected source/artifact and proposal pointer. The original whole-attempt time
deadline still applies; waiting does not reset its budget. Training-only feedback
from the last completed trial is preserved. An interrupted, incomplete
generation gets a new retry directory; failed evidence stays intact. A manual
proposal rollback deliberately makes an older checkpoint fail closed rather than
silently resume a different selection; start a new experiment from the restored
selection. Digests catch corruption and drift, not a malicious owner able to
rewrite every receipt and digest together.

## Acceptance coverage

The adversarial unit suite covers a real three-generation failure → repair →
evaluation → selection sequence; matched case inputs; heldout feedback
separation; regression/threshold/flat-baseline protection; prose, missing checks,
NaN and identity lies; source and evaluator drift; corrupt receipts and resumed
feedback; unique evidence paths; timeout and descendant cleanup; log limits;
unsupported commands; wall-clock limits; atomic promotion rollback and original
preservation. Linux/macOS POSIX cleanup and Windows Job Object paths still need
their own native CI evidence; passing one platform is not cross-platform proof.
