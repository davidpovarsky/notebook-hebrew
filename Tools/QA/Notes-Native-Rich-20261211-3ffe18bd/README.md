# Rich native Notes producer — source preparation

This is a separately scoped derivative of the original 1871ed8d synthetic Notes producer. It has not been staged on a Mac or run. It creates no Notebook ledger, changes no existing account, and does not reuse the completed three-note cohort.

## Concrete inputs and scope

The logical scope is 283615b0-6031-4a7d-b555-bb2f9fc22b2c; its planned folder name is NSQ-20261210-283615b0-6031-4a7d-b555-bb2f9fc22b2c. This UUID identifies the preparation, not an Apple Notes source. The account, folder, note and attachment IDs remain unset in the immutable manifest. Actual IDs will come only from native results and readbacks.

| Fixture | Existing source | Planned native operation |
| --- | --- | --- |
| F-RICH | Exact 966-byte HTML f9b9ab37… | One note with the prescribed title עשיר / Rich and unchanged HTML |
| F-PNG | Original 162-byte PNG 160fcb9d… | One uniquely titled asset note, then one native attachment |
| F-PDF3 | Original 1,444-byte PDF 489a2ece… | One uniquely titled asset note, then one native attachment |
| F-ATTACH24 | Original distinct A01–A24 PNGs, 4,291 bytes total | One asset note, followed by 24 explicitly selected, sequential attachment operations |

The three asset-note bodies contain only their unique heading labels, embedded in the manifest. They are not replacements for the binary inputs. No binary or F-RICH HTML was copied, regenerated or normalized during preparation. All 26 referenced binary bytes and SHA-256 values were read and verified on GCP against the retained manifest 129e7413….

## Original mechanism retained

The AppleScript still uses make new folder, make new note, make new attachment at targetNote with data (POSIX file sourcePath), and save attachmentObject in (POSIX file outputPath). Every note query remains bound to the explicit account, exact folder ID/name, exact note ID/title and unique membership. Protected/shared notes and shared folders are refused.

The original attach mode, including its zero-existing-attachments condition, is byte-for-byte unchanged. A separate attach-sequential mode is used for the new cohort. It requires the exact number and duplicate-free set of previously observed native attachment IDs. After its one native write, it requires one additional distinct ID and preservation of every prior ID. Native list order is not treated as identity.

## One operation and durable custody

Each invocation selects one folder creation, one note creation, one attachment, or a read-only observation. There is no all-notes or all-attachments write loop. The entire cohort would require 31 distinct Notes writes: one folder, four notes and 26 attachments.

The original intent/result mechanism is retained and made durable with file and parent-directory fsync. An intent is created exclusively before the native write. A prior intent or result prevents a second dispatch. A timeout, unexpected native count/ID or uncertain write result is retained and stops the sequence.

For A02 and later, every prior attachment must already have its successful native result and exact byte-readback receipt. The saved file is rehashed before the next attachment. No later/current intent may already exist. This preserves count, identity and content together.

The native write result is persisted before saving the attachment back to local evidence. If saving or comparing its bytes fails, that known attachment is not appended again. Readback-one is only for a successful native attachment whose first readback has not been dispatched; existing partial readback evidence is preserved and refused. An uncertain native write requires separate, scoped, read-only reconciliation. The producer never manufactures a successful result or adopts an unknown write.

## Finite execution path

The original AppleScript timeout is 25 seconds; each Python subprocess is at most 32 seconds. A caller must supply a fresh absolute deadline no more than 120 seconds ahead. There are at most three native calls and one Notes write per invocation. A selected attachment reserves enough time for both its native write and one saved-byte readback. Remaining time is rechecked before native dispatch.

OPERATION-PLAN.json contains the exact argument-vector templates and operation order. Placeholders are intentionally unresolved: no account ID, deadline, Mac staging receipt or native admission exists yet. No command in this preparation has been sent to a Mac.

The small future helper forecast is 32 MiB of new disk and 256 MiB helper RAM; existing Notes/Aqua and any other actual owners must also be accounted for by the root's fresh phase admission. This is a proposed footprint, not a reservation or an observed runtime measurement.

## What remains before native execution

1. Root assigns a finite compatible Mac interval and binds the current Notes account from genuine observed evidence.
2. Stage the exact two producer files, manifest, existing F-RICH HTML and 26 binary originals into the new isolated input directory; verify bytes and ownership. No old fixture or ledger is altered.
3. Confirm that the new folder is absent in that exact account, then dispatch only the selected authorized operation with durable PID/process-group custody.
4. Preserve each real result and complete native/readback reconciliation before the next operation. Any unknown write stops the sequence.
5. Read the actual new note body/plaintext and native attachment IDs. Native HTML preservation, valid multi-page PDF rendering, 24 distinct exported resources and real Notebook conversion/UI acceptance remain separate, unperformed checks.

The source comparison and Python syntax parse are preparation checks only. No AppleScript compilation, Notes write, native rendering, export, app import, ACK, Shortcut execution or acceptance test has been performed for this cohort.
