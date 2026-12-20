**For the current toolkit and LLM handoff, see [Start here](START-HERE.md).**

# Hermes Game Workflows

[Pier 07](current/skills/game-pipeline-builder/scripts/pier07/README.md) runs a local Godot trial with an animated Blender courier, seeded harbor, collision checks, same-process replay and a private browser preview.

Seven current skills and a small evidence toolkit for developing, testing, packaging and marketing games with Hermes. Turn real failures into narrow, evaluated workflow improvements while preserving the last accepted version.

**Status: toolkit 0.1.0 alpha; skills 1.9.0 candidate.** License selection remains pending. This is an independent downstream project, not an official Nous Research or Godot product.

## What you can do

| Skill | Use it for |
|---|---|
| [`game-dev-workstream`](skills/game-dev-workstream/SKILL.md) | Design, implementation, player experience, reliability, saves, diagnostics and release readiness |
| [`game-pipeline-builder`](skills/game-pipeline-builder/SKILL.md) | Repeatable asset preparation, tool/worker setup, engine feedback, builds and recoverable releases |
| [`game-launch-marketing`](skills/game-launch-marketing/SKILL.md) | Positioning, real gameplay captures, marketing derivatives, store drafts and audience feedback |

Use one skill for a small task or combine them for a milestone. They adapt to the active project and discover its real tools. They do not replace an engine, invent accounts, impose a visual style or treat a mockup as a shipped feature.

The toolkit provides repository checks, installation planning/recovery, evaluation fixtures and bounded candidate evolution. Its default checks run without a model, engine or network. Real runtime, device, human-playtest and store acceptance remain separate gates.

## Try the toolkit

Use Python 3.11 or newer in an isolated environment, from this repository. Use `python3` where that is your system's Python command:

```text
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell, or `source .venv/bin/activate` on Linux/macOS. Then:

```text
python -m pip install -e .
game-workflows doctor
game-workflows validate
game-workflows evaluate --output ./trial-results
game-workflows demo --output ./example-workspace
```

If PowerShell blocks activation, invoke `.venv\Scripts\python.exe -m pip install -e .` and `.venv\Scripts\game-workflows.exe` directly; changing the machine's execution policy is unnecessary.

Choose new output directories; results are retained rather than overwritten. `evaluate` runs deterministic fixtures by default. `demo` creates a code-only example workspace and a bounded deterministic improvement example. Neither result establishes that an LLM independently built a good game.

Engine checks are opt-in: provide the actual Godot executable together with `--allow-engine`. Honor the project's execution policy and use isolated profiles, serialized processes and timeouts. See [evaluations](docs/evaluations.md) before enabling runtime work.

![Original Triad Lab example after ordinary keyboard input](docs/media/triad-lab-native.png)

The bundled example is intentionally geometry-only. This is an actual Godot window from a virtual Linux display after keyboard input, rather than a proposed mockup; physical-device acceptance remains separate.

## Install the skills in Hermes

This checkout installs the seven skills listed in [Start here](START-HERE.md). Have a working Hermes installation and choose the intended **profile home**, not its `skills` subdirectory. Inspect the read-only plan first:

```text
game-workflows install --profile /absolute/path/to/hermes-profile
```

After reviewing the destination and recovery plan, execute the same scoped installation:

```text
game-workflows install --profile /absolute/path/to/hermes-profile --execute
```

Quote paths containing spaces. The installer records the prior version and a receipt for recovery; retain both. It does not install Hermes, configure a model, accept SDK terms or publish anything. Existing unowned content must be resolved rather than overwritten silently.

To inspect recovery, use the receipt path printed by the installer:

```text
game-workflows rollback --profile /absolute/path/to/hermes-profile --receipt /absolute/path/to/install-receipt.json
```

Add `--execute` only after reviewing that plan. Keep the receipt and backup together; recovery must verify actual restored bytes.

In Hermes, request a narrow outcome, for example:

```text
/game-dev-workstream Audit this game's save/load journey. Preserve all lifetime records. Identify concrete defects and acceptance gates before changing code.
```

If an installation is interrupted, inspect its owned transaction before changing files or removing a lock:

```text
game-workflows recover --profile /absolute/path/to/hermes-profile
game-workflows recover --profile /absolute/path/to/hermes-profile --execute
```

Recovery refuses active or unidentified writers and changed files. Retain the transaction history; this is recoverable local file promotion, not a guarantee against every filesystem or hardware failure.

For a new milestone, make an ordinary request naming the three skills:

```text
Use game-dev-workstream, game-pipeline-builder and game-launch-marketing for this milestone. Build a small playable prototype from this brief, then produce a verified package and truthful marketing drafts. Keep each stage's evidence and unresolved device checks separate.
```

Check discovery in the installed Hermes version/profile. Do not point production agents at writable candidate skills while an experiment is mutating them. [Architecture](docs/architecture.md) explains the boundaries; [support](SUPPORT.md) covers installation reports.

## Improve through evidence

```mermaid
flowchart LR
    B[Accepted baseline] --> C[Bounded candidate]
    C --> E[Independent evaluation]
    E --> D{Preserved and improved?}
    D -->|Yes| P[Reviewable proposal]
    D -->|No| R[Retain baseline]
    P --> H[Review and explicit installation]
    H --> L[Recorded lesson]
    R --> L
    L -. Next authorized experiment .-> C
