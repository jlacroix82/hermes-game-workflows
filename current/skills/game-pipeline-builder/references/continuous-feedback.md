# Bounded feedback and release recovery

Read for repeated trials, user-reported defects or a repaired pipeline. Apply this to the existing project record; a small fix does not require a new project-management system. Continuous feedback means each authorized iteration uses observed results. It does not create a recurring job or authorize unattended engine runs, installs, uploads or publishing.

## One iteration

1. **Observe:** Record a stable finding ID, the build/target, observed versus intended behavior, evidence, reproduction actions and player impact. Distinguish a user preference, product defect, fixture defect, runner defect and unavailable capability. Preserve the original failure even after a repair.
2. **Plan:** Choose the smallest testable hypothesis, owned files/stages and acceptance conditions. Specify dependent gates that a change invalidates, the number/time budget of attempts and a stop condition. Prioritize failures that block real play or corrupt progress before polish; do not convert untested guesses into requirements.
3. **Attempt:** Reserve a unique output root before execution. Record source/configuration/tool identities, input hashes, author/adapter assistance, command and deadline. Reuse verified upstream outputs only when dependency identities and output readback still match.
4. **Verify:** Compare the named expectation with actual output/behavior, retain raw diagnostics and record passed, failed or pending gates separately. Add a small regression case for a demonstrated recurring failure. For runtime/device claims, use actual target evidence; a pure recorder test or fixture cannot satisfy it.
5. **Promote or revise:** Promote a candidate only when all required gates for that candidate and target are satisfied. Identify optional skips and remaining device/store/user checks. If the hypothesis fails, record why and make a new attempt; do not overwrite a receipt, relabel a failed run or refresh a visual baseline simply to obtain green results.

For a bounded model repair, freeze the exact parent source and allowed regions, then inspect the returned full-file diff before accepting scope compliance. Retain/reject unrelated rewrites even when useful or behaviorally passing. Request a new attempt from the intended parent, or prospectively review a separate derivative contract with protected bytes and explicit allowed changes; keep the original scope failure. Inspect semantics inside allowed regions too: a function-name allowlist or small diff does not prove correctness.

At handoff, report the repaired behavior, verification scope, retained failure/regression case and the next useful unanswered question. Feedback can refine instructions, a reusable helper or an acceptance gate when the mechanism applies elsewhere. Keep game-specific constants and artwork out of a portable skill.

For candidate changes to the workflow itself, use [bounded-evolution.md](bounded-evolution.md). A recorded lesson is a proposal; evaluate the new instructions independently before installing them.

## Qualify a regression before scoring it

For a paired old/new input or render regression, establish the actual receiver's prerequisites on both candidates before evaluating the shared expectation: correct viewport and phase, ready camera/target, actionable control, projected point inside the viewport, and no unintended UI interception where relevant. Record which predicates were evaluated. If setup is unqualified, retain that result and diagnose whether the game, environment or fixture owns the mismatch; do not score unevaluated assertions as a pass or automatically blame game behavior. A fixture repair needs a new version and replay against both unchanged candidates with the original behavioral expectations retained.

Keep that qualified handler comparison separate from actual browser/native event delivery and pixel review. Preserve the earlier unqualified run, real user-flow failure, model proposal, coordinator application and independent replay. A repaired game's paired result supports that specific mechanism under its tested conditions; it does not prove that a skill revision or module split caused a general improvement in model quality.

## Stage identity and dependency invalidation

Use a dependency graph, not one boolean for the whole release. A stage receipt names its candidate, target, consumed source/configuration/tool identities, upstream receipts, required output paths/hashes, actual result and evidence location. A receipt is not reusable merely because a file with that name exists.

