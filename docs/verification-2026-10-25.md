# Recorded verification — 25 October 2026

This snapshot records completed source and runtime trials for toolkit 0.1.0
alpha and skills 1.9.0 candidate. It is not acceptance of every final
distribution, operating system, game, device or store. Final distribution
installation and archive readback checks remain pending.

## Offline regression

| Environment | Result | Elapsed |
|---|---|---|
| Windows | 131 tests: 128 passed; 3 operating-system capability skips | 103.431 seconds |
| Ubuntu, Python 3.12 | 131 tests: all passed | 30.684 seconds |

The eight public-protocol tests are included in these totals, rather than added
to them. They execute the nine original public examples against the reference
command and check literal shapes and outcomes. Offline fixtures test contracts
and failure handling; they are not a model-quality benchmark. See
[the evaluation guide](evaluations.md) for methodology and trust boundaries.

## Actual Godot and input checks

Controlled Linux runs with Godot 4.7.2 passed six game cases, including actual
disk reload and recovery from a synthetic torn save, plus seven native input
checks. These exercise the original Triad Lab example and its declared
transitions. They do not establish physical-device input, iPhone Safari,
production cloud saves or store acceptance.

## Actual local-model repair

A bounded two-generation trial used the locally hosted TP=8
`deepseek-v4.1-flash` model through the optional Hermes adapter. All three
selected skills were preloaded through Hermes' native loader. Total elapsed
time was 80.664 seconds.

| Stage | Observed result |
|---|---|
| Baseline | 110 of 111 checks passed across 10 cases: 5 training and 5 held-out |
| Generation 1 | An exact one-string repair passed 111 of 111 checks and was selected |
| Generation 2 | The unchanged candidate was rejected as inconclusive; the selected repair remained intact |

This was a coordinator-seeded code repair using pinned accepted skills. It
proves the recorded generation/evaluation/selection path worked for that task;
it does not prove that the skills improved or that a model independently
designed a good game. Provider token and cost information was unavailable and
remains unknown.

Two earlier paired rounds had failed or inconclusive outcomes involving
task-authoring and harness contracts. Those attempts were retained. Public wire
contracts were clarified before the later trial; these coordinator
interventions must not be attributed to improved skill or model quality.

## Remaining gates

- Final distribution installation and complete archive readback.
- Hosted GitHub CI and macOS runtime verification.
- Physical-device, browser, store and service acceptance for any advertised target.
- Matched repeated model trials that actually load candidate skill bundles before making a skill-quality claim.
- Human playtesting, perceptual media review and rights clearance for any released game or marketing asset.
- License, public repository identity, confidential reporting and authorized publication.

Keep these limits with any shared result. A passing source trial does not
silently accept a later package, and a local CI-like run is not a hosted CI run.
Follow [the public-release checklist](public-release.md) before publication.
