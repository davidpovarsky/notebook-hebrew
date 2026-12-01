# סנכרון פתקים בסבבים — תיעוד Notebook 1.5.0

מקטעי המדריך המקוריים בעברית, חוזה התעבורה ופקודות השחזור להלן נשמרים כתיעוד גרסה 1.5.0. להתקנת הגרסה שנמסרה כעת, **1.5.2 / 2026120102**, השתמשו ב[מדריך Apple Notes העדכני](Apple-Notes-Sync.md). הנחיות ההתקנה באנגלית להלן עודכנו לגרסה זו; הראיות ההיסטוריות נשארות משויכות לגרסאות שבהן בוצעו.

הקיצור **Notebook Notes Sync** מעביר בכל הרצה עד 100 פתקים. המחברת שומרת את ההתקדמות, והקיצור שומר עותק של נקודת ההמשך לאחר שמתקבל אישור השמירה. הרצה חוזרת ממשיכה לפי המצב ששמור במחברת. תצוגת ההתקדמות מציגה מספר פתקים שנשמרו בפועל.

## התקנה חד־פעמית

1. התקינו את **מחברת 1.5.0, בנייה 2026112904** מ־TestFlight ופתחו אותה. בהגדרות הסנכרון בחרו את תיקיית היעד.
2. פתחו בקבצים את **Notebook-Notes-Shortcuts-1.5.0.zip** וחלצו אותו. כבו אוטומציות ישנות שמפעילות את סנכרון הפתקים. פתחו את **Notebook Notes Sync.shortcut** מתוך התיקייה שחולצה והוסיפו אותו. השם מותקן בצורה הנכונה; אין צורך לשנות אותו. החליפו את הקיצור הישן; **Notebook Notes Sync Two-Way** אינו נדרש במקביל.
3. הפעילו פעם אחת ידנית ואשרו גישה לפתקים, למחברת ולקבצים כאשר המערכת מבקשת. התחילו בפתק ניסיון ותמונה שאפשר לזהות. כשהם מופיעים במחברת, הפעילו שוב ובדקו שלא נוצר עותק נוסף ללא שינוי במקור.
4. בקיצורים אפשר להוסיף אוטומציה אישית: **יישום → פתקים → נסגר → הפעלה מיידית → Notebook Notes Sync**. אפשר לבחור גם פתיחת מחברת, אך אין להפעיל עותקים שונים של הקיצור באותו טריגר.

שמרו על השמות המקוריים של הקבצים שבתוך החבילה. מערכת הקיצורים משתמשת בשם הקובץ במהלך ההתקנה; השם הראשי חייב להישאר **Notebook Notes Sync**, עם רווחים. ההרשאות והאפשרות להפעלה מיידית נשלטות בידי iOS/iPadOS. הפעילו את הקיצור ידנית תחילה; האפליקציה אינה מתקינה אוטומציות אישיות בעצמה.

## המשך בסבבים באמצעות התראה

כדי לאפשר לכפתור **המשך סנכרון** ולסיום סבב לבקש הרצה נוספת:

1. אשרו למחברת לשלוח התראות והתקינו גם את **Notebook Notes Resume**.
2. צרו אוטומציה אישית המופעלת כאשר מתקבלת התראה ממחברת. בחרו הפעלה מיידית אם האפשרות מוצעת במערכת.
3. הוסיפו **הפעל קיצור דרך → Notebook Notes Resume**. בשדה הקלט בחרו **התראה → תוכן משויך**. יש להעביר את האובייקט המשויך המקורי; כותרת ההתראה או הטקסט שלה אינם מזהים את בקשת ההמשך.
4. הפעילו סבב ניסיון. הקיצור הקטן מקבל את הבקשה המדויקת, מסיר את ההתראה בהתאם להרשאה ומפעיל רק את **Notebook Notes Sync**. לאחר שהסבב ונקודת ההמשך נשמרו, הוא מאשר שהבקשה הסתיימה.

אם המערכת מעכבת אוטומציה או מבקשת אישור, התקדמות הסנכרון נשמרת. אפשר לפתוח את המחברת ולהמשיך משם. אין הבטחה שקיצור יוכל לרוץ בכל מצב נעילה או רקע; בדיקת ההפעלה האמיתית במכשיר היא חלק מקבלת הגרסה.

