# notebook-hebrew · מפת קוד וקטלוג מאגר

<!-- code-atlas-live-sync-20261221 -->
## קטלוג חי לענף הנוכחי (`integration/notebook-final-recovery-20261209-f19b6fc7`)

- **מאגר:** `davidpovarsky/notebook-hebrew` · **ענף:** `integration/notebook-final-recovery-20261209-f19b6fc7` · **בסיס מסונכרן:** `f206f7a97470` · **תאריך סנכרון:** `2026-12-21`
- **סה״כ נתיבים במעקב (אחרי ניקיון):** `968` · **תיקיות קוד:** `75`
- **קבצי הקטלוג החי:** [תיקיות מימוש](.github/code-atlas/current/MODULES.md) · [עץ מלא](.github/code-atlas/current/TREE.txt) · [מפתח נתיבים](.github/code-atlas/current/paths.tsv) · [הצהרות קוד](.github/code-atlas/current/symbols.tsv)
- **כללי נקיות וראיות:** [`EVIDENCE_ARCHIVE.md`](EVIDENCE_ARCHIVE.md) · [`.github/workflows/evidence-hygiene-guard.yml`](.github/workflows/evidence-hygiene-guard.yml)

### עץ ברמה העליונה (integration/notebook-final-recovery-20261209-f19b6fc7)

```text
  .bundle/  (1)
  .github/  (7)
  .gitignore
  .gitmodules
  AGENTS.md
  CHANGELOG.md
  CLAUDE.md
  CONTRIBUTING.md
  Config/  (16)
  Design/  (77)
  Documentation/  (18)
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
  Packages/  (505)
  README.md
  SECURITY.md
  Tools/  (202)
  Website/  (14)
  agent.md
  fastlane/  (18)
```

### התפלגות נתיבים (integration/notebook-final-recovery-20261209-f19b6fc7)

| סוג משוער | כמות | דוגמאות |
|---|---:|---|
| משאבים ונכסים | 256 | `.bundle/config` · `.gitignore` |
| מימוש | 219 | `Config/notebookkit-resources.sh` · `Notebook/AppleNotesSyncIntent.swift` |
| מסכים וממשק | 197 | `Design/screenshots/app-store/creative/header.mp4` · `Design/screenshots/app-store/creative/header.png` |
| בדיקות | 166 | `NotebookUITests/AppleNotesImportUITests.swift` · `NotebookUITests/DeleteFlowUITests.swift` |
| תיעוד | 65 | `AGENTS.md` · `CHANGELOG.md` |
| בנייה וכלים | 32 | `.github/CODEOWNERS` · `.github/ISSUE_TEMPLATE/bug_report.md` |
| שירותים וליבה | 25 | `NotebookThumbnail/ThumbnailProvider.swift` · `Packages/NotebookHanlinIntegration/Sources/NotebookHanlinIntegration/NotebookBridgeRootOwner.swift` |
| מודלים וחוזים | 8 | `Packages/NotebookKit/Sources/NotebookKit/Render/TableModel.swift` · `Packages/NotebookTorahIntegration/Sources/NotebookTorahIntegration/NotebookSharedTorahSourceOwner.swift` |
<!-- /code-atlas-live-sync-20261221 -->

## לפני כתיבה ובדיקות

1. בדקו את הענף ואת השינויים המקומיים (`git status --short --branch` ו־`git rev-parse HEAD`).
2. קראו את `AGENTS.md` / `CLAUDE.md` ואת `EVIDENCE_ARCHIVE.md` לפני הוספת קבצים.
3. שמרו על הפרדת Upstream/Downstream; אל תשמרו ראיות, לוגים או `.xcresult` בתוך המאגר (שמרו תחת `/mnt/development/projects/agent-evidence/notebook-hebrew/` או `.reports/`).
4. ודאו שכל קובץ קוד חדש רשום ב־`Package.swift` / `.xcodeproj` / מניפסט הבנייה המתאים.
