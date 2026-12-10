# Nextcloud and WebDAV — current acceptance feasibility, 10 December 2026

**Real-provider acceptance remains BLOCKED_EXTERNAL in the allocated Mac1 environment.** This is a configuration/environment finding, with no fabricated provider test result. The check used only existing Notebook settings and application/extension metadata. No account was created, no credentials were retrieved, no server request was made, no personal files were enumerated, and no setting or application state was changed.

## Current observations

At **15:48–15:49 UTC**:

- No Nextcloud application was present in either `/Applications` or `/Users/m1/Applications`.
- The actual Notebook and NativeQA0606 preference files were readable. The source-defined `nextcloudConnection.v1` key was absent in both `com.davidpovarsky.NotebookHebrew` and `com.davidpovarsky.NotebookHebrew.NativeQA0606`. The disk-plist check independently confirmed this; no preference values or credentials were disclosed.
- File-provider registration enumeration via `pluginkit` failed with **`match: Connection invalid`**, exit 1. Its empty output is therefore **not proof that no provider is registered**.
- The live Asana task [1220973374452024](https://app.asana.com/0/1220940805360104/1220973374452024) remained open, last modified 3 December 2026. Its full description, both comments and zero subtasks were read. It explicitly retains the real-account/File Provider gate because no suitable provider/test account was configured in the prior environment.

These checks do not claim that every other device or account lacks a provider. A current physical-device acceptance result is still absent.

## Source recovery verified

The old product baseline `8cd13b0615b518b6c94afe83f7ff478a07c76187` lacks the accepted explicit Pause/Resume controls. The integrated candidate `1436d4df20bc907c3d87b8435668caf8f374565f` already restores them.

The candidate's manager and settings view are byte-identical to the accepted `89ed5328c7632b98cd81a28f5e0069552c62da65` and published `308c9a11c1bc6bcebc2b0538d8f0af393bb10091`:

| File | Git blob |
| --- | --- |
| NextcloudSyncManager.swift | `dac5f0dabe3b4d4e997eded918acae779edb4705` |
| NextcloudSettingsView.swift | `5b31991a42db466bb91e8fcc06d8870c317ba1ff` |

The candidate retains persisted pause state, ownership of the running synchronization task until cancellation completes, and explicit Pause/Resume controls. No further source change was made and no accepted focused tests were rerun.

## Acceptance gate

Direct WebDAV sync and the operating system's File Provider are separate paths. The existing 19 engine/WebDAV fixture tests and two manager tests remain historical component evidence; they do not prove a live server, document picker, relaunch bookmarks or revoked/unavailable provider behavior.

To run the real gate, the executing environment must already have a configured and authorized test connection plus a dedicated synthetic test collection. The File Provider portion additionally requires an available configured provider in the document picker. The full-app candidate and device/resource allocation remain the root coordinator's responsibility.

Once those prerequisites are established, run the separately documented synthetic scenarios: multi-file selection, individually granted files when a folder becomes unavailable, relaunch/bookmark restoration, offline editing/reconnection, conditional uploads/conflict preservation, pause/resume and crash recovery. Preserve all existing storage and ledgers. No personal collection should be used as a substitute fixture.

[Machine-readable observations and source equivalence](Nextcloud-Provider-Feasibility-20261210.json) contain the exact result boundaries. The Asana task is not closed by this feasibility report.
