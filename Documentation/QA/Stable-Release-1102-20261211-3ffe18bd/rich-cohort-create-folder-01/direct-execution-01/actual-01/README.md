# Actual original create-folder attempt 01

This one-use attempt completed its transport and independent physical closure, but did not qualify a created folder. Preserve the original operation status `UNCERTAIN_DO_NOT_RETRY_WRITE`, the canonical intent/error journal, and the null folder ID. No retry, journal reset, or successor is included.

## Actual outcome

The fresh same-caller no-prompt permission check succeeded. The unchanged original producer then launched osascript once and its AppleScript failed to compile with error -2741 at source range 5343:5349. That range is the local loop variable `offset` on line 78 of the original 06bb script; its only other use is on line 79. The native call returned exit 1 with empty stdout. The original write-dispatch counter is 1 because osascript was dispatched; it is not a confirmed Notes write. The compile-time diagnosis does not establish the current absence of the named folder.

The Python caller exited naturally with code 1. Independent physical closure was recorded at 2026-12-12T15:23:49.554501+00:00. The aggregate closure was recorded at 15:23:50.362501+00:00, within the original 120-second whole deadline. Provider job_a27cfac714ed succeeded with exit 0 at 15:23:50.374266+00:00; provider success denotes completed transport/closure, not successful folder creation.

## Scope and preservation

The attempted target was the exact new synthetic folder `NSQ-20261210-283615b0-6031-4a7d-b555-bb2f9fc22b2c` in the previously qualified explicit account. The original canonical journal is unchanged in location and preserved with its actual intent and error. No separate inspection, note creation, attachment write, sync, UI action, or automatic successor ran. Both protected snapshots are byte-identical. The original source and all 30 staged input files were verified unchanged by the physical observer.

The original native child PID is not recorded by the unchanged producer. The receipts truthfully verify its inherited private process group 5250 twice instead of inventing a PID. Caller PIDs 5250, 5251 and 5252 and group 5250 were absent in both independent observations; observer 5264 then returned naturally and the direct supervisor recorded two further empty child observations.

## Custody

All principal, journal, permission, admission, transport and preservation records in this directory are exact retained UTF-8 bytes. The four principal receipts and seven first journal/error records were first sealed in commit 2d06af4790cba423b95be92c722058ce0e4819ed and are not edited by this companion publication. `CUSTODY.json` gives per-file lengths and SHA-256 values.

`DIRECT-SUPERVISOR.dispatched.py` is the exact 122,123-byte in-session source sent to the provider, SHA-256 77bdefe0251f24dc543c941c3e5c2fba5d3f931688d920446343bc111ebc9505. The dispatch bootstrap verifies that hash before execution and supplies the same bytes as ACTUAL_SOURCE, which the reviewed supervisor saves on the Mac before caller launch. This file is deliberately identified as dispatched source: no complete independent native-file readback was performed. Its 68,446-byte line exceeds the previously observed 64 KiB Sentinel read cap. No additional Mac command was introduced to work around that read limitation.

`ROOT-ADMISSION.dispatched.json` preserves the in-session admission serialization; `ADMISSION.actual.json` is the separate exact Mac serialization. They are structurally identical. `PLAN.actual.json` is byte-identical to the reviewed source plan.

## Source and predecessor references

- [Reviewed execution source](https://github.com/davidpovarsky/notebook-hebrew/blob/25e66e8b41db8e9663224985fceaf383867f8ed6/Documentation/QA/Stable-Release-1102-20261211-3ffe18bd/rich-cohort-create-folder-01/direct-execution-01/README.md)
- [Original unchanged producer](https://github.com/davidpovarsky/notebook-hebrew/blob/52184057cf59bced8f377ed0740d2681de1fe5a3/Tools/QA/Notes-Native-Rich-20261211-3ffe18bd/synthetic_notes.py)
- [Original unchanged AppleScript](https://github.com/davidpovarsky/notebook-hebrew/blob/52184057cf59bced8f377ed0740d2681de1fe5a3/Tools/QA/Notes-Native-Rich-20261211-3ffe18bd/native-notes.applescript)
- [Qualified account custody](https://github.com/davidpovarsky/notebook-hebrew/blob/e05d6f1ba8c75965e64f32e2a2fae27e85433a0a/Documentation/QA/Stable-Release-1102-20261211-3ffe18bd/rich-cohort-default-account-id-01/direct-execution-01/actual-01/CUSTODY.json)

The next separately reviewed source work is the minimal two-token local-variable correction and one read-only original inspect-folder reconciliation. This publication supplies neither a new runtime grant nor a write retry.
