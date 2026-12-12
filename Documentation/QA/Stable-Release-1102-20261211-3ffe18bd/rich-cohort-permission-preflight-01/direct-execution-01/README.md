# Direct read-only Notes permission execution binding

This is source-only preparation for one nonprompting permission observation by `/root/apple_notes_sync`. No runtime admission, Mac invocation, Notes event, fixture creation or producer execution is supplied.

The two permission helpers are byte-identical to commit `4104663bb77b36624af25100d6f063141dff313f`: JXA `fbe49607` and Python `f3a0e90d`. They call public `AEDeterminePermissionToAutomateTarget` at most once with `askUserIfNeeded=false`, targeting only the single already-running Notes instance. Unknown, absent, raced, denied, would-prompt or unsupported cases remain blocked.

## Exact caller boundary

The fixed launch chain is Sentinel's authorized direct Mac1 root Python provider, then `/bin/launchctl asuser 501 /usr/bin/sudo -n -u m1 /usr/bin/python3 <control>/permission_preflight.py`. That unchanged Python helper invokes `/usr/bin/osascript -l JavaScript <control>/permission-preflight.js <nonce> <python-pid>`. No `-H` is added. Root confirmed this exact4104663 chain after Apple withdrew a generic historical `-H` carryover.

A later producer must match the declared provider, Aqua bootstrap, UID and executable chain. A different caller receives no transferable permission claim. Even a matched noErr result is only a time-local observation, not permanent permission, a producer grant, or Notebook/Shortcuts acceptance.

## Existing authority and preserved inputs

The phase binds the verified rich-stage RESULT `5bf24365`, independent physical `d6275f85`, aggregate `4302a425` and genuine provider `572b38c2` from canonical `9ad523fc`; complete actual companions are at `6bee52e1`. The Mac's retained raw files are hash-checked before work. The exact staged `synthetic_notes.py`, `native-notes.applescript` and fixture manifest are read only for identity and unchanged-content checks. No account, folder or source ID is fabricated. Their later producer commands remain uninvoked.

## Finite execution and evidence

The binding reuses F462's direct process, metadata and closure mechanisms. Whole/active/closure bounds stay120/100/20 seconds, own forecast .25GiB RAM/32MiB NEW, Mac1 OS margins4GiB disk/2.5GiB RAM plus ordinary and actual peers. The unchanged Python helper retains its25-second child timeout and32-second reserve requirement. Its deadline is inside the100-second active phase. The preflight narrows the original producer envelope to one permission-query attempt, zero Notes events and zero Notes writes.

Only the fresh permission-control and evidence paths are created. The independent physical phase binds the actual caller/native-child records, requires two empty PID/PG observations, rechecks source/producer inputs and the existing read-only ledger lock, and retains exact raw result/physical bytes. The provider then performs the original final two observations and must return naturally before the original whole deadline. Missing/unknown evidence remains HANDOFF; no retry or successor is authorized. A completed denied/unknown read can be physically closed without becoming permission to proceed.

Mac receipts and GitHub API publication are the durable custody route. This binding has no GCP filesystem reads, writes or reservation and does not modify the original GCP route or floors. The exported admission remains false/unset. `DIRECT-DISPATCH.js` refuses it until Root supplies a separate fresh phase-specific runtime grant and actual peer join.

Source and in-memory hash/diff/binder checks only. Python syntax/native runtime/permission validation are NOT_RUN. See `SOURCE-PROOF.json` and the exact forward/inverse diffs for the changed operational binding; no new generic controller library is introduced.
