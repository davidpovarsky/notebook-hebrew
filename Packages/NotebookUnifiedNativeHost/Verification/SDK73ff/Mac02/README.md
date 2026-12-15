# Mac2 original source preparation and producer attempts

This directory preserves actual receipts from the private Mac2 root
`/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c`.
It does not claim Apple compilation, linking, XCTest or NotebookApp621 acceptance.

## Exact inputs

| Input | Frozen revision or digest |
| --- | --- |
| Notebook consumer fixture | 98d52e3c95e81324c96666a7741aaaa5119a4a93 |
| Original anytype source | e16c4ddffa7b6e594e50a2296b36556398c902c3 |
| Original Hanlin application-v1 / 16 products | 73ff7415a09fa4884ac7dc7447e9a76a6b5c8548 |
| Original TorahInspectorKit | fc4b0aca347e6ad9f9172231b3f06d0fba184fea |
| Original complete-rich simulator archive | ee7d4d9942dbd336d64fdab7056b0170297ad6a36b62895acc1219322dfdd76f |

## Actual outcomes

- Canonical source acquisition02 completed. Its exact source roots and original
  Git objects are retained; the GCP application marker was preserved only as
  source evidence and was not installed at the Mac path.
- Transport02 verified all three original packet parts. Assembly03 stopped on
  a Linux directory SGID mode; assembly04 stopped on the Mac default mode of a
  newly created symlink. Assembly05 preserves the original directory modes and
  uses supported `lchmod` on only its own new symlinks. It verified all 27,890
  packet members, imported the 2,767 original base Git objects and retained
  1,728,970,188 bytes. The 104 genuine SwiftPM cache entries were hash checked
  and omitted under the original application-inventory exclusions. The
  application marker remained absent; this is source preparation.
- Original producer01 exited1 because the Mac's Xcode Python3.9.6 lacks
  `hashlib.file_digest`. The original native helper requires Python3.11+.
  Independent closure1dd5dbb3 records actual process return.
- Producer02 used existing Python3.12.16, but the controller's global process
  observer timed out. The controller stopped its owned command. Its original
  exit was not recorded, so this is **not an established installer failure**.
  Independent closure0d8432 records all five known PIDs and both groups absent
  twice. The application marker was absent.
- Prepared controller03 uses Darwin `ps -g` only for the owned command group.
  Its selection was verified on a live owned group and two returned groups.
  It records PID, parent, group and birth time; observer errors remain separate
  from the original command exit. Source/helper/flags are unchanged. At this
  receipt snapshot producer03 is **NOT_SENT**.
- Artifact03 really ran despite a timeout receiving the dispatch response.
  Its original curl command returned0/HTTP200. The 101,907,288-byte archive and
  all ten original framework files matched. Result921b6c10 records 67.75 seconds.
  Closure7c9dc8f8 records PIDs and groups53977/53980 absent twice at16:09:58UTC.
  The archive and 362,647,717-byte framework remain in the private source root.

All of these phases have returned their own future allocations to zero.
A new source producer or build needs fresh peer/resource admission.
The old Otz6GiB reservation is NEW disk only; it is not a RAM reservation.
No peer lease, source, simulator or cleanup selector was modified.

## Evidence and limits

`RECEIPT-INDEX.json` hashes101 raw files copied without modification. The
large original assembly packet manifest and Git-object import inventory remain
at the exact Mac paths identified in that index; they are not claimed copied
by this small receipt set. The GCP's successful original install and separate
check remain in `../Recovery02/`.

The command entry and result receipts for `source-acquisition02` and
`source-packet-transfer02` are retained on `development-server` in
`/mnt/development/projects/agent-evidence/notebook-hebrew/pr17-hygiene-3699c890-readonly-20261215/remaining-nativehost-at-5609c16-readonly/mac02-command-receipts-offload/evidence.tar.zst`
(SHA-256 `5dbe907fb0b89c400d57b41ed207161c99a312e18881a7d39255de3a6bf0c4a2`).
Extract the archive to recover their original repository-relative paths.
The independent restore is recorded in `/mnt/development/projects/agent-evidence/notebook-hebrew/pr17-hygiene-3699c890-readonly-20261215/remaining-nativehost-at-5609c16-readonly/mac02-command-receipts-offload/RESTORE-RESULT.json` beside the archive.

The SDK application marker binds absolute paths. The original application-v1
producer and its separate `--check` must succeed at the Mac path before a
host build claims SDK source admission. The local checkout-only
`.git/info/exclude` entry for `Dependencies/ManagedCompleteMiddleware/`
prevents the external original binary from becoming an untracked source file;
it does not remove that artifact from the mandatory native descriptor. Archive
and every member digest remain explicit before/after validation inputs.

**Apple module typecheck, link and hosted XCTest: NOT_RUN.**
