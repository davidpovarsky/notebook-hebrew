# Original AppKit SaveRequest3 adapter

Status: **prepared for source/control review; Apple execution NOT_RUN**.
The candidate is source `00bbf358cfa5ea62ce10aeeb3e7e46bf3834c8d5`, parent
`b7d5a7fa98dda27c34873b32fb8e011323bdb8d2`. The control commit must be a direct
child of that source and may change only this control directory. The source
manifest contains **451 original inputs / 9,119,784 bytes**, including the new
original NotebookKitTests fixture. No current Mac admission is supplied.

## Original execution route

`original_swiftpm_worker.py` is the complete, unchanged accepted Native01 worker
from `Documentation/Validation/RichTableLayout-20261213/Native01/worker.py`
(SHA256 `6239c30172d81c3b2c583b5e53524b95f62ff1d81d6231f1860827d8aa9f76cc`).
It is retained as evidence and is not the executable entry here. Its global
process inventory can block on the current shared Mac. `ORIGINAL-TO-ADAPTER.diff`
makes every adaptation explicit.

`original_uikit.py` remains byte-for-byte ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4.
The adapter calls its original public libproc Darwin identity, unchanged
`run_owned`, reaping/group return, source snapshot and four-pin graph checks.
It does not execute that module's UIKit command or renderer. Module root/evidence
locations are explicitly rebound to this private namespace. Its metadata helper is
bound to the same unchanged `run_owned`, with unique receipt names, individual
20-second limits and a separate aggregate 120-second metadata budget. Native
commands retain their own original deadlines.

The only executable application package is the original SwiftPM NotebookKit.
Its original Package.swift, Package.resolved, resources and test target remain.
The four revisions are recorded in EXPECTED.json. No Hanlin package/cache is read.

## Exact three cases

The filter is `NotebookKitTests.NoteExporterSaveRequestTests`:

- `testCurrentSaveRequestWritesOriginalPDFAndPNG`
- `testRetiredSaveRequestCannotUseItsChosenFilename`
- `testSaveRequestRefusesReentrantOriginalResolverLoad`

The fixture is the unmodified source00bb file in the original SwiftPM test target.
It exercises the real SaveRequest transaction called by NSSavePanel's completion,
real PDF/PNG rendering and atomic publication, retired source/delegate/folder
requests, and reentrant original resolver loads. It does not automate the full
SavePanel UI, establish a user approval, qualify window-close/deallocation
semantics, or qualify late print-panel rendering. Those boundaries remain open.

Original shared common arguments, with private paths substituted:

```text
--jobs 1
--package-path <root>/source/Packages/NotebookKit
--scratch-path <root>/derived
--cache-path <root>/packages
--disable-automatic-resolution --skip-update
```

Commands and deadlines:

| Phase | Original command | Limit |
| --- | --- | --- |
| Build | /usr/bin/swift build <common> --build-tests | 900 seconds |
| Discovery | /usr/bin/swift test <common> list --skip-build | 60 seconds |
| Native | /usr/bin/swift test <common> --skip-build --filter NotebookKitTests.NoteExporterSaveRequestTests | 180 seconds |

Discovery must contain exactly the three original method identifiers. Raw XCTest
acceptance requires native exit0, each expected case started and passed exactly
once, with no failure, skip, duplicate or unexpected start/terminal. A timed-out
test with zero starts stays NOT_RUN. Build, discovery, execution and physical
return are distinct receipts. Prior Native01 four-case PASS, Kit141 and UIKit
cohorts are not rerun or attributed to this source.

## Private namespace and admission

The fixed Mac1 namespace is
`/Users/m1/builds/notebook-appkit-save3-ilan-3ebed39c`.
Source is under `source`, fresh scratch under `derived`, and the private four-repo
cache under `packages/repositories`. `native01`, `launcher01`, and `return01`
are separate exclusive evidence directories. Mac1 hostname is
`109bcd84-6a7a-475f-9c53-0cf427912d04`, UID501; the worker must actually observe
Aqua/managerUID501. Existing Xcode27.0 build27A266a is required.

