# סנכרון עם Apple Notes

Notebook יכול לייבא שוב ושוב פתקים שיוצאו מ־Apple Notes, לעדכן קבצים ששונו במקור ולשמור שתי גרסאות כאשר יש גם עריכה מקומית. אפשר גם לשלוח יצירה של פתק חדש או תוספת טקסט מפורשת לפתק קיים, באמצעות קיצורים. הפעולות היוצאות מעבירות **טקסט Markdown**; קבצים המקושרים מתוך המחברת אינם מועלים ל־Notes.

הגדרת האוטומציה מתבצעת פעם אחת במכשיר שלכם. האפליקציה אינה מתקינה אוטומציות אישיות או קוראת את מסד הנתונים הפרטי של Notes.

## עדכון גילוי פעולות — גרסה 1.4.1 (2026112902)

גרסה 1.4.0 כללה מטא־דאטה במעטפת האפליקציה אך לא את המטא־דאטה של NotebookKit.framework המוטמע, ולכן מערכת Shortcuts דיווחה על כשל רישום. הגרסה החדשה מעבירה את ה־Intent ליעד הראשי, רושמת אותו ב־AppShortcutsProvider, ומטמיעה את פלט App Intents המקורי של Xcode גם ב־framework. שפת הממשק והקיצורים אינה משתנה.

בדיקת מערכת Shortcuts ב־iOS 27.2 Simulator עברה: חיפוש Synchronize, הופעת הפעולה Synchronize Apple Notes והוספתה לעורך ללא Unknown Action. צילומי מסך וגרסה מדויקת של הבדיקה נמצאים ב[דוח התיקון](Shortcuts-Discovery-1.4.1.md).

התקינו את 1.4.1 לפני הפעלת הקיצורים הישירים. הקיצורים המעודכנים נחתמו דרך Cherri וכוללים גם תיקון של תיאורי פעולות ו־Count. הורידו את הקבצים מתוך טיוטת ההפצה הפרטית של 1.4.1. הרצה מלאה של הייבוא/שליחה מול Notes אישי עדיין דורשת בדיקת מכשיר. אל תפעילו את שתי האוטומציות במקביל.

## הקיצורים החדשים (עדכון 29.11.2026)

שני קיצורים הופקו עבור האפליקציה שכבר הופצה ב־TestFlight, גרסה 1.4.0 (בנייה 2026112901). הם משתמשים ב־App Intent הקיים, ללא שינוי בקוד האפליקציה וללא צורך בבנייה נוספת.

- **Notebook Notes Sync** — 25 פעולות, כולל ייבוא פתקים ותמונות; מנוע המחברת מבצע את העדכון, זיהוי כפילויות, התנגשויות ושמירה.
- **Notebook Notes Sync Two-Way** — 85 פעולות, כולל שליחה של בקשות יצירה והוספה מפורשת לסוף פתק קיים, ולאחר מכן ייבוא. אין החלפה מלאה של פתק או מחיקה אוטומטית.

שני הקבצים נחתמו באמצעות שירות Shortcuty Sign של Cherri (HUBSIGN_REMOTE_SERVICE). תועדו מעטפת AEA1 ו־SHA-256; החתימה אינה ראיה להרצה. השמות, מזהה החבילה, מזהה הפעולה והפרמטרים תואמים למטא־דאטה של הגרסה הבנויה. קובצי ההורדה החתומים נשמרים בנפרד מהקוד. [מחולל](../Tools/Shortcuts/build_compact_notes_sync.py) ו[ראיית חתימה — קצר](../Tools/Shortcuts/Notebook%20Notes%20Sync.signing.json), [ראיית חתימה — דו־כיווני](../Tools/Shortcuts/Notebook%20Notes%20Sync%20Two-Way.signing.json).

בחרו תחילה תיקיית יעד ב־מחברת > הגדרות > סנכרון עם Apple Notes. התקינו את הקובץ החתום והפעילו אותו ידנית פעם אחת; אשרו הרשאות Notes ומחברת. מומלץ להשתמש באוטומציה אישית **פתקים → נסגר → הפעלה מיידית → הקיצור שבחרתם**, ולא להפעיל את שני הקיצורים באותה אוטומציה. הכפתור באפליקציה מחפש בדיוק את השם Notebook Notes Sync; אם בוחרים בגרסה הדו־כיוונית כקיצור הראשי, יש להחליף את הקיצור הקצר ולשמור את השם הזה. אין צורך בתיקיית ייצוא נפרדת במסלול הישיר.