```

Start with an observed failure and a measurable hypothesis. Use an immutable baseline, fixed budgets, independent cases and exact artifact identities. Reject candidates that weaken preservation, permissions or unrelated behavior even if one score rises. Preserve negative results and coordinator interventions. Recovery is part of acceptance.

This is a bounded process for the active task. It does not create an unattended scheduler or promise unlimited autonomous improvement. Read [the evolution contract](docs/evolution.md) and [evaluation methodology](docs/evaluations.md) before using `game-workflows evolve` with external workers.

## Documentation

- [Architecture and acceptance labels](docs/architecture.md)
- [Coverage and explicit limits](docs/coverage.md)
- [Recorded verification: 25 October 2026](docs/verification-2026-10-25.md)
- [Evaluations](docs/evaluations.md) and [candidate evolution](docs/evolution.md)
- [Optional live Hermes adapter](docs/hermes-adapter.md) and [dependencies](docs/dependencies.md)
- [Roadmap](docs/roadmap.md) and [release checklist](docs/public-release.md)
- [Research sources](docs/research.md)
- [Repository launch kit](docs/launch-kit.md) and [prepared social preview](docs/media/social-preview.png) ([editable SVG](docs/media/social-preview.svg))
- [Contributing](CONTRIBUTING.md), [security](SECURITY.md), [conduct](CODE_OF_CONDUCT.md) and [changelog](CHANGELOG.md)

## License and publication

A license has not yet been selected for this candidate. Do not assume the upstream Hermes/Godot licenses apply to this repository or redistribute it as an approved open-source release. The owner must resolve licensing, repository identity and confidential reporting before public launch. Third-party tools and generated game assets have their own rights and terms.

## Private game trials

- [Night Current](studies/night-current-2026-12-18/) compares a single author with three specialists. [Video](studies/night-current-2026-12-18/Night-Current.mp4) and [playable ZIP](studies/night-current-2026-12-18/Night-Current.zip). Both repaired versions passed ten checks. The reviewer chose the left side in both orders, so the result is inconclusive. The first-pass folders contain the raw modules. The repairs folder records directed prompts. The ZIP contains the final games.
- [Lumen Drift](studies/lumen-drift-2026-12-16/) compares unguided and GameFeelings-guided Godot builds. [Original pair](studies/lumen-drift-2026-12-16/comparison.mp4), [timing correction](studies/lumen-drift-2026-12-16/rechecked.mp4) and [source and evidence](studies/lumen-drift-2026-12-16/Lumen-Drift.zip). The follow-up corrects a half-second visual lead. Repair histories differed.

Keep trials private. Review generated code and assets separately before distributing any example.
