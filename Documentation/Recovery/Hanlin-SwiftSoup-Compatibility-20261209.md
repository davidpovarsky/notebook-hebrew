# Original Hanlin dependency compatibility — 9 December 2026

The isolated Notebook integration pins original Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0` (tree `d0dfde7b41ccdd83f6212819d560c75cdf753c30`). This is a reviewable shared-library contribution, not a production SDK release or owner ACK. The public inline factory remains closed. Notebook product/main/release refs and TestFlight0702 are unchanged.

## Concrete reason and source

Frozen Notebook b25bb148 with original Hanlin f4403e72 ran its real resolver successfully, but selected old SwiftSoup bba848db despite the exact2.14.4 requirement of shipped Apple Notes. This failed dependency admission before any application compiler. The original exit0 and rejected24-pin lock remain recorded, not relabeled as a compile failure.

Relative to f440, the only production path changed is original `Packages/HanlinPresentationSDK/Package.swift`: the same upstream URL requires exact2.14.4, resolving to `8397a860c6955924b584c50c5265c6aac0970015`. All original parser, runtime, renderer and test implementation bytes remain unchanged. Remaining changes are native fixture/launch provenance and raw resolution evidence. Actual manifest SHA-256: `5f0f12fa159842b94c624ebe6d3b2ae4f6661fcb371ae250cfeb245d5fc98576`.

## Independent source and resolver review

The original resolver passed53.102s on Mac2, job929369c9b2de, at00:42:56UTC. Its20-pin lock has exactly the seed identities: onlySwiftSoup changed and all19 other structured records are identical. Lock SHA-256: `9dbbeaa414de035b1810ab27f206f936c9ed267d6a111861eaa9193e19b41e87`. Raw6249-byte log: `2ab979dad792abdbcc28a4efd9dd412f55d44ddf8c43bb1ff27a6763caca700f`. Clean SwiftSoup8397 and uim-swiftc430 checkouts were read back. All1629 inputs stayed unchanged. Root independently compared all pin records and reviewed both process receipts.

A preceding mac-storage version probe timed out before resolution; its exit2/101-byte log remains separately recorded. No helper limit or security setting changed. Root caught and corrected a stale composed media-fixture manifest hash through its original generator; graph/scheme/test records stayed identical. Both fixtures now bind actual original inputs. Root verified all10 host/test records directly against original Git blobs; the sparse product Vendor checkout intentionally does not materialize the original Scripts/AI_HLYTests directories. An initial filesystem-only verification stopped at that missing sparse path and was superseded by exact Git object reads, without changing a test or input requirement.

## Remaining gates and ownership

The three whole original metadata/transaction files contain13 declarations and20 expected invocations, covering the production parser and cancellation/cache/retirement. Actual native acceptance is NOT_RUN. Original media-policy five suites also remain NOT_RUN after Mac1 native launch and ordinary app launch stalled with zero cases. Successful compilation is separate.

The full Notebook resolver must produce and verify its own graph; this20-pin component lock is not substituted for the app lock. Original Apple Notes pin and package URLs stay intact. Compiler, app interaction, seven real MiniApps scenarios, physical-device and distribution acceptance remain open.

[Original source branch](https://github.com/davidpovarsky/hanlin-ai/tree/fix/hanlin-swiftsoup-notebook-compat-20261209-f19b6fc7). Source-bound fixtures, test hashes and both resolver receipts are in `Packages/HanlinPresentationSDK/Verification/SwiftSoupCompatibilityNativeHost`. Owner review is requested in existing [Hanlin PRO03](https://app.asana.com/0/0/1221075810967698), story1221305802899209. An unanswered review is not transfer or activation authority.
