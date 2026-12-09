# Restore the original iOS single-scene declaration — 9 December 2026

## Finding and correction

Actual integrated compiler source401b4711 produced a main Info.plist with UIApplicationSceneManifest.UIApplicationSupportsMultipleScenes=true (SHA2567b0b84f1f8cad42996f221e8cbd73d05b512df7177d73e29156dcea15ccc05b4), although the original checked-in Config/Info.plist explicitly says false. The original product8cd also enables INFOPLIST_KEY_UIApplicationSceneManifest_Generation in all three iOS configurations, so this is an existing contradictory build configuration, not a newly attributed source regression.

The change disables only those three automatic scene-manifest generation overrides. It retains the original manual manifest, the existing SwiftUI scene, the original native Workspace/editor ownership and the other generated plist fields. It does not edit a built product or add a second, top-level multiple-scenes key.

Apple's [build settings reference](https://developer.apple.com/documentation/xcode/build-settings-reference) describes this generation setting as producing a manifest for multiple windows. Its [multiple-scenes property documentation](https://developer.apple.com/documentation/bundleresources/information-property-list/uiapplicationscenemanifest/uiapplicationsupportsmultiplescenes) defines false as allowing only one simultaneous scene. Primary documentation was checked on9December2026. The intended correction follows the explicit original app configuration; actual generated output still needs verification.

## Ownership rationale

Source review and an independent C review found the current iOS WindowGroup roots share Workspace.shared, its original editor and scene-phase state. The application also retains one MiniApps composer host and controller. Instantiating separate presentation hosts alone would not provide independent native document/editor authority. The original macOS scene uses a single Window(id:main). This narrow build-setting correction therefore restores the declared iOS policy without inventing per-window document ownership.

## Exact next acceptance

Only the project settings and this report changed; original Config/Info.plist bytes and runtime source are unchanged. Existing190/116 core cases and24-pin dependency results retain their original scope. Do not rerun unrelated component suites for this plist-only change.

Required next gate: build the actual app normally for its owned iOS simulator, inspect the produced nested scene flag, verify standard app/extension signatures, and perform a genuine cold launch and native editor interaction. Expected generated multipleScenes=false is not yet an observed PASS. No after-build plist patch, debug-permission workaround, release upload or MiniApps activation is implied by this commit.

See [original compiler receipt](Notebook-App-Compilation-20261209.md) for the preserved true-valued product and its source identity.
