# Unsigned Archive transfer02: separate receiving budget

Source preparation only. No Mac read, packet creation, stream, signing, current admission or runtime acceptance has occurred. The runtime operator remains `/root/apple_notes_sync`; this isolated QA candidate is prepared by `/root/asana_quality_storage`. The entire original transfer01 packet stays unchanged.

## What changed

Mac2 packaging retains its original 128 MiB local NEW cap and 0.25 GiB RAM. Mac1 receives a separate fixed 256 MiB combined allowance for the retained packet, complete restored Archive, four producer receipts and 2 MiB metadata allowance. PACK computes `min(128 MiB - 2 MiB, 256 MiB - actual_restore_estimate - 2 MiB)` before tar, then checks actual packet allocation against the local budget and its complete receiver projection against 256 MiB. The packet itself remains bounded by the original 128 MiB cap. STREAM and the receiver require the same hash-bound receiving allowance; the receiver checks actual allocated bytes.

Only budget bindings, dependent hashes and fresh 02 control, packet, receiver and evidence paths change. The native tar and SSH endpoint, complete Archive, dSYMs and receipts, file modes, directories, symlinks, five shipping products, owner, holder, source, lease and lock checks, OS and actual peer margins, 180 seconds whole / 150 active / 30 closure, 0.25 GiB RAM and no-retry behavior remain. The canonical sign/export root and strict sign disk gate are unchanged. The original PACK operator, launcher, root entry, endpoint and finite observer remain byte-identical.

## Why the original allowance cannot be assumed sufficient

The retained 1101 manifest `cb894ac1` has 233 entries: 144 files and 89 directories, totaling 142,142,999 logical bytes. Under PACK's minimum 4096-byte conservative rounding, its Archive alone needs 142,880,768 bytes before the four proof files. Including the 2 MiB allowance already exceeds 128 MiB by 10,760,192 bytes before any packet. This is a historical sizing counterexample, not an actual 1102 failure or predicted compression ratio. With 256 MiB, that historical lower bound leaves 123,457,536 bytes for a packet before proof-file allocation. Future 1102 size, hash and receipt fields stay NULL.

## Static validation and limits

`SOURCE-PROOF.json` records exact before/after hashes, reversible forward/inverse diffs, Python syntax parsing, unchanged helper bodies, dependent field checks and explicit synthetic source-cap and receiver-cap rejection arithmetic. No control or worker was imported or run. The last observed free space of 7,307,923,456 bytes would leave only 60,166,144 bytes above the unchanged 6,979,321,856-byte sign baseline after a full 256 MiB retained receiving allowance, before actual peers. This is arithmetic only; both receiving and signing require their original fresh joined admission and strict bounds. No capacity is reserved or credited.

`RECEIVER-BUDGET.diff` and its inverse describe the whole delta from the existing transfer01 directory. The prepared admission examples remain false. Actual Archive PASS/FULL, finished lease, size, packet and receiver receipts must come from the genuine 1102 run before any separate runtime grant.