## כשהריצה נעצרת

סגרו קודם ריצה קודמת או חלון הרשאה שעדיין ממתינים בקיצורים. לאחר מכן השתמשו ב־**המשך** במחברת או ב־Live Activity כאשר הכפתור מוצע. אל תפעילו כמה עותקים כדי לנסות לעקוף מצב ממתין.

נקודת ההמשך של הקיצור נמצאת ב־**iCloud Drive → Shortcuts → NotebookSync → checkpoint.json**. היא מכילה מזהי ריצה ומספרי התקדמות, ללא גוף הפתקים. אין לערוך אותה ידנית. אם היא חסרה, המחברת משתמשת ברישום המקומי שלה; קובץ פגום גורם להודעה ואינו מאפס את הסנכרון בשקט. אם שמירת הקובץ נכשלה אחרי שהפתקים נשמרו, ההרצה הבאה משחזרת את ההתקדמות מהמחברת.

פתקים חדשים או שינויים שנעשו בזמן סריקה נבדקים במחזור הבא. העברה ושינוי שם אינם סיבה למחיקת גרסה קיימת. כשהמקור אינו ניתן לזיהוי בוודאות, נשמר תוכן לבדיקה ולא נבחר יעד כתיבה לפי ניחוש.

## מה אפשר לשלוח בחזרה ל־Notes

הקיצור הדו־כיווני שולח בקשות שהוכנו במחברת: יצירת פתק חדש או הוספת טקסט מפורשת לסוף פתק שזוהה בבטחה. הוא אינו מוחק פתקים או מחליף גוף פתק שלם. קבצים ותמונות שמקושרים במסמך המחברת אינם מועלים ל־Notes במסלול היוצא.

לאחר הפסקה באמצע שליחה, ההמשך בודק את סימון הבקשה ב־Notes. סימון יחיד מאשר שהכתיבה כבר התבצעה; יותר מהתאמה אחת משאירה את הפעולה לבדיקה. אל תמחקו סימוני סנכרון מפעולה שעדיין ממתינה לאישור.

## חלופה לייבוא בלבד

לייבוא בלבד עם המשך אוטומטי, בחרו **ייבוא בלבד** בהגדרות המחברת והמשיכו להשתמש בקיצור הראשי **Notebook Notes Sync**. אין צורך לשנות שם או לערוך פעולות. **Notebook Notes Import** הוא חלופה להרצה ידנית: הוא משתמש באותו מנגנון המנות ונקודת ההמשך ומדלג על תור השליחה. הפעילו רק אחד משני קיצורי הסנכרון באוטומציה; קיצור ההמשך הקטן מכוון לשם הראשי **Notebook Notes Sync**.

אפשר להמשיך להשתמש בייבוא תיקיית ייצוא שמוגדרת במחברת עבור תוכן שהקיצור אינו יכול להוציא. פתקים נעולים, סריקות, ציורים, טבלאות או סוגי מצורפים שאינם חשופים לקיצורים דורשים בדיקה נפרדת.

---

# Current English setup and historical developer evidence

Install the distributed Notebook **1.5.2 / 2026120102** and extract [Notebook-Notes-Shortcuts-1.5.2.zip](../Tools/Shortcuts/Releases/1.5.2/Notebook-Notes-Shortcuts-1.5.2.zip) in Files. Open **Notebook Notes Sync.shortcut** from the extracted folder. The space-separated filename installs the exact name required by the dispatcher; no rename is needed. Select the destination, replace the older sync shortcut and run **Notebook Notes Sync** manually once. Grant Notes, Notebook and Files access. Test a synthetic note and image, then repeat without changing the source to confirm no duplicate import. Only then enable your personal App → Notes → Is Closed automation. For import only, choose that direction in Notebook while retaining the main shortcut. Do not run both workflows in parallel.

For notification continuation, install **Notebook Notes Resume** and use only an automation route that the device offers and that has been verified there. Where that route is supported, pass **Notification → Associated Content**, as the original native request entity, into the dispatcher. If no supported route is available, use Resume in Notebook. The dispatcher invokes the original `iTorahBridgeIntent` in Receive mode, reads its explicit JSON property, runs the fixed **Notebook Notes Sync** destination, then returns the round result to that same request. Dynamic shortcut selection and native union conversion are not prerequisites for this fixed route. Apple controls actual background/locked execution and first-run permissions.

