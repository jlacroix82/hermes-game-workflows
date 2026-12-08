# Design, prototype and balance

Use for a new concept, a mechanic change, a fun/balance assessment or prototype work.

## Establish the decision

Describe the player fantasy, the repeating decision, its competing options, the consequence of failure and why another run or turn is worthwhile. Separate a central differentiator from extra modifiers or more content.

For reference-game research, use `web_search` and `web_extract` when available, favoring official pages, developer material and actual demonstrations. State what the evidence establishes. A store description proves positioning, not every underlying mechanic. Compare the core decision, upgrade surface, build variety and player fantasy; identify close commercial overlap early.

For existing games, inspect the actual rules and score/state paths. Do not replace established genre, permanence, roster limits or progression gates merely because another game uses a different system.

## Choose a small experiment

- For a concept: one playable loop with enough variation to expose the intended tradeoff.
- For an upgrade: a before/after situation showing how it changes the best choice.
- For balance: a reproducible scenario and a measured outcome, with ordinary and extreme builds distinguished.
- For usability: an unfamiliar player attempting the action without coaching.

Define observations before implementing the experiment. Appropriate questions include whether players understand the available choice, use more than one strategy, recognize the cost of another roll, and can explain a loss. Avoid invented numerical success targets unless there is a business/design reason for them.

Use the current engine and a minimal scene or existing game path. For a new repository, choose the stack from the intended game/platforms and the owner's preferences; do not automatically copy another game's architecture. Preserve deterministic seeds for reproduction without changing ordinary RNG behavior.

Timebox rule and content exploration to the requested milestone. Establish one valid representative starting state and a concrete winning example, freeze the minimal rules, then implement and import a playable slice before searching for more boards, variants or optional content. If a solver or setup investigation is consuming the phase without producing runtime files, retain its useful result, choose the simplest valid case and move to implementation. Additional exploration should resolve a specific blocked rule or acceptance check.

Check that the small contract is internally consistent and its example is reachable. Walk an exact winning trace through affordability, resource updates, caps, maturity and terminal timing where relevant. Numeric bounds, puzzle parity or slot/position ownership can disprove a proposed example without an engine run. A self-authored table labeled "verified" is not executable evidence. Preserve contradictory clauses, resolve them with a dated amendment and freeze the corrected expected behavior before fitting implementation or tests to it.

## From playable blockout to finished assets

When a new slice needs both mechanics and art, use temporary geometry, sprites or UI to exercise the actual player loop in the target engine early. Play one complete path with ordinary controls, including failure and retry where they exist. Check that the player can read what happened, what changed and how to continue. Record the replay steps and unresolved stand-ins so later builds can be compared against the same actions.

Give each gameplay-critical stand-in a small replacement contract. For example, a door's trigger, clearance and blocked/open feedback need to work with both assets. Keep these bindings in the existing scene or content data. If mechanics and UI are authored separately, hand off the implemented inputs, state reads and outcome events with one working trace before wiring presentation. Verify that UI drives the mechanic and reads back its state.

When the loop is stable, import one representative final asset and replay the affected actions before replacing the rest. Compare collision, hit or interaction alignment, timing and readability at player scale. Record whether a failure came from the asset, importer, mechanic or presentation and rerun the same observation after the fix. Exercise the full promised loop again in the intended build. [GameFactory-3A generation workflow](https://github.com/OpenDCAI/GameFactory-3A/blob/6bff8b68bcbe3c99ab4fd913994e2b8933e92416/agent_skills/setting_overview.md) · [Mechanic implementation and UI handoff](https://github.com/OpenDCAI/GameFactory-3A/blob/6bff8b68bcbe3c99ab4fd913994e2b8933e92416/agent_skills/code_gen/mechanic/game_generation.md)

## Keep rules inspectable

Keep tuning values and content definitions centralized where useful. Name each cost, resource limit, rejection condition, trigger and once-only effect. Explain a preview from the same rule model as execution while leaving gameplay state untouched.

Test repeated inspection, rejected actions, successful actions and reloads where relevant. For simulations, record the rules/build version and distinguish assisted acceptance fixtures from evidence of ordinary-player difficulty.

## Deliver

Before expanding a promising loop into a production milestone, inspect complete-session pacing, progression choices and economic sources/sinks. For that broader assessment, use [player-quality.md](player-quality.md). Preserve the established challenge and intended asymmetries; do not infer enjoyment or human comprehension from simulated win rates.

Provide the concept or defect, the experiment/playable result, observations, uncertainty and a concrete decision. Expand only when the loop supports it. If the request is evaluation-only, finish the evaluation without silently implementing or redefining the game.
