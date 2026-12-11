# Native two-hour soak: finite observer implementation

Status: source implementation, focused Linux controls, and bounded actual Mac
metadata API qualification. No Notebook observer, application launch,
synthetic-library copy, two-hour campaign or eight/twenty-four-hour extension
was executed by this delivery. This is QL-04-STRESS work, not an additional
pre-release gate.

## Existing work retained

The original frozen application remains
`f0b1de974750e5430bdfc747a3568e60aaba4f57`, with the original 710 source inputs
and 134 app/framework/extension members. The existing Recovery200 controller,
the four-window native pass, PDF/attachment/1,000-document pass, 10,000-note and
100-ACK evidence, and 90,048 component operations are unchanged. Component
operations are never added to the full-app action counter.

The implementation imports the exact qualified original native helper
`mac_recovery_200_trusted_observed.py`, SHA256
`cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381`.
Its original trusted Sentinel-sudo → Aqua501 → m1 route, selected-PID observation,
real AppKit activation/hide/termination, AX readback, source/app identity checks,
and exact-scope closure are reused. Its source and the original 200-cycle
scenario are not edited or relabeled as a soak.

## What the new code does

`mac_soak_observer.py` executes one finite observer of at most 3,600 seconds,
including a 60-second closure reserve. The two-hour campaign requires 7,200
observed seconds in a 7,440-second campaign envelope, with the original
180-second initial startup allowance. Both UTC and monotonic boundaries are
recorded; a wall-clock correction cannot extend the monotonic envelope. All
persisted timestamps and cross-observer deadlines use the common boot epoch
from POSIX `clock_gettime_ns(CLOCK_MONOTONIC)`. The unchanged helper's local
operation deadlines continue to use its original local `time.monotonic()`.

Every five observed minutes, a burst performs twenty meaningful native actions:
open/edit/save four actual documents, open and navigate one PDF, reopen and
read back the four saved documents, and actually hide/foreground the app. The
four documents include the rich attachment note. The accepted three-, sixteen-
and sixty-four-page PDF fixtures rotate. Technical keystrokes, inventory reads,
readiness probes, resource samples, waits and historical component operations
are not counted as domain actions. Selected, acknowledged dispatch and verified
outcomes are separate; uncertain writes and unsaved edits are retained and
cannot be replayed by a successor.

The same app PID must retain the same public `proc_pid_rusage` process-start
absolute ticks, executable, bundle and library path. RSS, physical footprint
and raw CPU counters are distinct measurements. The ctypes structure follows
the actual Mac2 Xcode SDK `sys/resource.h` `rusage_info_v0` and `libproc.h`
declaration read on 11 December 2026. Header SHA256:
`1067178025c5fd88c9a1b8206a07c2695ef94dd471fe2783f06c512995382961`.
The actual original Xcode Python 3.9.6 toolchain executed this exact measurement
function on an owned self PID at 01:25 UTC on 11 December 2026. The result
confirmed the 96-byte layout, stable birth identity, positive RSS/footprint,
real file and directory fsync, atomic replacement and immutable-write refusal.
This qualifies those metadata operations only; Notebook execution remains open.

## Actual clock defect and qualified correction

That metadata run exposed a real platform difference: this Python 3.9.6
`time.monotonic_ns()` starts from each process's own origin. Such values cannot
be persisted as common timestamps across successive finite observers. The
adapter now requires the public POSIX shared boot clock, records an explicit
clock domain in the plan/state/handoff, rejects a legacy offer, and derives
the handoff deadline from its shared start plus 3,540 seconds. There is no
fallback to a local clock. Original resource guards and Recovery200 are unchanged.

The correction was exercised by two overlapping owned Python processes on
Mac2 at 01:29:13–14 UTC. Both observed the same live synthetic Python subject
and exact start ticks. All four shared-clock samples fell inside the parent
process's before/after brackets. The old local values actually jumped backward
from 300,781,208 to 39,027,083 ns when the successor started. The unchanged
accounting accepted 466,744,000 ns of observations and excluded the complete
311,197,000 ns handoff gap. This experiment has zero Notebook or two-hour credit.

Retained exact receipts:

- `mac-soak-native-api-qualification-20261211.json`, SHA256
  `78751e653e1ded683ac5de1390b75b8512ddfc94b29e81d7b69482428a6f6324`.
- `mac-soak-native-clock-qualification-20261211.json`, SHA256
  `00f4fc6dfc260445a42bb3d433a407930d4f36454ee54db4a7b096c20989d979`.
- `mac-soak-native-api-closure-20261211.json`, SHA256
  `0b98b0cc318de86a5ee7e1b75aab435272e43337ed2906b61ab6ecbd170949be`.

Both metadata controllers and all three owned child PIDs were absent in two
later external signal-zero checks. Source and evidence were copied byte-exactly;
the original failed/qualified receipts were not rewritten.

The two-second sample cadence and explicit ten-second observation-gap bound
are accounting rules, not application speed thresholds. Every unavailable or
long interval is excluded in full. An observer handoff is an explicit excluded
gap even when the app survives. A changed PID/start identity ends the cohort.
Readiness requires a real foreground window, exact AX body and an actual PNG
capture. PDF captures and native PDFKit observations are retained; a PNG header
or log is not represented as automatic visual pixel acceptance.

## Safe handoff between finite jobs

