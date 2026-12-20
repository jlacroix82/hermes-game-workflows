---
name: game-design-review
description: Review a game's difficulty, encounters, reward odds and input feedback. Use for pacing and balance decisions, loot or RNG audits, and action or animation feel.
metadata:
  version: "1.9.7-private.22"
  category: "games"
  tags: "games, design, balance, randomness, rewards, playtesting"
---
# Game design review

Help the owner make a specific design decision. Preserve the approved player experience, existing rules and organization of the project. Use the current brief and actual game path or evidence. In a new prototype, choose one representative encounter, decision or interaction to learn from.

## Start with the player decision

1. State what the player should feel, what choice should produce it, and what information the player has at that moment. For example, a last reroll can feel like a deliberate risk if the player understands its cost and can still choose to fire.
2. Identify the exact scenario and rule or presentation change under review. Separate an unclear outcome, input delay, a distorted reward distribution, and difficulty at the intended decision. Compare a plausible alternative that addresses the observed problem.
3. Name a check that could change the recommendation. For a supported odds or armor model, run the calculator with this case's inputs when scripting tools are available, then use the output as evidence. Verify game-specific results through the actual rules or a reproducible replay. Support a claimed sequence limit with a valid boundary example. Match relevant build or rule revision, starting state, inputs, settings, and seeds. Use fresh players for first-use comprehension where available. Keep simulated outcomes, actual play and player preference tied to their own evidence.

When the request is a review, deliver the design options and their evidence. When implementation is requested, use the agreed design and the project's existing authorized change and test workflow.

## Choose the relevant reference

| Review | Reference |
|---|---|
| Streaks, loot rarity, armor, health or numeric balance | [Balance and rewards](references/balance-and-rewards.md) and its optional [design calculator](scripts/design_math.py) |
| Difficulty, encounter pressure, player feedback, animation timing or a short playtest | [Encounters and feedback](references/encounters-and-feedback.md) |

If tools or direct player evidence are unavailable, state which judgment remains open and give a feasible way to get the evidence. Name the smallest next experiment or approval that would resolve the choice. Use the current workspace's handoff and acceptance records when available.

## Record the result

For playable builds require a seeded replay with state assertions and
three independently captured matching traces. Check loss, recovery and win.
Flag missing coverage. Keep human feedback and rendered review separate.

Use a short record with the intended experience, the current evidence, the recommendation and its tradeoff, and the observation that would change the decision. Include affected save or rule versions where relevant. For a mathematical example, give its assumptions and input. For gameplay claims, cite the actual build and scene. For capture review, cite the frame or timestamp inspected.

The community [GameDev Skill post](https://www.reddit.com/r/aigamedev/comments/1ydu45w/gamedev_skill_based_on_wyatt_chengs_advices/) prompted this workflow. The references cite original design material and translate the ideas into scoped experiments.

## Aurora Relay verification

At each scored crossing, inspect both safe and blocked lanes in world space. Test terminal HUD and a reset during motion. Count unique transforms against the intended layout. A passing state trace can hide stationary barriers, overlapping scenery or an inaccurate capture driver. Trigger capture inputs from simulation ticks and verify the terminal score before approving footage.

## Rendered feedback loop

Ask the model to separate observations from hypotheses. Verify apparent direction and target motion against the imported axes, real transforms and adjacent frames. A still does not establish timing or collision. Include a bank, approach, scoring, loss, victory and restart. Compare at matched states. Check alignment, silhouette, HUD contrast and bloom spill, then accept or reject each change. Require a mid-turn reset to restore every axis and camera pose.

## Video motion review

Judge a turn at original playback speed and in a labeled slow replay. Reverse the same clip in a separate blind session as a direction control. Check bank onset, settle time, camera displacement, target occlusion and mid-turn restart against simulation traces. Never infer a score from frame numbers. Compare motion comfort with responsiveness and late input risk. A clip and a correct direction label cannot prove precise timing, actual runtime FPS or player preference.

## Autonomous replay review

For an autonomous iteration, separate authoring, blind critique, editing and verdict sessions. Freeze the brief, inputs and success conditions before generation. Give the critic the first passing exported run with no suggested fix. Ask for one testable priority and early, middle and late evidence. Pass its report as data to the editor with the same recording. Review a synchronized pair in a fresh session. Check claims against source changes, HUD and state traces. Keep rejected attempts. Distinguish feedback improvements from rule changes, autonomous control and human playtesting.

Validate every claimed timestamp against actual clip duration. Reject unsupported observations even when the judge votes KEEP. Silent captures establish nothing about audio. Require gameplay claims to survive a counterexample such as a missed ability, plus direct inspection of the relevant moment.

## Reference comparisons

Use game-reference-intelligence during concept research and before committing visual or interaction changes. Define one player question and a measurable acceptance test. Use generic queries only with an authenticated GameFeelings connection. Keep project footage local. If unavailable, use authorized local clips and label the evidence internal. Give the reviewer anonymized playback, keep the order key private, verify its claims and retain unsuccessful trials.

## Pier 07 integration checks

Pair a successful route with a blocked route. Check speed on diagonals, boundary clamps, collision feedback, terminal input and restart. For streamed play, use browser input and confirm the authoritative position changed. Check disconnect diagnostics. Track physical device feel separately from loopback control. See Pier 07 in game-pipeline-builder.
