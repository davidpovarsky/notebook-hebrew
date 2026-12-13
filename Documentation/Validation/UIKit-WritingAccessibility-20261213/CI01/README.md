# Writing Accessibility3 — CI01 provider did not acquire a runner

Source: 99ae2757d777b71937f7ea809a1038ab03c9448f. Control: 2bf5b58fa6f597524b55597cc2d6d0c32450247f.
Run 49172669701 / attempt 1 / job 151266884185. One guarded normal trigger push; the original source and three selectors remain frozen.

## Actual outcome

GitHub's provider marked the run failure and its job cancelled. The original annotation is: “The job was not acquired by Runner of type hosted even after multiple attempts”. The job has runner_id 0, an empty runner name, and zero steps; the artifacts API reports zero artifacts. Creation was 2026-12-13 22:29:01 UTC and provider completion was 22:44:01 UTC. The metadata started_at equal to creation does not establish worker entry.

Resolve, build-for-testing, Native XCTest, and simulator execution are NOT_RUN / NOT_ENTERED. There is no compile or assertion failure, no accepted UIKit result, and no built Products archive to reuse. The prepared same-head failed-job retry is not executed and remains conditional on an actual capacity change.

The unique finite metadata watcher observed terminal state after 916.416s and exited. Its original PID/PG/birth were independently absent in two samples at 22:46:47 and 22:46:49 UTC. This proves return of that metadata worker only. There was no native build worker to close; no physical build closure is invented.

## Custody

The provider responses, exact commands/exit statuses, trigger receipts, original watcher records, and independent absence samples are retained unchanged. No artifact download, expanded Products tree, source mutation, retry, shared Mac allocation, or provider run cancellation was performed for this disposition. Source/controller qualification remains in its own reviewed source commits and does not become Native acceptance.

The delivery index covers every file in this directory except the index itself, with bytes and SHA-256. This is metadata evidence, not a native producer index.
