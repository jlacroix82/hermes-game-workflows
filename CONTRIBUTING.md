# Contributing

Help another developer reproduce a problem or complete a real game-development task. Small, evidence-backed fixes are easier to review than broad rewrites. The repository is an alpha candidate; licensing and the public contribution channel must be settled before accepting outside contributions for release.

## Before changing anything

Read the [architecture](docs/architecture.md), [coverage](docs/coverage.md), [security policy](SECURITY.md) and relevant skill. Check existing issues and project instructions. Keep proprietary games, player records, keys, raw conversations and identifying workstation details out of reports and patches.

For a defect, provide the smallest reproduction, expected behavior, observed behavior, exact versions and sanitized evidence. Distinguish a workflow failure from an engine, model, fixture, application-worker or environment failure. Use [security reporting](SECURITY.md) for sensitive issues.

For a new capability, explain the player/developer problem, the real tool path and the smallest acceptance gate. Mention costs, rights, platforms and new maintenance obligations. A reference guide is not an implemented integration.

## A useful patch

1. Preserve the current baseline and use an isolated workspace/profile.
2. Change the narrowest file or procedure that addresses the observed problem.
3. Add or update a meaningful regression. Keep independent evaluation cases independent.
4. Run repository validation and relevant tests. State skips and failures accurately.
5. Submit a reviewable diff with evidence, intervention level, risks and recovery notes.

For Python changes, use an isolated environment. The test extra includes the
pinned HTTPX mock-transport regressions; no real network is used by those tests:

```text
python -m pip install -e ".[test]"
python -m unittest discover -s tests -v
game-workflows validate
```

Engine/application runs require their declared opt-in, project permissions, bounded timeouts and isolated data. The default offline checks should not need accounts, GPUs, a local model or network access.

## Skill and evaluation changes

Keep entry-point instructions short and move specialized guidance into progressive references. Verify every relative link and command. Prefer a specific lesson supported by evidence over an incident diary or a rule for every imagined failure.

Do not weaken an expected outcome, remove a preservation gate or relabel a failed run to make a candidate pass. Fix obsolete fixtures with an explicit explanation and retain the original failure. Separate model-produced work from coordinator repairs. Report actual repeated results and sample sizes rather than a universal success rate.

Changes to evaluation rubrics, hold-outs, permissions, installation or promotion logic need separate scrutiny because they can change what “better” means. A candidate should not edit its own judge or grant itself more authority.

## Review and release

Explain what changed, why, how it was tested and any material gap. Keep generated evidence outside source unless it is a small, sanitized, intentional fixture. Do not include machine caches, large binaries, live telemetry or credentials.

AI assistance is welcome when attributable and reviewed. The submitter remains responsible for understanding the patch, its rights and the truth of its evidence. Identify material agent/model/coordinator intervention; a generated assertion is not independent verification.

Maintainers may request a smaller scope, a reproduction or missing evidence. No response-time commitment is currently offered. Publication, release credentials and paid services remain owner-controlled actions.
