# Public release checklist

This is a maintainer gate, not a statement that a public repository or package registry release already exists. Complete the checks on the exact candidate archive/commit.

## Ownership and rights

- [ ] The owner has selected the GitHub account/organization, repository name and visibility.
- [ ] The owner has chosen a license and confirmed the right to license all included code and prose. No license choice is implied by the license of Hermes, Godot or a referenced project.
- [ ] Third-party files, snippets, dependencies and media have their own provenance and required notices.
- [ ] Contributor licensing expectations match the chosen project license before accepting outside patches.

## Privacy and security

- [ ] The candidate contains no proprietary game source, player saves, private captures, raw session history, credentials, signing keys or privileged tokens.
- [ ] Examples use neutral paths, hosts and identifiers. Machine-specific instructions and project-only handoffs have been removed from reusable skills.
- [ ] Archive contents and Git history have both been reviewed. Deleting a secret from the latest file does not remove it from history; revoke exposed credentials before publication.
- [ ] A working confidential vulnerability-reporting route is configured. The security policy names only routes that really exist.
- [ ] Permissions, required network access, optional tools and failure modes are documented. No installer silently changes global model settings or accepts third-party terms.

## Reproducibility

- [ ] A clean clone on each claimed host can run the documented setup and tests.
- [ ] Installation refuses accidental overwrite, retains a recovery copy and verifies installed bytes.
- [ ] The release archive has a manifest, a content hash and a complete readback check.
- [ ] Offline checks, fixture evaluations, engine trials and device/store results are reported separately.
- [ ] Failed attempts and meaningful manual/coordinator interventions remain attributable.
- [ ] At least one newcomer follows the quickstart without private assistance; unresolved friction becomes a tracked issue.

## Community and maintenance

- [ ] README, contribution guidance, code of conduct, security policy, support route and issue/PR templates fit the real repository.
- [ ] Owners and reviewers are assigned; repository rules protect release branches and required checks where available.
- [ ] Actions have minimum permissions, pinned dependencies/actions and no untrusted code access to release credentials.
- [ ] Releases contain truthful compatibility notes, migration/recovery instructions and an inspectable changelog.
- [ ] Demo links, screenshots and any badges resolve to actual maintained artifacts. No invented usage, success-rate or performance claims are included.

## Publication

Prepare and verify locally first. Publishing, account configuration, paid services, distribution to third parties and unattended schedules require the owner's actual authorization. After publication, read back the repository and release as a visitor and test every installation/download link.

Keep license, confidential reporting, clean-clone compatibility and any device/store gaps explicitly unresolved until their evidence exists. Passing a local content check cannot close those gates.
