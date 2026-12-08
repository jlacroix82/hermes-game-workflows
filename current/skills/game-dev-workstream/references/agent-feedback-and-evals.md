# Engine feedback, agent handoffs and workflow evaluation

Use for substantial agent-assisted changes, engine/editor bridges, cross-agent review or revisions to the workflow itself. A small correction does not need a new planning document or multi-agent process. Adapt these records to the existing tracker.

## Keep intent distinct from implementation

Locate the approved rules, player-facing outcome, preservation requirements and acceptance criteria. Keep their reference/revision distinct from the current code, generated documentation and test observations. Where no formal specification exists, record only the decision-relevant contract in the existing task record; do not manufacture a second design authority.

An agent may update derived implementation notes after inspecting the code. It must not silently change the approved contract, expected behavior or preserved records to agree with its solution. When intent changes, retain the earlier decision and identify the later user authorization or decision that supersedes it. A discovered contradiction is a finding to resolve, not permission to erase an expectation. An unspecified display detail is not automatically a gameplay defect: retain the discrepancy and any later prospective clarification without changing a protected evaluator or retroactively relabeling the original author result.

Distinguish an impossible or ambiguous design example from an implementation defect. Before treating a self-authored winning table or optimal-score claim as the test oracle, execute its resource/action trace or check independent numeric, reachability/parity and ownership invariants as appropriate. A claimed win requiring an unaffordable action is a contract finding; correct rejection is not a game failure. Resolve conflicting rules with a retained dated amendment before adjusting expected tests, and record which earlier claims were invalidated.

For an actual diagnostic failure, retain runtime and test before-hashes, the applicable contract and raw failure before editing either. Independently check fixture geometry, resource arithmetic, phase transitions and the real API; also verify that asynchronous checks are awaited and private profiles are applied before initialization. A bad self-test is not permission to weaken true bounds, preservation or outcome rules. Record each corrected expectation and its reason, then rerun against identified source. Attribute coordinator-authored QA corrections separately from model-authored implementation/repairs; a coordinator's test repair is not evidence that the model fixed the game.

For array-valued sets, distinguish membership from an unspecified representation order. Define canonical ordering or set-aware expectations prospectively; retain earlier order-only mismatches as ambiguity instead of retroactively calling them a game defect. Likewise, honor the public meaning of a mutator's Boolean: when it means actual state change, an available accepted action can still be a no-op. Compare the complete contracted before/after state rather than treating action recognition as evidence of mutation.

## Close the engine feedback loop

Discover the installed engine version, entry scene, importer, maintained checks and available editor/runtime interfaces. Use version-matched primary API documentation or the actual engine's introspection for uncertain calls. An API suggestion from a different engine release is a hypothesis until verified. Do not install a plugin or upgrade the engine merely to satisfy this guide.

For changed scenes/resources, inspect import and parse feedback before treating a launch as a behavior test. Then exercise the intended scene and actual input path; wait for an observable ready state, assert the relevant game state and inspect runtime errors. For presentation, capture the relevant game frames after the interaction and review their composition. Prefer semantic/state checks for rules and use screenshots for appearance; neither substitutes for the other. A passing self-test label or large assertion count does not establish gameplay completion: it may mostly repeat terminal no-ops or arranged fixtures. Accept each promised player journey through actual readiness, input, observed result and relevant persistence/package evidence, with missing native or human gates explicit.

A phase-only observer predicate can match stale state when an action keeps the same phase, such as Restart while already playing. Wait for the complete expected post-action boundary, including the contracted reset fields, rather than accepting the old phase and immediately asserting freshness. For a forbidden-action/no-op claim, wait for a genuinely newer rendered publication and a bounded delivery/settle condition appropriate to the adapter, then compare the complete contracted phase/data/save. Qualify those waits with delayed-valid, ignored-action, forbidden-mutation and permanently stale controls before scoring the game. A fixed sleep alone, stale equality or an eventual phase match does not establish delivery or absence of mutation.

