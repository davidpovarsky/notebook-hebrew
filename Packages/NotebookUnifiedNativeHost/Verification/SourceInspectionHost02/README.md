# Source inspection host preparation — 2026-12-13

Status: SOURCE_ONLY_NOT_BUILT. Apple typecheck, build-for-testing, hosted XCTest, account/keychain/App Group execution, signature/resource admission, and native acceptance remain NOT_RUN.

The original prepare-host.py from Notebook 252e06764c65f78b761f97d2e71c70cfa0bc17b1 generated this separate host at 18:00:31.558–18:00:32.070 UTC, exit 0. Its source-only PREPARED.json is copied byte-for-byte with every generated file. The original source inputs are Anytype e16c4ddffa7b6e594e50a2296b36556398c902c3 and TorahInspectorKit fc4b0aca347e6ad9f9172231b3f06d0fba184fea.

The selected native case is:

NotebookUnifiedNativeHostTests/NotebookNativeSourceInspectionHostedTests/testOriginalSourceInspectionRetainsCommittedIdentityAfterChildRevocation

The host retains the original AnyNativeTestHostApp, Info.plist, entitlements, verified-unified-managed-complete-rich-v1 artifact profile, C++ interoperability, NotebookKit dynamic framework, original resource-finalization script fa8b698d3df63e2a63b871c5634fcc79e74e87730d6f2ff70e736ff6a7042971, and privacy manifest. PREPARED's resource-before-embed field describes generated build wiring; the resource phase and signing have not executed.

## Preserved first failure

Attempt 01 failed before creating a host because this private sparse checkout had not materialized Packages/NotebookKit/Package.swift. Its raw provider record is retained. The correction added the existing NotebookKit and NotesSyncKit paths to this private sparse checkout and verified their bytes against Git. No helper, source requirement, dependency pin, or build guard was changed. Attempt 02 then used a new output path and the same original preparation command.

The earlier managed-editor host and frozen Notebook98d52e3c95e81324c96666a7741aaaa5119a4a93 fixture remain separate and unchanged. This preparation does not repair or qualify the SDK73ff/current full20 dependency graph, and does not authorize shared writes.

## Reproduction

Use prepare-host.py at source252, an original verified e16 checkout with its unchanged native artifact descriptor, and the original fc4 Torah source. Python 3.11+ is required by the original native_artifacts helper when subsequently preparing/checking its SDK; no compatibility patch is used.

```sh
python3 Packages/NotebookUnifiedNativeHost/Validation/prepare-host.py \
  --notebook-root /path/to/notebook252 \
  --notebook-revision 252e06764c65f78b761f97d2e71c70cfa0bc17b1 \
  --unified-root /path/to/original-e16 \
  --torah-root /path/to/original-fc4 \
  --output /new/private/source-inspection-host \
  --fixture source-inspection
```

Generated project paths in this capture describe the actual GCP source inputs. Regenerate through the original helper for an Apple-host source location; do not rewrite or relocate an application-v1 SDK marker. A subsequent original SDK check and coherent dependency graph, real build, signature/resource admission and hosted XCTest are still required.
