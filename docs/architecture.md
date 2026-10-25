# Architecture

The repository has two layers: procedures an agent can read, and deterministic tools that record or check the work. Neither layer substitutes for an engine, a player, a device or a store service.

```text
Game request + project rules + preserved baseline
                       |
          Select the relevant skill
                       |
        Bounded implementation / experiment
                       |
     Source checks -> actual runtime -> package
                       |
        Evidence + review + explicit gaps
                       |
   Candidate lesson -> held-out evaluation -> review
                       |
             Promote or retain baseline
```

## Three cooperating skills

| Skill | Owns | Typical output |
|---|---|---|
| `game-dev-workstream` | Design, implementation, player journeys, reliability and platform readiness | A changed game with scoped acceptance evidence |
| `game-pipeline-builder` | Asset preparation, tools, workers, import, build and release automation | A repeatable path from masters to a verified artifact |
| `game-launch-marketing` | Positioning, real gameplay media, store drafts and audience feedback | Traceable marketing assets and a measured launch handoff |

Each skill works independently. References and templates are loaded when relevant; they are not a requirement to run every production stage for every bug fix. A template describes a contract unless a tested runner explicitly implements it.

## Deterministic tools and model work

The Python package validates repository content, evaluates submitted evidence and manages candidate changes. It does not silently call an LLM, start a game, install an engine, publish a site or create store accounts. Model and application operations belong to explicitly configured workers with their own permissions, budgets and receipts.

The controller host, model endpoint, application worker and publication destination may be different computers or services. Record those boundaries and transfer artifacts by identity. A file path on a render worker is not a usable controller path; a successful model response is not proof that Blender or Godot performed the operation.

## Evidence and acceptance

Keep approved intent, observations, hypotheses, changes and acceptance decisions distinct. Every meaningful result should identify the relevant source or package, environment, procedure, observed outcome and unresolved gates. Preserve failed attempts rather than rewriting them as successes.

The principal status labels are:

- **Source-ready:** implementation and named checks are complete; unrun engine or device gates are visible.
- **Package-verified:** the exact distributed artifact was read back and exercised for the declared scope.
- **Device/store-accepted:** the installed build and actual target/provider behavior passed the declared checks.

For media, distinguish editable masters, prepared exports, inspected composition and publication readback. For services, distinguish adapter source, compiled package, configured sandbox and actual account/device behavior.

## Improvement boundary

A useful lesson fixes an observed failure class. It belongs in the narrowest reusable reference, with a regression that would have exposed the failure. A game-specific balance choice stays in the game. The candidate cannot grant itself new permissions, change acceptance thresholds to pass, erase failures or overwrite its accepted baseline.

Promotion requires independent evidence, a reviewable diff and a recovery path. See [the evolution contract](evolution.md) and [evaluation guide](evaluations.md) for the executable gates. Installing a candidate is a separate action from evaluating it.
