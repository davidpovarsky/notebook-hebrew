# Live Activity — תוספת קבלה פיזית ממוקדת, 10.12.2026

**מפרט בלבד: כל התוצאות כאן NOT_RUN.** התוספת מפרטת את LA-01/LA-02 ואת נקודות החיבור ל־REC-05/06/07/08 ב[מדריך הראשי](Notebook-Full-App-Physical-Acceptance-20261210.md). היא אינה מוסיפה תרחישים למניין 54 ואינה מחליפה את מפרט הנתונים או את טבלת הכיסוי.

מקור הייחוס הוא f0b1de974750e5430bdfc747a3568e60aaba4f57. [תבנית הקבלה](Evidence/Live-Activity-Physical-20261210/acceptance-template.json) כוללת hashes של המקור, אך משאירה פרטי מכשיר, TestFlight, תוצאות וזמנים ריקים. בעל ההפצה קושר את הבנייה שתותקן למקור הזה או מתעד את ההבדלים.

## הכנה וגבול ההוכחה

השתמשו ב־runId ובנתוני F-PAIR/F-N201 של המדריך הראשי, לאחר SET-01 וקבלת מסלול ההמשך. מקור Notes חייב להיות סינתטי ומבודד בפועל. יעד Notebook נפרד אינו מסנן ספרייה אישית. שמרו Sync172/Resume4; נקודת החזקה דורשת נגזרת QA עם שם/hash/diff וקבלת scope. נגזרת Mac manual175 אינה הוכחת התראות iOS. אין לשנות ledger, ACK או claim כדי להפיק מצב תצוגה.

בדיקות NotesSyncKit עברו 10/10 ובדיקות המארח על f0 עברו 10/10, לרבות שני LiveControl ושני ActivityPublication. אלו ראיות רכיבים, המופנות בתבנית. בדיקות ה־Intent המותנות ב־os(iOS) לא בוצעו במבחן macOS. תוצאות אלה אינן ממלאות את שער המכשיר הפיזי.

לכל צעד שמרו צילום/סרטון ובנפרד קבלת מצב סמכותי מקריאה נתמכת של SDK/האפליקציה: session, batch, lease, phase, committedCount, totalCount ו־updatedAt. אם דרך קריאת ACK אינה זמינה בבנייה המותקנת, תעדו את החסר; צילום מונה בלבד אינו הוכחת ACK. כלי DEBUG אינו מסך שאפשר להניח שקיים ב־TestFlight.

## הבדיקה הממוקדת

| תת־רשומה / check קנוני | פעולה ותצפית | תנאי קבלה |
| --- | --- | --- |
| ACK / LA-01 | תעדו exporting/committing, השלימו ACK אחד, וקראו את המצב שוב. | המונה נשאר committedCount; הכנת מנה/ייצוא אינם מעלים אותו. F-PAIR במנה1 מגיע ל־1/2 רק אחרי commit מאומת. [מודל][state] [פרסום][presentation] |
| PAUSE / LA-01, REC-05 | ב־claim פעיל מוכח לחצו Pause פעם אחת; אחר כך אפשרו למנה לסיים. בצעו בנפרד Pause בין מנות. | בקשה פעילה מציגה pauseRequested בלי לשחרר claim או להגדיל מונה. ה־ACK הקיים נשמר פעם אחת ואז paused מונע מנה חדשה. אם החלון הוחמץ, רשמו NOT_OBSERVED. [ליבה][batches] |
| RESUME / LA-01 | מ־paused/waitingNext תקפים לחצו Resume פעמיים ברצף קצר; תעדו שני ניסיונות וקבלות תזמור. | לכל היותר כותב אחד. Resume תקף מעלה leaseEpoch, לא committedCount. ניסיון ישן אינו יוצר מנה נוספת. כפתור Resume מוצג רק כש־canResume והמשך אוטומטי מאפשרים זאת. [מארח][host] [widget][widget] |
| CANCEL / LA-01, REC-06/07 | ב־claim פעיל לחצו Cancel פעם אחת, ואפשרו סיום מוכח של המנה. בדיקת הדיאלוג בתוך האפליקציה נשארת REC-06 נפרדת. | הפעולה מבקשת ביטול; היא אינה מאשרת שה־Shortcut הסתיים. claim נשמר עד הגבול הסמכותי. ACK שנשמר אינו נמחק; אין Resume רגיל של סשן שבוטל. תוצאה לא ידועה נשארת INCOMPLETE. [ליבה][batches] [Intent][state] |
| STALE / LA-01, REC-08 | בעצירה מבוקרת מאושרת תעדו updatedAt/staleDate, המתינו ל־No recent update ובדקו את קישור פתיחת Notebook. | staleDate במצב כתיבה נגזר מעדכון ועוד90שניות; היעדר heartbeat אינו משחרר כותב. אין שינוי מונה/Restart אוטומטי. אישור סיום נשאר פעולה מפורשת לאחר הוכחה. [מודל][state] [ליבה][batches] |
| OLD-FENCE / LA-01 | רק אם המערכת מציגה בקר ישן אמיתי: רשמו session/lease ונסו פעולה אחת בסביבה המבודדת. | session/lease ישנים אינם משנים מצב עדכני. אם בקר כזה אינו נגיש, רשמו NOT_OBSERVED; אין ליצור Activity מזויף ולקרוא לכך בדיקה פיזית. [ליבה][batches] |
| UNAVAILABLE / LA-02 | עקבו אחר המדריך הראשי עבור Activity/התראות כבויים ב־QA, בדקו חלופה ידנית ושחזרו רק הגדרות ששונו. | מצב האפליקציה נשאר מדויק. חוסר משטח/הרשאה נרשם כפי שנצפה; אין שינוי חשבון/אבטחה לצורך עקיפה. [פרסום][presentation] |
| COMPLETE-UI / LA-01 | אחרי ACK סופי השוו completed, מונה ותוכן; תעדו סיום Activity. השלימו עברית/אנגלית ובהיר/כהה, RTL/LTR וגודל טקסט במשטח הנתמך. | אין פקדי פעולה פעילים בסיום. המקור מבקש dismissal לאחר90שניות; זמן נצפה נרשם בנפרד. המסך הנעול אינו חושף שמות פתקים, גוף, נתיב או מצורף; errorCode הוא קטגוריה קבועה. [מודל][state] [פרסום][presentation] |

מזהי הפקדים: notesSync.activity.pause, notesSync.activity.resume ו־notesSync.activity.cancel. שינוי שליטה/תצוגה סמנטי אינו ממתין להגבלת heartbeat של15שניות; תעדו את זמני הלחיצה והפרסום בפועל, בלי להניח SLA שלא נמדד. [מודל][state] [widget][widget]

שמרו expected, observed ו־status בנפרד. מכשיר שאינו נגיש נשאר BLOCKED_EXTERNAL/NOT_RUN, לצד מסירת בניית TestFlight המאומתת לבדיקה. אין במסמך טענה שבנייה חדשה כבר זמינה או שבוצעה בדיקת מכשיר.

[state]: https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Packages/NotebookKit/Sources/NotebookCapture/NotesSyncActivity.swift
[widget]: https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/NotebookWidgets/NotesSyncLiveActivity.swift
[host]: https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Notebook/NotesSyncHostIntegration.swift
[presentation]: https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Packages/NotebookKit/Sources/NotebookKit/UI/NotesSyncPresentation.swift
[batches]: https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncBatches.swift
