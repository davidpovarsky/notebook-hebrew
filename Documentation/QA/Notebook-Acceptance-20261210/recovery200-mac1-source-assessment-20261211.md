# Original Recovery200: Mac1 source assessment

Status: PREPARED SOURCE ASSESSMENT ONLY. No Mac workload, fixture copy, new admission, native test, or recovery cycle was performed by this assessment.

## Decision

The original Recovery200 controller can use Mac1 without a new application build, SDK build, simulator, signing operation, helper architecture, permission change, or change to its 200-cycle protocol. The unchanged controller is not hard-bound to the Mac2 hostname or to CFBundleVersion 2026120702.

The change is broader than paths alone: the existing signed Mac1 QA candidate is 1.5.2 / 2026121001 and has different signed bytes. A fresh Mac1 plan must explicitly bind its executable hash and complete 134-member identity as well as the host, paths and current root admission. Keep the original Mac2 prepared plan and all previous failure/closure receipts unchanged.

Mac1 is a practical alternative after the root's agreed finite GUI/native queue physically hands back. This report does not reserve the desktop or claim current host capacity.

## Unchanged executable and acceptance

Repository controller:

`Documentation/QA/Notebook-Acceptance-20261210/runners/mac_recovery_200_trusted_observed.py`

- Size: 39,180 bytes.
- SHA256: `cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381`.
- Existing prepared-v7 SHA256: `c51650953a9169419fae0b326feb596f033c41ace006a40aa16ef0096dc10ac7`.
- Source: `f0b1de974750e5430bdfc747a3568e60aaba4f57`.
- Bundle: `com.davidpovarsky.NotebookHebrew.QA.d2f85ca0`.
- Seed: `202612100402`.

The acceptance remains 200 verified recovery cycles, 180 normal closures and 20 forced stops only after saved readback; 200 actual background and foreground confirmations; exact disk/AX/cold-reopen equality; and retained receipts at the original verified boundaries. This does not establish precommit/pre-ACK crash boundaries, a continuous soak, or iOS orientation.

Keep all original allocation and admission conditions: 3,540 active seconds plus 60 seconds closure, 1 GiB owned monitored RSS, 128 MiB owned new/tracked files, the original 4 GiB entry OS disk reserve and 2 GiB OS RAM reserve, pressure level 1, fresh peer growth forecasts, and a root admission no older than 300 seconds. Runtime guards and refusal behavior remain unchanged. This assessment does not reinterpret unknown resources as zero or permit a stale admission.

The controller uses standard Python plus stock macOS commands. Its native route is root Sentinel Python → launchctl asuser 501 → sudo as m1 → the original native command. It requires existing AX trust; it neither requests nor changes permission. Exact source, application identity, codesign, preferences, resource admission and fixture checks precede native work. The first cycle waits for the exact fixture body through AX before editing.

Its exact CLI interface is `--plan <ROOT_ADMITTED_MAC1_PLAN> --attempt 4`. Do not use `--resume` for this new private Mac1 library. The root must bind the actual staged controller pathname and the new plan in its dispatch receipt before execution.

## Existing Mac1 candidate and source

