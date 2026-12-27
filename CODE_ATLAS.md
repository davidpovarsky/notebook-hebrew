# Notebook · מחברות בעברית

## חיבור לסוכנים ב־iOS

ב־`Packages/NotebookHanlinIntegration`, הקובץ `NotebookActionHost.swift` מחבר את פעולות הפתקים ל־`QuickCapture` ולפתק הפתוח. `NotebookExternalConnection.swift` מנהל את החיבור לשער באמצעות החשבון הפעיל. הבדיקות ב־`NotebookActionHostTests.swift` וב־`Tools/Hanlin/test_installer_metadata.py`.

<!-- code-atlas-live-sync-20261221 -->
## קטלוג חי לענף הנוכחי (`fix/it03-notebook-original-navigation-20261217`)

- **מאגר:** `davidpovarsky/notebook-hebrew` · **ענף:** `fix/it03-notebook-original-navigation-20261217` · **בסיס מסונכרן:** `2ec65e4b0229` · **תאריך סנכרון:** `2026-12-21`
- **סה״כ נתיבים במעקב (אחרי ניקיון):** `1,352` · **תיקיות קוד:** `100`
- **קבצי הקטלוג החי:** [תיקיות מימוש](.github/code-atlas/current/MODULES.md) · [עץ מלא](.github/code-atlas/current/TREE.txt) · [מפתח נתיבים](.github/code-atlas/current/paths.tsv) · [הצהרות קוד](.github/code-atlas/current/symbols.tsv)
- **כללי נקיות וראיות:** [`EVIDENCE_ARCHIVE.md`](EVIDENCE_ARCHIVE.md) · [`.github/workflows/evidence-hygiene-guard.yml`](.github/workflows/evidence-hygiene-guard.yml)

### עץ ברמה העליונה (fix/it03-notebook-original-navigation-20261217)

```text
  .bundle/  (1)
  .github/  (9)
  .gitignore
  .gitmodules
  AGENTS.md
  CHANGELOG.md
  CLAUDE.md
  CODE_ATLAS.md
  CONTRIBUTING.md
  Config/  (16)
  Design/  (77)
  Documentation/  (19)
  EVIDENCE_ARCHIVE.md
  Gemfile
  Gemfile.lock
  LICENSE
  Notebook/  (26)
  Notebook.xcodeproj/  (4)
  NotebookQuickLook/  (6)
  NotebookShare/  (8)
  NotebookThumbnail/  (6)
  NotebookUITests/  (25)
  NotebookWidgets/  (20)
  PLAN.md
  PRIVACY.md
  Packages/  (816)
  README.md
  SECURITY.md
  Tools/  (271)
  Website/  (14)
  agent.md
  fastlane/  (18)
```

### התפלגות נתיבים (fix/it03-notebook-original-navigation-20261217)

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| משאבים ונכסים | 466 | `.bundle/config` · `.gitignore` |
| מימוש | 279 | `Config/notebookkit-resources.sh` · `Notebook/AppleNotesSyncIntent.swift` |
| בדיקות | 230 | `NotebookUITests/AppleNotesImportUITests.swift` · `NotebookUITests/DeleteFlowUITests.swift` |
| מסכים וממשק | 202 | `Design/screenshots/app-store/creative/header.mp4` · `Design/screenshots/app-store/creative/header.png` |
| תיעוד | 90 | `AGENTS.md` · `CHANGELOG.md` |
| בנייה וכלים | 43 | `.github/CODEOWNERS` · `.github/ISSUE_TEMPLATE/bug_report.md` |
| שירותים וליבה | 31 | `NotebookThumbnail/ThumbnailProvider.swift` · `Packages/NotebookHanlinIntegration/Sources/NotebookHanlinIntegration/NotebookBridgeRootOwner.swift` |
| מודלים וחוזים | 11 | `Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift` · `Packages/NotebookTorahIntegration/Sources/NotebookTorahIntegration/NotebookSharedTorahSourceOwner.swift` |
<!-- /code-atlas-live-sync-20261221 -->

[תיקיות מימוש](.github/code-atlas/MODULES.md) · [עץ מלא](.github/code-atlas/TREE.txt) · [מפתח נתיבים](.github/code-atlas/paths.tsv) · [הצהרות נבחרות](.github/code-atlas/symbols.tsv)

**בחירת גרסה** · המדריך להלן מתייחס לענף ברירת המחדל `main`. לפני עריכה השוו את ענף העבודה ואת מזהה הגרסה. המפה מתעדת את מבנה הפרויקט ואינה מעניקה הרשאות כתיבה.

מדריכים נוספים למבנים אחרים באותו מאגר

- [`release/notebook-sync-recovery-20261211-3ffe18bd` · 09441331ff](.github/code-atlas/product/GUIDE.md)

**davidpovarsky/notebook-hebrew** · [עץ הגרסה](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/) · 569 נתיבים

`main` · `2d183931dbb792d59f835e853c8564201e5d5b81`

