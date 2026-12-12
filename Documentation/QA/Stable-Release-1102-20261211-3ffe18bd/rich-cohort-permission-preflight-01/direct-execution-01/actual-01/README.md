# Actual same-caller Notes permission check

The one authorized F09C invocation completed with `PERMITTED_AT_CHECK` at **2026-12-12 14:38:14 UTC**, and every owned process returned by **14:38:20.214922 UTC**. The underlying API returned raw OSStatus 0 with `askUserIfNeeded=false`. Exactly one permission API attempt occurred. It sent zero Notes events and made zero Notes writes, account queries or fixture-producer calls.

## Exact caller and target

The actual route was the authorized direct provider, then `launchctl asuser 501 → sudo -n -u m1 → /usr/bin/python3 → /usr/bin/osascript`, without `-H`. The osascript caller was PID 93024, UID/EUID 501, with Python parent 93023 and PG 93022. The existing Notes instance was PID 80400, bundle `com.apple.Notes`, launch epoch 1796587448.8099608; before and after observations matched. This operation did not launch Notes or display/request a permission prompt.

The result is local to that caller and target at the recorded time. It does not transfer to another caller or authorize a later operation. The original staged producer scripts remain unchanged and were not invoked. Explicit account selection and any new synthetic fixture write remain separate qualifications and operations.

## Complete return

The independent observer recorded PIDs 93022/93023/93024 and PG 93022 absent in two complete observations, then reported `FULL_PHYSICAL_RETURN` at 14:38:19.435096UTC. It also verified source/producer inputs unchanged and the read-only ledger lock free. The aggregate recorded two additional empty direct-child observations and `FULL_RECORDED_CHILD_RETURN` at 14:38:20.203518UTC. Provider `job_09f29b5b6ca6` then ended naturally with status `succeeded`, exit 0, error null and untruncated output. No stop signal or retry was needed.

The original 120-second whole / 100-second active / 20-second closure bounds and 0.25 GiB RAM / 32 MiB NEW were retained. Admission observed 7,079,493,632 free disk bytes against 4,865,392,640 required, and 7,559,142,440 available RAM bytes against 3,489,660,928 required, pressure 1. These are historical entry observations, not a new current capacity assertion. The original whole deadline was 14:40:10UTC; all owned scope is returned.

## Durable custody

The four principal raw files were published and byte-read back at cfda8bef41af2ae50f67dba0a62bb7f64b04b5fe. This complete publication adds the exact caller intent/child/result records, native admission/plan/launch/transport/log files and the 61,530-byte executed source. CUSTODY.json gives the raw byte counts and full SHA256 values. The native executed source equals the dispatched source; the actual plan equals the reviewed source plan, and both admission serializations are equal as objects. Two receipt API calls transiently returned errors before complete exact-file retrieval; they caused no native execution or permission replay.

No GCP packet or evidence file was written. Mac receipts and GitHub API readback preserve the outcome. The prior F462 stage, protected producer inputs and separate Mac2 queue remain unchanged; no automatic successor followed this check.
