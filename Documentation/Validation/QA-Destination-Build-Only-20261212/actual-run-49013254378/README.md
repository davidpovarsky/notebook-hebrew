# Corrected QA destination DEBUG build — actual result

The single authorized corrected BUILD_ONLY run passed for exact product `abddfe0dd2c734a9b769dda48efe0137ec776f78` (parent `9ce5592d82d6078b305095f630feb9f75f7dfabb`). CI `2fd19539f43c9195f668d5d4a29b9b7c3a5c591a` is a direct child of that product and adds only the six reviewed CI files.

- [Actual run 49013254378](https://github.com/davidpovarsky/notebook-hebrew/actions/runs/49013254378), job `150757335136`, attempt 1, GitHub conclusion `success` at 2026-12-12 19:14:47 UTC.
- Original compiler command returned 0 in 403.857971541 seconds. The original output query returned 0 in 5.126431958 seconds with the same build arguments plus `--show-bin-path`.
- Original result: `BUILD_PASSED_TESTS_NOT_RUN`; executed tests: **0**. This is compilation of DEBUG NotebookKit, not UI/native/app/archive/signing acceptance.
- Actual output: `derived/out/Products/Debug/libNotebookKit.dylib`, 51,057,104 bytes, SHA256 `39f7550cb3e231e00fb7bc1815f1bad3ef73af5201bbb3f9dd84b7289ea7d187`, as hashed by the original worker. The binary was not downloaded from the disposable VM.
- All 395 source inputs remained unchanged and all four original dependency pins/checkouts were clean.
- End-of-build owned allocation was 752,898,048 bytes within the original 2,684,354,560-byte growth allowance. This is not a measured peak or a hard memory cap.
- Independent physical closure completed at 19:14:38.552364 UTC: two empty owned process/group samples, GUI removed, original local lock available, no cleanup signals, next allocation 0. GitHub subsequently completed the observer step.

## Provenance and preservation

`GITHUB-JOB-150757335136.log` is the complete decoded GitHub job log, including its original UTF-8 BOM and ANSI/text bytes. The 23 files in `original/` were reconstructed from the original emitted log groups by removing only GitHub timestamp prefixes and the emitter's one extra print newline. Their recorded command-log hashes and receipt backreferences were checked. `ORIGINAL-EVIDENCE-INDEX.json` binds every reconstructed file; `INDEX.json` binds this complete local evidence leaf.

The pre-dispatch review is preserved exactly. The only warning accommodation accepts at most one occurrence of the exact previously observed `--skip-update` deprecation diagnostic, records it, retains the full query log, and still requires one absolute confined output path. The actual query emitted exactly that diagnostic and one path.

The prior failed run `49007347955` remains immutable and is still failed. Unreferenced candidate `33b51e76e8f937cf47b45d615d605d03860d1675` was never dispatched. Coordination authorization `ROOT-PR15-BUILD-ORACLE-A8C4-3ffe18bd` is consumed once by this run; no retry is authorized or performed.
