# Notebook · מחברות בעברית

[חזרה למפת המאגר](../../../CODE_ATLAS.md) · [תיקיות מימוש](MODULES.md) · [עץ מלא](TREE.txt) · [מפתח נתיבים](paths.md) · [הצהרות נבחרות](symbols.tsv)

**davidpovarsky/notebook-hebrew** · [עץ הגרסה](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/) · 8,793 נתיבים

`release/notebook-sync-recovery-20261211-3ffe18bd` · `09441331ffd8646eeb5bfd529df4ff3856a00210`

מקור ההשוואה — [lukaskaibel/notebook](https://github.com/lukaskaibel/notebook/tree/705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81) · 705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81

## משימה לדוגמה · עדכון סרגל הצד בעקבות שינוי קובץ

| תפקיד | מקום בעץ | דוגמה או הצהרה | השוואת הדוגמה |
|---|---|---|---|
| אירועי קבצים | [`Packages/NotebookKit/Sources/NotebookKit/Files`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Files) | [`Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift) [Diff3](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Files/Diff3.swift#L5) | זהה למקור |
| אינדקס | [`Packages/NotebookKit/Sources/NotebookKit/Index`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Index) | [`Packages/NotebookKit/Sources/NotebookKit/Index/TodoList.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Index/TodoList.swift) [TodoList](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Index/TodoList.swift#L8) | נתיב משותף שהשתנה |
| בקר תצוגה | [`Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift) | ↩ [SidebarController](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift#L66) | נתיב משותף שהשתנה |
| בדיקת שינוי קובץ | [`Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift) | ↩ [FileChangeTests](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift#L9) | נתיב משותף שהשתנה |

בדקו שינוי שם, העברה ומחיקה בזמן שמחברת פתוחה. תיקון תצוגה אינו מחייב שינוי בהצמדת SDK או במנגנון הסנכרון.

## איפה משלבים שינוי

| תפקיד | מקום בעץ | דוגמה או הצהרה | השוואת הדוגמה |
|---|---|---|---|
| עריכה | [`Packages/NotebookKit/Sources/NotebookKit/Editor`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Editor) | [`Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift) [WritingBar](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Editor/WritingBar.swift#L206) | נתיב משותף שהשתנה |
| תחביר | [`Packages/NotebookKit/Sources/NotebookKit/Markdown`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Markdown) | [`Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift) [Todos](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Markdown/Todos.swift#L547) | נתיב משותף שהשתנה |
| תצוגה | [`Packages/NotebookKit/Sources/NotebookKit/Render`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Render) | [`Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift) [SignShape](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Render/SignShape.swift#L12) | זהה למקור |
| סנכרון | [`Packages/NotesSyncKit/Sources`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources) | [`Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift) [NotesSyncEngine](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift#L7) | ללא התאמה במקור |
| חיבור מארח | [`Notebook/HostBindings.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook/HostBindings.swift) | ↩ [iTorahHostBridge](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook/HostBindings.swift#L11) | ללא התאמה במקור |
| ווידג׳טים | [`NotebookWidgets`](https://github.com/davidpovarsky/notebook-hebrew/tree/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookWidgets) | [`NotebookWidgets/NoteWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookWidgets/NoteWidget.swift) [NoteWidget](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookWidgets/NoteWidget.swift#L8) | נתיב משותף שהשתנה |

הטבלה מתארת סדר בדיקה מומלץ. הדוגמאות בתיקיות הן נקודות עיון. התאימו את השינוי למחלקה או לממשק הקיימים לאחר בדיקת הקריאות והבעלות.

## לפני כתיבה ובדיקות

1. בדקו את הענף ואת השינויים המקומיים. קראו את הוראות המאגר והוראות התיקיות החלות על הקובץ. [`AGENTS.md`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/AGENTS.md)
2. השוו את שורות היעד למקור ולהיסטוריה. שמרו את קוד המקור ואת החוזים הקיימים. הרחבה מקומית שייכת לשכבת הפורק. נתיב חדש או שונה אינו הוכחת בעלות.
3. ודאו שהקובץ נכלל ביעד, בחבילה או ברישום הנכון. [`Notebook.xcodeproj/project.pbxproj`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook.xcodeproj/project.pbxproj) · [`Packages/NotebookKit/Package.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Package.swift) · [`Packages/NotesSyncKit/Package.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Package.swift)
4. התחילו בבדיקה הקרובה לפעולה, שחזרו את המקרה המקורי והוסיפו מקרה גבול. [`Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift) · [`NotebookUITests/TodosTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookUITests/TodosTests.swift) · [`NotebookUITests/TextSizeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookUITests/TextSizeTests.swift) · [`NotebookUITests/SystemMenuTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookUITests/SystemMenuTests.swift) · [`NotebookUITests/TodoPickerTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookUITests/TodoPickerTests.swift)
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
  AGENTS.md
  Config/  (16)
  Design/  (77)
  Documentation/  (7905)
  Notebook/  (26)
  Notebook.xcodeproj/  (4)
  NotebookQuickLook/  (6)
  NotebookShare/  (8)
  NotebookThumbnail/  (6)
  NotebookUITests/  (25)
  NotebookWidgets/  (20)
  Packages/  (395)
  Tools/  (253)
  Website/  (14)
  fastlane/  (18)
```

## אינדקס לפי שמות ונתיבים

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| בנייה וכלים | 269 | [`Gemfile.lock`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Gemfile.lock) · [`fastlane/Appfile`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/fastlane/Appfile) |
| בדיקות | 151 | [`Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Tests/NotebookKitTests/FileChangeTests.swift) · [`NotebookUITests/TodosTests.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookUITests/TodosTests.swift) |
| ניווט ופעולות | 6 | [`Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift) · [`Notebook/AppleNotesSyncIntent.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook/AppleNotesSyncIntent.swift) |
| מימוש נוסף | 116 | [`Notebook/HostBindings.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook/HostBindings.swift) · [`Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncEngine.swift) |
| שירותים וגישור | 3 | [`Packages/NotebookKit/Sources/NotebookKit/Files/AppleNotesSyncService.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Files/AppleNotesSyncService.swift) · [`Notebook/NotesSyncHostIntegration.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Notebook/NotesSyncHostIntegration.swift) |
| מצב ובקרים | 24 | [`Packages/NotebookKit/Sources/NotebookKit/Render/RenderStores.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Render/RenderStores.swift) · [`Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController.swift) |
| מסכים ותצוגה | 104 | [`Packages/NotebookKit/Sources/NotebookKit/Editor/MarkdownTextView.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Editor/MarkdownTextView.swift) · [`NotebookShare/ShareView.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookShare/ShareView.swift) |
| רכיבי ממשק | 14 | [`NotebookWidgets/NoteWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookWidgets/NoteWidget.swift) · [`NotebookWidgets/TodosWidget.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/NotebookWidgets/TodosWidget.swift) |
| מודלים וחוזים | 2 | [`Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncModels.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncModels.swift) · [`Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift) |
| אחסון ונתונים | 1 | [`Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncStorage.swift`](https://github.com/davidpovarsky/notebook-hebrew/blob/09441331ffd8646eeb5bfd529df4ff3856a00210/Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncStorage.swift) |

העץ משקף את גרסת המקור שלפני הוספת המדריך. הסיווג האוטומטי הוא כלי איתור. סימוני ההצהרות נלקחו מסריקה טקסטואלית של קובצי מפתח לפי מזהה Git. היקף הבדיקות במדריך הוא המלצה בלבד.
