# Restore the original iOS single-scene declaration — 9 December 2026

## Finding and correction

Actual integrated compiler source401b4711 produced a main Info.plist with UIApplicationSceneManifest.UIApplicationSupportsMultipleScenes=true (SHA2567b0b84f1f8cad42996f221e8cbd73d05b512df7177d73e29156dcea15ccc05b4), although the original checked-in Config/Info.plist explicitly says false. The original product8cd also enables INFOPLIST_KEY_UIApplicationSceneManifest_Generation in all three iOS configurations, so this is an existing contradictory build configuration, not a newly attributed source regression.

The change disables only those three automatic scene-manifest generation overrides. It retains the original manual manifest, the existing SwiftUI scene, the original native Workspace/editor ownership and the other generated plist fields. It does not edit a built product or add a second, top-level multiple-scenes key.

Apple's [build settings reference](https://developer.apple.com/documentation/xcode/build-settings-reference) describes this generation setting as producing a manifest for multiple windows. Its [multiple-scenes property documentation](https://developer.apple.com/documentation/bundleresources/information-property-list/uiapplicationscenemanifest/uiapplicationsupportsmultiplescenes) defines false as allowing only one simultaneous scene. Primary documentation was checked on9December2026. The intended correction follows the explicit original app configuration; subsequent actual generated-output verification is recorded below.

## Ownership rationale

Source review and an independent C review found the current iOS WindowGroup roots share Workspace.shared, its original editor and scene-phase state. The application also retains one MiniApps composer host and controller. Instantiating separate presentation hosts alone would not provide independent native document/editor authority. The original macOS scene uses a single Window(id:main). This narrow build-setting correction therefore restores the declared iOS policy without inventing per-window document ownership.

## Initial acceptance plan

Only the project settings and this report changed; original Config/Info.plist bytes and runtime source are unchanged. Existing190/116 core cases and24-pin dependency results retain their original scope. Do not rerun unrelated component suites for this plist-only change.

Required next gate: build the actual app normally for its owned iOS simulator, inspect the produced nested scene flag, verify standard app/extension signatures, and perform a genuine cold launch and native editor interaction. At that initial source checkpoint, the expected generated multipleScenes=false was not yet an observed PASS. No after-build plist patch, debug-permission workaround, release upload or MiniApps activation is implied by this commit.

See [original compiler receipt](Notebook-App-Compilation-20261209.md) for the preserved true-valued product and its source identity.

## Actual signed Simulator build result

The frozen candidate `7328a6bbdf68f8aa1bfc27bf30994381cda4b1dd`, original
Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`, genuinely compiled under
Xcode 27.2 (27B52), arm64 iOS Simulator, through the original managed build
workflow. Raw build exit was0 after101.677 seconds. Normal Xcode simulator
signing remained enabled; the main app and all four original extensions passed
strict signature verification, followed by a successful deep bundle verification.

The actual generated nested
`UIApplicationSceneManifest.UIApplicationSupportsMultipleScenes` is **false**.
No after-build plist mutation or extra top-level key was used. The generated
Info.plist SHA-256 is
`bc3f3bbfc71c6e2ca1bee499f11c51c71d90c9f2e8cadb86e4ee6bbd66d94821`.
The executable is arm64, SHA-256
`b3b8cf6a2ba353930d620770df9989c6108aaa989dc4522f54d4df13ef392ddd`.
The437-file signed product was independently retained before future cache reuse.

All recorded2,772 source inputs remained unchanged. The actual24 checkout
revisions are clean and equal the admitted application lock, whose exact bytes
remain819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f.
Root independently verified all nine mirrored files/hashes, the actual build
success marker, nested plist value and eleven signature inspection results.
[Raw compact receipts](Evidence/Notebook-Single-Scene-20261209/RUN.json) and
[independent readback](Evidence/Notebook-Single-Scene-20261209/ROOT-READBACK.json)
retain the exact command, source, signatures and scope. Full compiler log SHA-256:
`c705e9fa0e5270b7988b39d39849864f71e66d6b3a24d746e5040376472b8228`.

This passes compilation, normal simulator signature and scene-configuration
gates only. A genuine Notebook cold launch/editor interaction is still required;
the independent Mac1 simulator host diagnostic did not reach an application UI.
No physical-device, shared-store, MiniApps runtime or distribution acceptance is
implied. Version/build1.5.2/2026120702 are retained fixture metadata, not a new
upload. The later Torah app composition0aec7c4 has its own required new graph gate.


## Encrypted archive and fresh restore

The closed signed Simulator build/evidence packet was uploaded with the original
archive-object.py helper, then fetched into a new destination. Both operations
exited0; the actual fresh restore completed on9December2026 at02:51:58 UTC.
The portable container contains80,496,805 bytes, SHA-256
d80c7eb1ee893fd8e6380cc2511968006b5d0a322cd79f112aa5f3fabe89b684.

All464 indexed payloads,437 signed app files, POSIX modes and the exact index
were verified after extraction. Metadata admission recorded no source extended
attributes, ACLs or symbolic links. Strict verification of the restored app and
four extensions, and deep app verification, all exited0. Root independently
checked the seven mirrored receipt/log hashes, actual helper return states,
matching source/remote/hash/length and all six restored signature outcomes.
The original packet, preserved signed product and original evidence remain
retained; no new runtime or distribution gate is implied by archival success.

Logical destination:
dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/fullapp-7328a6bb/notebook-7328a6bb-signed-simulator-build-only.tar.gz

[Archive and restore receipt](Evidence/Notebook-Single-Scene-20261209/Archive/RESULT.json)
SHA-25647c52b1db60d2805b6c9c1d7be29a0ef556059ab1d26c6e80868e758cf61e0ad
retains both actual commands and terminal outcomes.
