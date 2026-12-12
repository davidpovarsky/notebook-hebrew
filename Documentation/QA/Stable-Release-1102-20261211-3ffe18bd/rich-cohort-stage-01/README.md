# Rich-cohort input staging

Source-only derivative of the executed cold file stage (329a/560a), using the accepted persisted Archive stage caller (8481). Apple remains the sole execution owner. Nothing in this packet grants a Mac operation.

## One eligible first phase

Stage exactly 30 files (42,161 bytes) into the new cohort inputs: unchanged 06bb AppleScript, 8d12 Python, 4e26 manifest, original 26 binaries, and 966-byte F-RICH HTML. Every input is hash checked on GCP, transported as opaque bytes, and checked after an exclusive new write. The old cohort's state/session, eight managed files, 97-byte local note and configuration remain exact before/after under its existing read-only ledger lock. No AppleScript, syntax compiler, Notes event, app launch, sync or fixture write occurs.

The original stage limits remain 120 seconds whole, 100 active, 20 closure; .25GiB RAM and 32 MiB NEW. Mac1 floors remain 4 GiB disk / 2.5 GiB RAM plus ordinary and fresh actual peers. The GCP caller retains 112 MiB plus admitted peers at entry, 96 MiB plus peers while running, and a 16 MiB evidence cap. Forecasts are not observed fit.

## Runtime interface (not admitted)

`/usr/bin/python3 RUN-FILE-STAGE.prepared.py <fresh-AD-outside-E> <new-absent-GCP-E>`

The GCP evidence parent must already exist. The example AD is deliberately false with null times/peers. Root must supply the actual allocation, explicit +00:00 dates, fresh deadline, peer evidence and ordinary budgets (at least 512 MiB disk and RAM). One stage runs, followed in the same caller by independent physical closure and two local process observations. Provider natural terminal must still be retained by the execution owner. A partial or unknown result is preserved without retry or successor. A resource FULL never promotes a failed stage.

## Next operation is separate

The producer's exact later caller is `/usr/bin/python3 <inputRoot>/synthetic_notes.py <mode> --fixtures <inputRoot> --evidence <newRoot>/rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c --account-id <observed-explicit-id> --deadline-utc <fresh-deadline>`. That unchanged Python wrapper calls `/usr/bin/osascript <inputRoot>/native-notes.applescript ...`. No account ID or caller permission is supplied here. The initial inspect-folder operation and any new same-caller no-prompt privacy qualification need their own source review and actual admission. Producer limits remain 25-second AppleEvent, ≤32-second subprocess, ≤120-second operation, ≤3 calls and ≤1 Notes write.

## Validation

Only GCP source/JSON/syntax, exact payload hashes, consumed-field checks, helper equality and reversible diff application were checked. Five original stage helpers and seven caller helpers are byte-identical. All Mac, Notes, syntax and product acceptance are NOT_RUN. `STAGE-BINDING.diff`/inverse contain the complete source delta; `OPERATIONAL-EXCERPT.diff` elides only the old embedded payload for easier review. The frozen 1102/product/PR12/PR13 branches are not changed.
