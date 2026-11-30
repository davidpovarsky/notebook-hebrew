# Native adapter component — 2026-11-30

The NotebookKit source is included in the actual package target. This is a narrow
adapter to the same native document API used by Pinkha, not a second store.
It intentionally does not replace the existing NoteDocument file editor or provide
authentication/runtime transport. Those app-level steps remain unimplemented.
Only existing top-level paragraphs can be edited with native conditional versions.
Unknown rich blocks and attachments are not rewritten. No whole document conversion,
creation from Notebook, offline merge, or inter-app runtime connection is proven.

Native Pinkha branch source: a3874d3fa8ae368761d5b4a3614dc3663490f470.
Native overlay: 7a8c2757fffd79218e2beb259673fc474f82ecfa.
The Go engine is not compiled: dependency setup stopped at disk capacity.
Existing encrypted documents are unchanged; do not enable real user data.

Reproduction from the repository root:
```
swiftc -swift-version 6 Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentClient.swift Experiments/ManagedDocuments/ManagedNotebookClientProbe.swift -o /tmp/managed-notebook-probe
/tmp/managed-notebook-probe
```

Scaleway Mac isolated compiler/fixture result:
```
compile exit 0
probe exit 0 PASS native path shape and verified Unicode paragraph readback (fixture)
PASS stale snapshot rejected before PATCH
PASS foreign root scope rejected
PASS ordinary encrypted root rejected
PASS unverified ACK not retried
PASS revoked fixture lease rejected
PASS unsupported rich block not overwritten
```

These are component tests against a fixture, not real Any or an app E2E run.
