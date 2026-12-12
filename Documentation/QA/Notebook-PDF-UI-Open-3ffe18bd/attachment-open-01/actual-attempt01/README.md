# PDF attachment opening — actual attempt01

## Actual outcome

**Stopped before input: the general owned-window AX scan raised AXSubrole error -25200.** No PDF-link inspection completed, no row selection or attachment press occurred, and no PDF opening or visible rendering is accepted.

This is an observer failure, not evidence that the app lacks a PDF link action. It is also distinct from the historical SystemWide -25204 failures. The failing node's role/path was not included in the exception, so its identity remains unknown.

## One admitted execution

- Reviewed source packet: 397c0e5c089c89dfc95e941625a7f229f23d494b.
- Root grant: b02c18b65da98c38da3dc1a70bca4d6bfbedc1ee09687605072ee7a320cada49.
- Five exact files staged once; FILE-STAGE-RESULT SHA9498c21e639c9c3c4e77e4b341f6cbea3406dca95ccb8b7374e3a8102778bee8 and stage FULL7431df3efa02ee098682a5dc75601a8d3716edfd05cc2b8f2ac901ed41fe4b93.
- Native provider job_763984c2c441; actual admission 2026-12-12T01:01:16.683606Z, controller82402/PG82401; exact signed1102 app82423/PG82423.
- Entry disk7,233,204,224B; estimated available RAM8,589,934,592B; pressure1; fresh named-producer census empty.
- Original 300s whole, 270s active plus30s normal close, 1GiB RAM/128MiB NEW, 16input/24observation/48call caps were unchanged.
- The first observation failed; its exact provider trace is preserved in execution-control/OBSERVE-01-PROVIDER.json (826afa918af8a36b38b65272c6e60615e9b65fcb0e5422cb454b87c8f7c5a0c2). No completed observation JSON or screenshot exists.
- Zero UI-INPUT intents, zero PDF-OPEN intents, zero targeted PDF inspections completed, zero PDF presses.

## Failure and original closure

The retained trace goes through OBSERVE-OWN-UI.py scan line48 into pdf_subrole line109:
`AssertionError: {'attribute': 'AXSubrole', 'AXError': -25200}`.
That strict helper was called on every scanned owned node. It accepted AttributeUnsupported/NoValue as absent but raised on this generic AX failure.

UI-DONE records OBSERVATION_REFUSED_AXSUBROLE_FAILURE (bbf8e75ac6238bd53d05514cc0607a44ffe40f33a52bf3e2a0d8278e37cccd5d). The runner's generic OPERATOR_COMPLETED_NORMAL_UI reason and provider exit0 mean orderly termination only; they are not PDF/UI success.

The exact app terminated normally. Provider natural exit0 was at01:02:31.689845Z, duration75.28s. PHASE-RESULT reports74.503s and appAbsent/notesPreserved, with no closure or preservation error. Maximum sampled app+controller RSS was160,579,584B and growth71,151B; this is not a measured aggregate of every helper, whose original64MiB forecast remained charged.

External FULL was recorded at01:03:51.112716Z, within the original whole deadline01:06:17.181225Z. All19 recorded PIDs/19 private PGs were absent in two samples five seconds apart. The existing ledger lock was available and a locked read proved exact preservation.

| Receipt | SHA256 |
|---|---|
| native/PHASE-RESULT.json | c005c2ca18362f884b7bbc1c898bb86a09b999c273f23451c3430297af16cfc8 |
| native/PHYSICAL-CLOSURE.json | 7b18e426f0bcb66dc47cc7716d7a393e7670b92d64c861463e3dddd2a8d8e548 |
| native/LOCKED-AFTER-PHYSICAL.json | 99e6e2ed5a8c48836467056fec2b91ee14b1b83447b3b8049041e1f50239fca6 |
| native/AFTER-NOTES-PRESERVATION.json | 4bb0b992ffd9cf968098198d50f3afbb24fa505833dee81eab7d9e4118f5d2a8 |
| native/NORMAL-TERMINATE.json | 4df11ecb3eead747661ad1f4bf67700dd576c9fbe2feae3310978ce1bcb2cc6f |
| CUSTODY.json | 31dd07a86c0372574addb758f8d75ab80a161443cc692fc3d612f6ef4e4fabc8 |

The raw mirror contains23 files/98,876B, all byte-exact. The separately retained provider/source records preserve the actual script and trace rather than reconstructing a successful observation. Read-only mirror84019/PG84019 and SSH1514282 exited naturally0.

## Protected data and remaining acceptance

State1e092fe3fae8569c942a9949fbe23b43125e4fa3dacefedb5ab36be4db99e93b and incoming session2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067 remain exact. Outgoing operationDC2C004F-400B-4F56-B00C-E2EE4DB4FCD5 and claim268CA23D-A931-48DB-A74F-E21109D13706 were neither released nor consumed. BOTH/autoFalse/batch1, eight managed files and the97B private note3aad06cc remain unchanged.

The existing677B PDF6c8295e2 and four original references remain preserved. Actual native link support and actual opening/rendering remain open. No Notes, Shortcut, AppIntent, outbox, recovery, ACK, file editing, foreign-window input or direct PDF-open API occurred. No automatic successor is authorized by this result.

The next source-only correction must preserve this attempt and all strict candidate/action gates, while recording unsupported/failed optional attributes on unrelated scan nodes instead of aborting the entire scan. A separately reviewed namespace and fresh root grant are required for any next native attempt.

## Raw-source publication note

Git diff --check identified only the original trailing space in execution-control/PHYSICAL-SOURCE.py line12. That executed source is deliberately retained byte-for-byte (026df993ed6fa044c9c51d31201fec570264de1cf83fe506e887da41511669fd); it was not rewritten to make the formatting check pass.
