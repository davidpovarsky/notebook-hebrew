# Hosted consumer validation

`prepare-host.py` creates a new Xcode validation project for the existing
Notebook native consumer test. It copies these **unchanged original** files
from anytype-swift `e16c4ddffa7b6e594e50a2296b36556398c902c3`:

- `NativeApp/TestHost/AnyNativeTestHostApp.swift`
- `NativeApp/TestHost/NativeTestHost.entitlements`
- `NativeApp/Info.plist`

The host stays empty and does not start a second runtime. Its original Keychain
entitlements, Swift 6/Cxx unit-test configuration, bundle loader and runpaths
remain in use. The generated project changes only the isolated host identities
and the local consumer package bindings. No producer project, product entry
point or runtime is rewritten.

The preparer requires explicit absolute source roots and exact Notebook,
Unified Documents and TorahInspectorKit Git revisions. It compares each used
manifest, the test source and the copied host files against their selected
Git objects. It refuses an existing output directory. `PREPARED.json` records
the exact source hashes and environment; its status is
`SOURCE_ONLY_NOT_BUILT`.

The generated host also links the original dynamic NotebookKit product.
Its resource phase uses unchanged `Config/notebookkit-resources.sh` and the
original privacy manifest from the selected Notebook Git revision. Xcode's
generated App Intents metadata and the original NotebookKit/SwiftMath bundles
are finalized by that original script **before** the framework's
`CodeSignOnCopy` embedding phase, matching the existing native host projects.
The empty anytype host source and original Keychain entitlements remain intact.
The copied support files and phase identity are explicit prepared inputs.

The current prepared source uses Notebook
`98d52e3c95e81324c96666a7741aaaa5119a4a93`, including NotebookKit tree
`86b8af429c191f1e3ea95784f1a6a5b2fd6e35cf`, original anytype `e16c4d`
and original TorahInspectorKit `fc4b0aca347e6ad9f9172231b3f06d0fba184fea`.
The hosted test blob `5208ceb2302b7d9dfa19101bb7207084b8640c9b` is identical
to the reviewed Notebook consumer in `b9d4a08e`.

## Python runtime for the original application installer

The original Hanlin `Scripts/SDK/native_artifacts.py` uses
`hashlib.file_digest`, which requires **Python 3.11 or newer**. Use the same
supported interpreter for both the unchanged application-v1 producer and its
separate `--check`. Do not patch the original helper to support an older
runtime.

The existing Mac runtime was verified as **Python 3.12.16** at
`/opt/homebrew/opt/python@3.12/bin/python3.12`. The Mac's Xcode
`/usr/bin/python3` is Python 3.9.6 and the actual first installation attempt
failed at `hashlib.file_digest`. That failed attempt remains in the evidence.
For the private Mac source paths, the original installation command is:

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 \
  /Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/source-e16-02/Tools/Hanlin/prepare_sdk.py \
  --mode application-v1 \
  --source /Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/source-e16-02/Dependencies/Hanlin \
  --application-cache /Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/native-cache
```

Run the separate original check with the identical command plus `--check`
after the installer returns successfully. The owning controller provides private
temporary/cache directories, an explicit Developer directory, fresh resource
admission and physical process return. The supported Python runtime does not
change any original source, product selection or validation guard.

## Preparing an owned validation project

Run the preparer with the already verified original source roots:

```text
python3 prepare-host.py
  --notebook-root <absolute Notebook checkout>
  --notebook-revision <full exact Notebook commit>
  --unified-root <absolute original e16 checkout>
  --torah-root <absolute original fc4 checkout>
  --output <new private validation directory>
```

The one selected XCTest method is:

`NotebookUnifiedNativeHostTests/NotebookNativeManagedEditorHostedTests/testOriginalWorkspaceRevokesMountedEditorAndRetainsCommittedCreationAcrossReopen`

Before actual Apple work, the owning controller must separately verify the
original installed Hanlin application profile, original
`verified-unified-managed-complete-rich-v1` native artifact, physical source
inventory, available resources and exact build/test descriptor. Use the original
application-source producer/checker at the actual host path; the application
marker binds absolute paths and is not a relocation receipt.

The prepared environment uses only the original supported source-root and
artifact selectors. No additional capability flag, test skip, replacement
transport or producer schema is supplied. The selected complete-rich archive is
`ee7d4d9942dbd336d64fdab7056b0170297ad6a36b62895acc1219322dfdd76f`;
the prior source/artifact verification remains under
`../Verification/NativeCompleteRich/`.

## Current status

The original SDK73ff application installer and a separate unchanged
`application-v1 --check` **passed on GCP** after recovery of original Git
objects. Exact receipts and the full application inventory are preserved under
`../Verification/SDK73ff/Recovery02/`.

The original application-v1 installer and a separate unchanged --check also
**passed on Mac2** at the actual private source path. The new Mac application
marker is 8a16a7985ef0f5d99deb9190804fbd0dce4cbc8741db557c931728c4002edcc4
(27,519 entries, 16 products). Both phases have independent physical process
closure. The complete marker and 36 original receipts/source files are preserved
under ../Verification/SDK73ff/Mac03/, including their full hash index. This is
SDK73ff application-v1 evidence; it does not qualify the separate current
Notebook App SDK621 graph.

The generated Xcode project passed actual Apple plist parsing but remains source
preparation only. Apple compilation, module type checking, linking and execution
of the hosted test are still **NOT_RUN**. The original failed installation and rejected donor copies remain
documented separately; they were not converted into passing receipts.

## Separate consumer fixtures

The optional `--fixture source-inspection` selects the source-v1 identity
inspection scenario. `--fixture managed-assets` selects the real PNG/PDF
ordinary attachment export scenario documented in
[ManagedAssets/ACCEPTANCE.md](ManagedAssets/ACCEPTANCE.md). Each uses a new
output directory and the exact selected Notebook commit. Neither selection
changes the default frozen managed-editor input or its receipts. These newer
fixtures also remain source candidates until actual Apple compilation and
native execution are recorded.
