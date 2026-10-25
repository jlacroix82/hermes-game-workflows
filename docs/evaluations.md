# Evaluation lab: prove behavior before promoting a lesson

The lab runs real candidate commands against original, synthetic tasks. It has
three workstreams: gameplay/state/save preservation, exact release manifests,
and evidence-supported marketing claims. It uses Python's standard library and
has no network, model-provider, engine-install or account dependency.

The included deterministic reference verifies the **harness and contract**.
Its result is not a score for an LLM, Hermes, player enjoyment, art quality or
commercial readiness. A real skill comparison must actually run the selected
model with the baseline/candidate skill bundles on matched tasks and budgets.

## First useful run

From the source checkout:

```text
python -m evals.runner evaluate --output ../triad-eval-001
python -m unittest discover -s tests -p test_evals.py -v
```

After installing the toolkit, the equivalent default evaluation is:

```text
game-workflows evaluate --output ../triad-eval-001
game-workflows demo --output ../triad-demo-001
```

Use a new output directory for every attempt. The evaluator refuses to replace
existing evidence. The demo copies the original example and runs three finite
scripted proposals: improve failure feedback, reject unknown-lifetime-field
loss caught by held-out checks, and retain the previous candidate when a final
proposal supplies no improvement. It preserves its inputs and every rejected
receipt. The scripted repair worker does not invoke an LLM.

The unit suite also injects actual split-movement, faster-diagonal,
negative-resource, unknown-save-loss, unregistered-artifact and unsupported-claim
mutants. Each must fail its relevant fatal gate. Invalid JSON, failed processes,
timeouts, excess output and leaked child processes must not count as passes.

## Tasks and protected expectations

| Public task brief | What runs | Independently checked behavior |
| --- | --- | --- |
| [Game development](../evals/tasks/game-development.md) | Puzzle, action and management commands | Atomic coupled movement; phase/input and diagonal timing; resource recovery; terminal transitions; preserved lifetime/unknown save facts |
| [Production pipeline](../evals/tasks/production-pipeline.md) | Read real fixture files and produce a manifest | Exact bytes/SHA-256; registered files only; rejected traversal/private paths; input preservation |
| [Launch marketing](../evals/tasks/launch-marketing.md) | Classify claims against evidence records | Exact artifact/target/status matches; stale/failed/empty evidence rejected; unsupported promises pending |

The corpus has separate training and held-out cases for every workstream.
Public task briefs describe the contract; expected answers remain in
`evals/protected/oracles.json`. Requests sent to candidate processes contain
neither assertions nor expected answers. The runner records the actual oracle
and brief hashes, case IDs, split, seed, command, budget, checks and elapsed time.

The public briefs are standalone, with literal request/response shapes, state
keys, action discriminators, defaults, phase guards and preservation rules.
[The public JSON Schema](../evals/protocol/schema.json) describes wire shapes;
[nine original public examples](../evals/protocol/examples.json) illustrate
them separately from evaluator-only cases. Run
`python -m unittest discover -s tests -p test_public_protocol.py -v` to execute
these examples through the actual reference command and verify shapes/results.
This is a protocol regression, not a model-quality result.

If a trial exposes an omitted public field shape or transition, treat that as a
task-authoring gap. Preserve the failed attempt, clarify the public brief/schema,
freeze new task identities, and rerun a fresh matched trial. Never change the
protected oracle to accept the wrong protocol, or describe a better-written
coordinator prompt as proven skill/model progress.

This is logical separation, **not an OS security boundary**. A local trusted
worker can read its filesystem. Do not hand protected answers to a repair model,
include them in a repair prompt, or repeatedly tune to held-out feedback. In a
real trial, keep held-out files outside the model's workspace/tool scope and
rotate a fresh frozen corpus for confirmation after development. The scripted
demo intentionally reads only sanitized training feedback; the evaluator sees
both splits.

## Candidate protocol

The default candidate is [the original reference adapter](../evals/reference_candidate.py).
To evaluate a different trusted implementation, pass an argv array, never a
shell command:

```text
python -m evals.runner evaluate --output ../candidate-001 --candidate-argv-json "[\"python\",\"/absolute/path/candidate.py\"]"
```

Shell quoting differs by operating system; the Python API avoids that ambiguity:

```python
from pathlib import Path
import sys
from evals.runner import run_suite

report = run_suite(
    Path("../candidate-001"),
    candidate_argv=[sys.executable, "-I", "-B", "/absolute/path/candidate.py"],
    timeout_seconds=5,
)
```