The source is transferred through the existing authenticated Git route, on the
published preparation branch, with a depth of at least three so control/source/
source-parent objects are present. Use the existing sparse roots in the manifest
plus this control directory. Verify every original byte, blob, mode and private
path before entry. This directory itself does not clone, copy, install or submit
anything during import or source checks.

Only the four original bare repositories may be copied from the owner-qualified
Native01 cache into the private cache; no original cache is modified and no old
build product is treated as a new compile. The current owner must qualify actual
custody/absence of writers and record the finite copy separately. Copies must
be independent, without alternates, hard links or symlink aliases. The adapter
revalidates exact original remote URLs and pinned commit objects, then all four
clean checkouts after the build. A cache-custody receipt and current named peer
forecasts must be pinned in ADMISSION.json.

Original Native01 budget: work2GiB RAM plus separate1GiB RAM reserve, new4GiB disk
plus retained4GiB disk reserve, jobs1. Named remaining peer RAM/NEW are added.
Fresh original counters are free+inactive+speculative pages times vm_stat page
size, pressure exactly1, available RAM at least own+reserve+peers, and free disk
strictly above own-new+retained-reserve+peers. The same conservative original
minima are rechecked before the test. This is an admission forecast, not a hard
RSS cap or a measured peak. No historical40GiB threshold is introduced.

ADMISSION_TEMPLATE.json deliberately has status PREPARED_NOT_ADMITTED, null
current identity/timing/review fields and no forged ready cache/peer receipt.
It is not an executable admission. The eventual ADMISSION.json must contain the
reviewed control SHA, exact runtime hashes, matching Python, real current
forecasts/custody and an actual reviewed window. Entry must be within90 seconds
of its recorded admission, with at least1140 and at most1500 seconds remaining.
The native900/60/180 and separate metadata120 budgets are unchanged; the remaining
window is checked again before the test, and no phase borrows another's budget.
The outer caller must allow original child cleanup and its own independent return.

## Entry and return

Only after source/control/resource qualification, use the actual pinned Python
with `-B .../make_launcher.py --submit`. This creates exactly one private plist,
checks the actual label absent, persists bootstrapAttempted before bootstrap and
submits into existing gui/501. Label and ProgramArguments are read back from that
same plist. The label is
`com.notebook.qa.appkit-save3-ilan-3ebed39c-native01`.
A failed launcher is not proof that a bootstrap never entered; its attempt must
be joined to actual worker/GUI receipts.

The worker owns the private native lock. Every Git/toolchain/capacity/native child
uses original birth/parent/group qualification and reap records. The aggregate
result never claims its own process has returned.

After the worker's terminal receipt, run `verify_return.py` through a separately
bounded original observation. It joins the actual worker and launcher entries;
requires original lifetimes absent twice; checks every known child reaped and
its original group absent; joins the exact GUI label/program; unloads only that
completed owned label; verifies label absence, source/lock bytes and the private
lock free; and rechecks all return-reader children. A same-birth process that
changed group remains live. EPERM/unavailable identity or remaining groups
refuse physical closure. No fresh SDK query is required for return.

The return reader records its own Darwin identity and explicitly leaves its own
exit for the external caller's independent birth/absence observations. Failure
keeps RETURN-ERROR with CLOSURE_NOT_PROVEN. No script deletes source, caches,
products, prior receipts or another owner's work. Launcher/return metadata bounds
are20 seconds per child and are separate from the native phase limits.

CONTROL-SOURCE-CHECKS records19 source-only checks, including exact-count
qualification and lifecycle counterexamples. It is not an Apple compile or test.
The preparation's first mode assertion and wrong manifest-locator read are
preserved separately under the private build directory; the final private
working-tree modes were normalized to the original Git modes.
