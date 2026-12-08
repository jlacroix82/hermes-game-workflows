"""Validate a prospective studio task graph; do not execute or authorize it.

API: validate_plan(plan, PlanLimits(max_workers=2, max_tasks=8, max_calls=12)).
CLI: python studio_plan.py plan.json --max-workers 2 --max-tasks 8 --max-calls 12
CLI reads one bounded UTF-8 JSON input and writes a plan-only JSON result to
stdout (exit 0), or a refusal to stderr (exit 2). It never writes project files.

Exact example schema (all fields required; no unknown fields):
{
  "schema_version": 1, "objective": "Repair one input flow", "rigor": "standard",
  "max_parallel": 2, "owners": {"src/game.gd": "code"},
  "tasks": [
    {"id": "repair", "role": "implementer", "domain": "code",
     "write_files": ["src/game.gd"], "depends_on": [], "max_calls": 3,
     "deliverable": "Scoped source edit", "acceptance": ["Real input flow works"]},
    {"id": "review", "role": "reviewer", "domain": "qa",
     "write_files": [], "depends_on": ["repair"], "max_calls": 1,
     "deliverable": "Independent findings", "acceptance": ["Review current bytes"]}
  ], "delegations": []
}
Optional cross-domain work still requires an entry in the required delegations
array: {"file": "src/game.gd", "from_domain": "code", "to_task": "named-task"}.
Rigor is a declared label, not a completed release gate. Validate only declared
ownership, ordering and budgets; actual paths, permissions, protected evaluator
inputs, tool boundaries, semantic quality and runtime acceptance need their own
controls. No models, engines, network calls or orchestration are implemented.
"""
from dataclasses import dataclass
from pathlib import Path
import argparse
import itertools
import json
import re
import sys
import unicodedata

MAX_INPUT_BYTES = 262144
TOP_FIELDS = {"schema_version", "objective", "rigor", "max_parallel", "owners", "tasks", "delegations"}
TASK_FIELDS = {"id", "role", "domain", "write_files", "depends_on", "max_calls", "deliverable", "acceptance"}
RESERVED = {"con", "prn", "aux", "nul", *("com" + str(i) for i in range(1, 10)), *("lpt" + str(i) for i in range(1, 10))}


class PlanError(ValueError):
    """The declared plan is invalid; no execution should be inferred."""


def require(condition, message):
    if not condition:
        raise PlanError(message)


def integer(value, label, maximum):
    require(type(value) is int and 1 <= value <= maximum, label + " must be a bounded positive integer")
    return value


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", value), "Stable lowercase identifier required")
    return value


def text(value):
    require(type(value) is str and bool(value.strip()) and len(value) <= 4096 and "\0" not in value, "Bounded nonempty text required")
    return value


def file_path(value):
    require(type(value) is str and 0 < len(value) <= 512, "Bounded relative file path required")
    require(not any(c in value for c in '\\:*?[]{}<>"|') and not any(ord(c) < 32 for c in value), "Literal portable path required; no globs")
    parts = value.split("/")
    require(all(p not in ("", ".", "..") and not p.endswith((".", " ")) for p in parts), "Contained relative file path required")
    require(all(p.split(".")[0].rstrip(" ").casefold() not in RESERVED for p in parts), "Reserved device path refused")
    return value


def folded(value):
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", value).casefold())


@dataclass(frozen=True)
class PlanLimits:
    max_workers: int
    max_tasks: int
    max_calls: int

    def validate(self):
        integer(self.max_workers, "Caller worker cap", 64)
        integer(self.max_tasks, "Caller task cap", 256)
        integer(self.max_calls, "Caller total call cap", 10000)