Each invocation receives one UTF-8 JSON object on standard input and must write
one JSON object on standard output, exit zero, and leave input files intact.
Errors may go to standard error. The three task briefs define the result shapes.
The runner uses fresh owned working directories and private HOME/XDG/temp values;
it does not pass inherited API tokens or model configuration. It enforces wall
time/output budgets and cleans up its own Windows job or POSIX session, including
descendants left when the direct child exits. These limits are for authorized,
trusted commands; they are not protection against hostile code that deliberately
escapes process containment, accesses the network or reads unrelated files.

An optional `temporary_root=Path(...)` selects an existing short writable scratch
directory. The runner creates and removes only its unique owned child there.
This prevents Windows working-directory length failures in deeply nested
experiment receipts. It never recursively deletes the selected scratch root.

## Result interpretation

`report.json` contains one entry per executed case. Every entry has actual boolean
checks, `fatal`, a score in `[0,1]`, elapsed seconds and `model_usage: null` when no
model was invoked. The case score is the fraction of passed checks; suite score
is the mean of case scores. Fatal failures remain an independent rejection gate
and cannot be hidden by that mean. A nonfatal feedback/readability failure still
reduces the score and prevents a fully verified harness result.

Default status `harness-verified` means the selected adapter met the selected
synthetic contract. The separate engine section remains `not-run`. Reports also
record oracle integrity, owned temporary cleanup and exact actual scope. A
partial/training-only run identifies its selection; it is not full-corpus proof.
No model latency/token/cost, visual judgment or device result is fabricated.

For matched baseline/candidate comparison, freeze the same task/oracle hashes,
case IDs/splits/seeds, artifact targets, budget and evaluator. Retain every fatal
and previously passed gate. Compare useful declared metrics with a prespecified
minimum effect; lower time or file size cannot justify lost behavior. Use repeated
matched real-model trials for noisy latency/quality findings, and report
inconclusive changes honestly. Never promote a skill merely because its prose
mentions a requirement or its own author graded the result favorably.

## Real Godot gate

[Triad Lab](../examples/triad_lab/README.md) is one original Godot 4 code-only
project with puzzle/action/management modes. Its live keyboard/button interface
and headless driver share `rules.gd`. The driver uses actual disk save/reload and
recovery from a synthetic torn final journal line. Python and GDScript are checked
against independently authored assertions; agreement between implementations
alone is not the oracle.

The default never launches Godot. When the host's current execution policy allows
it, its coordinating owner may run:

```text
game-workflows evaluate --output ../triad-godot-001 --godot /absolute/path/godot --allow-engine
```

`run_suite(output, godot=Path(...), allow_engine=True)` serializes its own headless
engine invocations and uses owned project copies/private profiles with bounded
timeouts. The coordinating owner must still apply the host-wide launch guard,
suspension marker, process serialization and current user authorization. A
`--headless` flag does not make CPU/memory/storage use free. Source API callers
can supply `engine_command_prefix=[...]`; the standalone evaluator exposes
`--engine-launch-prefix-json` for a verified local guard adapter that forwards
the following Godot argv. Never run an unverified guard command.

The engine result stays pending until a real run passes. Headless rules/save
checks do not establish graphical layout, audio, exported packages, phone touch,
cloud sync or store acceptance. This tiny example intentionally does not pretend
to cover production journal compaction, corrupt-known-field migrations or sync
conflicts. Add project-specific gates for those systems when they exist.

## Evolution adapter and real-model extension

[evolution_worker.py](../evals/evolution_worker.py) accepts the bounded engine's
JSON request/result-file protocol. It verifies the frozen oracle/runner hashes,
case split/seed and actual source/artifact identity, then evaluates the
implementation **inside the assigned candidate source tree**. It never replaces
that candidate with the passing reference adapter. The response contains only
identity-bound boolean checks and the actual declared score metric. Source and
artifact bytes are checked again after evaluation.

For a real model trial, replace the scripted proposal worker with an authorized
adapter to the selected Hermes/model route. Freeze its skill bundle, task brief,
input source, tools, model/context settings and budget. Retain its real output,
route and usage, then independently run the returned project/artifact through
these gates and the project's visual/player/device gates. Keep tokens/cost null
when the provider does not return them. Useful lessons come from an observed
failure, bounded repair, regression, independent confirmation and a reversible
proposal; a deterministic demo cannot establish general model improvement.
