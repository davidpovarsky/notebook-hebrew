# Notebook release tooling

These scripts derive the version and build number from the exact checked-out
`Config/Shared.xcconfig`. Every stage requires the supplied full Git SHA to
match the checkout, and rejects modified tracked source files.

Use the existing Scaleway Mac signing environment as the normal m1 user.
Do not print environment values or move signing credentials. Each build has a
release root of its own, `~/builds/notebook-release-BUILD`, and
`NOTEBOOK_RELEASE_ROOT` must name it: there is no default. Copy
`required-entitlements`, `provisioning-appstore` and `ExportOptions.plist` from
the last build's folder, and check that the profiles are still valid.
Builds 2026122402 and 2026122601 were archived, signed and uploaded with short
shell scripts kept in those folders (`archive.sh`, `sign.sh`, then `altool`),
not with the scripts here.
Archives, exports and receipts are scoped by the source SHA. Existing products
and historical 1.5.0 scripts remain untouched.

## Sequence

1. The native owner stages the exact clean source and runs the relevant tests.
2. Run `release_preflight.py SOURCE_SHA` with the installed signing environment.
3. Archive all shipping targets for generic iOS with the source version/build.
   The expected unsigned product is
   `RELEASE_ROOT/archives/SHA_PREFIX/NotebookUnsigned.xcarchive`.
   The Torah library's sources come from `Tools/Torah/prepare-corpus.py`. With its variables set, Xcode rewrites
   `Package.resolved`: Maktabah and TorahInspectorKit leave it, being local then, and zstd goes from 1.5.7 to 1.6.0,
   which the locked Maktabah asks for exactly. Keep that file with the release's receipts and restore the checked-in
   one before the next steps, which refuse a modified source.
4. Run `audit_registered_actions.py SOURCE_SHA APP_PATH PHASE` against the
   archived app. It verifies App Intent embedding, discoverability and phrases.
5. Run `sign_and_export.py SOURCE_SHA`. It preserves the unsigned archive,
   signs the main app and all four extensions, exports and verifies the IPA.
6. Run `validate_verified_ipa.py SOURCE_SHA` only for the authorized candidate.
   It verifies the IPA digest and checks ASC for an existing build/upload
   before invoking validation and upload.
7. Run `observe_release_build.py SOURCE_SHA` at bounded checkpoints. A successful
   upload is not completion: retain the actual COMPLETE, VALID, tester-group
   and IN_BETA_TESTING observations.

The established `audit_app_bundle.py` at the release root must also verify
the exported app's English and Hebrew resources. Preserve all logs, signed
Shortcuts, archive receipts and release artifacts under the development
archive policy. A TestFlight receipt does not satisfy physical-iPad, File
Provider, background, notification or lock-screen acceptance.


## Entitlements and profiles

The app is signed with `RELEASE_ROOT/required-entitlements/BUNDLE_ID.plist` and the profiles in
`RELEASE_ROOT/provisioning-appstore`, not with the files in `Config`. When an entitlement is added there, add it to
`required-entitlements` too and replace the profile, also where Xcode looks for installed ones. Preflight and
`sign_and_export.py` stop when `required-entitlements` lacks something the app's own file asks for.

A renewed profile keeps its name, so Xcode may find several installed under one. Name profiles in `ExportOptions.plist`
by UUID.

## Export execution context

The installed distribution identity must be discoverable by Xcode in the process
that performs the export. On the configured Mac, explicit keychain lookup and
manual codesign can succeed in the headless Sentinel session while Xcode's default
identity search returns no identity. The same installed identity is visible in the
existing signed-in user's GUI execution context.

Preflight records both checks as `identityValidInInstalledKeychain` and
`defaultKeychainSearchIdentityVisible`. When
`exportRequiresExistingGUIContext` is true, the native build owner runs the exact
sign/export command through that user's established GUI runner. The sign/export
tool checks discoverability before copying or signing an archive. This requires no
new certificate, profile or global keychain search-list change.

A failed export attempt and its signed archive are retained. An export-only retry
uses the already verified signed archive and the same approved ExportOptions in a
new attempt directory; it does not rerun compilation or overwrite the failed attempt.
