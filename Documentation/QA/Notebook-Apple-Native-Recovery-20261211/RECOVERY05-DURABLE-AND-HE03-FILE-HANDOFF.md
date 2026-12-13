# RecoveryRun05 durable success and HE03 native file handoff failure

RecoveryRun05 invoked the original same-session SDK recovery once. It persisted epoch10/waitingNext with no claim, preserved both receipts and all five accepted files, and returned native exit0. Its CLI output was empty. The separate durable qualification preserves that delivery gap; the AppIntent source returns JSON text rather than void, so no whole output round-trip PASS is claimed.

HE03 then invoked the unchanged original175 once against epoch10. All seven ordinary permission responses completed. The selected Hebrew branch executed: native WebArchive conversion, reserved naming and Batch files append each returned one item without error. Both heartbeat calls succeeded. At commit169, the QA app could not open the exact temporary rich.webarchive path (ENOENT), and INFile decoding returned nil. The original exported-files guard rejected the missing file before the SDK commit or rich converter.

The preserved session is now epoch11/batch7/exporting with claim26851D89-4545-4F3F-8E02-5D2C96444787. No Hebrew note, asset or ACK was added. The PDF and English receipts, state52d04, five files, source-note metadata and configuration remain unchanged. All51 owned PIDs and50 process groups are absent in two independent observations. No native scope remains held.

The same WFMultipleValue array fallback warning also appears in the earlier successful English run, so that warning is not a justified schema fix. The exact cause of the temporary path becoming unavailable remains open. A narrowly scoped native byte-materialization correction is only a source proposal; no new workflow, recovery or retry has been run.

A delayed peer report disclosed a larger UIKit BFT allocation after this run entered. The original admission and actual census are preserved without retrospective correction or a causal claim about the app error.

Raw receipts, sources, provider custody, the original failed log-size guard, narrowed native logs, two stable durable readbacks and the successful-English control are in the accompanying QA directories. Shipping Sync172/Resume4, successful Append67, unknown outbox17F and original175 are unchanged.
