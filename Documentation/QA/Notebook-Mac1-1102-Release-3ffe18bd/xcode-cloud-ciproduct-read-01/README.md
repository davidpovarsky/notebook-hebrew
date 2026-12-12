# Existing Notebook app: one read-only Xcode Cloud product lookup

This is a **new source-only finite binding**, not an executed lookup or a claim that Xcode Cloud is available. It reuses the installed original release credential transport and the accepted direct Mac1 caller/physical structure. The original release observer is hash-qualified but is never invoked.

## Exact scope

One request: `GET https://api.appstoreconnect.apple.com/v1/apps/6840483652/ciProduct`. No redirect, relationship traversal, retry, workflow creation/update/run, build, upload, signing, keychain change, Notes event, app activation or successor is present. A complete existing-product response can supply only its opaque `data.id`; current workflows, private repository access and available build hours remain unqualified.

The original signing route is root provider → `launchctl asuser 501` → `sudo -n -H -u m1` → a fixed zsh command sourcing the already-installed `/Users/m1/.config/apple-signing/env.sh` → `/usr/bin/python3 -B`. This is the existing signing caller, not the separate no-H Notes caller. It confers no Notes/TCC permission. The exact original JWT assignments are copied with only one indentation level for the new try block. No token, key, environment value or Authorization header is printed or persisted. The outer caller withholds all child stdout/stderr and publishes only bounded counts/hashes plus the schema-verified result.

## Finite resource contract

The new phase is 60 seconds total, with at most 40 active seconds and a 20-second closure reserve; the single HTTP timeout is at most 30 seconds and also respects the remaining active deadline. Own RAM is 0.25 GiB and combined new allocation is 16 MiB. The fresh Mac1 gate retains 4 GiB disk and 2.5 GiB RAM for the OS, ordinary 0.5 GiB disk/RAM, and every actual peer. Current identity/Aqua, source, pressure, producer census, capacity and exclusive absent run-root guards must all pass.

The 128 KiB complete HTTP-response cap is an explicit local limit; Apple documents no numeric response cap for this endpoint. Control and response logical metadata share 1 MiB, with existing terminal/final reserves; combined allocation also includes new directories. Complete process census is bounded to 1 MiB, never truncated or partially accepted. Source, Python argument and provider-shell argument are independently bounded below 128 KiB.

## Actual custody and classification

The actual path is `/Users/m1/builds/notebook-sync-quality-d2f85ca0/asc-xcode-cloud-ciproduct-read-01`. It must not exist at entry. Original observer bytes are checked before and after; the existing environment loader is compared by complete metadata without publishing its contents. The single GET has an exclusive durable intent. Complete response bytes, HTTP status and stable error codes are retained. 401/403 are authentication/access limits, not an invitation to refresh credentials. A 404 PATH_ERROR differs from NOT_FOUND; neither proves absence of all Xcode Cloud products. Rate limits, service errors, transport/cap failures and malformed schemas remain unqualified.

A valid product requires the complete successful worker terminal, independent physical observation of the actual caller PID/private process group twice, natural observer exit 0, two additional outer caller/observer absence observations, the unchanged absolute deadline, and the genuine provider terminal. Missing terminal or child inventory remains HANDOFF_REQUIRED. A fully recorded denied/absent/unknown response is an observation, not product access.

## Reviewed-input interface

Load these four exact UTF-8 strings from this directory into the file map: `asc_ci_product_read.py`, `ASC-PHYSICAL.template.py`, `DIRECT-SUPERVISOR.template.py`, `PLAN.ciproduct.json`. Load `DIRECT-DISPATCH.js` separately. Call `bindDirectASCCiProduct(files, freshAdmission)` only after a separate Root runtime decision and current peer join. The example admission is false/null and deliberately refuses binding. The binder returns the exact Mac1 host/link command; it makes no tool call. Direct Mac and GitHub API custody require no GCP packet or filesystem artifact.

The supervisor and physical forward/inverse diffs are complete against immutable d7efa2ef. Eight supervisor helper functions and physical read_raw are unchanged. The two changed allocation helpers account for the entire new root/control/response set. The HTTP worker is explicitly new endpoint-specific code. Static Python parsing and one in-memory expired-admission rendering were performed; no Mac, credential read, HTTP request or acceptance test was performed.

Primary endpoint documentation: https://developer.apple.com/documentation/appstoreconnectapi/get-v1-apps-_id_-ciproduct.md
