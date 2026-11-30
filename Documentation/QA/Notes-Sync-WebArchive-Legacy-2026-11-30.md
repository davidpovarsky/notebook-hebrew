# Native Notes research and v7 acceptance — 30 November 2026

## External research and provenance
- iangray001/applenotes-mcp, MIT, inspected source at commit 5ca8bbe8b397fed8aa8fedde4954549d2c1cec3f: https://github.com/iangray001/applenotes-mcp/blob/5ca8bbe8b397fed8aa8fedde4954549d2c1cec3f/src/applenotes_mcp/bridge.py . Reference uses legacy Shortcuts identifiers and WFCreateNoteInput / WFInput / WFNote, with a typed Text action and Notes' own Markdown parser. We independently modified the existing Cherri workflow rather than importing or executing third-party MCP/server code.
- https://www.reddit.com/r/shortcuts/comments/1l9pvw2/ describes get file of type com.apple.webarchive as a workaround for Notes content extraction; experimentally verified below.
- https://support.apple.com/guide/notes/import-export-and-print-notes-not201900c07/mac and https://support.apple.com/guide/ipad/ipad50c393a8/27/ipados/27 describe official Markdown import/export. Manual route remains available for content unsupported by automation.

## Native Mac results
- Original failure: direct note and explicit Body/Attachments image extraction returned zero for real PNG fixture. Direct CreateNoteLinkAction created title only and incorrectly acknowledged the request. Guarded v6 blocked false ACK.
- Native Cherri legacy Create + Append probe succeeded, verified full readback Markdown, Hebrew, list and marker. Native single-create probe using com.apple.mobilenotes descriptor, legacy SharingExtension identifier and WFCreateNoteInput with combined title/body/marker succeeded in one action.
- Native WebArchive probe on exact PNG note yielded one image; file export preserved original 279 bytes and SHA256 64a28ab0c1f7f5001d70c989307eecc0a452b33eb97d0a3d5d8dfb0e9c56e435.
- v7 retains readback guards; uses legacy create and append, and get file of type com.apple.webarchive before Get Images. Compiled through Cherri 2.3.0, all output UUID references and nested controls verified, iPad automation trigger preserved. 131-action signed candidate SHA256 5e6445f5315aa00a73524ecc23ecde62c5a9ed57a8c8596854b967043a1aa682. Not a released shortcut.
- Positive create via actual Notebook UI outbox in new isolated test destination, exact v7 outbound slice: exit 0, acknowledged 1, independently verified native note title, Hebrew/English body, retry marker, empty outbox. See native-v7-outbound-create-receipt.json.
- Actual Notes -> Shortcuts -> production v7 import/commit/continue: isolated exact image note, native local folder picker, exit 0, committed 1/1, checkpoint cursor 1 on disk. Actual Notebook .assets PNG byte-identical and Markdown body/link verified. See native-v7-image-integration-receipt.json.
- Native legacy append directly to exact existing image fixture: exit 0; text before/after and Hebrew read back, original note ID and original attachment ID independently verified. See native-v7-append-image-receipt.json. This is not full Notebook queued append acceptance.

## Open gates
Full v7 multi-note mixed-attachment run, arbitrary non-image file/scanned attachment transport, queued append E2E, larger physical iPad inventory, notification continuation/background/locked Live Activity and new TestFlight remain unverified. Existing native 5/5 and 6/6 text fixtures and manual image import evidence retained. Only synthetic test notes modified. Uncertain old v6 request remains in separate test destination; do not retry it automatically. Do not declare production completion or ship without remaining gates.
