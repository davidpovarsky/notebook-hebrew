# Pending Focus3 — CI01 provider did not acquire a runner

Source: 8bbb4dc8abe1e84e81bd221f2ebfb1ab0bbe8ddb. Control: b0f13a93897e760cf229f9be8e5102da2d9ef6ae.
Run 49174499917 / attempt 1 / job 151272751650. One guarded normal trigger push; the original source and three selectors remain frozen.

## Actual provider result

The run is failure and the job cancelled. The exact original annotation is “The job was not acquired by Runner of type hosted even after multiple attempts”. runner_id is 0, runner name is empty, steps are empty, and the artifacts API reports zero artifacts. Job creation was 2026-12-13 22:46:16 UTC and provider completion was 23:01:16 UTC. The metadata started_at equal to creation does not prove worker entry.

Resolve, build-for-testing, Native XCTest, and simulator execution are NOT_RUN / NOT_ENTERED. There is no compile or assertion failure, no accepted UIKit result, and no Products archive. The prepared same-head failed-job retry is not executed and awaits an actual capacity change.

## Actual metadata observation history

watch01 was incorrectly submitted with an outer Sentinel timeout of 60 seconds despite its internal 2400-second bound. Sentinel reports timeout after 60.03 seconds at 22:47:18. There is no terminal RESULT.json from that worker. Its last queued observation at 22:47:01 became stale and is preserved as such. This observer failure did not cancel or change the GitHub run.

The original PID/PG/birth were independently absent in two samples at 22:58:54 and 22:58:56. After that return, watch02 was submitted in a separate namespace with an outer2460-second bound covering the unchanged internal2400/API30 limits. watch02 independently observed terminal metadata, exited after146.821seconds and was absent in two samples at23:03:44 and23:03:46. Both scripts, entries and the backend timeout are retained without rewriting watch01.

This qualifies return of the two metadata observers. No native build worker entered, so physical build closure is not applicable and is not invented.

## Custody

Provider responses and exact commands/statuses, the single trigger receipts, both watcher histories, and independent process samples are retained. There was no artifact download, expanded Products tree, source mutation, CI retry, shared Mac allocation, or provider cancellation for this disposition. Source/controller review remains separate from Native acceptance.

The delivery index lists every file in this directory except the index itself, with size and SHA-256. This is metadata evidence, not a native producer index.
