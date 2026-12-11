# Original SDK recovery and actual manual175 batch04

## Outcome

The original QA AppIntent recovery successfully fenced session **6D04AF39-6A25-4729-A2F5-E22210403E3D** from epoch3 to epoch4. The next real manual175 invocation then prepared one PDF-note claim at epoch5/batch3, but it did **not** reach a durable import or ACK. Its cancellation, native lifecycle, consent prompts, physical closure and stable locked state are retained without rewriting the failure.

Product source remains **f0b1de974750e5430bdfc747a3568e60aaba4f57**. QA1001 is the isolated signed app. This delivery changes only Documentation/QA.

## Completed original recovery

Actual v2 control B0EF0911-E769-46C2-BDA4-48FC28179CC0 ran once at 2026-12-11 09:13:53.574791 UTC. Its original three-action graph is Nothing → QA AppleNotesSyncIntent.resumeSync, literal session6D04/lease3/confirmedPreviousRunEnded:true → action output. Native exit0 followed at 09:13:57.671 UTC.

- Result: cb87ce6c1050869b0ec934dbee638c3eae894ac3b3e1bb2426adb7c3ffd59d4f
- Independent physical closure: b37669005a91a0f9da6b3aac9e06651f3e02756786b89fd026014a8925e6f857
- Existing-lock reconciliation: bdb264fbc4decdfbdfa83db7d9afe95b0c5cf264e41c098b6541265254b19711
- Actual recovered session bytes: 8abc28b35dfbef6ea69058602f5322d8580f5bda755a1a380507fe356d90637f

The persisted result is epoch4/waitingNext, no claim, batch2, unchanged manifest, empty committed and receipts, unchanged configuration, and empty destination. Only claim/leaseEpoch/status/updatedAt changed. CLI retained output is zero bytes: this is proof of a durable fenced recovery, not accepted progress output or an import ACK. Never replay this completed recovery.

## Preserved batch03 preflight failure

Batch03 failed before app launch or workflow dispatch because the fresh evidence namespace omitted the unchanged local MANUAL-175.signed.shortcut input. This was a staging failure, not a product failure.

- Entry failure: 66dbea2483888b35df5a4d55c6cdf3060e198168af14a03d8b26ecd3500b7ad7
- Physical closure: 58e25a155e65c5a62289acd473465280042aa5f1a49a950f5e2e0f5777e0beff
- Locked unchanged epoch4 readback: 2a5aadb0d966ea91407fdfaca5af12f74ede09b6360960758e4dce0dc4a166a6

No APP/ONE-RUN/RUN-PROCESS/output/consent intent existed. The failure directory is immutable. Batch04 was separately admitted after complete staging: original signed, unsigned and Cherri inputs, six local files, thirteen provenance/helper files, actual app executable/framework/metadata identity were verified in stage a50a4f3544171b7255b01bccf6bad90a6c5c9a33a8ebe8c50f448f8db8e66e43. No original Shortcut recompilation or edit was made.

## Actual batch04: partial claim, no import or ACK

One original installed manual175 F6041994-99B3-4FC9-BFDA-F5500C6CB23A ran at 09:22:23.269005 UTC. The unchanged native deadline was 09:23:23.266071 UTC, with original 80-second active / 120-second whole / 40-second closure limits. It retained importOnly, batchSize1, exact three synthetic source notes, the automatic owned destination, and the current original175 graph.

- Admission: 5f92318d03bc449f5dfeb1423b9a9fc35262983c08b32a68aec501635eb93b29
- Run process: 8aac2f9b497735957e6342b772ccae575289cb5d2eecfeb5aa6ab2f96e63dd47
- Native result: 76f529ae6e7e486d6e3948d0940587b836183ba52444e32749c29a908be81f83
- Exit -15; original reason OBSERVER_OR_ENTRY_ERROR_UNCERTAIN
- Physical closure: 2648828b7519006a3f79d1ae323be035bec5a77ca71718bf3fac3230c64966bf
- Existing-lock durable reconciliation: 144361eb227ad816294b4bfcb7307a79f9c6715bde64aba8425d276d49c22edb
- Actual partial session: e92725a2df5025d4077bb9bcbb97f9a2b58ab21f6b524e08bfbbc40aa33584ac

The stable actual session remains epoch5/exporting/batch3, claim **769DF9BE-507B-4580-A114-3E7D4CE7F457**, selected original PDF item at index1, committed[], receipts{}. Manifest and configuration are unchanged. Ledger contains only session-v2.json and sync.lock. The destination is empty. There is no CLI output or journal/ACK file. This phase is not import acceptance.

Physical closure checked all 45 recorded process IDs and 44 process groups twice; no signals were sent by that independent check. The resource observer had also recorded transient BackgroundShortcutRunner5409: the later lifecycle log identifies it as a separate zero-action spotlight-tool run, not a second invocation of our175 workflow. Its identity is retained explicitly; no foreign process was killed.

