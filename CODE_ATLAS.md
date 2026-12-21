# notebook-hebrew · מפת קוד וקטלוג מאגר

<!-- code-atlas-live-sync-20261221 -->
## קטלוג חי לענף הנוכחי (`qa/notebook-mac-debug-destination-picker-20261212-3ffe18bd`)

- **מאגר:** `davidpovarsky/notebook-hebrew` · **ענף:** `qa/notebook-mac-debug-destination-picker-20261212-3ffe18bd` · **בסיס מסונכרן:** `abddfe0dd2c7` · **תאריך סנכרון:** `2026-12-21`
- **סה״כ נתיבים במעקב (אחרי ניקיון):** `898` · **תיקיות קוד:** `57`
- **קבצי הקטלוג החי:** [תיקיות מימוש](.github/code-atlas/current/MODULES.md) · [עץ מלא](.github/code-atlas/current/TREE.txt) · [מפתח נתיבים](.github/code-atlas/current/paths.tsv) · [הצהרות קוד](.github/code-atlas/current/symbols.tsv)
- **כללי נקיות וראיות:** [`EVIDENCE_ARCHIVE.md`](EVIDENCE_ARCHIVE.md) · [`.github/workflows/evidence-hygiene-guard.yml`](.github/workflows/evidence-hygiene-guard.yml)

### עץ ברמה העליונה (qa/notebook-mac-debug-destination-picker-20261212-3ffe18bd)

```text
  .bundle/  (1)
  .github/  (7)
  .gitignore
  AGENTS.md
  CHANGELOG.md
  CLAUDE.md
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
  Packages/  (390)
  README.md
  SECURITY.md
  Tools/  (247)
  Website/  (14)
  agent.md
  fastlane/  (18)
```

### התפלגות נתיבים (qa/notebook-mac-debug-destination-picker-20261212-3ffe18bd)

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| משאבים ונכסים | 255 | `.bundle/config` · `.gitignore` |
| מימוש | 198 | `Config/notebookkit-resources.sh` · `Notebook/AppleNotesSyncIntent.swift` |
| מסכים וממשק | 194 | `Design/screenshots/app-store/creative/header.mp4` · `Design/screenshots/app-store/creative/header.png` |
| בדיקות | 140 | `NotebookUITests/AppleNotesImportUITests.swift` · `NotebookUITests/DeleteFlowUITests.swift` |
| תיעוד | 58 | `AGENTS.md` · `CHANGELOG.md` |
| בנייה וכלים | 28 | `.github/CODEOWNERS` · `.github/ISSUE_TEMPLATE/bug_report.md` |
| שירותים וליבה | 17 | `NotebookThumbnail/ThumbnailProvider.swift` · `Packages/NotebookKit/Sources/NotebookKit/Drawing/DrawingStore.swift` |
| מודלים וחוזים | 8 | `Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift` · `Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncModels.swift` |
<!-- /code-atlas-live-sync-20261221 -->

## לפני כתיבה ובדיקות

1. בדקו את הענף ואת השינויים המקומיים (`git status --short --branch` ו־`git rev-parse HEAD`).
2. קראו את `AGENTS.md` / `CLAUDE.md` ואת `EVIDENCE_ARCHIVE.md` לפני הוספת קבצים.
3. שמרו על הפרדת Upstream/Downstream; אל תשמרו ראיות, לוגים או `.xcresult` בתוך המאגר (שמרו תחת `/mnt/development/projects/agent-evidence/notebook-hebrew/` או `.reports/`).
4. ודאו שכל קובץ קוד חדש רשום ב־`Package.swift` / `.xcodeproj` / מניפסט הבנייה המתאים.