| Change or failure | Required response |
|---|---|
| Source, asset recipe, engine/template, export preset or injected platform adapter changes | Invalidate stages that consume the changed identity and their dependent gates. Preserve historical accepted receipts under their original candidate. |
| Required output is missing or hash/readback differs | Reject reuse; investigate corruption or ownership, then rebuild only affected stages and dependents in a new attempt. |
| Final summary path already exists after an accepted export | Preserve that summary and export. Create a new report attempt using the export receipt; do not rerun the engine to repair a write collision. |
| Archive destination collision, packaging error or publication failure | Resume the failed downstream stage against the retained accepted payload if its hashes still match. Publication evidence cannot inherit an earlier deployment's identity. |
| Interrupted stage has no accepted receipt | Keep its partial outputs and logs as unaccepted; resume from the last intact dependency. A stale lock or queued request is not proof that execution occurred. |
| New target or claimed device/provider behavior | Add that target's actual gates. Existing desktop or browser acceptance stays valid within its scope but cannot satisfy a new device/store claim. |

Before launching expensive stages, validate the entire declared output layout, every parent directory, unique preset identity, output collisions, space, dependencies and permission/host guards. Atomically commit the stage receipt only after output readback. A runner should still preserve execution logs and a checkpoint if later report writing fails.

When deriving or versioning a runner, preflight its effective output paths and receipt basenames against protected prior evidence before execution, including embedded path literals and nested helper destinations. Replacing a version string does not prove those destinations changed. Reserve fresh paths and reject existing receipt targets before mutation. If a collision occurred, preserve the actual new receipt and record the loss/recovery precisely: an exact copy restored from independently verified bytes is different from a history record reconstructed from an archive or tree. Label a reconstruction as reconstructed, never as the unavailable original or a new execution, and keep its provenance separate from the actual stage result.

## Evidence and the optional recorder

The bundled feedback recorder is an offline decision/evidence aid. It must not execute a build, create a pass on behalf of a test, grant publication permission or schedule another iteration. Its candidate identity and immutable event records help detect stale evidence; authoritative engine, archive, browser and device receipts remain the source of truth.

Record evidence near its actual producing stage, then link it into the feedback loop. Keep secrets and personal player data out of both records. A valid JSON receipt or a green readiness check proves record consistency only; inspect the producing evidence before claiming the game or target passed.

### Recorder commands and input contract

The implemented helper is [feedback_cycle.py](../scripts/feedback_cycle.py). Resolve the script from this skill's directory. These are the actual command shapes; replace absolute example paths with the selected project and JSON records. Python 3.9+ is needed for its path checks; no third-party package is required.

```text
python scripts/feedback_cycle.py init --project-root /absolute/project --root /absolute/project/qa/feedback-cycle-01 --attempt-limit 3
python scripts/feedback_cycle.py observe --root /absolute/project/qa/feedback-cycle-01 --input /absolute/project/qa/observation.json
python scripts/feedback_cycle.py attempt --root /absolute/project/qa/feedback-cycle-01 --input /absolute/project/qa/attempt-01.json
python scripts/feedback_cycle.py verify --root /absolute/project/qa/feedback-cycle-01 --input /absolute/project/qa/verification-01.json
python scripts/feedback_cycle.py lesson --root /absolute/project/qa/feedback-cycle-01 --input /absolute/project/qa/lesson-01.json
python scripts/feedback_cycle.py status --root /absolute/project/qa/feedback-cycle-01
```

`init` reserves a new ledger directory beneath the existing project; an existing directory is refused. Mutations are serialized by a writer lock and append hash-linked events rather than replacing the original observation. The recorder does not schedule or execute any stage. IDs use lowercase letters, digits, hyphens or underscores, start with a letter/digit and have at most 80 characters.

