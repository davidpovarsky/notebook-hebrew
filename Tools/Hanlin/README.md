# Notebook's original Hanlin SDK

The app and its MiniApps consumer use one original unified SDK. Prepare the
committed full20 profile with Python 3.11 or newer:

```bash
python3 Tools/Hanlin/prepare.py
python3 Tools/Hanlin/prepare.py --check
```

The wrapper invokes the unchanged original Hanlin installer with its original
lock, native-catalog, source and receipt checks. It installs into
`Vendor/HanlinSDK` and uses the project's ignored `.build/hanlin-native-cache`.
It does not write SDK source, invent a native artifact, or fabricate an
installation marker. `--check` is the original read-only check. An explicit
`--cache`, `--source-cache` or `--host-root` preserves the original installer's
supported input mechanism.

Both package manifests select the SDK in this order:

1. An explicit `NOTEBOOK_HANLIN_SDK_ROOT`.
2. The original `Dependencies/Hanlin` within an explicit
   `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT`.
3. The installed `Vendor/HanlinSDK` under this Notebook checkout.

For the default app installation, the original installed receipt must match
the committed revision and full product set. An absent or partial receipt is
rejected. Explicit validation SDK roots retain their original subset profile
support; those source-bound fixtures are separate from full-app acceptance.
Standalone MiniApps without an app SDK retain the original nested package
contract and its pinned `Vendor/Hanlin` source.

`ORIGINAL-INSTALLER.json` records the exact installer provenance. The full20
lock is adopted from the existing CurrentSDK621 work in commit
`d65345ab21232229688776b9c637460378a7e1b5`, without changing product selection.

## Current native catalog work

The original published catalog at revision621 differs from four dependency
inputs. The original producer run49130204942 has generated a new prepared
catalog matching all16 source inputs and all15 binary plus5 support archives.
The whole producer failed during its application compilation, after native
export succeeded. That application failure must be fixed and the full original
gate must succeed before the unchanged publisher/readback can adopt a catalog
successor. Until then the
original installer correctly rejects the stale catalog. Source wiring and
prepared artifacts are not Apple compilation, runtime or full-app acceptance.

## Complete app build entry

The normal Fastlane archive entry now runs `prepare-app.py` before signing or
archiving. The CI workflow supplies Python 3.12. Local builds can select an
already installed Python 3.11+ through `NOTEBOOK_HANLIN_PYTHON`.

```bash
python3 Tools/Hanlin/prepare-app.py
python3 Tools/Hanlin/prepare-app.py --check
```

This app entry follows the same explicit SDK-root precedence as both Swift
manifests. An explicit SDK root is checked read-only by the unchanged original
installer against Notebook's full20 lock; it is never overwritten. Without an
explicit root, the original installer prepares and checks `Vendor/HanlinSDK`.
A cold app checkout then initializes only the original UnifiedDocuments Git
submodule and verifies its exact committed revision and clean source. Existing
changes or a different checked-out revision are preserved and reported.
Explicit document roots retain their existing original package contract.

The generic wrapper's `--destination` is passed directly to the original
installer. `prepare-app.py --check` does not install or initialize anything.
These checks do not qualify Apple compilation, native behavior or distribution.
The current catalog blocker described above still applies; the app build entry
does not bypass it.

The installer and its sibling native_artifacts.py are both copied byte-for-byte
from the same original SDK commit and verified before invocation. The sibling
is required by the original generated/native ownership checks. Python bytecode
output and Git optional index refresh are suppressed for app preparation checks.
