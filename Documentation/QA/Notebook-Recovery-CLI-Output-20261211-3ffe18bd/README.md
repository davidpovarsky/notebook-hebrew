# Recovery v4 CLI output — source diagnosis

## Outcome and limits

The QA Recovery v4 wrapper has a concrete carrier mismatch against the approved Cherri `174bddee87313445c3ce16e2e27af696bbe118f5` output contract. Its last action places a bare `WFTextTokenAttachment` in `WFOutput`. Cherri's confirmed output schema requires Text (`literal` or `tokenString`), and its canonical emitter wraps this reference in a single-token `WFTextTokenString`.

The actual imported output UUID is correct. This is not a disconnected reference or a missing App Intent return declaration. The exact-native authoring route preserved the mismatched carrier as written.

**This source diagnosis does not establish the cause of the empty native CLI output or prove a corrected native result.** RecoveryRun05 ran once, exited 0, durably advanced the original fenced session from epoch 9 to 10, and produced a real zero-byte CLI output file. The successful durable recovery and the unresolved output transport remain separate outcomes. No recovery, native action, compiler, signing, installation, app launch, ledger readback, or test was repeated for this diagnosis.

## Actual byte and reference binding

The actual native shortcut is `E8E7E600-35C5-4791-827F-999AA470F8B6`, named `Notebook-QA-edd324e7-recover-session6D04-v4`. Its graph has exactly three actions: Nothing, the original `AppleNotesSyncIntent` with `action=resumeSync`, and Stop and Output.

The second action's UUID is `BEFA24C7-3666-55DA-BB83-95D8616490B5`. The output action references that exact UUID with `Type=ActionOutput`; it neither references Nothing nor a nonexistent action. Binary `ACTION-00.bin`, `ACTION-01.bin`, and `ACTION-02.bin` each decode exactly to the corresponding captured native graph action. `ACTION-02.bin` is 403 bytes with SHA-256 `c3e48ca77618ba562e73aef5eec2a8b125722025d0a09cd819de2fccbccb60b9`.

The authored source (`85fc0e1f…`), unsigned graph (`f0b7c6bb…`), signed shortcut (`9703f3d8…`), and actual imported graph (`6cf2c35c…`) are bound by the retained generation, signing, and import receipts. Native import changed only the literal payload's empty-attachment text-token wrapper to a plain JSON string. It did **not** normalize the output carrier.

The generator `GENERATE-CONTROL.py`, SHA-256 `fce923a175b9badddd0a4527b142e8f745aa810018941a9f08aead9b7d53604e`, authors that carrier at line 45 and feeds each action through `native.action(..., parameters: native.plist(...))` at lines 49–50. The prior compiler result's whole-graph equality therefore proves faithful preservation of the authored structure, not native output transport.

## Source trace

All source excerpts and complete file hashes are in `SOURCE-EXCERPTS.json`. Notebook files were read from immutable application source `f0b1de974750e5430bdfc747a3568e60aaba4f57`; Cherri files were read from immutable approved commit `174bddee87313445c3ce16e2e27af696bbe118f5`.

| Boundary | Exact source | Finding |
| --- | --- | --- |
| App Intent result | `Notebook/AppleNotesSyncIntent.swift`, lines 30–37 | `perform` declares `ReturnsValue<String>` and returns `.result(value: try await AppleNotesSyncBridge.perform(...))`. |
| Resume bridge | `Packages/NotebookKit/Sources/NotebookKit/Files/AppleNotesSyncIntent.swift`, lines 115–125 | `resumeSync` awaits `resumeBatchSyncJSON` and returns that value. |
| JSON producer | `AppleNotesSyncService.swift`, lines 494–497 and 689–698 | The successful recovery/resume path encodes the resulting progress with `JSONEncoder` and returns the UTF-8 JSON string. There is no successful empty-string branch here. This alone does not prove the value crossed App Intents/XPC or CLI transport. |
| Output parameter | Cherri `internal/language/schema/generated_registry.go`, lines 17955–17968 | `WFOutput` has Text type, accepted forms `literal` and `tokenString`, codec `text`, and confirmed schema status. |
| Canonical output conversion | Cherri `language_backend_adapter.go`, lines 780–825 | A bare action-output attachment is converted to `WFTextTokenString`, with one U+FFFC character and its original `Value` at `attachmentsByRange["{0, 1}"]`. |
| Exact-native bypass | Cherri `internal/language/lower/lower.go`, lines 5174–5192 and 264–272 | A `native.plist` parameter sets `ExactRawParameters` and routes to `EmitExactRawAction`. |
| Exact-native preservation | Cherri `language_backend_adapter.go`, lines 475–500 | The exact emitter clones and appends the supplied parameters without the ordinary output conversion. Generic `native.action` without the exact plist is not equivalent to this bypass. |
| Existing source contract | Cherri `p15_empty_list_test.go`, lines 319–329 | An existing assertion explicitly checks Output's single-token text wrapper. The test was read, not run. It is not a native runtime witness for Recovery v4. |

