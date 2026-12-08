# Local studio operations

Use for a project that needs a repeatable way to check its milestone, trace an
asset, collect playtest observations, or recover a working copy. Keep decisions
and assignment in the project's current brief and tracker. For a small correction,
use the current project evidence and finish the scoped change.

`scripts/studio/studio.py` is a local Python 3.10+ command line tool. See its
[operations guide](../scripts/studio/README.md) for commands and the record format.
Resolve the actual skill directory first. This tool operates on the explicit
`--project` directory and its `.studio` records. `doctor` checks available paths
and an optional Godot pin. Choose the task's actual authoring application and
execution host separately, using the normal Godot and Blender worker guidance.

1. Start with one player-facing objective and the chosen target. Reuse the actual
   brief. Define the smallest useful set of checks and the milestones that require
   them. Keep the claimed method and selected source/package paths current.
2. `stamp` before exercising the normal flow. Use the approved tool runner and
   keep the actual report with `studio_revision` from the stamp. `record` retains
   evidence by content hash. A source change or a different package can make the
   result stale. Use `status` to see open checks and `gate` to ask about a milestone.
3. Register the editable master, recipe, derivative and rights evidence when an
   asset is selected. Record a rights review only after the actual owner review.
   Use the asset-drift and coverage results to catch changes before shipping.
4. Intake feedback against the tested build digest. Keep the observation,
   reproduction and assistance state. Put action and retest ownership in the
   existing tracker. Use the [feedback cycle](continuous-feedback.md) for a repair
   or reusable lesson and compare it on a different real case before promotion.
5. `snapshot`, `verify` and `restore` selected files to a fresh destination.
   Reopen the source and exercise the recovered package for the milestone that
   needs recovery evidence. Keep Git history and other backups separately.

The recorder checks identities and consistency. A gameplay result needs an
actual gameplay check. Use real rendered captures for appearance, actual devices
for device or provider claims, and neutral sessions for player comprehension and
feel. Keep these methods visible in the project's criteria. A passing milestone
has the scope declared in its project file. Store approval and publishing follow
the existing release workflow.

On the x213 profile, the existing `godot-skills-private15.json` config provides
the pinned Godot worker. Reuse the shared guard, isolated profiles and engine lock.
Use the main workshop for source and records and the approved worker for games
while JAL-NEWLEGO is suspended. The studio tool can reuse a chosen engine, model,
DCC or automation adapter without changing the project's dependencies.
