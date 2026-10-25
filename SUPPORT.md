# Support

Start with the [quickstart](README.md), [coverage](docs/coverage.md) and the relevant skill. This candidate is not a commercial support contract and does not promise response times.

When the public repository is configured, use an issue for a reproducible defect or capability request. Do not report vulnerabilities publicly; follow [SECURITY.md](SECURITY.md). The current candidate has no public support address, chat server or private-reporting channel to advertise.

## What to include

- Toolkit and skill versions, operating system, Python and Hermes version/profile type.
- The command or requested task, expected result and observed result.
- Whether it was an offline check, model run, engine run, exported package or real device/store check.
- A small sanitized reproduction and the relevant receipt/error excerpt.
- Any coordinator repair, changed fixture, retry or environment limitation.

For model work, include the actual model/route, usable context and tool capability without disclosing API keys or private endpoint credentials. For application work, identify controller, worker, tool versions and artifacts. For a regression, include the last known-good version and the first failing one if known.

Do not upload whole proprietary game folders, player saves, signing files, raw account reports or full conversation histories. A synthetic example is usually more useful and safer.

## Useful first checks

Run `game-workflows doctor` and `game-workflows validate` in the isolated environment. Read the actual failure before reinstalling anything. Confirm the intended Hermes profile and skill discovery; duplicate skill names or a stale session can mask the installed version.

Retain installation receipts and backups. Use the documented rollback command rather than deleting profile folders. An accepted source check does not mean an existing exported game includes that change; inspect artifact identity before reporting a package regression.

For third-party engines, stores, SDKs, models or MCP bridges, this repository can help isolate a reproduction. It cannot grant provider access, approve store submissions or guarantee upstream fixes.
