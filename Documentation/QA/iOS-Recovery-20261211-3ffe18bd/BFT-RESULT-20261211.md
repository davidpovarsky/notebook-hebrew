# Actual iOS build-for-testing result — 11 December 2026

## Result and limits

The one admitted build-for-testing run passed on Mac1. It rebuilt the original frozen f0b1de974750e5430bdfc747a3568e60aaba4f57 application and verified the simulator app, four extensions, UI runner and xctestrun. All 710 frozen inputs still matched after the run. This is build and artifact acceptance; **zero UI or unit test methods ran**.

The original iOS recipe retains version **1.5.2 / 2026120702**. This newly rebuilt simulator artifact is separate from the signed desktop QA candidate 2026121001 and from the existing TestFlight build. No Archive, IPA export, Apple validation or upload was performed in this lane.

## Actual execution

- Source controller: source-v2, SHA-256 04da00153cd0f08107f69933e9875902c27926cf86048f1cc2e39ffbf10145da.
- Plan: SHA-256 9b6ea0fec9e1003d3177f159cf0b960092c77e41b22c17769f2cd7739825d17b.
- Root admission: d5294d183940bc970c36887c485cda0d6d8c2e8fbbaff8348c53f85d13fe5da4, at 02:01:54.711630Z; absolute deadline 02:31:54.711630Z.
- Host: 109bcd84-6a7a-475f-9c53-0cf427912d04, normal m1 in the original Aqua session; Xcode 27.0 /27A266a.
- Sentinel job: job_04bddbdaf885, started 02:03:13.908765Z, succeeded exit 0 at 02:12:09.763507Z, duration 535.85 seconds.
- Recorded processes: Sentinel launcher 83036, Aqua wrapper 83040, controller 83042, managed build 83071, xcodebuild 83077.
- The actual build command exited 0 without a stop reason. No retry or automatic UI dispatch occurred.
- The controller reported scoped process-group RSS peak 224,854,016 bytes. This excludes detached/shared Xcode services and is not whole-machine or full-build memory usage.

The original assertion set checked expected bundle identifiers, version, simulator platform, strict signatures, NotebookKit dynamic framework/resources/privacy files, Hebrew/English resources and byte-identical generated App Intents metadata. The simulator signing is not a distribution-signing claim.

## Artifact custody and actual test target

Original Products remain at:

/Users/m1/caches/managed/derived/8e53126f8ff60a0ba4da64cf/Build/Products

A separately retained APFS clone of the complete Products tree remains at:

/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-bft-01/preserved-products

Both copies were verified: 172 application files and 8 UI-runner files, no symlinks in either manifest. Strict signature verification passed during BFT; the later external observer independently rehashed every recorded file in both copies. Both copies remain retained and charged to disk.

The actual xctestrun is NotebookUITests_iphonesimulator27.0-arm64-x86_64.xctestrun, 5,704 bytes, SHA-256 4e8162ad20921d86d00bf78fbf8c99659a997917bc55f421f6b131eadd5f3137. Original and preserved copies match. Its only test target is NotebookUITests, with the real NotebookUITests-Runner.app and Notebook.app paths.

There is no NotebookKitTests test bundle in this build. The two iOS-only LiveControl callback methods belong to that separate Swift package test target and are not covered by this artifact or the pending four UI selectors.

## Physical closure and resource handback

The independent external closure completed at 02:21:39Z. Two observations at least five seconds apart found all five recorded PIDs and three recorded process groups absent with ESRCH. The Notebook operation lock and managed workspace lock were free; the managed lease was finished with exit 0. The observer itself then exited naturally.

RESULT.json and PHYSICAL-CLOSURE.json retain budgetsReleased=false: they do not self-authorize reuse of resources. Root accepted their exact hashes and reported the actual 3 GiB disk /3 GiB RAM handback in coordination message 994e07f3. Retained source, dependencies, original Products, preserved Products, raw logs and result.xcresult remain in custody.

## Durable receipt mirror

The Mac1 evidence root is:

/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-bft-01

The complete top-level receipt/log mirror is:

/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-bft-01

The mirror verified all 34 original top-level files, 3,005,965 bytes, with exact SHA-256 and 0644 modes. Its manifest SHA-256 is 4c61db93b5b44910c0b1579a69a8bb8f8033881fd5433e6739ee460992379f74. Products and result.xcresult remain on Mac1; this mirror does not claim to be a complete encrypted archive.

| Receipt | SHA-256 |
| --- | --- |
| RESULT.json | eaaec5ebdb10d5b72abb47fd84568fd2453286df378057e9b3556cfb06e03519 |
| ARTIFACT-CHECKS.json | 3235fbd2e63b46f7d0012646a37683173d5d7fe7b6ce42ab7b5e5659ba9983ec |
| PRODUCT-CUSTODY.json | 700efd52a5d48aa30e95ad2b60c708d54aaaeb523389f1919ab2e073c246c01a |
| ACTUAL-TEST-TARGETS.json | 5f00cb98503e011c30c342748d6535f557fdf2628822e36b9c6ba2788e69dd68 |
| PHYSICAL-CLOSURE.json | 1c50deae080435c6e37580983b1699c70311b8235cfe835c730d28ced88dc391 |

Selected unchanged receipts are copied into actual-bft/ for review. Full raw build output remains in the external evidence mirror and on Mac1.

## Storage assessment and next gate

A read-only audit at 02:29:00Z inspected only our closed derived key. lsof +D returned no open handles, both locks were free, and the exact managed lease was finished. Intermediates.noindex occupied 853,672 KiB, ModuleCache.noindex 115,040 KiB, Index.noindex 77,676 KiB and original Products 459,844 KiB. The three inspected candidates had owner 501:20, no symlinks and no nonzero file flags.

Free bytes at audit end were 4,934,094,848. No cleanup, compression or archive operation was performed. If fresh root resource accounting admits the UI phase, retaining these reusable files is preferable to unnecessary cleanup. A later small shortfall could be assessed against only ModuleCache.noindex and Index.noindex (197,341,184 bytes of combined apparent allocation; exclusive APFS reclaim is not measured). Any retirement still needs root's specific admission and applicable retention/restore checks. All Intermediates, including raw .dia diagnostics and XCBuildData, remain retained.

The original four UI cases are still NOT_RUN. They require a separate fresh root admission and device ownership, with the original 2 GiB new disk /3 GiB RAM forecasts, current peers and original margins. No assertions, test selectors or product inputs have changed.
