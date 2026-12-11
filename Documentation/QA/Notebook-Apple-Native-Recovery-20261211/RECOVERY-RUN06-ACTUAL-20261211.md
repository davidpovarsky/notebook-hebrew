# Actual fenced recovery and JSON return — 11 December 2026

RecoveryRun06 completed the original QA resumeSync once. It preserved session 6D04AF39-6A25-4729-A2F5-E22210403E3D and moved lease epoch 11 to 12, retired only claim 26851D89-4545-4F3F-8E02-5D2C96444787, and returned to waitingNext at batch 7. Both completed PDF and English receipts, the manifest, state52d04, all five managed files and the importOnly/batch1/automatic=false configuration remain exact. No new note import or ACK occurred.

The actual native command entered at 13:16:19.576 UTC and exited0. The original controller completed in 6.905 seconds under unchanged60 native/80 active/40 closure/120 whole limits. Its deliberate retained output contains211 bytes of JSON: session6D04, epoch12, batch7, waitingNext, two committed, three total, zero deferred, canResume=true, updatedAt13:16:22Z. The decoded9-field progress equals the stable durable session after only the original documented Foundation-Date to ISO8601 conversion.

## Evidence

- RUN-RESULT.json: d1275c51162457821ab2c865edc2f093d0a1f0e469352b9d3b6b6d9c55868de3.
- RECOVERY-QUALIFIED.json: 04e6afbc485ffa81f267e04ba65d8ad22ff867c03dd9672a6c7f1fad8ea933d2.
- PHYSICAL-CLOSURE-FULL.json: 0c1036745ca8635778e4102983b8296ad0cbd11c1cbfe6737cd994caff805f07. All14 recorded PIDs and13 PGs were absent in two observations5.209 seconds apart, including the eight finished observer helpers. No signals were sent by this independent closure.
- LOCKED-DURABLE-RECONCILIATION.json: 89d160e5dfa5b01fe4ff008e28e443c6c3277d589ce3e4a94ee63ea437cb89e5. Two stable reads acquired the existing no-follow sync.lock without creating or replacing it.
- Current session: ca1d10e0d88058e2565b308d21500815d3bbf43d1230038247cde62163066532.
- Retained211-byte JSON: 968f751bf5ba261e8d488dfedf90f667e55d625c2e0167285bcd02b8cb6e5f50.
- Original output custody: 46a7fd07ad0aa5239a9abed13ea942aef242daf684823e2b0e8ac8d3384dfe64.
- Native mirror: eed2754f316e039cba11fec16b713c314f5bc18898fdeb8f19087d218b5d41e9,49 files/280,289 bytes.

## Original output path and retained failure

The controller observed the original CLI-OUTPUT.txt, copied its211 bytes to CLI-OUTPUT-RETAINED.txt and recorded matching hashes. A separate immediate read also observed the original complete JSON. A later read-only qualifier found the original path absent and failed with FileNotFoundError. The exact failed source, provider traceback and later absence receipt f63777d6cbfd7afc8e5d16a75cb841b69c415d91070ebd62d20052b7fc1f7321 are preserved. Nothing reconstructed or recreated the original path.

Final qualification uses the deliberately retained byte-identical output and the already recorded original custody. It proves that this invocation returned the expected JSON; it does not claim continued existence of the original diagnostic transport path. The cause of the later disappearance is unknown. There was no workflow replay or additional recovery.

## Permission and source scope

The existing V5 three-action control uses the reviewed canonical TextTokenString output carrier. The source-only mismatch in the earlier V4 bare attachment remains documented separately; the current result does not establish that it was the sole cause of all earlier empty outputs.

The corrected consent driver9e709 was staged with truthful plan954be871. Old unrun driver23c8/plan2d989 and the superseded plan82a280 remain intact. The plan correction changes only bindingOnly and sourceChangeScope, accurately distinguishing the new narrowly recognized output-prompt predicate from runtime binding changes.

Only one standard run-actions Allow was observed and performed during Run06. The one-text output prompt did not appear, so this run does not exercise or independently accept that new predicate. All actual prompt, screenshot, intent and result bytes are retained.

## Next boundary

Manual177 is already installed and its actual177-action graph is qualified, but it has not run. The next separate admission may attempt only the remaining Hebrew/image note in this exact epoch12 session. It must preserve the prior receipts/files and return a nonempty exact durable ACK. Actual materialization, rich image fidelity and Notebook sidebar/rendering/cold reopen remain open.

Original Sync172, Resume4, successful Append67 and uncertain outbox17F remain untouched. All changes in this commit are Documentation/QA; the app product remains frozen at f0b1de974750e5430bdfc747a3568e60aaba4f57.