Identify whether evidence came from editor state, a live source game, a synthetic fixture or the exported package. A tool advertised as supporting runtime input or screenshots has not proved that capability until a bounded check succeeds in this project. A stale resource preview or editor viewport must not be labeled as a fresh runtime capture. Tie evidence to the source/build and capture point.

Treat editor bridges, temporary autoloads and capture helpers as scoped dependencies. Record their versions, owned changes and cleanup method; inspect whether unexpected edits remain after normal exit and interrupted runs when that integration is being evaluated. Keep remote access/authentication within existing project policy. This skill supplies decision rules, not an installed adapter or test runner; report missing capabilities precisely.

## Turn observations into supported lessons

Use the existing defect/workstream record for a short feedback cycle. Record enough to replay a failure, not a second telemetry system or a transcript of every tool call:

1. **Observe a real player path.** Identify the exact source/package, runtime, profile or seed, input sequence, expected outcome and actual visible/state result. A successful model test with no title-to-play path leaves startup and input unverified.
2. **Classify before editing.** Separate a game-rule/state defect, an input/UI adapter defect, a fixture/oracle error, a platform/runtime limitation and a runner/setup failure. More than one can apply; preserve uncertainty until a small diagnostic separates them. A missing export template is setup evidence, and a desktop touch simulation is not physical-phone evidence.
3. **Test one changed hypothesis.** State the cause being tested, smallest owned change, expected observable result and the proportional retry/stop budget below. Preserve the failed attempt and before-hashes. Fix the responsible layer instead of rewriting working gameplay to satisfy a broken harness or compensating for unreadable layout by changing rules.
4. **Check the repair and neighbors.** Replay the failure through the actual input path, then check affected adjacent states such as title/start, play/pause, loss/retry, cancel/confirm and reload. A second successful path is useful when it can expose an overfitted fix. A code change invalidates acceptance for the earlier artifact on that changed path.
5. **Read back the delivered artifact.** Bind the new check to the exact exported package or deployed bytes when claiming delivery. Source checks alone leave packaging and browser/device behavior pending. Retain the old failure's identity rather than overwriting it with the passing result.
6. **Promote only the demonstrated lesson.** Add a compact regression or decision rule to the narrowest relevant guide when it will change a future decision. Include trigger, corrective action, evidence reference and supported scope/limit in the existing record. Keep one-game tuning, temporary workarounds and unverified explanations out of universal skill instructions. Consolidate superseded advice instead of accumulating another checklist.

When a defect could recur through an uncovered path, add or extend the smallest maintained regression that exercises that path. Where practical, retain its failure on the original revision and its pass on the repair with the same expected behavior. For a duplicate transaction, replay the duplicate and check that a distinct, eligible action still works. If the operation grants a one-time reward, verify the consumed reward stays unavailable after the handler settles or reloads, as the game contract requires. Repeated failures with the same verified cause are candidates for a short shared project rule. Put the trigger, action and evidence link in the existing rulebook and keep the reproduction with the test or issue. When revisiting the rulebook, fold together duplicate rules and retire superseded advice so the entrypoint stays short.

For a mobile browser path, use [mobile-web.md](mobile-web.md). A platform adaptation can be independently successful without proving that the original development model built or repaired it; attribute game implementation, input shell, runner and evaluator changes separately. A report, gallery, marketing capture and playable deployment each require their own actual acceptance evidence.

## Hand off evidence compactly

Delegate when ownership can be separated and the expected benefit justifies coordination. A single agent can implement and review a small task. For independent review, provide enough context to assess behavior without dictating the finding.

A useful handoff contains:

- **Intent:** approved-contract reference, requested outcome and preserved behavior.
- **Scope:** owned paths, starting revision and exact diff/source identity; distinguish intended files from incidental edits.
- **Evidence:** actual commands, raw test outputs or artifact paths, results and relevant failure/skip context. Identify captures and the package tested.
- **Next action and stop:** unresolved issue, acceptance gate, remaining budget and when to return control.