בדיקת הייבוא בסימולטור iOS 27.2 נעצרה ב־timeout של simctl openurl, ולאחריו גם פעולות צילום מסך וקריאת מכולת האפליקציה נתקעו. לכן חתימה והתאמת החוזה אומתו, אבל ייבוא הקובץ והרצה בפועל במכשיר טרם אומתו. לפני הפעלה אוטומטית בדקו ידנית פתק ניסיון, סנכרון חוזר ללא כפילות, שינוי ותמונה. בגרסה הדו־כיוונית בדקו גם יצירה והוספה עם אישור הביצוע.

## הפעלה באמצעות הקיצור הקיים Export Notes

המסלול הזה משתמש בקיצור שכבר נמצא אצלכם, ואינו דורש התקנה של קובץ קיצור חדש:

1. בחרו ב־Notebook, בהגדרות **סנכרון עם Apple Notes**, תיקיית יעד לייבוא. מומלץ להתחיל בתיקייה ייעודית. קבצים שכבר קיימים ואינם מזוהים כסנכרון קודם נשמרים; הייבוא הראשון עשוי ליצור עותקים בשמות פנויים.
2. הפעילו את `Export Notes` ושמרו את הייצוא בתיקייה נפרדת. בחרו אותה בשדה **תיקיית ייצוא** ב־Notebook. תיקיית הייצוא ותיקיית היעד חייבות להיות נפרדות, ואינן יכולות להיות זו בתוך זו.
3. הפעילו **סנכרון תיקיית הייצוא כעת**. לאחר הבדיקה הראשונה אפשר להפעיל **ייבוא עם פתיחת מחברת**. האפשרות הזו מייבאת קבצים שכבר יוצאו; היא אינה מפעילה בעצמה את Notes.
4. כדי לקבל ייצוא חדש בעת היציאה מפתקים, הוסיפו ביישום קיצורים אוטומציה מסוג **יישום → פתקים → נסגר**. הגדירו הפעלה אוטומטית לפי האפשרויות שבגרסת המערכת שלכם. באוטומציה העבירו את תיקיית הייצוא הקבועה כקלט לקיצור `Export Notes`, ולאחריו הוסיפו את הפעולה של Notebook **סנכרון פתקים מ־Apple Notes**, עם **ייבוא התיקייה שהוגדרה**.
5. הפעילו פעם אחת באופן ידני ואשרו את הגישה המבוקשת. אפשר ליצור אוטומציה נוספת כאשר Notebook נפתח. אין צורך לפתוח את Notebook שוב מתוך האוטומציה.

