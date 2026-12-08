# Bounded improvement of skills and runners

Read when improving reusable workflow instructions, agent adapters or pipeline tooling from observed results. Ordinary game fixes use [continuous-feedback.md](continuous-feedback.md); evaluating a changed workflow is a separate gate from accepting the game that inspired it.

## One reviewable experiment

Freeze an accepted baseline, a narrow failure hypothesis, permitted edit surface, target artifact, training cases, independent evaluation cases and preservation checks. Choose a finite generation count, wall-clock deadline, per-worker timeout and output budget. A candidate cannot change its own oracle, permissions, budgets or baseline.

Evaluate actual behavior appropriate to the claim: parse/import, real input transitions, save/reload preservation, artifact readback or reviewed media. Count failures, timeouts and coordinator repairs. A documentation fixture or keyword check may establish a narrow contract, but cannot establish agent competence, enjoyable games or device compatibility.

Generate into a new owned candidate directory. Compare against the same baseline using matched tools, starting states and budgets. Require all fatal gates, no preservation regression and a meaningful improvement under the predeclared metrics. Retain the baseline when evidence is inconclusive or the candidate is worse. Never increase the metric by weakening what the test expects.

Keep held-out answers and evaluator-only material out of the authoring context. Prompt separation is not filesystem isolation: a trusted subprocess running as the same user may still read neighboring files. Use real access separation when that boundary matters. Exposed hold-outs become regression cases; reserve fresh cases before claiming another held-out comparison.

## Evidence and worker contract

The [bundled recorder](../scripts/feedback_cycle.py) records observations, attempts and lesson proposals. It does not execute a candidate, judge evidence truth or install a skill. Use an existing project runner when it already enforces the required experiment boundaries.

An executing runner should exchange ordinary JSON files with explicit schemas:

| Operation | Required boundary |
|---|---|
| Evaluate | Identified source/artifact, case/seed/budget, declared checks and finite metrics; result binds back to exact input identities |
| Propose | An owned editable copy and training feedback; no evaluator answers, original-source writes or permission escalation |
| Decide | Unchanged contract/evaluator, comparable cases, mandatory preservation and measured improvement |
| Resume | Original spec, remaining budget, intact source/output identities and hash-checked prior receipts; no accepted stage rerun merely to repair reporting |
| Recover | Retained accepted bytes and an inspectable rollback proposal, with exact readback after actual restoration |

These are design requirements, not a portable schema implemented by the recorder. Do not invent a worker payload from this table; inspect the selected runner's actual schema and example.

## Optional repository toolkit

If the separately installed `game-workflows` toolkit is available, inspect `game-workflows --help` and its current evolution documentation. Its initial commands are:

```text
game-workflows doctor
game-workflows demo --output /absolute/new/example-workspace
game-workflows evolve --spec /absolute/reviewed/evolution-spec.json --output /absolute/new/attempt
```

The demo supplies an offline deterministic example. Inspect its generated files and actual protocol before adapting a spec. The toolkit uses trusted Python worker argument arrays and explicit local-command opt-in; it is an experiment coordinator, not an execution sandbox. Review workers before executing them. It does not install Hermes, select a model, authorize engine/GPU work or publish results.

The spec separates original source/artifact, immutable contract, evaluator and candidate workers, local-execution consent and finite limits. Each evaluator response identifies its case/source/artifact and supplies boolean checks and finite metrics. Each candidate response names the completed owned source/artifact. Malformed, stale or inconsistent evidence must fail closed. A proposed winner still needs human review and separate installation/activation evidence.

Without this toolkit, follow the same bounded procedure through the project's verified runner and existing records. Do not install a framework solely because this reference mentions it.

## Lesson promotion

After acceptance, write a compact trigger, corrective action, supporting evidence and known limits in the narrowest relevant reference. Add the regression that would have caught the failure. Keep balance constants, private hosts and trial logs in the project. Consolidate contradicted advice instead of appending endless rules.

Recheck the lesson on a different task before a general capability claim. Evaluate side effects such as instruction length, tool cost, latency, recovery and unrelated-task performance. Improvement should make future work more dependable, not merely produce more instructions.
