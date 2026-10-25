# Security policy

This repository can guide an agent and contains optional tools that interact with local files, subprocesses or application bridges. Treat downloaded skills, project instructions, external content, models and MCP servers as inputs that need an appropriate trust boundary.

## Reporting a vulnerability

Do not put exploit details, credentials, private game data or identifying logs in a public issue.

The candidate does not yet have a configured public repository or confidential reporting address. Before public release, the maintainer must enable GitHub private vulnerability reporting or publish a verified confidential contact here.

Once private reporting is enabled, use the repository's **Security → Report a vulnerability** route. If it is unavailable, open a minimal issue asking for a confidential security contact and omit the vulnerable path, reproduction and exploit details. See [GitHub's coordinated-disclosure guidance](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/about-coordinated-disclosure-of-security-vulnerabilities).

A useful confidential report identifies the affected version/commit, prerequisites, impact, a minimal reproduction and a suggested containment if known. Sanitize evidence. Do not test against other people's projects, accounts, infrastructure or player data without authorization.

## Scope and current support

The current toolkit is an alpha candidate. There is no guaranteed security-response time, bug bounty, penetration-test certification or supported long-term release branch. Report suspected issues in the latest candidate; maintainers must assess earlier affected versions rather than assuming only the newest one matters.

Important areas include path traversal, archive handling, destructive file writes, symlink escapes, subprocess injection, secret exposure, untrusted promotion evidence and candidate changes that bypass budgets or permissions.

## Safe operation

- Inspect installation plans and candidate diffs. Keep accepted skills and recovery copies separate from writable experiments.
- Use isolated game saves, application profiles, staging directories and least-privilege worker access.
- Keep signing keys, service-account credentials, symbol-upload tokens and publication credentials outside skill files, archives and model transcripts.
- Do not expose an unauthenticated application bridge to a network. A client timeout is not proof that work in the application stopped.
- Honor engine execution policy, suspension markers and explicit store/publication permissions. A skill cannot authorize itself.

Content checks and finite tests reduce known risks; they do not prove that arbitrary commands, models, plugins or generated game code are safe. Security-sensitive changes need threat-focused review and relevant negative tests.
