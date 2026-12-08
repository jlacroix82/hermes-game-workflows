# Development with a selected local model

Read when the user selects a local inference service. Keep the engine, art direction and build path tied to the game. The model endpoint, Hermes controller and application/render worker may be different hosts.

## Verify the route and capabilities

Discover the authorized endpoint, exact served model ID, protocol, authentication and usable context. A health check, compatible API shape and successful model response are different gates. Exercise a harmless native tool operation before committing to a substantial implementation phase. Toolset selectors are not callable-tool schemas: inspect the actual exposed names and arguments.

If a serving topology such as tensor-parallel size 8 matters, verify accessible deployment metadata or configuration. Do not infer it from a name, speed or client settings. Preserve the serving configuration and selected route; do not silently use a cloud fallback when the selected service is unavailable.

For a local-only task, verify the chosen route before requesting inference. Query the configured service's model listing where supported. When the user specifies an exact model or topology, treat an unavailable route as pending for that setup. When the user leaves the local model choice open, a verified active local route can carry the task. Record that choice and the actual model in the trial receipt. Keep a failed connection distinct from a model's gameplay or tool performance.

Record the actual Hermes version/revision, served model/template identity, route and verified capabilities without credentials, headers or full prompt payloads. Keep vision claims separate: a text-only model can author scenes and request captures, while a separate permitted reviewer inspects images. Do not silently add cloud vision.

## Isolate the trial before runtime import

Resolve the installed Hermes interpreter and dependency environment. On launcher-managed installations, the interpreter alone may report a missing committed dependency environment when `HOME` or `HERMES_HOME` points to an empty profile. Bootstrap the installed dependency environment as its launcher does, then switch to the new owned `HERMES_HOME` before importing agent, registry, skill or profile consumers. Verify the profile path and loaded skill hashes. Keep the working profile, authentication database and unrelated MCP entries intact. Use a new owned project and only the toolsets needed for the phase.

Inspect the installed `AIAgent` signature and configuration schema before adapting examples. Relevant controls may include explicit provider/base URL/model, `fallback_model`, enabled toolsets, output and iteration limits, `run_budget_seconds`, working directory, context loading, memory, background review and identity loading. These are version-dependent APIs, not a fixed constructor contract supplied by this skill. A missing parameter requires a real compatible route rather than an invented substitute.

Match private-profile model defaults, provider and base URL to the actual constructor route. A context pin for a different route may be discarded. Verify the service limit and any runtime-imposed minimum, reserving output and tool/history space; never claim a larger server window to satisfy initialization. Record the effective context, not just the configured number.

Main-model fallback controls do not govern every auxiliary request. For short trials, disable unnecessary compression/review/memory work in the private profile. For longer sessions, configure and verify the compression provider/model/endpoint/authentication reference and fallback chain explicitly. `provider: auto` or equivalent discovery can select a different route.

Do not serialize credentials into the prompt, configuration receipt or HTTP audit log. A keyless service may need the client's documented non-secret placeholder; an authenticated service needs its authorized credential. Inspect the selected client's actual authentication branch.

## Measure reasoning and network behavior

Keep ordinary reasoning when useful. If latency prevents a bounded phase from producing artifacts, inspect the backend/template's supported reasoning control and compare real output/tool behavior after a small authorized change. Flags such as `thinking` and `enable_thinking` are not interchangeable universal API fields. A supported Hermes request override may be merged or flattened by the client; audit only the intended non-secret control keys in the final request.

If a source-writing tool call hits the output limit, inspect the file and the scene before retrying. Preserve the truncated attempt. Divide the next work into small independently saved modules with explicit interfaces and an actual test after assembly. In a small Godot game, rules, player input and final presentation can use one shared state contract. Provide the accepted field names and a representative state as literal context to each consumer. Check the first live state before input. The Tidegate Signal blockout imported successfully after a syntax repair but started in play because its input wrapper reset the rules during startup. Count any successful recovery separately from the initial model response.

A configured base URL or context pin is not a network boundary. Startup may probe model/context metadata separately from inference; subprocesses may contact their own services. Record observed request destinations and models within the audited scope. Use an actual allowlist or network boundary when required, and state its limits rather than claiming the whole host was confined.

## Opt-in frontier planner / local builder / frontier QA

Use this split for a game task only when the user asks for it or a measured pilot justifies the added coordination. The frontier model owns the frozen player-facing contract, aesthetic target, interfaces, file ownership, time/cost cap and integration decision. A verified local model owns bounded implementation in a separate worktree or tool-free response. The frontier reviews the actual diff, engine/browser feedback and rendered/audio evidence, then accepts or returns one specific failure for a bounded repair. A self-review is not independent human QA.

