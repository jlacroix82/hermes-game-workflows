# Coverage and limits

Coverage means that a procedure, test or artifact exists for a stated problem. It does not mean every game, operating system or store has passed it. Use this matrix to choose the next evidence gate.

| Area | Included | What still needs project-specific evidence |
|---|---|---|
| Concept and design | Audience, core decision, scope, playable experiments and balance investigation | Unfamiliar-player comprehension, interest, pacing and enjoyment |
| Game implementation | State transitions, action costs, randomized invariants, progression and regression procedures | The game's actual rules, seeds, flows and exported runtime |
| Saves and lifetime records | Isolation, preservation, migration, offline/conflict and recovery guidance | Real save fixtures, destructive interruption tests and restore readback |
| Presentation | Art families, UI, typography, animation, audio and capture review | Actual compositions, listening, accessibility and hardware inspection |
| Assets and production | Stable IDs, masters, provenance, dependency recipes, caching and staging | A representative asset carried through the chosen applications and engine |
| Local and remote tools | Capability discovery, worker boundaries and optional Blender MCP setup/probe | Exact installed versions, real application operations, cancellation and readback |
| Performance | Comparable environment, bounded runs, package identity and regression reporting | Frame-time, memory, loading, battery and thermal measurements on target hardware |
| Browser/mobile | Touch, lifecycle, readable controls and browser-local persistence procedures | The shipped URL and real target browsers/devices, including iPhone Safari |
| Diagnostics | Crash/error collection, privacy, build identity, symbols and report-to-fix guidance | The chosen SDK/provider, native crash capture, matching symbols and consent behavior |
| Stores and services | Steam, Microsoft, Apple and Google integration/readiness guidance | Accounts, IDs, signing, SDK compatibility, sandbox behavior and submission acceptance |
| Localization | String inventories, pseudolocalization and script/layout review | Language expertise, real fonts, mixed-direction text and localized captures |
| Publishing and rights | Dependency/asset notices, submission dependencies, rollout and recovery | Legal review when needed, actual rights and the selected distribution route |
| Marketing | Positioning, capture matrices, derivatives, press kits, campaigns and truthful claims | Reviewed media, real audiences, attributable results and authorized publication |
| Support and operations | Triage, reproduction, ownership, backups and handoff | Named operators, real restore drills and the product's support commitments |
| Workflow improvement | Bounded candidate/evaluation/promotion and rollback procedures | Independent tasks and repeated runtime outcomes for each claimed capability |

## Deliberate boundaries

The default workflow does not install multiplayer, payments, live generation, chat, moderation, analytics or store SDKs in every game. These create new obligations and are added when the product needs them. Console certification, legal clearance, child-directed services, authoritative competitive scores and user-generated content need their own scoped review and specialist evidence.

These workflows can assist other engines through their discovered commands and formats. The bundled procedures include Godot-specific experience; that is not a tested Unity, Unreal or console compatibility claim. A local LLM is usable when its tool behavior, context and inference route are verified. A powerful GPU alone does not establish that capability.

## How to read evaluation results

Repository validation establishes structure and declared invariants. Fixture evaluations establish only the cases and artifacts they actually inspect. Runtime trials establish the named environment and behavior. Human playtests establish observations from the sampled players. None can replace all the others.

Publish aggregate results together with fixture identity, sample size, failed attempts, intervention level and exclusions. Do not describe a repaired coordinator-assisted trial as a fully autonomous success. See [evaluations](evaluations.md) for the maintained test contract.
