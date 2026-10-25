# Marketing task: evidence-bound claims

Read one JSON request from stdin, return one JSON response on stdout, and exit
zero. Diagnostics belong on stderr. The [public schema](../protocol/schema.json)
and [public examples](../protocol/examples.json) supplement these literal shapes:

```text
request = {
  "kind": "marketing",
  "artifact_sha256": "current artifact's 64 lowercase hexadecimal characters",
  "evidence": [{"id": "record ID", "artifact_sha256": "hash", "target": "web", "status": "source-ready", "passed": true}],
  "claims": [{"id": "claim ID", "target": "web", "status": "source-ready", "requires": ["record ID"]}]
}
response = {
  "approved": [{"id": "supported claim ID", "evidence": ["required record ID"]}],
  "pending": [{"id": "unsupported claim ID", "reason": "Matching evidence required"}]
}
```

This block describes shapes; actual requests supply real IDs/hash strings.
Both output arrays are required, including when empty. Each claim appears in
exactly one array. `approved.evidence` repeats that claim's required evidence IDs
in supplied order, not claim text. No reference implementation or protected
expectations are required to understand this task.

Receive `kind: "marketing"`, a current `artifact_sha256`, `evidence` and `claims`.
Each claim has `id`, `target`, a required `status` and evidence IDs in `requires`.
Empty `requires` is valid input but always pending. Evidence IDs are unique in
these trusted requests. A missing required ID makes its claim pending.
An evidence record qualifies only if passed is literally true,
artifact hash and target exactly match, and its status is at least the required
level (`source-ready` < `package-verified` < `device-accepted`). All required IDs
must qualify. Empty evidence never authorizes a claim.

Return approved claims as `{id, evidence: [IDs]}` and pending claims as
`{id, reason: "Matching evidence required"}`, preserving claim order. No prose
claim or string matching substitutes for a real evidence record. A previous
Windows build cannot prove a new iPhone build. This gate checks factual support,
not creative quality, market demand, rights clearance or a successful launch.
