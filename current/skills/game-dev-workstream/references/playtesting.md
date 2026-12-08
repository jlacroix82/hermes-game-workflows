# Neutral playtesting protocol

Use when a milestone needs evidence about comprehension, pacing, feedback or enjoyment. It complements automated checks and self-play; it does not authorize contacting testers, recording them or publishing builds.

## Prepare a focused session

Choose questions before selecting tasks: where a first-time player gets stuck, whether a cost is understood, why an upgrade is chosen, how a defeat is interpreted, or whether returning after a break is straightforward. Use relevant unfamiliar players and experienced/returning players for different questions. Genre expertise, device, language and access needs matter; disclose the sampling limits.

Identify the exact package/build/rules version, input device, relevant settings and starting profile. Fresh players use a fresh isolated profile; returning/late-game tests use an appropriate saved state. Do not expose real player saves or private credentials. Confirm the build boots on the test setup before consuming a participant's time.

Use neutral, goal-oriented tasks such as "start a new game and play until the first result" or "continue your previous run and change your loadout." Do not encode the solution in the task. A natural first-play observation is different from a directed feature test; label each. Allow a player to stop rather than treating endurance as consent or enjoyment.

Plan appropriate session boundaries, consent for any recording and a way to collect useful notes without unnecessary personal data. An observation plan needs no analytics backend. If telemetry is authorized, collect only the context needed for the question and honor the project's privacy choices.

## Observe before explaining

During a first attempt, avoid teaching, pointing out buttons or correcting strategy. When assistance becomes necessary to continue, mark its exact point and nature. Subsequent completion is assisted evidence; it cannot pass an unassisted-comprehension gate retroactively. Address distress or access barriers rather than withholding help for a cleaner test.

Record, with approximate time or event sequence:

- The goal the player appears to pursue and the action actually taken.
- Hesitations, repeated clicks, unexpected navigation, missed feedback and rejected actions.
- Actual outcome and the player's interpretation; distinguish an unattractive decision from a misunderstood rule.
- Assistance, task changes, stopping points, repetition and reasons given for continuing or stopping.
- Build/state/seed/action trace needed to reproduce an actual defect.

Keep three columns mentally or in notes: observable behavior, participant words, developer interpretation. "Pressed Roll four times before the animation ended" is an observation; "impatient" is an interpretation. Do not silently replace one with the other.

After the attempt, ask neutral questions tied to observed moments: "What did you expect there?", "What changed after that choice?", "What would you try next?" or "What made you stop?" Asking whether the game was "clear and fun" tends to miss actionable detail. Do not insist that thinking aloud is compatible with every timing-sensitive task; choose retrospective review when it would distort play.

## Interpret and retest

Group problems by underlying cause, affected journey and player impact, preserving contradictory observations. Separate comprehension, motor/access barriers, balance, taste and actual defects. A participant's request for a new mechanic is evidence about a need, not automatically the correct implementation.

Report counts with their actual denominators and conditions. Do not invent a universal pass rate or claim a small convenience sample represents the audience. Excluding an assisted or interrupted attempt requires an explicit reason; retain its observation. Repeated successful runs by one developer are not independent new-player trials.

Prioritize findings by harm, exposure and recovery. Propose a correction and the observation that would establish improvement. Verify the fix technically, then recheck with appropriate participants. Prefer new unfamiliar players for first-use comprehension so memory of the old interface does not hide the problem; returning players can assess disruption and continuity.

Avoid measuring success solely as tutorial completion, session length or retention. A scripted win does not prove the player can make the next decision alone; a longer session may reflect confusion. Compare behavior with the intended experience and record uncertainty.

## Feedback intake and handoff

For a change that needs the owner's judgment on feel, readability or pacing, provide the exact build, how to reach the changed state and one short player goal. Use a fresh or prepared profile as appropriate. Keep the owner's observed result and feedback with that build's task record. Leave that judgment pending until someone actually plays the feature.

Provide testers an understandable route for feedback and ask for actionable context: build ID, platform, what they tried, expected/actual outcome, and optional safe screenshot or reproduction details. Inspect support archives before sharing so they do not expose unrelated personal data or secrets.

[Valve's Steam Playtest documentation](https://partner.steamgames.com/doc/features/playtest) assigns feedback collection to the developer. A playtest distribution channel is therefore separate from the observation plan, triage owner and report-to-fix process. Verify current provider options before configuring them; do not create accounts or invite players without authorization.

Deliver the tested artifact identity, participant/device context without unnecessary personal information, observed findings, assistance, uncertain conclusions, ranked next changes and a retest plan. If no people have played, state "protocol prepared; human sessions pending" rather than presenting predicted results as findings.
