# Design sources and decisions

Checked 25 October 2026. These are primary sources informing the repository's design; their external capabilities and requirements can change. The procedures here are independently written and do not copy upstream implementation or imply endorsement.

| Source | What it establishes | Decision here |
|---|---|---|
| [GitHub community profiles](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories) | GitHub surfaces standard community files and valid issue templates to contributors. | Provide useful support/contribution/security documents, with working routes before public launch; a checklist score is not project quality. |
| [GitHub coordinated disclosure](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/about-coordinated-disclosure-of-security-vulnerabilities) | Vulnerability disclosure can use private advisories or a maintainer's confidential channel; a public contact request must omit exploit details. | Never invent a security address or advertise an unconfigured private channel. Keep sensitive reports out of ordinary issues. |
| [Hermes skills documentation](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/skills.md) | Skills use progressive references; native discovery and write behavior depend on the installed Hermes version and configuration. External skill directories are not inherently read-only. | Ship ordinary skill folders, preserve host configuration, test discovery and separate candidate evaluation from installation. Use filesystem permissions or isolated profiles for protected baselines. |
| [Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent) | The upstream agent supplies the runtime and tools; this project is a downstream workflow collection. | Document actual runtime/model versions and avoid presenting this repository as an official Hermes distribution. |
| [Nous Research self-evolution](https://github.com/NousResearch/hermes-agent-self-evolution) | Its published design evaluates candidate skill changes with execution traces and constraints. At this check, its README distinguishes implemented skill evolution from planned broader evolution stages. | Use bounded candidates and explicit acceptance evidence. Do not claim upstream planned tools/system/code/continuous stages are already provided here. |

## Synthesis

Experience becomes useful when another developer can reproduce a failure, test a narrow correction and recover from a worse candidate. A model's confidence, a longer skill file or a successful self-review is weak evidence on its own. The evaluation and evolution contracts therefore keep independent cases, immutable attempts, negative results and artifact identity central.

A general game workflow also needs human judgment: test results cannot establish enjoyable pacing, appropriate art direction, accessible interaction or accurate marketing. Those remain explicit review gates tied to actual media and player journeys.

## Updating this research

For each substantive external change, record the source, date, exact affected behavior and a small reproduction. Update the relevant guide and evaluation together. If a source contradicts an old lesson, preserve why the decision changed rather than silently treating the older result as current. Research alone does not authorize installations, account changes, submissions or publication.
