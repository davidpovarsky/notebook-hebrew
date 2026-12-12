# Exact recorded-scope kernel observer — source only

This is a narrow alternative to the failed `020f` whole-host `ps` census. It preserves that source and actual `3a67ff1e0fce2d0f20ed2982ad95b9dd5db348bd` failure. Nothing here has executed on a host. Admission is false and Root must grant a separate one-use observation.

## Scope and caller

The request pins the ten numeric PIDs and six actually observed PGIDs from the immutable latest actual. Five births are known; the other five remain unknown. The expected inherited group of PID 29630 is descriptive only. The same root Python/host contract and SHA-pinned cc0d31 process-identity module are reused. The observer emits its own entry, then queries only the recorded IDs plus its own identity cross-check. It spawns no children and invokes no ps, GET, Notes, UI, signals, or filesystem writes; Python bytecode output is disabled.

Use `bindLateASC02Observer(files, request)` in `DISPATCH.js` with exact UTF-8 `OBSERVE.template.py` and `REQUEST.prepared.json`. Only `authorized`, `rootAuthority`, `createdAtUTC`, and `absoluteDeadlineUTC` are filled at an explicitly authorized dispatch. The same direct provider/host/link and 60-second timeout remain. The binder returns source/bootstrap/command for in-memory custody; it does not dispatch.

## Kernel evidence

Apple's immutable XNU source is linked and hashed in SOURCE-PROOF. `proc_pidinfo` flavor 3 with argument 1 includes zombies. A numeric PID is absent only when the original identity helper returns None and the direct call returns zero with ESRCH. A valid current identity, including a reused numeric PID, blocks closure. The struct size/offsets and the observer's original identity are cross-checked before the target queries.

`proc_listpids` type 2 filters the exact process group across active and zombie lists. A positive fixed 1024-byte buffer avoids the NULL-buffer all-host size query. Zero bytes with errno zero qualifies empty membership; any error, invalid length, saturation, or member prevents return. Only bounded numeric identities/counts/hashes are emitted, never unrelated process command lines.

The Apple header labels this interface private and subject to change. Runtime availability/ABI support is therefore unproved until the actual call; unsupported behavior refuses. The two complete observations are separated by at least five seconds. The observation deadline is set once at confirmed entry to min(entry+20s, fixed transport deadline). Wall and monotonic checks cannot reset it. The original .25 GiB RAM / 16 MiB NEW ceilings remain; planned disk writes are zero and stdout is capped at 32 KiB. Each query retains a four-second elapsed qualification check. This cannot interrupt a blocked kernel call without forbidden signals or new children: a delayed or missing return stays HANDOFF and the 60-second provider boundary remains authoritative.

## Acceptance limits

Only `LATE_KNOWN_SCOPE_RETURN` with two complete empty samples, a true new-window deadline check, and a genuine natural successful/untruncated provider terminal can support a new late return of the recorded scope. No original timely FULL, ASC GET, global idle, escaped/other-group descendants, namespace absence, or retry is established. Unknown/error/nonempty outcomes stay HANDOFF. All earlier failures and their consumed grants remain intact.

The source/diff and binder checks are static only. The expired serialization is 12568 bytes of Python, 17017 bootstrap bytes, and 17079 shell bytes, all below the original 131072-byte caps. No Python, Darwin, provider, or host operation was run for this publication.