The similar conversion in `language_emit_adapter.go` is a quarantined legacy/migration helper (its own lines 26–28); this diagnosis relies on the active canonical backend above, not that legacy path.

## Shipping Resume4 is a different control

The original shipping `Notebook Notes Resume` is a four-action iTorah notification dispatcher: comment, receive the exact notification request, run fixed `Notebook Notes Sync`, and complete that same request. It does not call `resumeSync` and has no explicit Stop and Output action.

Its completion action already puts the run-workflow action's result into a single-token `WFTextTokenString` in the `text` field. This is a relevant structural comparison, not proof that the three-action recovery control's CLI transport works. Shipping unsigned SHA-256 is `d7bfb0f7705eef358af257427c77362184dec6f9a8869ad4a2f1bce33f143054`; released signed SHA-256 is `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d`. Both remain unchanged.

## Minimal proposed correction — not applied

Change only the output action's `WFOutput` carrier to the representation already produced by approved Cherri:

```json
{
  "WFSerializationType": "WFTextTokenString",
  "Value": {
    "string": "\uFFFC",
    "attachmentsByRange": {
      "{0, 1}": {
        "Type": "ActionOutput",
        "OutputUUID": "BEFA24C7-3666-55DA-BB83-95D8616490B5",
        "OutputName": "Recovered original QA session"
      }
    }
  }
}
```

Preserve the three action identifiers, producer/output UUIDs, return name, exact original session/fence payload, App Intent descriptor, workflow content classes, application source, and shipping shortcuts. `WFOUTPUT-PROPOSAL.json` records only this field comparison; it is not an executable workflow, signed shortcut, or installed change.

Any runtime validation needs a new root-coordinated window. It must not replay the already completed epoch-9 recovery. A separately authorized read-only status/checkpoint control could isolate output transport without a new session mutation; that is a proposed future observation, not an execution or success claim in this report. If the canonical carrier still returns zero bytes, the App Intents/Shortcuts/CLI boundary remains to be observed.

## Original failure and custody remain authoritative

The actual one-shot CLI used `shortcuts run ... --output-path CLI-OUTPUT.txt --output-type public.plain-text`. `RUN-RESULT.json` is `2263e09ad7a788bbcef4e5bdcbf6820d6d709bb5191ee3842a4293a551c06e1b`; `OUTPUT-CUSTODY.json` is `4af032b863dab8e6657cf0e6b27992ed5c38f9355b5f2638930cf2684f0521e6`. The output file exists with length 0 and SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

`RECOVERY-DURABLE-QUALIFICATION.json` (`685ada4db8c9a3ccf84a85bfc43fac9fca3f237b8f37fd30d84e398d6e865baf`) retains the durable-fence PASS, the empty-output transport qualification, and the earlier diagnostic assertion failure. The original locked readback `81402fd27babfd744682f578b61f53c163c72dd1ad0149900792489e0d2baa1d` and physical closure `ea1be0fd20f65004d3f482850f4cab7a965eeaf46b27be6146073852b350cc93` remain unchanged. None of its 15 durable checks was rerun.

Full source/evidence paths and hashes are recorded in `EVIDENCE-MANIFEST.json`. This packet contains source excerpts and scoped QA facts only; no raw GUI/account captures, credentials, signed application, or user Notes corpus.
