# Playable previews and audience feedback

Read for a gallery with playable games, remote playtests, or repeated feedback about whether the game and its presentation make sense. Adapt the checks to the requested audience and supported platform; this does not require a new hosting service, analytics stack or scheduled campaign.

## Make the requested experience reachable

If the user asks to try the game, lead the handoff and each relevant gallery entry with its direct play action. Keep screenshots and promotional art available, clearly identified, without making the player search through a report to launch. Give only the instructions needed to start: supported browser/device, sign-in or invitation requirement, loading gesture, orientation and actual controls. State meaningful prototype limits and whether records stay in that browser, sync within a store, or transfer elsewhere; do not infer cloud sync from a reload test.

Reuse an existing authorized destination where practical. Inspect its current audience before changing it and retain that audience on redeploy. A private signed-in preview does not become public or shareable to friends merely because a URL exists. Verify the actual access path for the intended participant; do not publish access keys, embed credentials, create bypass links or add an account collection flow merely to simplify a trial. Existing authorization for a specific publication remains valid; a changed audience is a separate decision.

Keep these acceptance facts independent:

| Evidence | What it establishes | What still needs separate evidence |
|---|---|---|
| Source or wrapper change | The intended implementation exists | Exported bytes and behavior |
| Media reviewed | Particular captures, artwork or copy passed their review | A runnable game or player comprehension |
| Package exported and identified | A concrete build exists | Hosting, loading and ordinary play |
| Published destination read back | Authorized content and links are live | Successful engine startup or gameplay |
| Actual runtime exercised | Specific actions and visible outcomes on the named browser/device | Other browsers/devices or unexercised lifecycle behavior |
| Target-device acceptance | The named hardware/browser/input conditions were exercised | Broader compatibility or store acceptance |

Check the final published page and assets, not just a local preview or an intermediate loading screenshot. Bind the play URL, deployment/revision and package identity to the runtime record. For multiple games, provide a direct link and evidence row for each; a passing shared wrapper does not prove all packages load.

## Observe play and comprehension separately

Confirm the supported start, first action, feedback, ordinary result/exit and relevant reload behavior through normal player inputs. Include retry/cancel/rejection states when they affect the offered trial. Use visible readiness and outcomes, rather than treating a download, canvas presence or timer delay as gameplay success. Preserve the existing regression evidence and retain failed attempts with their context.

Review controls and explanations against actual rules and current state. For example, an ability refilled by collecting an item must not be described as passively recharging. Contextual actions must distinguish start, retry, confirm and cancel; a generic shortcut can quit one game while opening a menu in another. If the game becomes too small to understand on the target screen, a technically responsive canvas alone does not pass readability. Prefer fixing the relevant layout or showing truthful readable state through the real input/state path; do not alter outcomes to make a demo appear successful.

For touch or mobile claims, select meaningful device checks such as simultaneous controls, release/cancellation, safe-area readability, app switching, audio start and storage. Mark source review, mock event checks, desktop-browser checks and physical-device evidence separately. Report a pending device gate plainly when the device is unavailable; a resized Chromium window does not establish Safari or two-finger acceptance.

Observe whether a new player can explain the objective, choose a first action, interpret feedback and understand an outcome without coaching. Record the actual misunderstanding or action sequence rather than declaring the game intuitive from an automated completion. Marketing clarity, mechanical correctness and enjoyment can fail independently.

## Close one feedback loop at a time

Use [../templates/audience-feedback.md](../templates/audience-feedback.md) or an existing issue format for feedback that will drive a change. Keep factual reproduction, subjective preference and proposed remedy distinct. Preserve the player's wording when useful; do not silently convert "this feels weak" into an unreported mechanical defect.

Capture only relevant context: build/deployment, browser/device, viewport/orientation, input method, storage/profile state, settings, starting state, actions, expected/observed result and a safe evidence reference. Label unknowns instead of filling them with guesses. An anonymous session label is normally enough; omit credentials and unnecessary personal data. Do not install tracking, collect crash/player telemetry or configure recurring follow-ups merely to complete this record.

For each actionable item:

1. Identify player intent, impact and the concrete question the next change will resolve. Separate reproducible defects from preferences, access problems and missing evidence.
2. Define visible acceptance and affected existing flows. For an unresolved creative choice, use the existing iteration allowance and review gate from the asset-production reference; do not start an unlimited variant search.
3. Make the smallest supported change, preserving earlier media/builds and recording authorship, changed IDs and source/export identities. A phone wrapper or copy repair is not autonomous model-authored gameplay.
4. Recheck the reported case and relevant neighboring flows. Review the actual exported media or published game/page after an authorized update. Link the before/after evidence and resulting revision; a proposed fix or local edit does not close a published defect.
5. Record fixed, declined with reason, pending evidence or awaiting a product decision. If the change still fails, retain that result and choose another bounded step; if it passes, stop and return a usable review handoff.

Reuse a demonstrated lesson in the workflow only at the level supported by the evidence. A recurring missing acceptance gate may justify a reusable check; one person's art preference usually belongs in that game's brief. Keep campaign metrics unknown until real sourced observations exist. A published demo, favorable comment or successful automated run alone does not demonstrate reach, retention, conversion or commercial readiness.
