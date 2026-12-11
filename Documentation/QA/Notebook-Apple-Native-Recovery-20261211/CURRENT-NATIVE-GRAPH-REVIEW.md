# Current installed manual175 graph custody — 11 December 2026

## Outcome

One native Copy of the existing owned manual shortcut was performed. The initial aggregate pasteboard reader returned only the first action and correctly failed its full-graph gate. That failure remains preserved. A separately authorized, read-only inspection of the same unchanged pasteboard found **175 per-action items**, totaling **80,128 bytes**, without another Copy, GUI input, workflow run, AppIntent call, or Notebook launch.

All 11 current Notebook actions now contain both the QA outer identifier and QA AppIntentDescriptor. The historical production-outer / QA-descriptor discrepancy remains recorded as an earlier actual finding; it is not relabeled or removed.

The Apple lane reconciled every serialized difference and the critical source bindings for one first batch. Independent native-quality review and a fresh root resource admission are still required before that batch. No Notes → Notebook → durable ACK run or acceptance is claimed by this report.

## Native ownership and the original failed aggregate reader

- Existing name: Notebook QA edd324e7 scoped manual v2.
- Native UUID: F6041994-99B3-4FC9-BFDA-F5500C6CB23A.
- Existing editor window 5320, Shortcuts PID 79088, exactly175 actions.
- Operator source: 4dc8274b3348ef920dc13cc45ae309d373b306c3a731c53ce483c916b7090511.
- Shared finite envelope: 60 seconds; own32 MiB new disk /256 MiB RSS.
- Current screenshot: a313fb3e951d2108256eb4a4ae0068aa6e3e687462edc8218b83d57708752d38. The blank-card point was independently bound through AXScrollArea → AXSplitGroup → the exact owned AXWindow.
- Exactly one focus click, Select All and Copy; no paste, parameter edit, workflow invocation or application launch.
- Original aggregate reader used NSPasteboard.dataForType and returned the438-byte representation for action0, the unchanged synthetic scope comment. SHA256:5047fbd6eaa9b0a909be0ec0b48970112f3a5d4f81d43a9cea007d8e787cd648.
- The initial175-action count gate failed and stopped. The result did not establish that native Copy itself had selected only one action.
- Physical closure20667a815e8c5c189d1b74fbc6b2621a19f94404640cfcf3ecf4592bfdae723a found all16 recorded own PIDs and their groups absent twice at04:21:24 UTC. Existing Shortcuts was neither terminated nor signaled. The native workflow still had175 actions; fresh QA ledger and managed imported-notes root remained lexically absent.

The original Copy advanced the public pasteboard change count from11 to12. The exact post-Copy value12 is retained in copy-CHILD-8.json, SHA829801ad314cb8d3edbb14f96d68cb0f61738e65c02c2624c0fccafa7addb382. No prior clipboard contents were read.

## Corrected inspection of the retained owned payload

The root authorized a separate read-only phase: at most30 seconds,2 MiB new evidence,256 MiB RSS, no GUI focus or input and zero new Copy operations.

Reader source280962455601a9d0b54ed31bdd1d2e87d53d706acdce41b44e41b66548a5b188 first required:

1. The retained exact changeCount12 before and after the read.
2. Exactly the public type com.apple.shortcuts.action.
3. Exactly175 pasteboardItems, each with that same type.
4. The aggregate first representation matching the original438 bytes and SHA5047fbd6.
5. No more than512 KiB total owned item bytes.

All requirements passed. Each original per-action plist is preserved separately with its byte length and SHA256 in ITEM-MANIFEST.json. No whole shortcut was reserialized or reimported.

- Result657b1dae8610c31d97555b6572c565f86dc363975fe8061038c2a12ecc653888.
- Current parsed native graph3e38b2ec3103bb6604708d63b6a3f629adf3986d640fa7333e91c6ef5e4de044.
- Full authored/native comparison2730a8836315fba7ca4fba3f421dd07bd0eabccdeb34c942590eecc55fb65824.
- Actual reader duration0.48 seconds, peak self plus maximum child RSS55,066,624 bytes,357,255 bytes of evidence before its external closure record.
- Physical closuree896876fe7464f42ca58929033a474415ccd078644a11de449a73c7de5618376 found all3 recorded own PIDs and groups absent twice at04:24:02 UTC.
- Closed original item-phase mirror:184 files,358,061 bytes, exact bytes/hashes verified; manifest951e29a795a0ab471ac3210e4b528a2190856bfa154c733341e1957bbe824e65.

## Source and critical-field reconciliation

The authored unsigned manual remains e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410. All175 action identifiers and action UUIDs match exactly in the current native representation. All11 Notebook AppIntent actions, including checkpoint43, prepare51, pending60, commit169 and continue171, exactly match their authored parsed dictionaries and point to com.davidpovarsky.NotebookHebrew.QA.d2f85ca0 with teamNA6HPWARQ2.

There are89 actions with parameter-level representation differences, totaling102 differing leaves. Every difference was classified:

| Difference class | Leaves | Binding preserved |
| --- | ---: | --- |
| Per-item control-flow GroupingIdentifier tokens |70| All action UUIDs, control-flow modes, order and ordered nesting |
| Empty-attachment text token converted to the same literal string |14| Exact text, including all rejection messages and the empty-outbox hard stop |
| Omitted empty attachment maps |11| Exact dictionary keys and literal values |
| Display OutputName changed to Note |5| Exact OutputUUID and reference type |
| Native Notes bundle canonicalization |2| Same native NoteEntity and same exact title filters |

No difference is unclassified. The70 per-item clipboard group tokens are all distinct; the authored whole workflow has33 groups. These per-item representations are **not** a round-trip workflow serialization. They were never pasted, rebuilt or imported. The ordered control-flow modes and action identifiers produce the same33 nested frames as the original source. No app or shortcut edit is justified by these representation differences.

The empty-outbox guard remains condition62, exact Stop-and-output63, End If64. The subsequent outgoing condition65 has the same predicate; Create106 and Append122 are enclosed by65…139. The isolated app's previously reviewed importOnly configuration returns an empty outgoing list without claiming the original outbox. Current commit169 still receives Batch files and the exact prepare51 payload; continue171 receives commit169, and output174 returns the original commit ACK. Those three native actions are exactly equal to their authored dictionaries.

Detailed Apple-lane review: SEMANTIC-REVIEW-APPLE-LANE.json, SHA9253b5e66b737d008bdde369af292c15e2245b8691e50a7113eb3eed00640ae7. This is source and native custody qualification for the next isolated invocation, not proof that the invocation, native file delivery, durable storage or ACK has succeeded.

## Preservation and next authorized boundary

The original successful Append67, shipping Sync172, Resume4, existing Notes, uncertain production outbox and all ledgers were untouched. The current first-batch controller remains the independently reviewed3c138083 source and bfc9ac51 plan,120/80/40 seconds with one complete60-second native window,128 MiB new disk /1 GiB RAM. It has not yet been staged or run.

The next action is one root-admitted first batch followed by independent physical closure and actual locked durable ACK/file reconciliation. A timeout is uncertain until that reconciliation; no reset, replay, second batch or production shortcut route is implied by this qualification.
