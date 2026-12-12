# Closed AppKit5 archive and verified retirement

This record closes the storage lifecycle of the already accepted AppKit5 build on source `2a3ad789e022124a1b7ff75d588f42dbda95638d`. It adds no native test acceptance. The current UIKit `d2ee3e5d2551456a9737f31f5397073d60a223e8` build remains passed; its four native cases have not run.

## Actual outcome

The encrypted archive contains the complete former `fadb149066d08aeb65eafe33/out` tree: 674,568,023 logical bytes and 6,271 filesystem entries. A fresh filesystem restore matched every entry's content and metadata, including ownership, mode, flags, ACLs, xattrs and symbolic-link target. Strict signatures verified for both the original and restored `NotebookKitTests.xctest`. Only after that actual restore and physical return was the closed owned output tree retired.

The 420 source files, 27 accepted native raw files, 1,217 entries outside `out`, four repositories/checkouts, and current and historical UIKit Products remain local. The original AppKit route had no managed lease file; the evidenced absence remains unchanged.

## Failure and continuation history

The initial immutable ZIP PUT reached its original 55-second limit and remains **TIMED_OUT**. A subsequent original fresh GET verified the exact remote 188,025,817-byte ZIP and full SHA-256. That reconciles the remote bytes; it does not turn the timed-out PUT into a successful operation. No ZIP reupload occurred.

The original 600-second lifecycle expired. A distinct authorized continuation completed the metadata PUT and fresh GET. An agent interruption then left less than the unchanged 140-second entry reserve for full restore, so no restore entered under that clock. A separately authorized restore-only 600-second lifecycle performed the original full restore in 10.116 seconds. A separate 120-second retirement phase followed its genuine physical return. All failed receipts and both expired clocks remain in the raw archive.

## Physical return and capacity

Retirement FULL `948928e60c24db8a22b662449248633df0c26195877d988dde5474b2d166b93c` records two absent samples for all three recorded PIDs/private process groups and release of the three original locks. The small proof capture and reader also physically returned, FULL `cb10b5c3c509dbad573d3c1a21645bebb1b9b85c3cd077f1870a4670698a1e41`.

The immediate observed free-space change was 6,011,293,696 to 7,778,717,696 bytes. This includes removal of the fresh restored copy and verified local archive scratch, so it is not an exclusive net gain from the former output tree. The later physical measurement was 7,777,013,760 bytes: 276,049,920 bytes below the original UIKit fresh-device admission requirement. It is not a future admission claim.

The unchanged raw physical adapter used an overbroad legacy field, `sourceAndProductsDeleted=true`. `PHYSICAL-FIELD-CLARIFICATION.json` explicitly preserves that raw receipt and corrects its interpretation: source files and accepted raw evidence were retained; the compiled `out` tree and its Products were retired after verified archival. The clarification records all four actual removal paths.

## Evidence layout

- `APPKIT5-ARCHIVE-RAW01.tar.gz` contains all 83 archive-phase raw files, 9,941,513 uncompressed bytes, including actual controls, logs, failed attempts, full metadata and physical receipts.
- `RAW-MANIFEST.json` records each raw file's exact path, size, mode and SHA-256.
- `RAW-FRESH-RESTORE.json` proves all 83 files were freshly extracted and matched.
- `Receipts/` contains byte-identical copies of the principal results, handbacks and clarification.
- `Reviews/` preserves the independent source reviews.
- `DELIVERY.json` binds immutable encrypted-object identities, lifecycle boundaries, preservation and acceptance limits.

The archive ZIP and root metadata object paths and hashes are in `DELIVERY.json`. Their fresh full restoration was verified before local archival scratch was removed. No old native case was rerun and no UIKit, Runtime, Application or final-composition acceptance is inferred.
