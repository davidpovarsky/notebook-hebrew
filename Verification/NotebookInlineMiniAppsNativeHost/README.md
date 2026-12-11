# Original Notebook inline authoring consumer qualification

This is the source-bound successor of the original UIKit host preparation at
Notebook `78da630de2c427bea39d2a54991235f74726fcd2` (prepare SHA-256
`46c56af159b1b8528a7cea5966f87c90884aa5f042069f683dcc76e9dfb6a92b`).
It retains the original app and test targets, original Composer host/parser/
serializer, TEST_HOST/BUNDLE_LOADER, LLDB, Automatic simulator signing, and
NotebookKit resource and CodeSignOnCopy framework embedding.

## Current immutable inputs

Notebook implementation and the whole original consumer fixture are from
`84a06cd1d44e75c6f48f0c16995b9842f663443f`. The fixture has fourteen methods:
the eleven retained controls plus three authoring ownership methods.
Its SHA-256 is
`74b9a706a670759b6aa4eb3dbbe2acf7e0c9e07e33a16bc56a2022c0415cf0e6`.

The exact raw Hanlin checkout is
`e56f8ef72f94cf532d12acf0b8f0256c279bad22`, tree
`add071786418a4d55d6ed8be11dc2d08c82b78a2`. Set
`NOTEBOOK_HANLIN_RAW_ROOT` to that real checkout before invoking the original
`prepare.py` entry. Its original Composer fixture and scripts must be present.
The generated input manifest records the two existing nested package environment
variables that resolve Notebook's packages to this same original checkout.
Leave `NOTEBOOK_HANLIN_SDK_ROOT` unset for this original raw-package route.

The generator changes verification metadata only. It does not change production
package manifests, the product's Vendor/SDK pin, implementation, test assertions,
runtime, storage, provider authority or document save behavior.

## New graph resolution and original native gates

The original historical consumer lock `819ab3a6...` had twenty-four pins
for raw Hanlin439. The current producer-only natural lock `47e5c7f4...`
has twenty pins. Neither is current consumer dependency acceptance. This
successor deliberately writes no synthetic or historical lock. The original
resolver must resolve the exact changed consumer graph once and preserve its
natural lock, complete checkout identities, clean state and any discrepancy.
Only that qualified receipt may bind the original strict BFT/native controllers.

Use the existing Mac storage plan/lease and original finite controller custody,
Xcode27.2, the whole `NotebookInlineMiniAppsNativeTests` target, and a genuinely
owned iOS27 simulator. Preserve original BFT900/resolve600 bounds, actual source
and dependency checks, TEST_HOST/BUNDLE_LOADER, all signature checks and the
unchanged generated xctestrun. Native acceptance requires fourteen actual method
passes with no failed, skipped, substituted or excluded assertion. Source
generation and successful compilation do not satisfy that gate.

The prior native runner SHA-256
`20db1182742aa30af57c68d74a562f1b436d83a3847282468dc7d601bf066e74`
has been restored byte-for-byte from the original retained file and authenticated
against its original archive index. Bind that original control before native
execution; do not substitute the different mounted14 target/ledger. No C11 or
current consumer14 pass is claimed.

## Scope

These controls cover original identity, opaque/profile preservation, staging
failure/retry, public presentation revocation and the captured authoring binding
across Undo/Redo, same-value replacement and close. They do not prove mounted
rich-editor interaction, real NoteDocument durable save, gallery/picker UX,
whole-app integration, two physical UIWindowScenes, shared writers, external
AI services or release acceptance. Those retain their own original gates.

## Preserve the current product math dependency

The current product lock 1aa0548b pins canonical SwiftMath 1.7.3
(fa8244ed). The local NotebookKit manifest permits later compatible versions,
so the first genuine consumer resolution selected 1.8.0 (cd11ac42). That
actual natural lock and its clean 23 checkouts remain preserved as an unaccepted
dependency variant. The original host now declares the existing product's
SwiftMath version through one standard exact-version package reference, without
changing package manifests, product linkage, implementation, or any test body.
The original resolver must still generate and verify the host's own natural
lock; neither the product lock nor the producer-only lock is copied into it.
