# Player quality: making a game solid

Use for a whole-game evaluation, a substantial milestone, release readiness, or a request to make a game feel solid. Select only relevant sections for narrower work. This guide establishes product acceptance; it does not authorize changing the game's identity, adding features or running restricted tools.

## Define the experience before judging it

Establish the intended audience and assumed knowledge, core decision/fantasy, typical session/context, intended challenge, progression shape, and promised platforms/input methods/languages. Mark unknowns rather than inventing them. Define which outcomes must always hold and which losses, surprises or asymmetries are intentional.

Agree project-specific quality targets where they matter: readable display sizes, response/feedback timing, startup and save delays, frame pacing, supported hardware, and reasonable session boundaries. Derive targets from the game and observed needs; there is no universal win rate, test count, frame rate or soak duration that proves quality.

Use [../templates/quality-review.md](../templates/quality-review.md) within the existing project tracker when the audit needs a durable record. Assess evidence as observed, reproduced, inferred or untested. A good receipt or large automated check count cannot establish enjoyment or new-player comprehension.

## Prioritize player harm

Rank concrete findings by impact, likelihood/exposure, recoverability and scope. Maintain stable issue IDs and a specific reproduction, affected path, proposed correction and acceptance evidence. Use the project's severity scheme, or start with:

| Priority | Player consequence | Release treatment |
|---|---|---|
| Blocker | Progress loss, repeatable crash/hang, inaccessible required flow, impossible unintended progression, or an advertised core path that cannot be completed | Resolve and verify, or explicitly change the supported scope and communicate the limitation; never mark the defect passed merely to ship |
| Major | Repeated confusion, broken choices/rewards, severe hitching or a costly workaround affecting ordinary play | Fix before the relevant milestone unless the owner accepts a concrete, disclosed limitation |
| Minor | Localized presentation/friction with a usable, understandable path | Prioritize by exposure and cost; retain in the tracker if deferred |

A designed defeat, permanent injury or difficult encounter is not automatically a defect. A softlock is an unintended state where required progress or a valid intended ending/exit cannot be reached. Do not erase deliberate consequences under the label of reliability.

## 1. Follow complete player journeys

Map important states and transitions, including fresh start, tutorial, ordinary play, reward, defeat, retry/new game, continue, return to title, completion and replay where the design has them. For each risky transition identify preconditions, legal input, authoritative state change, visible outcome, focus/control owner and persistence behavior.

Check fresh and returning profiles, ordinary and dense/late-game states, both success and rejection, and supported input methods. Test these boundaries where relevant:

- New Game uses the selected mode/loadout/start location and preserves only the intended permanent records. Continue restores the actual existing journey rather than starting a new one.
- Back, cancel, skip, repeated input and opening/closing overlays leave a legal state. A single press must not close one screen and trigger the next screen accidentally.
- Reward/settlement interruption, save failure, app suspend, focus loss, controller disconnect, audio interruption and reopening recover according to the game's policy. Decorative callbacks must not be the sole authority for committing progress.
- A loading/network operation has a bounded wait, useful status and a valid failure/retry/cancel path where supported. Optional services cannot silently block an otherwise offline game.

Automate stable state/invariant checks; inspect real focus, visuals, audio and lifecycle behavior using the relevant runtime/devices. Source inspection alone leaves those acceptance gates pending.

## 2. Make actions feel reliable and understandable

For important actions, trace: input -> accepted or explained rejection -> perceptible acknowledgement -> rule outcome -> next legal action. Measure where time is spent if a response feels slow; separate an immediate acknowledgement from a deliberately longer animation.

Use press/hold/repeat and input buffering deliberately. Check dropped actions, double activation, click-through, held-key leakage after a modal closes, stale targets after list changes, hot-plug/focus restoration and rapid input during transitions. Buffering or animation cancellation should match the genre and established design, not be added universally.

Compare descriptions, previews, actual costs and outcomes from the same rules. The player should recognize what acted, what changed, why it mattered and when control returned. Explain disabled or rejected actions usefully without exposing intentionally hidden information. Feedback must reflect a committed event; showing the same event again must not grant it again.

Use visual/audio hierarchy in busy scenes: essential warnings, action confirmation, damage and rewards should remain distinguishable. Bigger effects, louder audio and extra camera shake are creative choices, not evidence of improved feel. Check supported mute/volume and reduced-motion configurations in the mixed scene.

## 3. Evaluate the whole session and progression

Follow opening, middle, late play and the intended stopping/replay point. A sandbox need not gain an ending. Examine where new decisions enter, where mastery pays off, when repeated chores dominate, and whether the player can stop/resume at a sensible boundary. Record confusing goals, forced waiting, unnecessary screens, abrupt difficulty and repeated dead time before adding more content.

Trace resource sources, sinks, action costs, rewards, unlock conditions and supply limits. Compare ordinary, weak and strong starts/builds under comparable conditions. Look for one dominant routine, rewards that cannot help when received, runaway advantage, accidental unwinnable spirals, missing prerequisites and indefinite farming that violates the intended economy.