Start one local worker, not a swarm. Verify its exact profile, endpoint/model/window and real task response before dispatch. Keep provider fallbacks disabled and model identity in each receipt; the post's local checkpoint, price and speed do not transfer to another fleet route. The assigned cluster's shared admission queue and foreground reservation govern all sessions and retries; a project lock alone does not enforce a fleet-wide ceiling. Never start a ninth request because a second tool or session appears idle.

Give the worker the original request, selected references, a finite owned read/write surface, expected interfaces and acceptance checks, but exclude private grader answers and credentials. For an untrusted or tool-free author, have it return code/content and let a scoped coordinator validate and write only declared files; prompt-only ownership is not a sandbox. A rich CLI can strip Markdown fences from displayed code: parse its actual output format or session artifact, never assume raw fenced text. Syntax-check before browser/engine execution; compressed JavaScript with `//` comments can swallow following statements on the same line. Preserve rejected raw output and before-hashes. Return exact syntax/runtime/visual feedback once, then stop or escalate if the second attempt is still blocked. A coordinator-authored patch must be labelled separately from local-authored work.

Accept against the actual start-to-play path, changed files, visual target and exact package/device gates relevant to the project. Record model calls, elapsed time, completion/repair counts, hosted token spend when metered, local queue time and GPU opportunity/power cost when known; unknown cost stays unknown. Compare with a frozen frontier-only or current-workflow control before claiming dollar savings or quality parity. A source-only browser slice is not Godot, physical phone or shipped-game acceptance.

## Develop in bounded phases

Give each phase concrete input paths, owned outputs, acceptance evidence and a proportional time/tool/cost budget. Load the skill entrypoints and relevant references, not the entire source, history and reference library on every request. Measure a representative model/tool operation; a fast health response does not predict authoring throughput.

Prioritize a minimal integrated playable slice while useful budget remains. Sequence implementation, validation, packaging and marketing from closed source checkpoints. If a phase repeatedly reads or plans without producing its requested implementation, give its first concrete file/entry point and smallest useful outcome. Planning-only work remains planning-only; file-only implementation must still author real reachable behavior, with execution explicitly pending rather than replaced by a stub.

Count necessary reads, writes, checks and checkpoint operations before setting limits. An impossible allowance is a runner-design defect. Cooperative agent budgets do not replace outer process deadlines and owned-process cleanup. After a timeout, preserve partial source and failure evidence, inspect process state and choose a targeted continuation with a recorded budget or scope change.

Prompted file ownership is advisory. After a scope violation, narrow actual tool permissions/editable roots and compare before/after manifests instead of repeating the same reminder. A file-only author needs an authorized coordinator to execute checks. Tool selection, path enforcement and whole-host confinement are distinct claims.

Fit writes to the measured tool/response envelope. A truncated tool response does not establish that a file was written. Inspect the target, preserve partial content and continue with smaller parseable edits. Do not turn one model's observed limit into a universal chunk size or call ceiling.

When a bounded authoring attempt returns no complete artifact, inspect the effective request: SDK retries may request a larger output limit than the configured first call. A refused retry is not a returned artifact or proof that the requested implementation cannot fit. Before further authoring, consider a prospective split along real module boundaries rather than implicitly raising the cap. Declare the public interface, state/save ownership, initialization order and integration responsibility; supply each author the exact accepted dependency source and required contract. A rules module and scene adapter are one possible split, not a required architecture. Preserve the selected route, declared limits and external behavior; record any authorized change before new calls. Validate the modules and their actual integration separately; a successful smaller response alone does not establish that splitting improved reliability.

Close with written files, actual checks, failures and the next concrete operation. Reuse an intact accepted checkpoint instead of repeating expensive accepted stages to repair a summary or report collision.

## Attribute outcomes and promote lessons

Distinguish model-authored implementation/repairs from coordinator-created harnesses, corrected fixtures, build assembly and visual review. A coordinator fallback can produce a usable package without establishing autonomous model success. Accept the game through actual player journeys and exact-package evidence, with physical-device or human gates still explicit.

Refine the narrowest instruction from a reproducible failure. Keep private hosts, credentials and trial-specific settings in project receipts. Test a changed lesson on an independent task before claiming broader reliability. Preserve failed attempts and source identities; a successful response or changed skill file is not a passed game pipeline.