def validate_plan(plan, limits):
    """Pure deterministic declaration validation; limits come from the caller."""
    require(type(limits) is PlanLimits, "Independent caller limits required")
    limits.validate()
    require(type(plan) is dict and set(plan) == TOP_FIELDS, "Unknown or missing plan fields")
    try:
        size = len(json.dumps(plan, ensure_ascii=False, allow_nan=False).encode("utf-8"))
    except (TypeError, ValueError, RecursionError, UnicodeError) as exc:
        raise PlanError("Finite ordinary JSON plan required") from exc
    require(size <= MAX_INPUT_BYTES, "Plan input allowance exceeded")
    require(type(plan["schema_version"]) is int and plan["schema_version"] == 1, "Unsupported schema version")
    text(plan["objective"])
    require(plan["rigor"] in ("prototype", "standard", "release"), "Unknown rigor")
    parallel = integer(plan["max_parallel"], "Parallel cap", limits.max_workers)
    owners, tasks, delegations = plan["owners"], plan["tasks"], plan["delegations"]
    require(type(owners) is dict and len(owners) <= 2048, "Bounded owner map required")
    require(type(tasks) is list and 1 <= len(tasks) <= limits.max_tasks, "Task allowance exceeded or empty")
    require(type(delegations) is list and len(delegations) <= 2048, "Bounded delegation list required")

    spellings, file_keys = {}, set()
    for path, domain in owners.items():
        file_path(path)
        identifier(domain)
        parts = path.split("/")
        for end in range(1, len(parts) + 1):
            prefix = "/".join(parts[:end])
            key = folded(prefix)
            require(key not in spellings or spellings[key] == prefix, "Case or Unicode path alias refused")
            spellings[key] = prefix
        file_keys.add(folded(path))
    for path in owners:
        parts = path.split("/")
        require(not any(folded("/".join(parts[:i])) in file_keys for i in range(1, len(parts))), "File/directory ownership conflict")

    by_id, writes, total_calls = {}, {}, 0
    for task in tasks:
        require(type(task) is dict and set(task) == TASK_FIELDS, "Unknown or missing task fields")
        task_id = identifier(task["id"])
        require(task_id not in by_id, "Duplicate task ID")
        identifier(task["domain"])
        require(task["role"] in ("implementer", "reviewer"), "Unknown task role")
        text(task["deliverable"])
        acceptance = task["acceptance"]
        require(type(acceptance) is list and 1 <= len(acceptance) <= 16, "Explicit acceptance checks required")
        for check in acceptance:
            text(check)
        files, dependencies = task["write_files"], task["depends_on"]
        require(type(files) is list and len(files) <= 2048, "Bounded write list required")
        require(type(dependencies) is list and len(dependencies) <= limits.max_tasks, "Bounded dependency list required")
        require((task["role"] == "reviewer" and not files) or (task["role"] == "implementer" and bool(files)), "Reviewers are read-only; implementers declare writes")
        for path in files:
            file_path(path)
            require(path in owners, "Write must match an exact declared owner path")
        for dep in dependencies:
            identifier(dep)
        require(len(files) == len(set(files)) and len(dependencies) == len(set(dependencies)), "Duplicate write or dependency")
        total_calls += integer(task["max_calls"], "Task call cap", limits.max_calls)
        by_id[task_id], writes[task_id] = task, set(files)
    require(total_calls <= limits.max_calls, "Total planned call allowance exceeded")
    for task in tasks:
        require(all(dep in by_id for dep in task["depends_on"]), "Unknown dependency task")

    done, remaining, waves, ancestors = set(), set(by_id), [], {}
    while remaining:
        ready = sorted(t for t in remaining if set(by_id[t]["depends_on"]) <= done)
        require(bool(ready), "Cyclic dependency graph")
        wave = ready[:parallel]
        for task_id in wave:
            deps = by_id[task_id]["depends_on"]
            ancestors[task_id] = set(deps).union(*(ancestors[d] for d in deps))
        waves.append(wave)
        done.update(wave)
        remaining.difference_update(wave)
    for a, b in itertools.combinations(sorted(by_id), 2):
        require(not (writes[a] & writes[b]) or a in ancestors[b] or b in ancestors[a], "Unordered tasks share a writable file")

    grants = set()
    for grant in delegations:
        require(type(grant) is dict and set(grant) == {"file", "from_domain", "to_task"}, "Unknown or missing delegation fields")
        path, owner, target = file_path(grant["file"]), identifier(grant["from_domain"]), identifier(grant["to_task"])
        require(path in owners and owners[path] == owner and target in by_id, "Delegation owner or target mismatch")
        require(path in writes[target] and by_id[target]["domain"] != owner, "Delegation must grant an actual cross-domain write")
        require((path, target) not in grants, "Duplicate delegation")
        grants.add((path, target))
    for task_id in sorted(by_id):
        for path in writes[task_id]:
            require(by_id[task_id]["domain"] == owners[path] or (path, task_id) in grants, "Cross-domain write lacks owner delegation")
    return {"schema_version": 1, "status": "plan-only-valid", "objective": plan["objective"], "rigor": plan["rigor"],
            "task_count": len(tasks), "total_max_calls": total_calls, "max_parallel": parallel, "waves": waves,
            "scope": "Declared plan only; no execution, permission grant, protected-evaluator access or semantic acceptance."}


def load_plan(path):
    """Read only the selected bounded JSON input; duplicate keys are refused."""
    def unique(pairs):
        value = {}
        for key, item in pairs:
            require(key not in value, "Duplicate JSON key")
            value[key] = item
        return value
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    require(len(raw) <= MAX_INPUT_BYTES, "Plan input allowance exceeded")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=lambda _: (_ for _ in ()).throw(PlanError("Nonfinite JSON refused")))
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise PlanError("Invalid ordinary UTF-8 JSON plan") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    for flag in ("max-workers", "max-tasks", "max-calls"):
        parser.add_argument("--" + flag, type=int, required=True)
    args = parser.parse_args(argv)
    try:
        result = validate_plan(load_plan(args.plan), PlanLimits(args.max_workers, args.max_tasks, args.max_calls))
    except (PlanError, OSError) as exc:
        print(json.dumps({"status": "plan-only-refused", "error_type": type(exc).__name__, "reason": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