Preserve intentional build differences and difficulty. Useful upgrades change which choice is attractive; every build need not have equal strength. Separate balance defects from unclear feedback, inaccessible interaction and legitimate bad luck. Simulations can test economic/rule boundaries; they cannot establish whether repetition is enjoyable or a loss feels fair to a new player.

## 4. Exercise randomness and interacting systems

Inventory dimensions that actually change behavior: seeds, stages, loadouts, content tags, status effects, inventories, modes, histories and profile states. Define invariants such as valid references, bounded resources, single settlement, achievable required objectives and a next legal action or legitimate terminal state.

Use targeted boundary cases and sequence tests, then risk-based combination sampling. Pairwise coverage can be a useful starting point, but it does not prove higher-order interactions; target known multi-system dependencies explicitly. Include successful, rejected, interrupted and repeated actions. Long descriptions or extreme inventories also belong in presentation coverage.

Keep the build/rules version, initial state, seed and action trace for each failure; reduce it to a small reproduction and retain a regression case. A seed alone is insufficient if code or action order changed. For random sweeps, report sample count, distribution, time bound and coverage gaps. Do not claim all combinations were tested or silently filter difficult seeds to improve results. Use isolated fixtures and execution guards.

## 5. Make the claimed experience accessible

Check complete required flows under each advertised input method, including settings, confirmation dialogs, pause and recovery. Evaluate remapping/conflicts where supported, readable prompts, focus visibility/order/restoration, touch targets and safe areas on the intended device. A mouse-only setup screen can break an otherwise working controller path.

Check selected text size and supported languages in dense screens, numeric displays, long names and error states. Use text/shape or another supported channel so essential meaning does not depend on color or sound alone. Supported alternatives must convey the relevant information; a generic flash does not explain a specific danger.

Assess motion/flash intensity, repeated/held-input demands, timing pressure, subtitle needs and pause/reading pace for the actual game. Propose appropriate alternatives or assists for owner consideration rather than silently changing difficulty or promising support that has not been tested. Keep comfort settings reachable, persistent and active across scenes; include a usable recovery from an invalid display/control setting where relevant.

Use these primary references as design guidance, with project-specific testing; they do not confer certification:

- [Microsoft XAG 101: text display](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/101) for reading choices and actual layouts.
- [Microsoft XAG 103: visual and audio cues](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/103) for alternate ways to perceive essential information.
- [Microsoft XAG 107: input](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/107) for complete configurable input paths and physical demands.

## 6. Treat content as part of the rules

Validate more than file existence. Check authored descriptions against actual costs, triggers and rewards; maintain consistent terminology, numeric formatting and interaction verbs. Review speaker identity, pose, props, location and chronology across complete relevant story branches. Include skipped/replayed scenes and conditional story states.

For supported languages, inspect shaped text, glyphs, expansion, names, plurals and formatting in context as applicable. Do not automatically translate or rewrite narrative outside scope. A schema cannot prove semantic continuity; mark unread branches unreviewed rather than claiming all dialogue is correct.

## 7. Prove sustained behavior on claimed targets

Use representative hardware, late/large profiles and the intended quality settings. Measure startup, expensive interactions, save/load, frame-time distribution and memory/storage growth. Include a bounded normal-length or repeated-session run justified by the game, with resource cleanup and recovery checks. Mobile thermal/battery or physical input/audio claims need corresponding real-device evidence.

Separate consistent frame pacing from average FPS and immediate acknowledgement from total operation time. Check idle/background behavior and repeated scene transitions, not only a battle benchmark. Honor existing caps and budgets; do not impose one game's settings on all titles. Record regressions as well as wins and keep the target/platform claim within the measured scope.

## 8. Observe people and close the loop

Use [playtesting.md](playtesting.md) to prepare and interpret unfamiliar-player and returning-player sessions. Agent self-play is useful defect-finding; it is not independent human evidence of comprehension, fun, fairness or willingness to return. If testers are unavailable, prepare the build/tasks and leave those judgments pending.

Separate an observed problem from a participant's proposed fix and from the developer's interpretation. Prioritize the underlying cause, make the smallest appropriate correction, verify technical behavior, then recheck player-facing comprehension. A fixed explanation may remove the need for an unnecessary new feature.

Before calling the milestone ready, account for unresolved high-impact defects, declared target/device gates, known workarounds, support/report intake and an update/recovery path. Use a report-to-fix rehearsal and save-compatible hotfix when release scope calls for them. State who handles incoming reports and how a version/seed/action trace reaches the defect queue; adding a telemetry SDK is not itself an operating support process.

## Deliver

Produce a ranked assessment with evidence, not a list of desirable features. Include the intended experience, actual reviewed journeys/devices/profiles, concrete defects, required acceptance, coverage limits and the next highest-value action. Mark findings unverified where appropriate. Only implement fixes when implementation is authorized; a broad assessment request does not authorize redesigning the game, external tester outreach or uploading a build.
