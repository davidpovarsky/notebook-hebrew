# Original UIKit selection oracle — CI03

**Native executed and failed: three starts, zero passes, three failed cases;
independently physically closed.** These are actual assertion failures, not a
no-start timeout. Raw XCTest and the xcresult tree/summary agree. The original
strict qualifier correctly refuses acceptance.

Foreground grid activation succeeded. Endpoint assertions disagree with the
native UITextView oracle on writing direction (custom RTL1 versus native0),
vertical origin and height (for example y+1 and 19.09375 versus21), and some
horizontal edges. Original whole-cell geometry and source/session assertions
were not removed. Native endpoint-caret envelopes versus glyph selection
geometry require further diagnosis. This receipt does not assign an unlabelled
loop iteration a word or direction, or infer an oracle fault from missing
selectedRange assignment.

## Exact run and retained source

- Source: 20df503b2fddeda67655e65321ea084c8ef31533.
- CI controls: 13815230001a18a30545624334f7e8149b2f67b0.
- Run: https://github.com/davidpovarsky/notebook-hebrew/actions/runs/49144533828 (attempt1), job151176981002.
- Native xcodebuild exit65, natural 245.9710945s; timedOut=false, original360 deadline unchanged.
- Artifact16689905272: 110849873B, SHA256 646e871c463bd49842069636f6e772e5b367282570c909d7d6f0f738ffde97f6.
- All 1302 raw evidence entries verified by size and SHA256.
- All15 control hashes match the frozen commit.
- Products:319 members; every member CRC/mode/bytes/hash and donor manifest verified.
- Retained manifest SHA256 73b356b781365c3653c3debe34ad6d9e6e03081b60e047f5530c324d60b585cd.
- Physical closure SHA256 5b88c89a227ca05acf8ff4656367a6d23047f1572cc2e57d76e675e5c06e6cbb.

No BFT was repeated. Existing Products were requalified against exact source,
original descriptor, four pins, Xcode27/runtime and four signatures. Original
failed/no-start attempts remain separate and unchanged. The corrected
coordinator reporting records executed failures without changing acceptance.

Physical closure proves original source unchanged, original children reaped,
two absence samples before and after native state return, GUI labels absent,
owned iPad Shutdown, local lock available and next allocation0. All native child
exit records remain. Shared Mac allocation is0.

## Evidence and custody

Complete raw evidence and xcresult are in raw/. EVIDENCE-INDEX.json is the
producer manifest. RAW-XCRESULT-INDEPENDENT-QUALIFICATION.json is a separate
readback and never rewrites original receipts. GCP-CUSTODY-QUALIFICATION-01.json
records transport/member verification. Products.zip and the provider archive
remain retained at /mnt/development/projects/evidence/notebook-uikit-selection3-ci-ilan-3ebed39c/reuse01.

The first full-log transfer refused terminal escape sequences, yielding empty
FULL-JOB.log. Its failed receipt and empty file are preserved. FULL-JOB-RAW.log
was retrieved into a new file using gh --allow-escape-sequences, redirected to
disk. Native execution and the downloaded artifact were not repeated. Raw
evidence bytes are unchanged.
