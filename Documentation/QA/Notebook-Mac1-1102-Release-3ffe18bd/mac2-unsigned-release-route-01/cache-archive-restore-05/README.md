# Restore05: exact string-directory schema correction

The previous restore04 result remains FAILED at immutable e9130eb402226833fbcbbbd2ab83edb3d0d36486; all four raw principals plus retained-artifact, package-before and fresh-admission receipts are hash-bound in this packet. The exact retained 46398737 archive manifest represents `selectedDirectories` as 15 strings. The package-repository assertion incorrectly indexed each matching string using `x["path"]`. This source changes only that expression to `x[len(package_prefix):]`, retaining equality with the five original repository names. It adds no mixed-schema fallback or relaxed membership predicate.

The same authenticated manifest still has 1,743 entry objects, and the frozen731751 source manifest still has 710 file objects. Their existing loops are unchanged. ACTUAL-SHAPE-PROOF.json records the exact strings and resulting five-name equality. Its check is pure JavaScript over already-published JSON, not Python or controller execution.

Failures now include at most eight code-location frames from the existing exception object (file suffix256 characters, function128, integer line). Source lines, locals and external files are not read. The original error, FAILED disposition, cleanup and no-retry behavior remain.

The original runner/launcher/finite utility and all18 worker helper bodies remain exact. The physical kernel helper changes only its evidence leaf. New control/evidence leaves are `control-archive-cache-restore-05` and `ios-cache-archive-restore-05`. INPUTS.json lists the exact eight operational files. The command remains `/usr/bin/python3 <exact staged packet>/RUN-CACHE-COPY.prepared.py <fresh actual admission JSON> <new absent GCP evidence directory>`.

All original160MiB/.25GiB/120-100-20/54-second,16MiB evidence, OS/peer, four-lock, frozen710, five-pin, connectivity, packet and retained-artifact guards remain. All actual admission/owner/peer and new-artifact result fields are null/false. The retained unknown .zst is verified in place and is never moved again or published. No new runtime or automatic Archive is authorized.