The controller never creates a service, detaches a worker, extends a Sentinel
timeout, starts the next observer or silently grants an eight/twenty-four-hour
phase. The root coordinator must use a new finite tool call and a fresh actual
GUI/resource join for every incoming observer.

1. The outgoing observer stops new bursts after 3,300 seconds, seals an offer,
   retains the app/resource reservation and continues observations briefly.
2. A genuinely started successor verifies source/app/corpus, existing trust,
   fresh root admission, exact process lifetime and the offer hash. It writes
   a unique `HANDOFF-READY.json` and waits for the runtime lock. It does not
   mutate or launch the application while the predecessor owns the lock.
3. The predecessor joins its sampler, rechecks the original resource guard and
   clean saved boundary, seals immutable `SEGMENT.json`, records transfer and
   releases the lock. The successor verifies the sealed parent hash and current
   inventory, acquires ownership, then acknowledges it before native work.
4. With no ready successor, the outgoing observer normally closes its exact
   app and returns an honest partial receipt. A ready successor that never
   accepts is cancelled under the reacquired lock, then the app is closed.
5. If ownership/acknowledgement becomes uncertain after lock release, the old
   observer neither closes the successor's app nor overwrites its campaign
   checkpoint. It records `HANDOFF_UNCERTAIN_EXPLICIT_ROOT_RECOVERY_REQUIRED`
   with the exact retained scope. This is a failure requiring root reconciliation,
   never a released budget or a two-hour pass.

`runtime.lock` enforces one writer; unique observer IDs and immutable receipt
paths refuse duplicates. The durable journal persists each selected action
before dispatch, an acknowledgement after the native dispatch returns, and its
actual proof before clearing the pending action. Parent receipts are SHA-bound.

## Inputs still required before native execution

The prepared plan deliberately has `rootGUIAdmitted=false` and missing actual
Recovery200 and fixture-isolation receipt hashes. It cannot be launched as an
accepted run in this state. Before admission:

- Obtain the real Recovery200 terminal success and physical closure on the
  unchanged product. The old pre-entry refusal and all earlier failures remain.
- Make one fresh, separately admitted synthetic fixture copy. The original
  library is the accepted `mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library`.
  The new library must have all 1,043 matching relative files. Every copied
  file must have an independent inode; a hard-linked original is refused.
- Write the fixture manifest as `{ "sourceSHA": "f0b1de...", "files": {
  "relative/path": "sha256" } }`, using the full source SHA. Record a distinct
  isolation receipt with `originalLibraryPath`, `isolatedLibraryPath`,
  `verifiedMemberSHA256` (the manifest file SHA) and
  `distinctPhysicalDestination=true`. Hash and retain both actual receipts.
- Stage the two new modules beside one another. The original helper and v7
  prepared artifact plan are already staged on Mac2 under their exact original
  filenames. Do not rebuild the application or alter its QA defaults.
- Fill only the missing real input receipts and current root admission fields,
  then freeze/hash that concrete plan. Each observer uses the same campaign
  contract; only admission time/reference and peer growth may change.

The original 1 GiB owned RSS, 128 MiB new working-file allowance, 2 GiB RAM and
4 GiB disk entry margins remain. The runtime keeps the original 2 GiB disk
floor, 20-second critical-pressure and 30-second unavailable-observation stops.
Existing and concurrent peer allocations must be reconciled by root; these
values do not reserve a Mac by themselves.

First admitted job (original Sentinel `sudo:true`, `background:true`, timeout
3,600 seconds):

```text
python3 mac_soak_observer.py --plan SOAK2H-admitted-observer01.json --observer observer-01 --successor observer-02
```

When the real offer exists, root verifies its file SHA and starts the next
independently admitted finite job. Repeat with a third observer only if required
to reach 7,200 observed seconds, while retaining the original campaign deadline:

```text
python3 mac_soak_observer.py --plan SOAK2H-admitted-observer02.json --observer observer-02 --successor observer-03 --attach-offer /exact/campaign/observer-01/HANDOFF-OFFER.json --offer-sha256 EXACT_FILE_SHA256
```

The ready packet additionally binds the canonical JSON content hash of the
offer. Both values are explicit, different representations; neither is guessed.

## Focused source verification

The original `python3 -m unittest -v test_soak_protocol.py` run passed 24 source controls:
actual OS cross-process lock exclusion, exact handoff/parent receipt binding,
PID reuse, wrong library, observation gaps, duplicate/backward samples,
unacknowledged or uncertain actions, unsaved edits, failed-parent refusal,
pre-dispatch evidence failure, immutable receipts, absent successor closure and
protection of successor data/app after an uncertain handoff. Native callbacks
in the final two adapter control tests are spies; they are not native app tests.

The additive clock correction runs six focused `test_soak_clock` controls:
shared-clock selection, refusal without a usable shared API, invalid values,
actual handoff deadline construction, legacy-domain refusal before native lookup,
and exclusion of a handoff gap despite a new process origin. The two existing
adapter closure controls are rerun because their execution loop now reads the
shared clock. The unchanged pure protocol controls retain their original receipt.

A two-hour result requires both actual time/action reconciliation and physical
closure. Even a real pass provides no eight/twenty-four-hour, 5,000-event,
save-boundary/ACK-fault, iOS orientation, physical-device, sanitizer or provider
reconnect acceptance. Those original gates remain separately open.
