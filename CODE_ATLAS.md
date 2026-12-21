# notebook-hebrew · מפת קוד וקטלוג מאגר

<!-- code-atlas-live-sync-20261221 -->
## קטלוג חי לענף הנוכחי (`feat/notebook-table-escapes-gilad-v5-20261214`)

- **מאגר:** `davidpovarsky/notebook-hebrew` · **ענף:** `feat/notebook-table-escapes-gilad-v5-20261214` · **בסיס מסונכרן:** `f4f33f0dd401` · **תאריך סנכרון:** `2026-12-21`
- **סה״כ נתיבים במעקב (אחרי ניקיון):** `1,462` · **תיקיות קוד:** `100`
- **קבצי הקטלוג החי:** [תיקיות מימוש](.github/code-atlas/current/MODULES.md) · [עץ מלא](.github/code-atlas/current/TREE.txt) · [מפתח נתיבים](.github/code-atlas/current/paths.tsv) · [הצהרות קוד](.github/code-atlas/current/symbols.tsv)
- **כללי נקיות וראיות:** [`EVIDENCE_ARCHIVE.md`](EVIDENCE_ARCHIVE.md) · [`.github/workflows/evidence-hygiene-guard.yml`](.github/workflows/evidence-hygiene-guard.yml)

### עץ ברמה העליונה (feat/notebook-table-escapes-gilad-v5-20261214)

```text
  .bundle/  (1)
  .github/  (9)
  .gitignore
  .gitmodules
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
  Packages/  (866)
  README.md
  SECURITY.md
  Tools/  (332)
  Website/  (14)
  agent.md
  fastlane/  (18)
```

### התפלגות נתיבים (feat/notebook-table-escapes-gilad-v5-20261214)

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| משאבים ונכסים | 574 | `.bundle/config` · `.gitignore` |
| מימוש | 279 | `Config/notebookkit-resources.sh` · `Notebook/AppleNotesSyncIntent.swift` |
| בדיקות | 230 | `NotebookUITests/AppleNotesImportUITests.swift` · `NotebookUITests/DeleteFlowUITests.swift` |
| מסכים וממשק | 202 | `Design/screenshots/app-store/creative/header.mp4` · `Design/screenshots/app-store/creative/header.png` |
| תיעוד | 92 | `AGENTS.md` · `CHANGELOG.md` |
| בנייה וכלים | 43 | `.github/CODEOWNERS` · `.github/ISSUE_TEMPLATE/bug_report.md` |
| שירותים וליבה | 31 | `NotebookThumbnail/ThumbnailProvider.swift` · `Packages/NotebookHanlinIntegration/Sources/NotebookHanlinIntegration/NotebookBridgeRootOwner.swift` |
| מודלים וחוזים | 11 | `Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift` · `Packages/NotebookTorahIntegration/Sources/NotebookTorahIntegration/NotebookSharedTorahSourceOwner.swift` |
<!-- /code-atlas-live-sync-20261221 -->

## לפני כתיבה ובדיקות

1. בדקו את הענף ואת השינויים המקומיים (`git status --short --branch` ו־`git rev-parse HEAD`).
2. קראו את `AGENTS.md` / `CLAUDE.md` ואת `EVIDENCE_ARCHIVE.md` לפני הוספת קבצים.
3. שמרו על הפרדת Upstream/Downstream; אל תשמרו ראיות, לוגים או `.xcresult` בתוך המאגר (שמרו תחת `/mnt/development/projects/agent-evidence/notebook-hebrew/` או `.reports/`).
4. ודאו שכל קובץ קוד חדש רשום ב־`Package.swift` / `.xcodeproj` / מניפסט הבנייה המתאים.
