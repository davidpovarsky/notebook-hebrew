# First integrated Notebook application compiler — 9 December 2026

## Actual result and source

PASS: the actual Xcode 27.2 (27B52) iOS Simulator application build exited 0 in 302.220 seconds. Source is `401b4711605f8b98896b1261cdc45e6c4fb14e61`, tree `afdb0457e0874b79b710e72457e22bb0a8fb7011`, with original Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. All 2,763 admitted source files retained their bytes and executable modes; all 24 dependency checkout HEADs remained exact and clean. The resolver-generated lock remained `819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f`.

The main arm64 Notebook application and original QuickLook, Share, Thumbnail and Widgets extensions were built. The main executable SHA-256 is `97835c27fbebc2396f50a600de114e437f26a74d971a082531baf4200043e6b0`. Version/build remain 1.5.2 / 2026120702 for this compiler fixture. This does not replace or re-upload the existing TestFlight build with that number.

This was explicitly a compilation gate with `CODE_SIGNING_ALLOWED=NO` and `CODE_SIGNING_REQUIRED=NO`. It did not install or launch Notebook, run UI tests, sign for distribution, activate the inline factory or qualify the requested seven MiniApp scenarios. A normal signed simulator application is required for the next real app interaction gate.

## Exact receipts

[Evidence directory](Evidence/Notebook-App-Compilation-20261209/) contains original RUN, preflight, generated product, source/dependency reconciliation, transfer receipt, actual generated Info.plist and the independent root review. Root independently checked all six transferred file sizes/SHA-256 values, raw successful build evidence and exact 24-pin equality against the committed application lock.

The full 5,155,911-byte compiler log is retained at `/mnt/development/projects/evidence/notebook-ios-candidate-f19b6fc7/401b4711/fullapp-mac1/build.log`, SHA-256 `0a30eb816a4fc351d24bcc109536b46f8da7278bfd1168f9320b6206ef441d77`. Native evidence is `/Users/m1/builds/notebook-recovery-ios-f19b6fc7/evidence/build-01`. The log has a genuine BUILD SUCCEEDED marker and no compiler errors; it contains 74 warning lines across 15 message families, including existing Swift concurrency/deprecation and dependency architecture warnings. No zero-warning claim is made.

The closed complete app/evidence packet has 410 files, 77,766,700 bytes and SHA-256 `4da4d2955cf736d905c2005c880fb67180a19ae9b1b0370a8d88798182277bc8`. Its first original encrypted upload returned Drive403 RATE_LIMIT_EXCEEDED/defaultPerMinutePerProject. The outer wrapper exited 0 but the actual put exited 2; no get ran. Archive/fresh-restore acceptance is therefore NOT VERIFIED. The immutable local packet remains available; normal archive retries are serialized with the other owner and use the same original helper/account/configuration.

## Actual generated scene finding

Generated main Info.plist SHA-256 is `7b0b84f1f8cad42996f221e8cbd73d05b512df7177d73e29156dcea15ccc05b4`. Its scene manifest has `UIApplicationSupportsMultipleScenes=true` and an empty `UISceneConfigurations` dictionary. The checked-in Config/Info.plist instead says false. The project enables scene-manifest generation in all three iOS configurations. Direct source comparison confirms those generation settings already exist at original product `8cd13b0615b518b6c94afe83f7ff478a07c76187`; this is not asserted to be a new compiler regression.

Original iOS NotebookScene uses a WindowGroup with Workspace.shared. The new app-scoped MiniApps host also shares presentation state. Review the actual scene/presentation ownership before activation; do not infer runtime isolation from the source plist alone or change existing window behavior without a concrete supported correction and product verification.

## Adjacent accepted and pending gates

Original Hanlin metadata/parser/transaction source `4c82825f28eb539fa2ce22885dc9ac5c72aa935d` separately passed all 20 actual UIKit invocations from 13 original methods, with zero failed/skipped cases and strict sealed app/test signatures. Its production bytes match Hanlin4391; fixture signing changes do not change the consumed app source. This establishes that component boundary, not the media-policy suites or actual Notebook rendering.

The original media UIKit suites, 11 Notebook inline-adapter methods, real mounted original editor input/save/reopen, multiple instances, native visual review, current shared AI factory and coordinated release remain open. No product/main/release reference or internal TestFlight version changed.
