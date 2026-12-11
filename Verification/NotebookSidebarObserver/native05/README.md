# Native Sidebar observation 05 and target-title readiness

The real Mac1 observation ran on 2026-12-11 from 04:01:34 to 04:01:48 UTC. Cmd-K, exact native field typing and Return executed once. The first original full-body observation then stopped because the window title changed from the Hebrew application title to LOCAL-000990 between its before and after authority snapshots. PID, birth, foreground, window 5345 and bounds remained exact. The body was read but was not accepted across that transition. No mouse-move or wheel input executed, and no Sidebar gap acceptance is claimed.

All 30 recorded owned PID/group identities were absent in two independent snapshots at 04:03:09 and 04:03:10 UTC. The original Sidebar lock was free; all 1043 original/copied payloads and 134 app members remained exact. The desktop and the finite execution allowance were returned. The complete raw 86-file packet is preserved and independently restored on GCP; archive custody is recorded separately.

## Narrow source corrections

The wheel child now runs with check=False only inside the existing once-only dispatch recorder, followed immediately by the same required zero exit assertion. This retains stdout when an input partially dispatches and fails. It does not replay input or allow subsequent actions after failure. One new inert failed-child/no-replay test passed before the actual observation.

The new target-title readiness check defers the body read while the current exact owned window still carries another title. It returns rc=1, empty output and nativeBodyReadExecuted=false to the unchanged original wait_text loop. That loop alone can retry this read-only readiness within its original, nonrenewed 20-second budget. Each observation retains its original six-second/global deadline. After the target title is ready, the original full body read and complete before/after authority equality remain unchanged. A title change during an admitted read is still fatal.

The new title candidate has not been staged or executed natively. Independent source review accepts it conditionally on actual native execution; it grants no layout or wheel acceptance.

## Qualification accounting

The executed command produced 17 passing invocations covering 12 distinct tests: three new title-readiness cases and nine legacy cases. An imported TestCase fixture caused five explicitly selected legacy cases to be discovered twice. This duplicate count is disclosed rather than reported as 17 distinct tests. The import was changed to a module namespace to prevent future duplicate discovery; no tests were rerun for that correction. The executed test source and original log remain in canonical evidence. The current module discovers exactly its three cases.

HANDOFF.json binds all source, archive and review identities. NATIVE-DIAGNOSTIC.png is the real failure screenshot, not a generated illustration. The product code, original app, source payloads, original f266 body reader, test assertions, resource limits and input guards are unchanged.
