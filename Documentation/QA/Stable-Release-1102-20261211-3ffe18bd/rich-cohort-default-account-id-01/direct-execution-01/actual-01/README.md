# Actual default-account ID qualification

The one D7EF phase completed on Mac1 as provider `job_deea4375a728`, naturally succeeded/0 at **2026-12-12T15:01:32.832106+00:00**. The original 120/100/20-second envelope was retained. All owned processes and groups returned; no successor was invoked.

## Actual result

The unchanged no-H Aqua501 → Python → osascript caller performed one fresh no-prompt permission check. It returned raw OSStatus 0, then completed one PID-addressed `defaultAccount.id()` getter. The existing Notes process remained PID80400, bundle `com.apple.Notes`, launch epoch1796587448.8099608 before and after the read.

The qualified opaque account ID is in `RESULT.mac-raw.json`. No account names, content, folders or notes were enumerated. The high-level getter attempt count is one; underlying AppleEvent count was not instrumented and remains null. Notes writes and producer invocations are zero. This permission observation is time-local and is not portable to a different caller.

## Custody and return

- Source commit: `d7efa2ef982aef963e5c461ec3ccbbf5baa19958`.
- Actual supervisor: 79,974 bytes, SHA256 `2afd57bb45ca01245ed73b3edfca7e71fe998812921985b8c369395117623dce`, read back exactly from the Mac.
- Result: `aa09645d60f0d92f7c89646b507d2e300cd003c0186aa1208eb5026916b65463`.
- Independent physical FULL: `b057a45ba729eef55a5281fb1b486447be6f8d2ea37bc4c688468c0d901470d5`, at15:01:31.957366UTC; three owned caller PIDs and their private group absent twice, original read-only ledger lock free, producer inputs unchanged.
- Aggregate return: `89f5b5f7164d75f4857a9e36a0d9fbdd89b6d1799a880217c4bb583687d6818c`, at15:01:32.823718UTC; independent observer natural0 and two further empty recorded-child observations.
- Provider envelope: `2656ecf6a232e4942c3e3ccc23ea7c10eebbd840ddb9fac55742f113c3e0b5c0`, succeeded/0, no error or output truncation, finished before15:03:23.770UTC.
- Admission recorded free7,048,368,128B and availableRAM7,559,142,440B/pressure1 against original requirements4,865,392,640B disk and3,489,660,928B RAM. These are historical observations, not later admission or reclaimed-space claims.

All native caller records, the exact actual admission/plan, execution source and complete provider envelope are retained. Four transient MCP exact-file read errors were resolved by completing those same receipt reads; the account operation was not repeated. Publication uses GitHub API custody without a GCP evidence-file write.

The original 8d12/06bb producer and manifest remain unchanged. The later create-folder operation requires its own finite binding/admission and stable canonical journal; no folder or note has been created by this phase.