## Actual permission and cancellation cause

The first observer handled three ordinary prompts and stopped on the observed share-three-notes/two-texts grammar. A same-run reviewed Allow Once was then sent for prompt04. Four ordinary responses total were recorded, with no uncertain AX action.

Prompt04 and prompt05 have identical screenshot bytes but different actual windows:

| Receipt | Window | Meaning |
|---|---:|---|
| ab916c6d45780f34a3983cab6262f846a18ba55e5142fbf6dae4ff95818b7a44 | 5507 | QA heartbeat144 |
| e198254969a0a6202265cc1527820d00efcf85cdbd3d7cb01601390aba5a47a0 | 5509 | QA heartbeat165 |

The common actual screenshot is 9ef88b57fcaeba1d6a2daec13b9a1e417a3081ace14bfe7a5fbea622af5c7bad. It names the exact F604 Shortcut, all three synthetic note titles, the current original SDK prepare envelope and the sealed incoming epoch4 checkpoint, targeting Notebook. The current QA graph and live signed-app identity establish that route.

Lifecycle selection a3f07b84b168df533e340be879979505b1f7652235ed7b64609e4655bd5284d5 proves call4 object0x74f7759400 completed successfully at 09:23:09.963634 UTC. Call5 object0x74f7759680 began at09:23:10.079871 and was cancelled at09:23:22.458640. Native workflow completion followed at09:23:22.461134. The new window therefore represented a legitimate successive permission, not an unchanged old prompt to click again.

The original observer recognized only three notes plus one checkpoint text. It handed both two-text prompts to the agent unnecessarily. Context/tool latency exhausted the remaining native interval. Separately, the controller's existing call() budget subtracts a1.25-second child-cleanup margin; at09:23:22.440717 its next process census correctly declined to launch, but checked() converted this normal deadline boundary into a generic assertion and early cancellation. The complete traceback and original result are preserved.

No commit169 or continuation171 was reached. The intermediate get-type/text/name/variable actions ran, but no retained exported file was accepted; do not relabel them as rich export or import acceptance.

## Narrow prepared corrections, not yet run

semantic-consent-v4 adds only the actually observed three-note/two-text grammar. It verifies the exact static prompt/title multiset, incoming checkpoint against the sealed pre-run state, and the complete prepared envelope against the actual current claim under the existing lock. It checks session, manifest, one newer epoch/batch, PDF selection/basename, current-run claim time, empty committed/receipts and original capture format. It permits Allow Once only. Current-window identity, existing per-window anti-repeat, current live app/workflow/source binding and maximum response count are unchanged. An unknown data/app scope still stops for actual review.

- Driver9937bf533cc4864a9028a327b81134863fbeff630a008033224d95cb5acd7bfa
- Runnerbe17bb4da479f93744e0018d03638b111f4f3c2b2bea429fa9a697c3bfe662ac
- Full diff7b13beb08ad275d09fd2e3fd5f2a08ba5f35991c5a1714e836855b54a994479b
- Retained-input verificationa6c6f4b346564c729e5f5477d57b840384948cd7360b41d7b019f0d1008b2ec9

Both actual prompt payloads match the exact pure predicate, and wrong lease/session/export basename are rejected. This is focused source verification, not native acceptance.

The controller correction waits only the remaining original60 seconds when its observation margin is reached. It records that boundary and preserves timeout/uncertain-result handling and all original resource/closure bounds. It does not increase runtime or turn a timeout into success.

## Prepared original recovery v3

A unique three-action QA control has been compiled and signed using the retained approved Notebook Cherri174bd/a30cae and original action definitions. It calls original QA resumeSync with literal session6D04, lease5, confirmedPreviousRunEnded:true. It is bound to physical2648828, locked144361, actualpartial e927 and claim769. Expected recovery is epoch6/waitingNext/no claim, unchanged batch3/manifest/config/empty committed/receipts/destination. No manual ledger edit is involved.

Sourcecf65748f3313d9486a39919101f592d6b98b96b436fe3b8f4ae39c3b853b5d1e; unsignedd258b90109c8cab54a4d4d31ba8627cf1705f0fcece5675e7ccaa59178b82b9f; signeda8d953ccf97dc3bbab98b110e0e6b8a7d7f25a150ff234184aaeb41ddd038093.

The exact source/unsigned/signed/plan and import operator are staged only, 10 files/61958bytes, UID501:GID20, verified6868e9f8f1baeafe7b89f76d372f342c1daa7e2747267b2abf43376dc4fe55bb. No native import or recovery was executed. Native qualification requires actual Add/Copy and full current three-action graph under a fresh finite foreground/resource allocation. The reversible installation retains the previously approved300-second human-review envelope; app execution remains original60/80/120.

Shipping Sync172/Resume4, original F604 graph, Append67, production outbox17F, user contents and all failed histories remain untouched. There is no automatic recovery or subsequent batch.
