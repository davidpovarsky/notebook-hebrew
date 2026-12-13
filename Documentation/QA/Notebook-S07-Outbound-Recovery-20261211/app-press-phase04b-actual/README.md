# Actual phase04b: app-owned Settings actions reached the UI; recovery remains blocked

## Outcome

**PARTIAL.** The signed 1102 QA application opened normally. Exactly two app-owned `AXPress` calls succeeded: opening its standard application menu and choosing **Settings…**. The resulting focused **Apple Notes Sync** window had 43 recorded accessibility rows and no exact **Resume interrupted send** control. No recovery request or confirmation occurred.

The original outgoing claim remains **CLAIMED**: generation `268CA23D-A931-48DB-A74F-E21109D13706`, operation `DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5`. The state/session hashes, BOTH configuration, private 97-byte note, all eight managed files and prior inbound receipts are unchanged. There was no Shortcut/AppIntent invocation, Notes write, ACK, new queue entry, global input or permission change.

This is an actual success of the two explicitly scoped app-owned actions. It is **not** successful claim recovery, a pass of the whole Settings route, or a replacement for the preserved phase02/03 SystemWide failures.

## Actual timing and closure

| Boundary | UTC on 2026-12-11 |
| --- | --- |
| Normal launch intent |23:06:17.656942 |
| Original active deadline |23:10:47.656935 |
| Original whole deadline |23:11:17.656935 |
| Normal app/controller closure |23:08:14.103164 |
| Provider natural exit0 |23:08:14.110734 |
| Independent full handback |23:09:53.612464 |

Native observation lasted 116.447 seconds. The operator requested normal termination of the exact owned app after the missing target was recorded. `PHASE-RESULT.json` truthfully records `OWN_APP_EXITED`; controller/provider exit0 does not assert functional recovery.

The unchanged physical helper proved 33 recorded PIDs and 32 private groups absent twice. The external supplement checked the additional 11 recorded PIDs / 11 groups twice, including entry, normal-close and postflight helpers, and bound the terminal provider result. One short existing-metadata reader had no captured PID; its natural tool exit and exact argv absence are disclosed in that supplement. No foreign process was signalled.

## Exact UI evidence

- `native/UI-INPUT-01-RESULT.json`: application menu, AXError 0, SHA`b4ef5bbf864ce690f23a851096c9cc5013ae4c99ff79de8f32622edb568cac63`.
- `native/UI-INPUT-02-RESULT.json`: Settings, AXError 0, SHA`063acbec2cf65e56fcafdf046a204e50e0456ac207a29590c5655c7088bd0509`.
- `native/UI-OBSERVATION-03.json`: full retained observation, 169,889 bytes, SHA`e95622c371f581ef51ccef22932cfd37a6cb253b09d067caaa0b1097afa8e174`. Its Settings window 6019 belongs to QA PID 50209, is focused, and has 43 recorded AX rows.
- `native/UI-OBSERVATION-03-WINDOW-00.png`: 62,738 bytes, SHA`8b3b72eb11a746d33f9556c0484b0ed33ff5887823fadbda157893cff78823fc`. It shows the completed three-note inbound state, **Sync now**, and **Show imported notes**. Neither button was pressed.
- The retained tree contains zero exact `Resume interrupted send` matches. This describes the recorded UI; source diagnosis of the missing control is separate.

The observation also records higher on-screen Notification Centre window 51 and Dock window 37, each with 1920×1080 bounds and alpha 1, as well as the untouched foreign authentication window 5445 and Force Quit window 2991. Those metadata did not establish any clear rectangle under the approved full-window occlusion predicate. **No relocation was requested.** Window bounds/alpha are not treated as proof of pixel opacity, and this geometry finding is not claimed to cause the missing recovery control.

## Protected state and primary receipts

| Raw receipt | SHA-256 |
| --- | --- |
| PHASE-RESULT.json | fae99b3517aaba6c31a2f2c1a42f7703618694a48e66059b467d4ec95121f45a |
| PHYSICAL-CLOSURE.json | c702de96713f8ca9bf11cd3ad86ec857390160ecbec0c6e8f3d7f2a5af4209f7 |
| PHYSICAL-EXTERNAL-SUPPLEMENT.json |1adef141999276d49396ed9a7a8de785c71c7164b6d68b033f0d0648bd47136c |
| LOCKED-OUTGOING-RECOVERY.json |3b730068513772b18332352c9766b23fac74953ef369c84b70deb36e302db8ee |

The two locked reads agree on state SHA`1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b`, session SHA`2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067`, and private note SHA`3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2`. `exactOriginalCapturedClaimReleased` is false. The original data, receipts, unknown older operations and protected production shortcuts were preserved.

## Admission and custody

Source publication 3000e117 was unchanged. The cold predecessor FULL`b6dd8f40…` and locked`5b1f24b4…` were consumed before stage. The six-file stage preserved all source hashes and returned fully before the separate native admission.

The native admission bound 7,272,325,120bytes free, estimated 8,761,733,283bytes available RAM, pressure 1 and no named producer. It conservatively charged the storage read's full .25 GiB / 16 MiB above ordinary .5 GiB / .5 GiB, even though that read subsequently supplied its authentic full return. The original 1 GiB / 128 MiB forecast, 300 / 270 / 30 seconds and 16 / 24 / 48 action / observation / call limits remained unchanged.

`MIRROR-CUSTODY.json` records 54 raw files, 1,085,248bytes, with SHA`39f7d55047bbae12ffc589b1c837dc2a14433496c515b3c7dd06b2f6bc02e715`. The tool turn was interrupted after the mirror had completed; the next GCP-only read recovered and rehashed all 54 existing files. No Mac observation or transfer was repeated. Mac JSON bytes are stored unchanged in `native/`; provider and GCP wrapper records are labelled separately.

All native/GUI resources were returned. No retry or automatic successor is authorized by this report.