| Input | Required fields and behavior |
|---|---|
| `observe` | `case_id`, `expected`, `observed`, `reproduction`, `category`, nonempty string-map `scope`, unique `required_gates`, and `evidence` file-path list. Categories are `game`, `input`, `fixture`, `platform`, `runner`, `presentation` or `marketing`. Freeze the actual tested scope and required gates; do not broaden them during verification. |
| `attempt` | `case_id`, unique `attempt_id`, concrete `hypothesis`, `outcome` (`passed`, `failed` or `blocked`), `candidate` and `evidence` file-path lists. Optional `condition` text records a materially changed observed environment for a retry. Record after the attempt's real result exists. A passed attempt still needs verification. Repeating an unchanged hypothesis/candidate/condition is refused, as is exceeding the per-case attempt budget. Changing descriptive text alone is not a useful new experiment. |
| `verify` | `attempt_id`, the original `scope`, and `checks`: objects containing `gate`, `passed: true` and an `evidence` file-path list. Every required gate must appear once, and candidate/attempt evidence must remain unchanged. Failed or blocked attempts cannot be verified. Keep failed/pending gate details in raw evidence and leave verification unrecorded until the required scope passes. |
| `lesson` | Unique `lesson_id`, verified `attempt_id`, the same `scope`, `statement`, `applies_when`, `exceptions`, `regression_case` and `target_skill`. Candidate and verification evidence must still match. This records a proposal for review and behavioral replay; it does not modify or install a skill. |
| `status` | Reports remaining attempt budget and whether recorded verifications still match current files. Changed/missing evidence invalidates current reuse; historical events remain. This is structural consistency, not an independent assessment of the evidence's truth. |

Evidence/candidate lists contain 1–200 existing project-relative file paths with forward slashes; directories, parent escapes, linked paths and files above 64 MiB are refused. Select compact actual receipts/manifests/captures as appropriate; do not replace a large artifact's independent readback with an unverified self-declared checksum. Freeze observed failure evidence as an immutable raw copy rather than pointing at a live candidate file that the next repair will edit. The helper snapshots file bytes and hashes but does not interpret test output or authenticate who produced it.

### Compact example cycle

The following four objects illustrate a runner fix, with a narrow scope and two required gates. Save each object as its corresponding input JSON only after its referenced real files and results exist; these names are examples, not shipped fixtures or passed tests. The retained export receipt identifies the accepted upstream package, while the new resume receipt must show that no engine was rerun.

```json
{"case_id":"report-resume","category":"runner","scope":{"target":"web","stage":"report-recovery"},"expected":"Resume reporting from an intact accepted export without another engine launch.","observed":"A missing report parent caused the runner to repeat an accepted export.","reproduction":"Use the archived failure trace; exercise the runner with its documented interrupted-report fixture.","required_gates":["parent-preflight","resume-no-reexport"],"evidence":["qa/report-resume/failure-raw.txt","qa/report-resume/export-accepted.json"]}
```

```json
{"case_id":"report-resume","attempt_id":"report-resume-01","hypothesis":"Create report parents during preflight and reuse export only after matching input/output hashes.","outcome":"passed","candidate":["tools/release_runner.py"],"evidence":["qa/report-resume/attempt-01.json"]}
```

```json
{"attempt_id":"report-resume-01","scope":{"target":"web","stage":"report-recovery"},"checks":[{"gate":"parent-preflight","passed":true,"evidence":["qa/report-resume/preflight-check.json"]},{"gate":"resume-no-reexport","passed":true,"evidence":["qa/report-resume/resume-check.json","qa/report-resume/export-accepted.json"]}]}
```

```json
{"lesson_id":"report-resume-lesson","attempt_id":"report-resume-01","scope":{"target":"web","stage":"report-recovery"},"statement":"A report-stage repair can retain an intact accepted export.","applies_when":"The producing stage receipt, dependencies and output hashes are unchanged.","exceptions":"Changed source, preset, template, adapter or corrupted outputs invalidate dependent acceptance.","regression_case":"Interrupt final reporting and assert report recovery without a second engine invocation.","target_skill":"game-pipeline-builder"}
```

Use a fresh case when the required target/scope changes and link the earlier case in its reproduction/evidence record. If a writer is interrupted, preserve the ledger and lock for inspection; do not erase a lock while another writer may still own it. A broken or partial ledger must fail closed and retain recovery evidence rather than being silently truncated. The stage-level dependency graph and promotion policy above remain the runner/coordinator's responsibility. Review a lesson, implement any accepted instruction/helper change in a new skill candidate, and run a new behavioral trial before promoting the changed skill; an earlier game result cannot accept newly edited instructions.
