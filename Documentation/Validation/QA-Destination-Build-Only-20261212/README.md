# Exact NotebookKit DEBUG compiler result

The requested compiler command completed with exit code **0** for Notebook `abddfe0dd2c734a9b769dda48efe0137ec776f78`. The GitHub workflow and original `BUILD-RESULT.json` remain **FAILED** because the additional product-path assertion found no library matching `*/debug/libNotebookKit.dylib`. These are separate recorded outcomes; no result has been relabeled.

## Actual run

- CI commit: `99d816af9a661b6cfa8547404277ee2daf38e21e`, a direct child of the requested source.
- [GitHub run 49007347955](https://github.com/davidpovarsky/notebook-hebrew/actions/runs/49007347955), job `150737931693`, attempt 1, public standard GitHub macOS ARM VM, Xcode 27.0 (27A266a).
- Original command: `swift build --jobs 1`, with the original package, scratch, cache, resolution, and update arguments, followed by `--configuration debug --product NotebookKit`. The complete literal command is in the untouched original result.
- Command exit code: **0**, elapsed **439.929886292 seconds**. The full compiler log ends with `Build complete! (403.04 sec)` and contains the actual `NotebookKit-product` build steps.
- All **395** source inputs passed the original comparison; all **four** exact dependency revisions were clean after compilation.
- **Zero tests executed.** No discovery, test process, application archive, signing, merge, or shared-Mac allocation was part of this run.

## Guard failure and limits

The new artifact collector assumed a lower-case `*/debug` directory. The authentic accepted donor recorded its test executable beneath `derived/out/Products/Debug`. That discrepancy explains why the collector's path assumption is unsupported by the actual original route. The current compiler log does not print a dynamic-library path or hash, and the finished VM was not probed again. Current artifact custody is therefore **not established** by this evidence.

The assertion stopped execution before the following growth-budget calculation and the build worker's next `verify_ci` call. Those checks are not claimed as completed. The original `finally` source check and the independent physical closer's `verify_ci` both completed successfully. No automatic retry is authorized or performed.

## Physical return and raw provenance

The independent original closer completed at **18:09:28.662179 UTC**, without signals. It recorded two empty owned-process samples, removal of the exact GUI job, the available original local lock, unchanged source and controls, and allocation zero. GitHub then recorded the job and run as completed/failure, updated at **18:09:42 UTC**.

All **23 original emitted files** are preserved under `actual-run-49007347955/`, along with the complete original GitHub job log, terminal API response, and the extraction index. Original whitespace and ANSI sequences are retained. `RAW-EVIDENCE-INDEX.json` documents removal only of GitHub's timestamp prefix and the single newline added by the original emitter; the independent original result, compiler-log, and coordinator hashes match.

This is evidence for the exact requested DEBUG compiler command and its physical return. It is not a passing CI status, a native-test result, a current dynamic-library hash, or full application acceptance.
