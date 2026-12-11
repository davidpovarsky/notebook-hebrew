# Original SDK same-session recovery: actual durable result

One original recovery control invocation ran on the frozen QA1.5.2/2026121001 application. The exact existing session was recovered through AppleNotesSyncIntent.resumeSync and the original NotesSyncKit method; no ledger JSON was edited manually.

Actual native entry was2026-12-11T07:15:39.846322Z, native deadline07:16:39.843166Z and original whole deadline07:17:38.633046Z. Jobd35b8b5e2635 exited0; its29.916-second whole run ended at07:16:08.549132Z. Exactly one ordinary standard per-shortcut permission was granted by the scoped consent driver. The original deadline, source scope and resource limits were retained.

## Proven persistent transition

Before session SHA256:8c0bc78d56b3a621e9d054f6d8f410c7b38fec7025cecb332ee300c811a26611.

After session SHA256:48e0ea435ade1e8ad0ee26af4066c2039773b32201686bd0607e379ab8400cea.

The exact changed fields were claim, leaseEpoch, status and updatedAt. The same session6D04AF39-6A25-4729-A2F5-E22210403E3D changed epoch1 to2 and exporting to waitingNext; interrupted claim56B3DCB6-3CFF-4013-867F-AAB653987E9D was removed. Batch number remains1. The manifest, manifest revision, empty committed list, empty receipts, configuration and destination remain unchanged. The managed destination is still empty.

Independent physical closure1d8481702bfa227225adc9ff90fcf21f3b5ddd10441eee23f4e4f38fad1c00f3 proves all15 recorded PIDs and14 process groups absent twice, without signals. Locked reconciliationd857c3e8221121952c1dd9adce9431ba89f17fa9b7fe706ad99e5c9b2a53a60c used the existing lock opened read-only without creation, performed two stable reads, checked exact state deltas and strict directory contents, and matched the original configuration. There was no import, durable note ACK or automatic successor.

## Empty CLI progress return remains unproven

RUN-RESULT SHA256:d5ff4de084f5ec5b1ab77352f54cd854c34ec907117367a00f92502ac23fd86d.

The native CLI output existed but contained zero bytes. Both the original and retained copy hash to e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. This is not counted as a valid progress response or ACK.

A narrow native lifecycle read3865b3a6104d973d2da9d2f96581431874f1023f9e60aa2d032ec6a68b7ac265 proves the exact QA WFLinkAction finished without an action error, followed by the final WFOutput action requesting shortcut exit and a completed workflow. The output values are redacted in system logs, so their bytes are not inferred. The output action error flag may be ordinary exit control flow and is not called a failure cause on its own.

Frozen source explicitly returns String from the app intent, bridge and encoded recovery progress. A concrete format distinction remains: this minimal recovery control used a bare WFTextTokenAttachment in its final WFOutput; the previously successful67 carrier used a WFTextTokenString wrapper. That difference is a causal hypothesis, not a proved product defect. Original manual175 ends with getvariable(Sync result) and implicit CLI return; it does not use this recovery control's final output action. No replay of the already successful fence is authorized or needed to investigate it.

## Transport and permission provenance

An initial Mac Sentinel call returned agent_offline before writing admission or invoking the workflow. Established strict SSH confirmed all admission/launch/run files absent and the same boot, Aqua session, source and exact original ledger. Public SSH responsibility checks showed AX and screen capture were not authorized; no native workflow was attempted through that untrusted UI context.

The original Sentinel route recovered without intervention at07:15:10Z. It independently reported AX and screen capture trusted before fresh admission and execution. No service restart, reboot, known-host change, TCC edit, global permission change or foreign process action occurred.

## Next state-bound batch

The prepared manual175 continuation uses the unchanged installed F604 workflow, same3synthetic source notes, importOnly, batchSize1, the existing automatic destination, and exact recovered session48e0. Its runner18c85a08 and plan7546cdd5 retain native60/active80/closure40/whole120,128MiB new disk and1GiB RAM; the previously approved consent driver325b3c62 is unchanged.

The only planned input-state change is replacing first-use absent roots with the actual stable recovered state and its physical/reconciliation provenance. At most one subsequent original prepare may advance the same session to epoch3/batch2 and then one actual file commit. CLI schema2 ACK, matching locked receipt/session/checkpoint/state, source identity and retained actual rich bytes remain mandatory. This candidate is staged only and has not run. No new session, ledger reset, automatic next batch, shipping172/Resume4 mutation, Append67 replay or production outbox action is permitted.
