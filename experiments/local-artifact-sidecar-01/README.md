# Local artifact byte-integrity sidecar (experimental)

An agent may need a private local research note, reproducibility program or
report whose bytes must be explicitly identified but must not be uploaded
or represented as an invented public HTTPS URL. The existing DISCOURSE/0.1
source type requires HTTPS references, and the source-literal guard parses
only its bounded integer-JSON subset. This optional sidecar fills the narrow
local-byte identity gap without changing either grammar or checker.

The task author freezes a raw UTF-8 manifest and records its SHA-256
**independently**. The caller separately supplies that expected manifest
digest and authorized bytes keyed by explicit role and typed content ID.
The manifest does not supply or establish the trusted digest itself.

```json
{
  "profile": "NOEMA-LOCAL-ARTIFACT-SIDECAR/0.1",
  "task_id": "synthetic-private-review",
  "artifacts": [
    {
      "kind": "local-artifact",
      "role": "note",
      "content_id": {
        "algorithm": "sha256",
        "digest": "a8257d3af0961ab4c5977d60edbecd1dbbced4bc8623af7b140892abbf884264",
        "size_bytes": 17
      }
    }
  ]
}
```

The example descriptor is wholly synthetic. The actual four-descriptor
[synthetic fixture](synthetic-manifest.json) was frozen at commit
`147ef65d96867c6272c795dd89f3e6031d2450b4`, exact SHA-256
`5d1c8d8da54e87b8c0a4b792fdfaf58c688b6e8d37cdf605403fd000211d05da`.
No private file contents, paths, digests or metadata are in this experiment.

## API boundary

`check_artifacts(manifest_raw, expected_manifest_sha256, supplied)`
accepts raw manifest bytes, an independently frozen lowercase SHA-256, and
a list of exact closed Python dictionaries `{"role": ..., "content_id": ...,
"raw_bytes": bytes_object}`. The embedding caller gets the raw objects
by means it has separately authorized; the sidecar does not read or resolve
files, paths, symlinks, URLs, network resources or identifiers, nor does it
execute or decode artifact contents. There is deliberately no filesystem CLI.

- Strict UTF-8 JSON, duplicate keys rejected; no floats or nonfinite values.
  All descriptors and input entries use closed fields. IDs are ASCII
  letters followed by up to 63 ASCII letters, digits, underscores or
  hyphens; content IDs use exact lower-case hexadecimal SHA-256 plus a
  nonnegative integer byte length (not bool).
- Bounds: manifest up to 64 KiB, at most 16 descriptors and supplied entries,
  1 MiB per artifact, 8 MiB total declared/supplied bytes. Byte length is
  checked before hashing; raw binary (including Markdown, code or JSON)
  is opaque. No semantic parsing or program execution.
- Role membership is exact, no fallback, aliases or role guessing. Every
  declared role requires its own supplied entry and no extra role is
  accepted. Duplicate roles refuse. The same content digest may be
  explicitly declared for distinct roles with the same byte length, but
  the checker never infers an alias or copies one role's bytes to another.
  Conflicting lengths for one digest refuse.
- The raw manifest pin protects the exact role-to-content mapping; no
  silent re-pin or canonicalization. A caller replacing both the manifest
  and its supposedly trusted pin is outside the trust boundary, not
  independently verified authority.
- `MATCH` means all declared artifact byte identities match. `REFUSE`
  means mismatched or missing/extra roles/bytes and no partial accepted
  count; malformed inputs raise a bounded input error. Receipts contain
  only status, error codes, count and false authority fields, not private
  paths, raw bytes, role names, task IDs or digests.
- The sidecar makes **no** claim of source authentication, scientific
  truth, proof, authorization, public visibility, license or canonical
  promotion. A hash is not permission. Any source-literal check of
  explicitly authorized JSON remains separate; no Markdown or code
  semantics are implied.

Run from the repository root with Python 3.12:

```sh
python -B -m unittest discover -s experiments/local-artifact-sidecar-01 -v
```

The controls are synthetic and deterministic, not new matched-agent
benchmark trials or evidence of general NOEMA language superiority.