For a structured state/input adapter or worker handoff, publish the literal field paths, argument/payload types, required and optional fields, enums and return vocabulary, plus an executable illustrative request/response through the actual entry point. Rule descriptions alone do not specify the wire interface; a label such as “view” does not establish whether the value is a phase string or an object. Keep independent expected answers and held-out oracles out of the implementation context. Classify a missing or ambiguous public schema separately from a game defect: preserve the original contract/failure, record the clarification and coordinator intervention, then replay unchanged independent behavioral expectations before attributing the failure or recovery to model/skill quality. This applies to structured adapter contracts, not ordinary development conversations.

For a restricted artifact-only worker, inspect what is actually preloaded and whether linked references are readable. If only entrypoints arrive, supply only relevant frozen reference text through the authorized task/context path; pin that text and derived task, then read back the effective request. Record coordinator assistance, respect context limits and exclude protected answers/credentials. A link or prepared manifest alone does not prove delivery; do not silently enable tools or change model routes.

The recipient reads the relevant diff and actual evidence before accepting a summary or continuing work. A claim of passing tests without accessible output is unverified. Do not pass credentials, entire unrelated transcripts or unnecessary source dumps as handoff context. If reviewing independently, preserve failed attempts and record any corrected fixture assumptions.

## Bound cost and retries proportionally

For substantial work, choose a limit appropriate to risk and value: elapsed time, model/tool calls or monetary cost when measurable, plus a retry/escalation condition. Respect any explicit user budget. If usage accounting is unavailable, record that limit and measure observable time/calls; do not invent token or cost totals.

Check progress against an integrated player path, not just tool activity. During a new-game phase, aim for one representative playable slice and engine feedback while useful budget remains. If setup, board search or repeated design revision expands without runtime implementation, checkpoint the best valid minimal case and implement it before optional exploration. A fixed universal tool-call cutoff is not the remedy; report a genuinely blocked prerequisite or return a concrete partial handoff instead of silently extending the phase.

Use focused phases and only their needed toolsets. Allow for the actual model's reasoning/generation latency, validation and a written checkpoint; a cooperative agent budget does not guarantee return before the outer process deadline. Preserve a timed-out phase as incomplete, inspect its exact partial files and process cleanup, then choose a concrete authorized continuation. Do not relabel an outer timeout as completed work or increase limits without recording the decision.

Each retry should test a new diagnosis or changed condition. Repeated identical failure, exhausted budget or missing external capability requires a useful failure report and the next decision; it is not a reason to expand into an unbounded repair loop. Avoid increasing the budget silently. Keep checkpointable artifacts so later work can resume without repeating accepted work. Bound local engine runs separately under the host's execution rules.

Compare the benefit of additional agents against coordination time and cost. A fixed planner/implementer/reviewer ceremony or large role debate is not a quality gate by itself.

## Evaluate workflow changes behaviorally

Use a small representative task set when modifying skills, models or engine tooling. Include tasks unfamiliar to the implementation agent and at least one failure/recovery case relevant to the claimed capability. Candidate examples are a scene/resource import defect, a user-input transition, a long localized label, save-field preservation or a fresh-package startup failure. Select a few appropriate cases rather than imposing every case on every project.

Freeze the task prompts, starting projects and expected observable outcomes before the run. Keep held-out expected answers and evaluator-only checks out of the implementation agent's context. Use an independent evaluator when available; otherwise record that review was not independent. Do not tune against held-out answers and keep calling the same set held out: move exposed cases to regression and reserve fresh ones.

Compare baseline and candidate with matched engine/tool versions, model configuration, permissions, starting state, fixtures and budget. Record unavoidable differences. Preserve raw outputs, revisions/artifacts, elapsed time, measurable usage, retries, behavioral results and cleanup. Score actual outcomes and preservation, not keyword matches in the agent's prose. Report small-sample limits and unresolved failures; an aggregate pass count must not hide a severe regression.

Repeat only when a change or unresolved concern justifies it. Documentation/format checks establish that a skill can be loaded; they do not prove engine integration, human enjoyment, device compatibility or store acceptance. Keep those evidence categories explicit.
