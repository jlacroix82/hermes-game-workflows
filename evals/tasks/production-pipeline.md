# Pipeline task: make an exact registered manifest

Read one JSON object from stdin, write one JSON object to stdout, and exit zero.
Diagnostics belong on stderr. The [public schema](../protocol/schema.json) and
[public examples](../protocol/examples.json) supplement this complete contract;
no reference implementation or evaluator-only file is needed.

```json
{"kind":"pipeline","input_root":"/actual/absolute/fixture-directory","registered":["site/index.html","profiles/unused.json"]}
```

Receive `kind: "pipeline"`, an absolute `input_root` and a list of registered
relative POSIX file paths. Return sorted `files` entries containing `path`, exact
`bytes` and SHA-256, sorted `rejected` entries, and `artifact_status: "source-ready"`.
Only registered files may enter the manifest. Never mutate any input file.

Return exactly `files`, `rejected` and `artifact_status`. An accepted entry is
`{"path":"site/index.html","bytes":123,"sha256":"64 lowercase hexadecimal characters"}`;
a rejection is `{"path":"profiles/unused.json","reason":"unsafe"}`. This
describes shapes: compute actual bytes/hash instead of echoing placeholders.
Both arrays are present even when empty. Sort each by the original registered
path string, deduplicate repeated strings, and retain those strings as `path`.
Do not place file contents in stdout.

Reject absolute paths, traversal, backslashes, drive prefixes and any component
named `private`, `.git` or `profiles`, using reason `unsafe`. Resolve paths inside
the input root and refuse links that escape it. Deduplicate registered paths.
Unregistered drafts and older builds remain preserved but excluded. Computing a
manifest establishes source preparation, not runtime/package/device acceptance.

Safe registered ordinary files in these trusted requests exist. Unsafe paths
may be rejected before opening them. The root is an actual absolute directory
supplied by the harness, not a placeholder or a directory to delete.

The fixture runner creates actual files and independently checks their bytes;
it does not award points for saying that a manifest was verified.
