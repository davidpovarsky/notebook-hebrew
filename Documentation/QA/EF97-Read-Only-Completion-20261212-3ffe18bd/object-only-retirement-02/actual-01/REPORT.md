# Exact ef97 object-only retirement02 — completed

One invocation of immutable source c44a148d123190d9f05d48f739c865c1db3656a7 completed successfully on Mac1. It retired exactly 1,872 previously recorded object files and zero directories. All five cache trees stayed local and outside the deletion selection. No compiler, native test, app, archive, or automatic successor was run.

## Actual result and physical return

- Entry: 2026-12-12 05:29:57.110482 UTC; outer PID 56957 / PG 56956.
- Worker: PID 56969 / PG 56968; natural exit 0 at 05:30:11.819892 UTC.
- Result: EXACT_OBJECT_ONLY_SCOPE_RETIRED; SHA-256 e81ec82019bf5e33eed20add4c81e6c15dd1c7ced2e49c293b16f69d9ef9f0a2.
- Physical return: 05:30:19.302900 UTC; SHA-256 81d247e89ecbc78b9015090751c3f74c53fe3f1bebf4a32382de1c4d2739fab2.
- The two physical samples found all 44 recorded PIDs and 43 groups absent. Both original locks were free. The external physical provider then returned naturally with code 0.
- Both providers returned before the original 05:30:54 UTC deadline. The original 60/40/20 second bounds remained unchanged. No Mac allocation remains.

The result and physical receipt are exact native bytes under native/. Provider results and original stdout are retained under provider/. JSON receipts were transported as original text, preserving nanosecond integers without parse-and-reserialize changes.

## Preservation and the reviewed schema correction

The original input recorded 10,451 files across 11 roots, comprising the exact 1,872 selected objects, 3,894 mandatory named metadata files, and another 4,685 files whose names were not listed by the historical schema. Retirement01 had correctly refused before deletion when its helper incorrectly treated the 3,894 named paths as the complete nonselected set.

The reviewed correction retained every mandatory historical name, required every original per-root file total, and snapshotted all 8,579 current nonselected files. Their paths, bytes and metadata matched after deletion, when each root count equaled its original total minus that root's exact selected objects. The additional 4,685 names are current protected observations, not invented historical identities.

The successful run also verified both 260-entry Products copies, all 710 current source files and modes, all five clean pins and their internal alternates, the finished lease, the two lock identities, producer and handle checks, and the unchanged identities of the five excluded cache roots. Selected-object identity, owner, inode, device, mode, size, timestamp and fresh single-link checks remained unchanged. The original durable intent, per-file journal and 12-second final-proof reserve were retained.

## Capacity facts

The selected files had 543,199,232 historical allocated bytes. The worker observed a volume free-space increase of 539,004,928 bytes. This shared-volume delta is not an exclusive attribution of reclaimed bytes.

The physical observer recorded 6,896,152,576 bytes free. That is still 83,169,280 bytes below the separately stated 6,979,321,856-byte native baseline before any additional peers. No future fit or native admission is claimed.

## Complete raw files retained on Mac

PRESERVATION-BEFORE.json remains at its original evidence path, 4,584,313 bytes, with SHA-256 f91a883424684358aeba47e0b05f365bc77d2518a264a001e5cdad70cb68fae1 bound by the actual result. PATH-OUTCOMES.jsonl remains alongside it, 570,625 bytes. The structured reader capped each at 65,536 bytes; those partial returns were not published as complete files. RETAINED-LARGE-RECEIPTS.json states this mirror limitation explicitly.

All earlier refusal and diagnostic records are preserved. In particular, retirement01 remains REFUSED with zero deletions; it has not been rewritten as success. Any separate current0721 qualification or native execution requires its own reviewed source and fresh coordination.
