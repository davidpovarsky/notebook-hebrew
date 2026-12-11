# Original Hanlin composition contract

This host composes the existing Notebook MiniApps extension and original Torah Sheet with `NotebookHanlinWorkspace`. It keeps `NoteDocument` and the existing insertion checks authoritative. The two consumers must select the same original unified HanlinSDK. Standalone MiniApps users retain their original nested-package contract.

## Reproducible original SDK selection

`HanlinSDK.lock.json` is the exact ten-product input already accepted by the original Hanlin installer. It selects SDK revision `26c0541c1504760f64ffed58d8a1dbc3bff033ef` for isolated compatibility. Use the original installer and sibling scripts from tooling commit `6315f47e8c49c544e35c591d1b8a98a9257cd377`; the installer SHA256 is `5af797117070e63f31e8e7bca8b451d2f7e0f902e0775b31d160060cd5125301`.

Run that unchanged installer with the Notebook checkout as `--host-root`, this file as `--lock`, and an owned `--destination` such as `Vendor/HanlinSDK`, then run its original `--check`. Set `NOTEBOOK_HANLIN_SDK_ROOT` to that absolute installed destination for both package resolution and compilation. The original installer is the authority for generated Package.swift, target ownership, resources and its installation receipt; no generated SDK source is maintained here.

The Torah provider remains original Unified Documents revision `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` and TorahInspectorKit `fc4b0aca347e6ad9f9172231b3f06d0fba184fea`. Initialize the pinned `Vendor/UnifiedDocuments`, or set `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` to its verified original checkout containing PinkhaKit and PinkhaSharedTorah. Do not set an unrelated annotation-component or alternate corpus root.

The existing `Vendor/Hanlin` gitlink is unchanged. Selecting this separate explicit SDK for compatibility does not update that product gitlink. The accepted native4 five-product installation is a separate preserved profile.

## Exact consumer boundary

When the explicit SDK root is selected, MiniApps uses its five original products from that single package. Any explicit bridge/presentation override must identify the matching original nested directory in the same checkout. Conflicting roots and an invalid explicit SDK refuse manifest evaluation. Six actual SwiftPM declaration cases verified these contracts, preserving both installations.

This profile does not expose HanlinApplication, invent an authenticated principal, install a shared-conversation factory, or connect a live gateway. The original integration continues to report unavailable capabilities truthfully until the canonical producer installation supplies them. Full original iOS AI rendering requires its original additional product and complete producer contract.

## Resolution and acceptance state

The original resolver generated the app's twenty-pin Package.resolved from the ten-product graph. Nineteen retained pins are byte-identical to the earlier app lock. Streaming Markdown alone changes from `104aebfa14f30c6e516fff446e39d4e9d5ebd04b` to the exact revision required by SDK26c, `a5b5448cbc375089618cf7d465c456501c759481`. Seven unselected legacy dependencies were removed by the resolver, with no new pins.

Original union installation/check and all six selector cases passed; source reviews accepted the App/PBX and selector. Public proof: `417a292ae6e8af23d835c40098a75e070b7ef053` on the native-recovery evidence branch. The first combined app resolver reached its finite deadline after writing this lock and retrieving the official SwiftSyntax prebuilt. Its terminal result remains failed; full successful resolution and the actual app build are still required. No combined-app, live-gateway or authenticated shared-conversation acceptance is claimed by this source candidate.
