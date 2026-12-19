# Start here

The seven folders in [current/skills](current/skills) are the active Hermes instructions. Give an LLM this file, the relevant SKILL.md files and the referenced guides for its assignment.

| Job | Skill |
| --- | --- |
| Plan a game, build a playable slice and improve it from feedback | [Game Dev Workstream](current/skills/game-dev-workstream/SKILL.md) |
| Research gameplay references and run blind comparisons | [Game Reference Intelligence](current/skills/game-reference-intelligence/SKILL.md) |
| Evaluate the core loop and prioritize fixes | [Game Design Review](current/skills/game-design-review/SKILL.md) |
| Create and review visuals, sprite families and terrain | [VisualForge](current/skills/visualforge/SKILL.md) |
| Build and verify asset exports, engine imports and release packages | [Game Pipeline Builder](current/skills/game-pipeline-builder/SKILL.md) |
| Design motion, capture video and retarget animation | [Character Motion Design](current/skills/character-motion-design/SKILL.md) |
| Prepare store and marketing assets | [Game Launch Marketing](current/skills/game-launch-marketing/SKILL.md) |

Private studies include the [Forma recipe](studies/forma-review-2026-12-06/hockey-goal.forma), [GameAssetStudio timing trial](studies/game-asset-studio/SOURCE-TRIAL.json), and [Stick & Puck mockups](studies/stick-puck-style-study-2026-12-06/comparison.html). The studies distinguish synthetic checks, headless imports and visual concepts.

The original October toolkit, CLI, tests and examples are retained at the root for reproducibility. The installer in this checkout and its Python distribution selects all seven current skills. The historical three-skill source is also available for explicit legacy installs.

From the clone root, use an existing Python environment or a fresh virtual environment:

```sh
python -m pip install .
mkdir -p ./hermes-profile
game-workflows install --profile ./hermes-profile
game-workflows install --profile ./hermes-profile --execute
```

Use a fresh profile for evaluation so Hermes sees one copy of each skill. For an existing profile, review the plan and check for same-name skills outside the managed directory before switching. Repository read access and a configured Hermes model are separate prerequisites for running a model session.