Existing application:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app`

| Binding | Retained value |
| --- | --- |
| Bundle | com.davidpovarsky.NotebookHebrew.QA.d2f85ca0 |
| Version / build | 1.5.2 / 2026121001 |
| Signing team | NA6HPWARQ2 |
| Complete member count | 134 |
| Regular-file bytes | 79,331,516 |
| Main executable bytes | 175,568 |
| Main executable SHA256 | e57534a6e9a1fd75fcddb80a08e1ea28781008698ece1322451d5148a0a0eb4b |
| NotebookKit framework executable bytes | 51,585,456 |
| NotebookKit framework executable SHA256 | 87ffc1558a8b604d3f53ebb6c2abb31dc870fc95dc5c5d0522357da9ead99ead |

Retained identity evidence:

`/mnt/development/projects/notebook-sync-release-d2f85ca0/Documentation/QA/Evidence/QA-Version-Signed-Transport-20261210/`

- `MAC1-TRANSFER-APP-MEMBERS.json`: `96b65de760fb6ee7057d4faae030c42584660f0324dda7d82bfd881af14d1356`.
- `MAC2-SIGN-RESULT.json`: `ebca66822bd28f570236f9ed72c82bc9a9adb5988d41c8d0a6b88bba3d80f598`.

The direct GCP manifest comparison found exactly 26 changed entries relative to the original v7 app: 14 signed Mach-O files, 5 Info.plists, 5 CodeResources and 2 localized InfoPlist.strings. The other 108 entries, including App Intents metadata, are equal. The signing result preserves source f0, unchanged product/SDK source and entitlement/App Intents metadata, and the diagnostic version/display change from 0702 to 1001. This is source continuity and documented signing/version change, not identical binary bytes.

The old v7 executable hash `9c784ffe3b37a40683cd7f5fd0a231e456d5f0a372cbc6bac6cd85c0b4fc1566` must not be retained as the Mac1 `appBinarySHA256`.

The transport member JSON is a dictionary keyed by relative pathname. Normalize every entry in Python sorted pathname order into the controller's exact schema:

- File: `{"path": relative, "bytes": size, "sha256": hash}`.
- Symlink: `{"path": relative, "link": target}`.

Keep all 134 entries. Do not compare only the main executable or selected metadata.

The existing Mac1 source and manifest already use the same absolute source names as the old host:

- `/Users/m1/builds/notebook-sync-quality-d2f85ca0/source`.
- `/Users/m1/builds/notebook-sync-quality-d2f85ca0/inputs/SOURCE-f0b1de97.json`.
- Manifest SHA256: `b2e476b749f904d50e25bca91324a32c5acb82d58bff59fb4f4a8d2bd69c6b21`, 710 inputs.

The controller will revalidate all source hashes and modes. No source copy or broad cache/binary search is needed for this route.

## Fixture equivalence and uncertain writes

There is no known accepted Mac1 Recovery200 library. The Apple lane's B/library is a different fixture and must not be substituted.

The unchanged controller contains the original two literal documents. A source-only AST extraction computed their exact UTF-8 identity without creating a file:

| Name | Bytes | SHA256 |
| --- | ---: | --- |
| recovery-en.md | 55 | 2a57191d9975f13e4ca3e5092a39721a76ee3690fe60ca8e9f834bff3ed91f19 |
| recovery-he.md | 90 | f32b65f54da1830e4a72a80059d63794f2b5a149ffcc503496554bfbbb737705 |

Total fixture content is 145 bytes. For the future Mac1 admission, use a new absent private `libraryPath` and a separate new `evidenceRoot`. The original controller can create these literals through its existing empty-library branch. If a nonempty library differs, the original guard refuses it; do not reset it. Do not copy or modify the old Mac2 library merely to change hosts.

Original Mac2 library:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-recovery-03-5f215a58/library`

The retained sequence contains no edit/save operation or completed recovery cycle:

| Scope | Recorded action/result | Receipt |
| --- | --- | --- |
| Attempt01 | One unacknowledged open; zero cycles, edits or saves; original file hashes retained | RESULT 83435a4bffcd113ee5001001b98298723878fbad7c9cc4efaf73bfaa3f7677a6; closure ae3e631a83250e3e8ee972c08783ffbfd4f26c3d26844bdb6a6c74e5ddb16907 |
| Attempt02 | One open; zero cycles, edits or saves; documents and 134 app members exact | RESULT c8678f9207b37342626ddf1a31a106f180e72cdd562b1f216b4342e122ac37eb; closure 298dbf835f0cf0a873b749f9a1c127af45926cf8246310299cdee7379d6f0431 |
| Trusted readiness | Exact body read only; zero edits/saves; before/after baseline hashes equal | RESULT 1052ff98bc9b07da87c455d05a82d88d803ac6284c996e66a792da5df05ce6bf; closure ad49626a345e19e6a8f27646b6d4dadc0051518833c7f64a64c4c3baae2645fe |
| Trusted attempt03 | Prelaunch disk-admission failure; zero cycles/actions | RESULT f341190ce6f9df8f300b2c86d75e161d082f408145b0f224de68ad7a64555b96; closure d5b40486b7e2fa69de720d3c44114869edc5285d4f4daa2798f7a547a1b9aaad |
| Prepared attempt04 | Unentered; at 2026-12-11 02:37:22 UTC root admission remained false/null, no dispatch/admitted record, evidence mac2-recovery-200-06 absent | Source-only/current scoped recovery record; no runtime result |

The recovered 01:03:22 UTC record also retains both original library hashes. These are retained observations, not a new claim about live Mac2 file contents after that observation. The unchanged Mac2 fixture can remain untouched.