מקור ההשוואה — [lukaskaibel/notebook](https://github.com/lukaskaibel/notebook/tree/705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81) · 705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81

## משימה לדוגמה · עדכון סרגל הצד בעקבות שינוי קובץ

| תפקיד | מקום בעץ | דוגמה או הצהרה | השוואת הדוגמה |
|---|---|---|---|
| אירועי קבצים | [`Packages/NotebookKit/Sources/NotebookKit/Files`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Files) | [`Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift) [Diff3](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift#L5) | זהה למקור |
| אינדקס | [`Packages/NotebookKit/Sources/NotebookKit/Index`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Index) | [`Packages/NotebookKit/Sources/NotebookKit/Index/KeptIndex.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Index/KeptIndex.swift) [KeptIndex](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Index/KeptIndex.swift#L21) | זהה למקור |
| בקר תצוגה | [`Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift) | ↩  | נתיב משותף שהשתנה |
| בדיקת שינוי קובץ | [`Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift) | ↩  | זהה למקור |

בדקו שינוי שם, העברה ומחיקה בזמן שמחברת פתוחה. תיקון תצוגה אינו מחייב שינוי בהצמדת SDK או במנגנון הסנכרון.

## איפה משלבים שינוי

| תפקיד | מקום בעץ | דוגמה או הצהרה | השוואת הדוגמה |
|---|---|---|---|
| עריכה | [`Packages/NotebookKit/Sources/NotebookKit/Editor`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Editor) | [`Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift) [WritingBar](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift#L206) | נתיב משותף שהשתנה |
| תחביר | [`Packages/NotebookKit/Sources/NotebookKit/Markdown`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Markdown) | [`Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift) [Todos](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift#L547) | נתיב משותף שהשתנה |
| תצוגה | [`Packages/NotebookKit/Sources/NotebookKit/Render`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Render) | [`Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift) [SignShape](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift#L12) | זהה למקור |
| ווידג׳טים | [`NotebookWidgets`](https://github.com/davidpovarsky/notebook-hebrew/tree/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookWidgets) | [`NotebookWidgets/NoteWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookWidgets/NoteWidget.swift) [NoteWidget](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookWidgets/NoteWidget.swift#L8) | נתיב משותף שהשתנה |
| כניסת היישום | [`Notebook/NotebookApp.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Notebook/NotebookApp.swift) | ↩  | זהה למקור |

הטבלה מתארת סדר בדיקה מומלץ. הדוגמאות בתיקיות הן נקודות עיון. התאימו את השינוי למחלקה או לממשק הקיימים לאחר בדיקת הקריאות והבעלות.

## לפני כתיבה ובדיקות

1. בדקו את הענף ואת השינויים המקומיים. קראו את הוראות המאגר והוראות התיקיות החלות על הקובץ. 
2. השוו את שורות היעד למקור ולהיסטוריה. שמרו את קוד המקור ואת החוזים הקיימים. הרחבה מקומית שייכת לשכבת הפורק. נתיב חדש או שונה אינו הוכחת בעלות.
3. ודאו שהקובץ נכלל ביעד, בחבילה או ברישום הנכון. [`Notebook.xcodeproj/project.pbxproj`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Notebook.xcodeproj/project.pbxproj) · [`Packages/NotebookKit/Package.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Package.swift)
4. התחילו בבדיקה הקרובה לפעולה, שחזרו את המקרה המקורי והוסיפו מקרה גבול. [`Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift) · [`NotebookUITests/TodosTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/TodosTests.swift) · [`NotebookUITests/TextSizeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/TextSizeTests.swift) · [`NotebookUITests/SystemMenuTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/SystemMenuTests.swift) · [`NotebookUITests/TodoPickerTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/TodoPickerTests.swift)
5. ודאו שההפרש כולל רק את השינוי שלכם. תעדו גרסה, קבצים ובדיקות בפועל.

```sh
git status --short --branch
git rev-parse HEAD
git log -5 --oneline -- "Packages/NotebookKit/Sources/NotebookKit/Files"
git diff --check
```

## עץ ברמה העליונה

```text
  .bundle/  (1)
  .github/  (6)
  Config/  (16)
  Design/  (75)
  Documentation/  (5)
  Notebook/  (23)
  Notebook.xcodeproj/  (4)
  NotebookQuickLook/  (6)
  NotebookShare/  (8)
  NotebookThumbnail/  (6)
  NotebookUITests/  (22)
  NotebookWidgets/  (19)
  Packages/  (316)
  Tools/  (19)
  Website/  (14)
  fastlane/  (18)
```

## אינדקס לפי שמות ונתיבים

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| בנייה וכלים | 61 | [`Gemfile.lock`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Gemfile.lock) · [`fastlane/Appfile`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/fastlane/Appfile) |
| בדיקות | 105 | [`NotebookUITests/TodosTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/TodosTests.swift) · [`NotebookUITests/TextSizeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookUITests/TextSizeTests.swift) |
| מימוש נוסף | 98 | [`Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift) · [`Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift) |
| מצב ובקרים | 24 | [`Packages/NotebookKit/Sources/NotebookKit/Render/RenderStores.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Render/RenderStores.swift) · [`NotebookShare/ShareViewController.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookShare/ShareViewController.swift) |
| מסכים ותצוגה | 97 | [`Packages/NotebookKit/Sources/NotebookKit/Editor/MarkdownTextView.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Editor/MarkdownTextView.swift) · [`NotebookShare/ShareView.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookShare/ShareView.swift) |
| רכיבי ממשק | 13 | [`NotebookWidgets/NoteWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookWidgets/NoteWidget.swift) · [`NotebookWidgets/TodosWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/NotebookWidgets/TodosWidget.swift) |
| ניווט ופעולות | 4 | [`Packages/NotebookKit/Sources/NotebookCapture/NewNoteIntent.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookCapture/NewNoteIntent.swift) · [`Packages/NotebookKit/Sources/NotebookCapture/WidgetIntents.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookCapture/WidgetIntents.swift) |
| מודלים וחוזים | 1 | [`Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/2d183931dbb792d59f835e853c8564201e5d5b81/Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift) |

העץ משקף את גרסת המקור שלפני הוספת המדריך. הסיווג האוטומטי הוא כלי איתור. סימוני ההצהרות נלקחו מסריקה טקסטואלית של קובצי מפתח לפי מזהה Git. היקף הבדיקות במדריך הוא המלצה בלבד.