ב־Apple, הטריגר **נסגר** חל גם כשעוברים ליישום אחר; הוא אינו מחכה לסגירה כפויה של התהליך. שמות המסכים והגדרות ההפעלה ללא אישור משתנים בין גרסאות המערכת. ראו את [תיעוד הטריגרים של Apple](https://support.apple.com/guide/shortcuts/apde31e9638b/ios) ואת [הגדרת האוטומציות](https://support.apple.com/guide/shortcuts/add-automations-apdfbdbd7123/ios).

## העברה ישירה מהקיצור אל Notebook

אפשר להתאים עותק של `Export Notes` ולקרוא לו בדיוק **Notebook Notes Sync**. כך הכפתור **הפעלת קיצור הפתקים** ימצא אותו.

במקום פעולת **שמירת קובץ** אחרי קובץ ה־Markdown בעל השם, הוסיפו **הוספה למשתנה** בשם `Exported files`. בצעו זאת גם לאחר מתן השם לכל תמונה. אפשר להסיר את שרשרת יצירת עותק ה־HTML, שאינה נחוצה לייבוא ה־Markdown. לאחר סיום הלולאה החיצונית, הוסיפו את פעולת Notebook **סנכרון פתקים מ־Apple Notes**, בחרו **ייבוא פתקים שיוצאו**, והעבירו את המשתנה `Exported files` לשדה הקבצים.

יש להעביר את **כל קובצי ה־Markdown והתמונות שנאספו**. תוצאת הלולאה המקורית לבדה אינה בהכרח מכילה את כולם, משום שהפעולה האחרונה בה היא תנאי ותמונות. פעולת הייבוא צריכה להופיע אחרי סיום הלולאה, כדי שלא להעביר אצווה חלקית כשקיצור נעצר באמצע.

בשרשראות ניקוי השם בקיצור המקורי, חברו כל פעולת החלפת טקסט לפלט של הפעולה שלפניה, ושמרו במשתנה את הפלט האחרון. בגרסה שסופקה, חלק מהמשתנים הצביעו על פלט מוקדם ולכן דילגו על חלק מהניקוי. המחולל המצורף כבר משתמש בשרשרת רציפה.

התאמה זו מספקת ייבוא ישיר. שליחה חזרה אל Notes דורשת גם את רצף השליחה והאישור המתואר בהמשך, או את הקיצור המלא לאחר חתימתו.

## מצב התבנית המקורית בת 93 פעולות (היסטורי)

קיים מחולל של קיצור מלא בן 93 פעולות, יחד עם הקובץ [Notebook-Notes-Sync.unsigned.shortcut](../Tools/Shortcuts/Notebook-Notes-Sync.unsigned.shortcut). **הקובץ אינו חתום ואינו מוצג כקיצור מוכן להתקנה ב־iPhone או ב־iPad.**

ניסיון חתימה בכלי הרשמי של Apple נעצר בהודעה:

> In order to do this, you must be signed into iCloud.

להפקת קובץ חתום יש להריץ את פקודת החתימה שלהלן ב־Mac שהבעלים כבר מחובר בו ל־iCloud. חתימת אפליקציה באמצעות חשבון המפתחים או App Store Connect אינה מחליפה את הדרישה הזו. בשלב המקורי לא נעשה שימוש בשירות חתימה חיצוני; בעדכון שלעיל נחתמו שני קיצורים חדשים דרך Cherri.

לאחר חתימה, התקינו את הקיצור, שמרו על השם `Notebook Notes Sync`, הפעילו פעם אחת באופן ידני, ורק לאחר מכן הוסיפו אוטומציה אישית. יצירה והוספה לסוף פתק עדיין דורשות בדיקה ראשונה במכשיר; החתימה אינה הוכחה שהפעולות בוצעו מול Notes.

---

## Behavior and safety model

The user's Markdown files remain the source of truth. The connection's bookmark, checkpoint, journal, pending outbound operations and hash-addressed recovery copies live in the app's Application Support directory, outside the note library. Assets remain ordinary files next to the imported notes under `.assets/apple-notes/`.

The engine compares the last imported content hash, current local content and incoming revision. An unchanged source leaves a local edit alone. When both sides have changed, Notebook keeps the local file and writes a separate incoming version with an Apple Notes suffix. Repeating the same source revision does not repeatedly create the same conflict. An existing unrelated file is never chosen as the first import's overwrite target.

Missing source notes are reported only for inventories marked complete. They are never automatically deleted. A locally removed imported file is reported rather than silently recreated. Attachments receive content-addressed names, so a new attachment revision does not overwrite bytes still referenced by an older note or conflict copy. Unlinked exported attachments are retained in an `Imported attachments` note. Duplicate HTML representations of Markdown notes are ignored; distinct HTML attachments are retained.

A process lock protects checkpoint changes across callers. Every note mutation has a durable journal first. Recovery completes or preserves an incoming conflict when another writer changed the target during an interruption. File reads and writes are coordinated with the file provider, and path containment is checked again inside the coordination callbacks. Existing child symlinks cannot redirect writes outside the chosen folder. Open Notebook documents are asked to finish their pending saves before applying incoming changes; their normal presenter and conflict handling remains in use afterward.

The service captures the destination URL, security scope and checkpoint identifier before an asynchronous operation. Its busy state includes export staging. Source and destination edits are refused during a run. Returning to a previously selected destination reuses that destination's checkpoint, including canonical path aliases.

### Identity and renames

There is no assumption that the supplied shortcut exposes an immutable Apple Notes database identifier. Its filename convention is:

```text
2026-11-29T10:00:00Z^Folder^Title.md
```

Notebook normalizes the timestamp's time zone while retaining all supplied fractional digits. The legacy identity combines that timestamp with the original folder and title. A renamed or moved legacy note therefore becomes a retained new copy; the old copy is not retired based on a timestamp guess. A native Markdown export without that filename convention uses its relative file path as its identity.

Timestamp collisions are remembered across imports, including separately supplied batches. A timestamp that became ambiguous does not become appendable again merely because one colliding note is absent from a later export. The outgoing shortcut also requires exactly one accessible Notes match before appending. Creation dates remain an identity hint, not a universal guarantee across accounts, recreated notes or manually reconstructed exports. Use creation of a new copy when the original target cannot be established confidently.

An explicit manifest can provide stable, producer-owned note IDs. For these IDs, a source title or folder change can rename the corresponding local file, provided its local content is still the imported baseline. A locally changed old path is preserved. This stronger rename behavior applies only when the producer supplies the stable ID; the bundled legacy export does not invent one.

### Completed exports and existing folders

The direct file bridge is called after the Notes export loop finishes. The JSON bridge additionally requires `complete: true`; a false completion flag is rejected before note writes. Reusing an already completed run ID with different content is rejected. A successful return is a receipt for that completed application; cancellation can leave earlier per-note commits, which are safe to replay and recover.

An existing export directory has no producer completion marker. The configured-folder reader stages it through the existing `AppleNotesImport`, rejects reported conversion problems and checks that the source's file metadata did not change during staging. Such a directory is never treated as an authoritative inventory. It may contain stale files left by an older `Export Notes` run, and a producer can leave an incomplete directory after cancellation. This mode keeps useful non-destructive incremental import without claiming a transactional export from another program.

On app activation, importing a configured folder is throttled to at most one attempt per 20 seconds. This is activation-based import, not a continuously running background watcher. iOS can suspend background work; the completion receipt and checkpoint determine what completed. Personal automations and first-run permission prompts must be configured on the device.

Locked notes, shared-note permissions, scans, drawings, tables and attachments unavailable to the Shortcuts conversion are not promised to round-trip. Use Apple Notes' native Markdown export and Notebook's existing Apple Notes import for content that the shortcut cannot expose.

## App Intent contract

The app exposes one discoverable action named **Synchronize Apple Notes**. Main-app metadata was inspected in a real iOS Simulator build and contains:

| Field | Value |
| --- | --- |
| App bundle | `com.davidpovarsky.NotebookHebrew` |
| Intent identifier | `AppleNotesSyncIntent` |
| Qualified Swift type | `NotebookKit.AppleNotesSyncIntent` |
| Developer team | `NA6HPWARQ2` |
| Execution preference | Background; `openAppWhenRun: false` |
| Parameters | `action: AppleNotesSyncAction`, optional `files: [IntentFile]`, optional `payload: String` |

Apple documents background intent configuration in [supportedModes](https://developer.apple.com/documentation/appintents/appintent/supportedmodes). The system ultimately controls execution conditions.

| `action` | Input | Result |
| --- | --- | --- |
| `importFiles` | `files`: named Markdown files and attachments from a finished loop | JSON receipt |
| `importFolder` | No additional input; uses the configured export folder | Human-readable status |
| `importManifest` | `payload`: the completed JSON snapshot below | JSON receipt |
| `pendingChanges` | No additional input | JSON array of exclusively claimed outbound operations; empty if another claim remains active |
| `acknowledgeChanges` | `payload`: JSON array of successfully applied operation IDs | `{"acknowledged": N}` |

The generated action descriptor uses the actual extracted identifier and parameters. It does not add a separate app extension or bypass the existing `NotebookKitIntents` package registration.

### Explicit manifest example

All nonoptional fields shown here are required. Attachment `data` is Base64-encoded binary data. `legacyCreatedAt` is optional and normally omitted by a stable-ID producer.

```json
{
  "version": 1,
  "runID": "32938668-3BBD-4979-99B2-A1D679A5387D",
  "sourceID": "my-reviewed-notes-bridge",
  "complete": true,
  "completeInventory": true,
  "notes": [
    {
      "id": "producer-owned-stable-note-id",
      "title": "Example",
      "folder": "Imported Notes",
      "markdown": "A note with an attachment: [file](Attachments/example.txt)",
      "assets": [
        { "path": "Attachments/example.txt", "data": "aGVsbG8K" }
      ]
    }
  ]
}
```

The selected destination is bound to a source ID. A different source ID is rejected. Run IDs identify completed payloads; note IDs identify the notes across runs. Neither should be generated again solely because the note title changed. IDs must be unique within a snapshot. The current limits are 25,000 notes, 8 MiB of Markdown per note, 64 MiB of attachments per note and 128 MiB of combined incoming content. JSON input is also limited to 128 MiB before decoding. Export smaller folders when a limit is exceeded.

## Supported outgoing changes

Settings can queue a new Apple Notes copy of the current Markdown note, or explicit text to append to a known, unambiguous legacy source. Queuing does not itself change Apple Notes. The current document is saved first, and the outbox assigns a unique request UUID.

`pendingChanges` returns objects of this form:

```json
[
  {
    "id": "22E50ABA-8219-4DBA-95F6-2144558E9925",
    "kind": "append",
    "sourceNoteID": "created:2026-11-29T10:00:00Z",
    "title": "Example",
    "markdown": "An explicit addition.",
    "marker": "[notebook-sync:22E50ABA-8219-4DBA-95F6-2144558E9925]"
  }
]
```

The generated shortcut follows this order:

1. Claim the pending batch. A claim does **not** expire automatically, so a permission dialog or a long-running shortcut cannot make a second run acquire the same batch.
2. Search accessible Notes for the operation UUID. If its marker already exists, acknowledge it without writing again.
3. For `create`, invoke Apple's **Create Note** action with the Markdown and marker. For `append`, require exactly one creation-date match, then invoke **Append to Note**. An ambiguous target is left pending.
4. Acknowledge that single operation only after the Notes action returns successfully. An error or cancellation before acknowledgment leaves the request pending.
5. After processing outgoing changes, collect a fresh Notes export and deliver it to Notebook once the export loop has finished.

After an interrupted send, first end the previous shortcut, including any permission dialog. In Notebook settings choose **Resume interrupted send**, confirm that the previous shortcut has ended, then run it again. Recovery clears the claim, not the pending requests or their markers. A successful Notes write followed by a lost acknowledgment can therefore be recognized on retry. Manually resuming while the old shortcut is still running can produce a duplicate; the confirmation exists because the app cannot prove that a separate Shortcuts execution has ended. Do not remove a retry marker while its operation is pending. Keep the destination connection unchanged until a send finishes or is deliberately recovered.

Repeated acknowledgments of known IDs are accepted. Unknown IDs are rejected. Reusing a queued request ID with different content is rejected. A partial acknowledgment removes only the completed requests and leaves the rest claimed. Newly queued requests do not unlock an existing claimed batch.

This is a supported creation/append channel, not unrestricted two-way document replacement. Replacing a complete existing Notes body, synchronizing deletions, moving shared notes and uploading Notebook's local attachment files are not implemented.

## Generate and sign the full shortcut

The generator produces a deterministic unsigned binary property list and validates action UUID references and nested control-flow groups. It contains no personal note content or credentials.

```sh
python3 Tools/Shortcuts/build_notes_sync.py --team NA6HPWARQ2
python3 Tools/Shortcuts/build_notes_sync.py --team NA6HPWARQ2 --check
```

To inspect a readable representation:

```sh
python3 Tools/Shortcuts/build_notes_sync.py --team NA6HPWARQ2 --json /tmp/Notebook-Notes-Sync.json
```

On a Mac already signed into the owner's iCloud account, run Apple's supported command:

```sh
shortcuts sign --mode anyone \
  --input Tools/Shortcuts/Notebook-Notes-Sync.unsigned.shortcut \
  --output Tools/Shortcuts/Notebook-Notes-Sync.shortcut
```

Apple receives the workflow for validation when signing for sharing; see [Run shortcuts from the command line](https://support.apple.com/guide/shortcuts-mac/apd455c82f02/mac) and [Share shortcuts on Mac](https://support.apple.com/guide/shortcuts-mac/apdf01f8c054/mac). The unsigned artifact is explicitly named to avoid confusing it with that signed output. The signed filename is reserved and is not generated after a signing error.

The default workflow targets iPhone/iPad Notes (`com.apple.mobilenotes`). A Mac-specific variant can be generated with `--notes-bundle com.apple.Notes --output /tmp/Notebook-Notes-Sync-Mac.unsigned.shortcut`. The discoverable `CreateNoteLinkAction` and `AppendToNoteLinkAction` schemas, including `interpretAsMarkdown`, were checked against the installed Notes metadata on macOS 27. This schema inspection and static validation do not establish successful execution on a physical iPhone or iPad.

## Verification and remaining device checks

The automated regression coverage includes repeated imports, explicit-ID rename/history, local conflicts, interrupted journals, invalid exports, collision-safe names, locally missing notes, source absence without deletion, attachment revisions, separate HTML attachments, cross-process locks, corrupt checkpoints, path escape prevention, fractional timestamps, sequential legacy collisions, persistent append ambiguity, nonexpiring claims, explicit recovery and partial acknowledgments. Service regressions pause export staging and attempt a configuration switch, and verify checkpoint reuse when returning to a destination. A real importer regression stages the same configured folder twice, checks canonical relative identities and verifies that the second import creates no duplicate notes.

Run the integration tests on the Apple SDK runner:

```sh
swift test --package-path Packages/NotebookKit --filter AppleNotesSync
```

The small native development harness also compiles the real engine, service, settings UI and App Intent against the Apple SDK. Its adapters for the existing Notebook importer, workspace and document presenter are explicitly separate from the real NotebookKit integration tests; they are not evidence of a completed physical-device sync.

Before treating a personal automation as configured, verify on the owner's device: one initial import; a second unchanged import; a source text edit; a simultaneous local/source edit; an image; a locked/unsupported note; a deliberate interruption; one queued creation and its retry; one unambiguous append and its retry; and exit/open triggers. Do this with disposable example notes before using the outgoing channel for important content. No personal Notes database was accessed by the build and schema checks.
