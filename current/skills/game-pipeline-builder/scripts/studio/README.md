# Local game studio

Use this tool to run an existing game project from a brief through a verified internal build. It keeps milestone status, asset receipts, tester observations and recovery copies beside the project. Each team can keep its current issue tracker, design documents, engine and playtest tools. A Python 3.10 or newer interpreter is enough to run the record commands.

On x213, use the registered Godot worker through Hermes `game-pipeline-builder` and its guarded engine tools. The Studio tool itself reads and writes files. On JAL-NEWLEGO, keep engine and game validation on the approved off-host runner.

## Start a project

Run from the project directory, using the actual path to `studio.py`. `--include` selects paths to keep in a working recovery copy. Use narrower selections than an entire repository. Choose the existing game source, editable masters and design files. Add build output once a milestone has an exact package to recover.

```sh
python3 /path/to/studio.py doctor --godot-config ~/.hermes/toolchains/godot-skills-private15.json
python3 /path/to/studio.py init --id harbor-test --title "Harbor Test" --include game --include masters --include design --asset-root game/assets
python3 /path/to/studio.py status --format markdown
```

`doctor` locates installed executables and compares the configured Godot bytes with the expected pin. A discovered tool still needs qualification for the intended operation. `init` creates a new `.studio` folder and refuses an existing one. For an established project, use a trial copy first. Keep the project in Git as usual and use a single existing issue tracker for ownership and commitments.

Write the first playable objective and the intended player response in `.studio/brief.md` or your established design brief. Edit `.studio/project.json` to choose the milestones, checks and inputs that matter. Each check has `id`, `method`, `expect` and `inputs`. A milestone names its required check IDs and can include `asset_review: true`. The supported methods are `source`, `headless`, `rendered`, `package`, `device`, `human` and `restore`.

Name the input paths that could invalidate a check. Use authored sources plus the exact package for a build gate. Include the relevant design brief if an approved design change should invalidate the test. Use a narrow set for a focused fix. A newly added or removed file under a selected directory changes its identity. Restore snapshots include the selected working files and the Studio records.

## Attach check evidence

Import the project on its approved runner before stamping so generated resource IDs and import settings are settled. Stamp before executing a check. Use the existing test tools and save their actual output. On automated checks (`headless`, `package`, `restore`), have the adapter save a JSON report containing boolean `ok` and `studio_revision` copied from the input stamp it received before the run. Keep the runner's actual exit status, check counts and evidence alongside that identity. Use `--attach` to retain supporting logs or captures you have reviewed.

```sh
python3 /path/to/studio.py stamp --check core-loop > run-input.json
# Run the planned check on the approved runner with run-input.json as its input identity.
python3 /path/to/studio.py record --check core-loop --stamp run-input.json --report actual-result.json --outcome pass --reviewer "Runner owner" --summary "Played the normal route through victory and retry."
python3 /path/to/studio.py gate --milestone prototype
```

`record` accepts `pass`, `fail` and `blocked`. It compares the supplied stamp with current bytes and compares machine reports with the stamp and outcome. Evidence files are copied by content hash. Keep stamps and external test outputs outside the paths they exercise. A milestone uses the most recent applicable attempt per check. An invalid, stale or unsuccessful attempt blocks readiness. A successful headless check establishes its recorded behavior. Rendered review, physical input, accessibility and human feel have their own checks when the brief requires them.

## Keep the art traceable

Add entries to `.studio/assets.json` under `assets`. Give each entry an `id`, `author`, `origin`, `license`, `recipe`, `masters`, `runtime` and `license_evidence`. `masters` and `runtime` are path lists. `license_evidence` is a local document. If an imported asset has no editable source available, record the reason in `master_exception`. Keep the license as received plus any attribution text in scope. Use a matching asset registry row for each file shipped in `asset_roots`. Godot's `.uid` and `.import` sidecars belong with the project settings.

After the asset owner confirms the rights and file lineage, record the reviewed bytes. A change to the master, derivative, license evidence or catalog entry requires a new review. The command records a human decision and verifies its file identity.

```sh
python3 /path/to/studio.py review-asset --asset relay --reviewer "Asset owner" --basis "Original Blender master and export recipe verified."
python3 /path/to/studio.py assets
```

Use the pipeline skill's Blender MCP connection when the job benefits from a live editor. For a repeatable background job, retain the actual Blender version, script, source, GLB and game import evidence. Keep pixel masters, audio session sources, animation clips and tool presets with their derivatives in the same way.

## Follow player observations to a retest

Use [the feedback example](playtest.example.json) to record an observation against the exact build digest. Use a private participant code if your project keeps one separately. Record whether assistance was needed. Feed the highest-impact observations to your existing tracker with their expected outcome, steps and release identity. Use the pipeline skill's existing `feedback_cycle.py` to retain failed attempts, the verified repair and a proposed regression lesson. A new similar defect becomes a matched comparison before it changes the shared skills.

```sh
python3 /path/to/studio.py feedback --input observation.json
python3 /path/to/studio.py status --format markdown
```

## Recover a project

Write backups outside the project. The tool captures and reads back each selected file, refuses Git LFS pointers in place of assets, and restores only to a fresh directory. It omits Git metadata, generated engine caches and common environment or signing files. Select the remaining inputs deliberately and keep repository history, signing material and real player saves in their appropriate separate backups.

```sh
python3 /path/to/studio.py snapshot --out ../harbor-test-recovery.zip
python3 /path/to/studio.py verify --archive ../harbor-test-recovery.zip --sha256 RECORDED_DIGEST
python3 /path/to/studio.py restore --archive ../harbor-test-recovery.zip --sha256 RECORDED_DIGEST --out ../harbor-test-restored
python3 /path/to/studio.py status --project ../harbor-test-restored --format markdown
```

Store an independent copy on a separate disk or supported backup host and keep its recorded digest separately. For an important milestone, import the restored source on the approved worker and exercise the recovered package. Record the restore against the archive that was tested. The tool verifies selected working bytes up to 32 GiB and 50,000 files per copy. Larger projects can select separate coherent scopes or use their existing backup system and attach an equivalent restore receipt.
