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
