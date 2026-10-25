# Development with a selected local model

Read when the user selects a local inference service. Keep the engine, art direction and build path tied to the game. The model endpoint, Hermes controller and application/render worker may be different hosts.

## Verify the route and capabilities

Discover the authorized endpoint, exact served model ID, protocol, authentication and usable context. A health check, compatible API shape and successful model response are different gates. Exercise a harmless native tool operation before committing to a substantial implementation phase. Toolset selectors are not callable-tool schemas: inspect the actual exposed names and arguments.

If a serving topology such as tensor-parallel size 8 matters, verify accessible deployment metadata or configuration. Do not infer it from a name, speed or client settings. Preserve the serving configuration and selected route; do not silently use a cloud fallback when the selected service is unavailable.

Record the actual Hermes version/revision, served model/template identity, route and verified capabilities without credentials, headers or full prompt payloads. Keep vision claims separate: a text-only model can author scenes and request captures, while a separate permitted reviewer inspects images. Do not silently add cloud vision.

## Isolate the trial before runtime import

Resolve the installed Hermes interpreter and source. Set `HERMES_HOME` to a new owned profile **before importing Hermes**. Keep the working profile, authentication database, unrelated MCP entries and broad environment files intact. Use the intended skill hashes, a new owned project and only the toolsets needed for the phase.

Inspect the installed `AIAgent` signature and configuration schema before adapting examples. Relevant controls may include explicit provider/base URL/model, `fallback_model`, enabled toolsets, output and iteration limits, `run_budget_seconds`, working directory, context loading, memory, background review and identity loading. These are version-dependent APIs, not a fixed constructor contract supplied by this skill. A missing parameter requires a real compatible route rather than an invented substitute.

Match private-profile model defaults, provider and base URL to the actual constructor route. A context pin for a different route may be discarded. Verify the service limit and any runtime-imposed minimum, reserving output and tool/history space; never claim a larger server window to satisfy initialization. Record the effective context, not just the configured number.

Main-model fallback controls do not govern every auxiliary request. For short trials, disable unnecessary compression/review/memory work in the private profile. For longer sessions, configure and verify the compression provider/model/endpoint/authentication reference and fallback chain explicitly. `provider: auto` or equivalent discovery can select a different route.

Do not serialize credentials into the prompt, configuration receipt or HTTP audit log. A keyless service may need the client's documented non-secret placeholder; an authenticated service needs its authorized credential. Inspect the selected client's actual authentication branch.

## Measure reasoning and network behavior

Keep ordinary reasoning when useful. If latency prevents a bounded phase from producing artifacts, inspect the backend/template's supported reasoning control and compare real output/tool behavior after a small authorized change. Flags such as `thinking` and `enable_thinking` are not interchangeable universal API fields. A supported Hermes request override may be merged or flattened by the client; audit only the intended non-secret control keys in the final request.

A configured base URL or context pin is not a network boundary. Startup may probe model/context metadata separately from inference; subprocesses may contact their own services. Record observed request destinations and models within the audited scope. Use an actual allowlist or network boundary when required, and state its limits rather than claiming the whole host was confined.

## Develop in bounded phases

Give each phase concrete input paths, owned outputs, acceptance evidence and a proportional time/tool/cost budget. Load the skill entrypoints and relevant references, not the entire source, history and reference library on every request. Measure a representative model/tool operation; a fast health response does not predict authoring throughput.

Prioritize a minimal integrated playable slice while useful budget remains. Sequence implementation, validation, packaging and marketing from closed source checkpoints. If a phase repeatedly reads or plans without producing its requested implementation, give its first concrete file/entry point and smallest useful outcome. Planning-only work remains planning-only; file-only implementation must still author real reachable behavior, with execution explicitly pending rather than replaced by a stub.

Count necessary reads, writes, checks and checkpoint operations before setting limits. An impossible allowance is a runner-design defect. Cooperative agent budgets do not replace outer process deadlines and owned-process cleanup. After a timeout, preserve partial source and failure evidence, inspect process state and choose a targeted continuation with a recorded budget or scope change.

Prompted file ownership is advisory. After a scope violation, narrow actual tool permissions/editable roots and compare before/after manifests instead of repeating the same reminder. A file-only author needs an authorized coordinator to execute checks. Tool selection, path enforcement and whole-host confinement are distinct claims.

Fit writes to the measured tool/response envelope. A truncated tool response does not establish that a file was written. Inspect the target, preserve partial content and continue with smaller parseable edits. Do not turn one model's observed limit into a universal chunk size or call ceiling.

Close with written files, actual checks, failures and the next concrete operation. Reuse an intact accepted checkpoint instead of repeating expensive accepted stages to repair a summary or report collision.

## Attribute outcomes and promote lessons

Distinguish model-authored implementation/repairs from coordinator-created harnesses, corrected fixtures, build assembly and visual review. A coordinator fallback can produce a usable package without establishing autonomous model success. Accept the game through actual player journeys and exact-package evidence, with physical-device or human gates still explicit.

Refine the narrowest instruction from a reproducible failure. Keep private hosts, credentials and trial-specific settings in project receipts. Test a changed lesson on an independent task before claiming broader reliability. Preserve failed attempts and source identities; a successful response or changed skill file is not a passed game pipeline.