The distributed app source is `1e6abbfbd22de34eef7d9ee634ec7a50000662ba`; see the [1.5.2 release receipt](Notes-Sync-1.5.2-Release.md). The newer editor/shared-library integration candidate is not another distributed release. In the 1.5.2 shortcut, `checkpointSync` reads the acknowledged checkpoint from Notebook; exported files are staging. Use the [current shortcut source and checkpoint contract](../Tools/Shortcuts/cherri-sdk-checkpoint-20261201/README.md) for that version. The file-checkpoint transport and generator commands below describe the original 1.5.0 implementation.

## Historical version 2 transport — 1.5.0

The generator emits one bounded round. `prepareSync` receives schema version 2 and three native Dictionary string fields:

| Field | Contents |
| --- | --- |
| `manifestJSON` | JSON array of metadata records with `title`, `folder`, ISO `createdAt` and `modifiedAt`. No note bodies or attachments. |
| `checkpointJSON` | Last acknowledged checkpoint read from the Shortcuts file, or an empty string when absent. |
| `triggerJSON` | Optional validated route from Shortcut Input, or an empty string for a manual invocation. |

Swift normalizes these fields to the canonical object contract and rejects malformed nonempty values. Native Dictionary serialization performs string escaping. The metadata list is frozen for each call; `selectedEntries[{index, exportBasename}]` refers to that same retained native Notes list. Indices are never persisted as identities. The app chooses at most 100 entries, supplies opaque collision-free filenames, and preserves the existing import journal and identity migration.

The Shortcut converts only selected Notes to Markdown and images. It sends files with the **exact unchanged prepared envelope** to `commitSync`. Only after durable ACK does it mirror the canonical checkpoint with Shortcuts' Save File action. `continueSync` is invoked **after** Save File succeeds, so the notification adapter cannot race ahead of that boundary. A lost ACK or failed checkpoint write is reconciled against the app ledger rather than replaying a blind external write.

Incoming trigger JSON contains only `schemaVersion`, `purpose`, `sessionID`, `leaseEpoch` and `requestID`. It is validated by `prepareSync` before outgoing Note mutations. A busy or paused lease returns `wait`, with no Notes writes. Inbound and outbound acknowledgments remain separate. Outbound claims retain the existing non-expiring uncertainty guard and now refuse ambiguous duplicate markers.

## Historical reproduction — 1.5.0

From `Tools/Shortcuts`:

```sh
python3 build_batched_notes_sync.py --mode full --output 'batched-1.5.0/Notebook Notes Sync.unsigned.shortcut'
python3 build_batched_notes_sync.py --mode import --output 'batched-1.5.0/Notebook Notes Import.unsigned.shortcut'
python3 build_batched_notes_sync.py --mode dispatcher --output 'batched-1.5.0/Notebook Notes Resume.unsigned.shortcut'
python3 -m unittest -v test_batched_notes_sync.py
python3 package_signed_shortcuts.py
```

Add `--check` to verify deterministic byte reproduction. `sign_batched_shortcut.py` uses the established Cherri HubSign service protocol and records input/output SHA-256, remote hash validation, action count and AEA1 header. It does not label these artifact checks as native import or execution acceptance. Native discovery, actual Shortcuts import/run and physical iPad lock/background acceptance remain separate release evidence, recorded against the exact app build and shortcut hashes.

`package_signed_shortcuts.py` checks each signed origin against its signing receipt and packages unchanged bytes under the exact space-separated install filenames. Its deterministic ZIP has a portable filename, and its delivery manifest records both the original and installed filenames with their SHA-256 values. Keep the hyphenated origins for audit; distribute the ZIP to users.

Native simulator inspection on 2026-11-29 confirmed that the main filename installs **Notebook Notes Sync** and that the dispatcher renders the original **Receive request → Run Notebook Notes Sync → Return result** actions. A separate signed `syncStatus` fixture invoked the actual app action and displayed the expected JSON `null` with no destination configured. The iOS 27.2 simulator has no Apple Notes application: its Notes actions explicitly report that Notes must be installed. Full Notes export/import, checkpoint persistence and notification execution therefore require a device with Notes; the successful status fixture does not establish those results.
