# Offline aggregate feedback runner

Use after a release has approved aggregate data, or when preparing the pipeline without credentials. The installed stdlib-only working core is `/home/jarvis/dev/game-feedback-loop/`; read its README for the validated JSON export contract and exact heuristic thresholds.

```bash
python3 /home/jarvis/dev/game-feedback-loop/src/feedback.py --input /absolute/private/aggregate.json --out /absolute/private/report
python3 -m unittest discover -s /home/jarvis/dev/game-feedback-loop/tests -v
```

It accepts two equal-duration non-overlapping aggregate windows with build/source IDs, export timestamp, reporting lag and visit/conversion/review counts. It emits evidence-bearing Markdown/JSON reports and deduplicated private task drafts. Missing, suppressed, lagged or low-sample inputs are inconclusive, not zero. Source/build/metric meaning remains platform-specific. Keep synthetic fixture reports clearly labelled; do not present them as audience results.

This is an offline JSON-export adapter, not a live Apple/Steam connector, model integration, automatic kanban dispatcher or scheduled weekly digest. It cannot infer whether an opaque ID conceals a secret; the upstream exporter must enforce authorized aggregate-only data. Use one writer per output directory. The thresholds are explicit starting heuristics, not statistical significance or a causal release-effect test.

Before live adoption require the actual game/store, authorized source data/access, agreed metric definitions, privacy/route policy and notification cadence. Do not install a proprietary product, add credentials, schedule reports or publish merely because the runner exists. Listing/region/monthly analysis requires separate approved inputs. Each task requires source completeness checks, an artifact-backed bounded decision, a follow-up metric/window and explicit external-write authorization; read back after an authorized publication.

When recovering an approval that ended after preparation, inspect its source exchange and search for later completion first. Record offline implementation acceptance separately from live integration and measured results. A working fixture is neither live-store readiness nor proof that an issue exists in a real game.
