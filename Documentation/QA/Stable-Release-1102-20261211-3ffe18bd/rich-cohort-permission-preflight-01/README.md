# Notes automation permission preflight: source-only draft

This preserves the already-authored permission-check draft for review. It is based on stage commit e64094c678c87ff7fb1aedfe2ef40044746ce036 and leaves that stage and its 30 inputs unchanged. No permission check, Notes operation, fixture write, or Mac invocation has run.

## Same caller boundary

The intended existing outer launch chain is:

    /bin/launchctl asuser 501 /usr/bin/sudo -n -u m1 /usr/bin/python3 <control>/permission_preflight.py <arguments>

The Python helper invokes exactly:

    /usr/bin/osascript -l JavaScript <control>/permission-preflight.js <nonce> <python-pid>

The established producer uses the same Python -> /usr/bin/osascript executable chain with native-notes.applescript. This draft does not assert that the JXA bridge is available or that a permission observation transfers permanently to a later operation.

The fixed future control path is /Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/permission-preflight-control-01. The helper takes --fixtures, --evidence, --deadline-utc, --admission and --admission-sha256; it requires the existing inputs directory and a fresh caller evidence directory.

## Read-only behavior and bounds

The JXA helper locates only the already-running com.apple.Notes process via NSRunningApplication. Exactly one matching PID, bundle ID and launch time must remain unchanged before and after the permission query. It does not instantiate Application("Notes"), launch or activate Notes, send a Notes event, alter TCC, or dispatch a producer write.

It attempts the public AEDeterminePermissionToAutomateTarget API at most once, with askUserIfNeeded=false and the process-target descriptor. Only raw noErr (0), successful return and the unchanged target identity can yield PERMITTED_AT_CHECK. Denied (-1743), would-prompt (-1744), other statuses, unavailable bindings, malformed return, absent/ambiguous/raced targets and exceptions remain blocked.

The original producer envelope is <=120 seconds whole, native call <=25 seconds and subprocess allowance <=32 seconds, <=3 native calls and <=1 write. This preflight narrows that to one permission-call attempt and zero Notes events/writes. The Python helper reserves 32 seconds before spawning and retains bounded output plus entry/intent/child/result records; a blocked completed read is not permission to continue. There is no retry or automatic successor.

## Actual execution remains unbound

These two helpers are not a standalone runtime grant. The existing outer stage/admission/independent-physical route still needs a separately reviewed binding with genuine successful stage receipts, current caller/bootstrap identity, resource and peer fit, source/input preservation, and automatic physical closure. No actual admission or permission is supplied here. The outer private process group remains responsible for whole-phase closure.

Runtime permissions, JXA ABI/descriptor bridging and native behavior: NOT_RUN. Python syntax validation: NOT_RUN. Existing helper bodies stamp/digest/record are copied unchanged from producer 8d128b66. Full source provenance and hashes are in SOURCE-PROOF.json.