The old trusted-readiness evidence is Mac2 evidence. Preserve it as history; do not relabel it as a Mac1 readiness PASS. A separate readiness helper is not a prerequisite for this host rebinding: the unchanged cd2 controller already validates current AX trust and the exact body before any edit.

## Host and current lane binding

Future Mac1 admission must explicitly name:

- Host `host_4b47bdb65d00e49d`, link `link_6b05f2866b80819186b74f8c85154eac`, hostname `109bcd84-6a7a-475f-9c53-0cf427912d04`.
- m1 UID501 with the existing Aqua/native route.
- The signed QA1001 app identity above, same frozen source/710 inputs, new private fixture/evidence paths, unchanged cd2 hash and all original limits.
- A fresh root owner/GUI admission and actual current peer growth forecasts; no inherited Mac2 admission.
- Exclusive desktop input during native UI operations. Cmd-S and actual foreground checks require the root's agreed input ownership even though the controller restricts its app PID and library.

The Apple lane's retained Discovery03 handoff proves the same candidate was actually launched on Mac1 at 02:55:04 UTC on 2026-12-11. Its runner re-read preferences immediately before launch: automatically=false, direction=importOnly, and integer batchSize=1. It reported no ledger/Imported Notes at entry. App PID35305 closed normally at 02:59:12, followed by independent closure receipt prefix 528dee03 at 03:00:22. These are peer terminal observations, not a fresh Mac read by this assessment, and do not constitute a sync/ACK PASS.

The new Recovery200 entry must revalidate these preferences itself. It must wait for the root's current UI4/editor/Shortcuts queue and all actual host commitments, including a peer that closes with zero test bodies. A completed prior job releases only that job's admitted scope after physical handback; it does not make the whole host idle.

## Next action

The root can select this no-build Mac1 route and prepare a new host-bound plan under an explicitly owned namespace. Copy only the unchanged 39,180-byte controller and the small new plan if they are not already present; reuse the existing app and 710-input source. Include these staging bytes in the existing/new finite allocation. The two new literal documents are created by the original controller only after actual admission.

Before dispatch, record the fresh plan/controller hashes, host, current root approval, complete app identity, actual peer join, fixture nonexistence, finite deadline, input ownership and physical-closure responsibility. Execute the original controller once with attempt 4, retain every failure/uncertain action, and require its original actual-cycle counters and independent physical closure. If Mac1 cannot satisfy its unchanged entry conditions, keep the original Mac2 route queued without changing thresholds.

No alternate test, fixture mutation, app build, controller change, test replay, native acceptance or runtime result was created by this source assessment.


## Actual preparation on Mac1

At 2026-12-11T03:21:48.509785+00:00, the authorized one-off metadata stage completed with exit 0. It wrote exactly two files, 75705 bytes total, under:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/recovery200-mac1-prepared-04`

- `mac_recovery_200_trusted_observed_cd2fea9b.py`: unchanged 39,180-byte controller, SHA256 `cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381`.
- `PLAN.recovery200.mac1.prepared.json`: 36,525 bytes, SHA256 `a17e5cffec231c984749838cfc0413962a4d01c2e1934801c9e4c0cb422b7a2e`.

Both files were read back byte-for-byte and fsynced, with owner501/group20/mode0644. The original controller was not executed. The stage checked the source-manifest hash and 710-input count and the presence of the existing app/source paths; it did not rehash the application or 710 individual source files.

The new private library `/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/recovery200-mac1-3ffe18bd-04/library` and new evidence root `/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac1-recovery-200-3ffe18bd-04` were absent before and after staging. No fixture, application launch, native action, simulator or recovery cycle was created.

The exact staged plan is retained in `runners/mac_recovery_200_mac1.prepared.v1.json`. It has `rootGUIAdmitted=false`, null root-admission fields and null peer growth forecasts. It includes all134 signed QA1001 identities and the same original acceptance limits. `recovery200-mac1-staged-20261211.json` records the actual terminal staging result. This is preparation, not runtime permission or acceptance.

The root should preserve the prepared plan and derive a separate fresh admitted plan only after the current host/input/resource join. For example, once that separate plan actually exists:

```bash
python3 /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/recovery200-mac1-prepared-04/mac_recovery_200_trusted_observed_cd2fea9b.py \
  --plan /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/recovery200-mac1-prepared-04/PLAN.recovery200.mac1.admitted.json \
  --attempt 4
```

Run through the original root Sentinel route. The example admitted filename has not been created by this stage. No `--resume`, automatic replay or old Mac2 mutation is authorized by staging.
