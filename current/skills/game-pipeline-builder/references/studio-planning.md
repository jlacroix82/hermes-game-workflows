# Check a prospective multi-writer plan

Read when parallel implementation or a shared-contract change needs explicit ownership and dependency ordering. A small correction can stay with one owner and the existing tracker. This is an optional declaration check, not an agent launcher or another production framework.

## Freeze the coordinator's contract first

Record the actual ownership map, approved changes, integrating owner, current parent identities and finite worker/call allowance outside the author proposal. A model's proposed owner map or delegation cannot authorize itself. Review that proposal against the frozen coordinator contract before delegating work. Preserve the chosen model/provider and actual available tools; role names do not select a different model.

Give a worker only its task, required document sections and interfaces. Keep independent acceptance answers outside its context. Consultations return advice, not cross-domain write authority. Escalate a concrete conflict to the smallest common integrating owner; retain useful partial work when another dependency blocks. Do not spawn a fixed studio roster or loop through directors.

Use the existing work-item record for changed contracts and consumers: inspected set, owner, assumption, assessment, evidence and known uninspected dependencies. Invalidate dependent acceptance when its upstream identity changes, keeping unrelated accepted work and older receipts. An unknown dependency is not verified unaffected. Readiness, implementation completion, runtime/package/device acceptance and human quality remain distinct.

## Optional pure plan check

[studio_plan.py](../scripts/studio_plan.py) checks declarations only. It reads one bounded UTF-8 JSON file and writes JSON to stdout; it runs no agents, code, engines or network requests and changes no project files. Use [the plan example](../templates/studio-plan.example.json) for its exact schema. The separate work-item view is a record, not this runner's input.

```text
python studio_plan.py plan.json --max-workers 4 --max-tasks 8 --max-calls 12
```

These are example ceilings. The coordinator must supply the actual authorized limits; the plan may lower but cannot raise them. API callers use `validate_plan(plan, PlanLimits(max_workers=4, max_tasks=8, max_calls=12))`. Use `load_plan(path)` to reject duplicate raw JSON keys before the API call.

All top-level fields are required: `schema_version` (1), `objective`, `rigor` (`prototype`, `standard` or `release`), `max_parallel`, `owners` (exact relative file to owner-domain map), `tasks` and `delegations`. Each task requires `id`, `role` (`implementer` or `reviewer`), `domain`, `write_files`, `depends_on`, `max_calls`, `deliverable` and a nonempty `acceptance` list. IDs/domains are lowercase identifiers. No extra fields, globs, absolute/escaping paths or case/Unicode aliases are accepted.

An implementer declares at least one write; a reviewer is read-only. All writes match the exact owner-map spelling. Two tasks writing the same file must be ordered by a declared dependency path, even if a particular schedule would happen to separate them. Cross-domain writes require a prospective delegation `{ "file": "src/ui.gd", "from_domain": "ui", "to_task": "named-task" }` matching the actual owner and named task. The dependency graph is acyclic, task/call counts fit the caller's caps, and the output waves use deterministic sorted ready tasks within `max_parallel`.

`plan-only-valid` means those declared relationships passed. It does not verify real paths/symlinks, grant filesystem or evaluator access, enforce actual call usage or establish that a claimed delegation was approved. The owning coordinator still controls execution, single-engine serialization, immutable input/profile identities and timeouts. Each authored request uses the [context guard](authoring-guards.md); each repair uses an exact-parent byte scope before promotion. Run the authorized behavior/render/package gates afterward. A plan validation never resumes a suspended host.

## Source

Adapted coordination and change-propagation ideas from [Claude Code Game Studios, pinned revision](https://github.com/Donchitos/Claude-Code-Game-Studios/tree/05ad7c8a5b8aa2aa86bbd3439ae7cf7295cac418). [Full MIT notice](ccgs-source-notice.txt). The helper is a narrow portable implementation for this Hermes workflow; upstream Claude hooks, commands, fixed model tiers, engine-version choices and 49-agent hierarchy are not installed.
