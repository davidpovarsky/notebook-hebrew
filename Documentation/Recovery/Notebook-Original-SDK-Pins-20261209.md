# Original shared SDK source pin — 9 December 2026

Notebook now records the original shared repository as `Vendor/UnifiedDocuments`,
a Git submodule at `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` from
[davidpovarsky/anytype-swift](https://github.com/davidpovarsky/anytype-swift/tree/b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599).
Its exact original tree is `d3ce20f797297bdcded635efc09e25baae0735b6`.
No original SDK source, manifest, contract or upstream branch was modified.

## Reproducible package composition

The previous NotebookTorahIntegration and NotebookUnifiedDocuments manifests
required an externally supplied absolute checkout path. That remains supported:
an explicitly set `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` takes precedence, and an
invalid override still fails. Without an override, both consumers locate this
pinned original submodule relative to their own manifest. Missing real original
modules fail with an initialization instruction; there is no fallback SDK or
copied implementation.

Initialize the recorded submodules with the normal Git workflow. A source-only
checkout may materialize the original modules sparsely, but must include every
transitive local package and retain original relative symlinks. Root's isolated
source checkout includes PinkhaKit, PinkhaSharedTorah, UnifiedDocumentsSDK,
PinkhaAnyEngine, PinkhaAnyHost and PinkhaAnyIntegration. The Gitlink identifies
the original repository commit, not the earlier 135-file Torah validation export.
Exact native job input manifests still govern which bytes a particular job used.

| Dependency | Original immutable source |
| --- | --- |
| Shared SDK and provider packages | anytype-swift b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599 |
| TorahInspectorKit | fc4b0aca347e6ad9f9172231b3f06d0fba184fea |
| Default original Maktabah provider | a2a44d34d312fa2eb229a6b4e003ed88b068faad |
| Hanlin, independently retained | 4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0 |

## Runtime and evidence boundaries

A source pin does not enroll a document, open a shared database, add an App Group,
provide a native corpus artifact, create a Hanlin conversation, or establish
authority to write a shared document. The original SDK's contract 0.1.6,
operation lifetime, CAS, uncertain-write handling and explicit enrollment remain
with their original owners. No `PINKHA_*` fixture activation is introduced.

The previously accepted original SDK/Notebook 21-case cohort remains bound to
its exact recorded source and dependency graph. The new manifest default is a
source-composition change and awaits actual resolution/build at the application
owner's next frozen candidate. The existing 24-pin application lock is retained
as the prior receipt until the real resolver produces the new graph. No lockfile
is synthesized. Shared writable activation and three-app acceptance remain open.
