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
of its recorded admission. The launcher requires1480–1500 seconds remaining;
the actual GUI worker independently requires1420–1500 seconds remaining, so a
submission delay cannot consume the worker's full original window unnoticed.

The worker minimum is native900+60+180 + metadata120 + two original20-second
cleanup allowances + terminal30 + independent return90 =1420 seconds. The
launcher additionally reserves its two original20-second commands and one
original20-second cleanup. Before every metadata or native child, the adapter
requires all still-pending native deadlines, the unspent metadata budget and
the160-second cleanup/terminal/return reserve. It refuses before child creation
when that complete budget is missing; it never truncates900/60/180 to fit.

The window is anchored once to monotonic time; a wall-clock correction cannot
extend it. One one-shot SIGALRM ends new worker activity140 seconds before the
window end, leaving original cleanup20, terminal30 and independent return90.
The launcher has its own one-shot cutoff preserving the full worker minimum.
The timer raises the existing cancellation route through unchanged run_owned.
It is never restarted during cleanup; no further metadata/native child may enter
after it fires. A final observation interrupted by expiration records failure
and CLOSURE_NOT_PROVEN. There is no hard os._exit and no timer-based claim that
a process or group returned. Terminal recording is best effort on a failing
filesystem; the outer original observer must still verify actual worker exit
and run the unchanged independent return reader within its reserved interval.
A missing, late, or incomplete return remains unqualified, not a resource release.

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

CONTROL-SOURCE-CHECKS retains the original811f19 source-only checks, including
exact-count qualification and lifecycle counterexamples; these historical checks
are not relabelled as a successor execution. WINDOW-CONTROL-CHECKS records22 new
timing-boundary checks and one real finite Linux POSIX child cancellation through
unchanged run_owned, including reap/group absence and refusal of the next child.
Neither receipt is an Apple compile or Native acceptance.

The811f review found a concrete defect:1140 seconds covered only the three native
deadlines, omitted metadata/cleanup/return, and capacity() only checked whether
the window had already ended. That candidate was never entered on Mac. This
direct-source successor changes only worker/launcher timing and its documented
bindings; verify_return.py, original drivers,451 source inputs and the3 actual
AppKit cases remain byte-exact. No old receipt or failure is overwritten.
The preparation's first mode assertion and wrong manifest-locator read are
preserved separately under the private build directory; the final private
working-tree modes were normalized to the original Git modes.
