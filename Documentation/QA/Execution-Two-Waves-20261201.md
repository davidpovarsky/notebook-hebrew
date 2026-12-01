# Notebook — two-wave execution, 1 December 2026

This is an execution and acceptance record for the owner's current request.
It supplements the existing completion ledger and physical-iPad checklist.

## Audit and ownership

Asana project [Notebook עברית](https://app.asana.com/1/1219597879016953/project/1220940805360104)
has 33 tasks: 21 completed and 12 open at the initial audit. All twelve open
task records, their returned comments, subtasks and existing acceptance descriptions
were inspected. Historical accepted work remains accepted within its tested scope.

Coordinator Desktop chat: `01a2317f-de4c-76c2-b164-fcbb44113b7f`.
The owner explicitly requested subagents and suitable model selection.
Two independent lanes acknowledged their assignments:

- `notebook_release`: **GPT-6.2 Sol, High**, normal-app implementation acceptance,
  native Shortcuts execution, iOS archive/signing and authorized TestFlight delivery.
- `notebook_shared_storage`: **GPT-6.2 Astra, High**, Notebook-side rich Markdown,
  resource confinement and draft/recovery integration on the isolated experiment.

Each lane has exclusive write and validation ownership. The release lane owns
Notebook's simulator/Shortcuts execution. The experiment lane may use independent
component-test workspaces. The coordinator owns Asana writes and this record.
No nested agents or duplicate checks are authorized by these assignments.

## Two waves

Wave 1 completes or verifies implementation for S03–S07 and the Notebook side of
P1. The normal release and P1 experiment have independent scopes; P1 does not enter
the normal TestFlight build. Wave 2 accepts the combined release and system/device
behavior, and closes parent tasks only when their remaining child gates pass.
A task's implementation wave does not waive its device acceptance.

| Task | Wave | Owner/model | Classification at dispatch | Remaining scope |
| --- | --- | --- | --- | --- |
| [P1 — Notebook × Pinkha: אחסון מסמכים משותף ללא E2EE (ענפי ניסוי נפרדים)](https://app.asana.com/0/0/1221023840458267) | 1 | notebook_shared_storage — GPT-6.2 Astra High | IMPLEMENT_GAP | P1 across Notebook and Pinkha/Anytype in isolated experimental worktrees, including remaining runtime/identity/assets/macOS/network/migration acceptance. The owner explicitly authorized built-in subagents for the Pinkha side of this request. The first Notebook increment passed 49 checks; physical-device gates remain open. |
| [S11 — קבלת גרסת TestFlight באייפד פיזי וסגירת שערי המשימה](https://app.asana.com/0/0/1220975988582793) | 2 | השיחה הראשית — תיאום קבלה; משתמש — התקנה והרשאות במכשיר | BLOCKED_EXTERNAL | המשתמש אישר בשיחה ב-01.12.2026 שאין מכשיר זמין כרגע. יש להשאיר פתוח את 26 תרחישי TestFlight/iPad/רקע/נעילה; מסירת IPA או סימולטור אינה ביצוע קבלה. |
| [S03 — אחסון checkpoint עמיד, ACK ו-replay בטוח](https://app.asana.com/0/0/1220975988549833) | 1 | notebook_release — GPT-6.2 Sol High | VERIFY_REGRESSION | שימוש חוזר בשתי בדיקות checkpoint שעברו על 1e6; השלמת קיצור 127 פעולות, הרצה תואמת וקריאה מאוחרת. force quit/reboot/הרשאות פיזיים יישארו פתוחים עד מכשיר. |
| [S07 — דו-כיווניות בטוחה במנות ושימור outbox](https://app.asana.com/0/0/1220975988539945) | 1 | notebook_release — GPT-6.2 Sol High | VERIFY_REGRESSION | שימוש חוזר בראיות Append ו-marker יחיד; השלמת בדיקות הפרעת כתיבה/ACK אפשריות ב-Mac, תוך שימור תורים ומצבי כתיבה לא ודאיים. |
| [S05 — שילוב iTorahShortcutsKit וטריגר התראה להמשך](https://app.asana.com/0/0/1220994928125428) | 1 | notebook_release — GPT-6.2 Sol High | VERIFY_REGRESSION | שמירת iTorahShortcutsKit המקורי ושימוש חוזר בבדיקות budget; אימות מסלול Receive/Run/ACK ככל שנתמך ב-Mac. אין להחשיב queued כהצלחה; תלות SDK פיזית פתוחה. |
| [S06 — Live Activity אינטראקטיבי ואנימציות התקדמות](https://app.asana.com/0/0/1220994928146852) | 1 | notebook_release — GPT-6.2 Sol High | VERIFY_REGRESSION | שימור בדיקת semantic publication על 1e6; מטריצת ActivityKit/Resume בסימולטור ככל שניתן. נעילה/רקע ומשטחים פיזיים פתוחים ללא מכשיר. |
| [S04 — תזמור סבבים, pause/resume, heartbeat ונעילת ריצה](https://app.asana.com/0/0/1220992686258883) | 1 | notebook_release — GPT-6.2 Sol High | VERIFY_REGRESSION | שימוש חוזר בבדיקות cancellation/fencing על 1e6; קבלת פקדים והרצות Shortcuts/תחרות אפשריות ב-Mac. אוטומציות iPad/מערכת יישארו שער נפרד. |
| [S09 — מטריצת בדיקות עומסים, הפרעות וקבלת מכשיר](https://app.asana.com/0/0/1220994928146599) | 2 | notebook_release — GPT-6.2 Sol High; תיאום ראיות בשיחה הראשית | VERIFY_REGRESSION | קבלת המועמד המשולב, חתימה/ייבוא/הרצת הקיצור, iOS archive ו-TestFlight. 30/30 בדיקות native קודמות ניתנות לשימוש חוזר בלבד לפי התאמת מקור. TIMEOUT היסטורי נשמר. S11 אינו חוסם מסירת מועמד לפי הבהרת המשימה. |
| [Apple Notes — קיצור, אוטומציות ופעולות דו־כיווניות נתמכות](https://app.asana.com/0/0/1220973251738915) | 2 | notebook_release — GPT-6.2 Sol High; שערי מכשיר בשיחה הראשית | VERIFY_REGRESSION | קבלת הזוג app/Shortcut החדש ומסלול Notes אמיתי במק. אישורי ואוטומציות iPad וכתיבה עם הפרעות במכשיר נשארים פתוחים ללא מכשיר. |
| [Nextcloud — קבצים בודדים, פתיחה מרובה ושגיאות ספק](https://app.asana.com/0/0/1220973374452024) | 2 | השיחה הראשית — ספק קבצים וקבלת משתמש | BLOCKED_EXTERNAL | קבלת Nextcloud File Provider אמיתי, בחירה מרובה, bookmarks לאחר relaunch ותיקייה לא זמינה. אין חשבון/ספק בדיקה מוגדר; המשתמש אישר שאין מכשיר זמין. ראיות WebDAV אינן תחליף. |
| [גל 2 — תיקוני אחסון וחלוניות, סנכרון פתקים ו־Nextcloud, תרומה למקור והפצה](https://app.asana.com/0/0/1220973323922384) | 2 | השיחה הראשית — שילוב ועדכון Asana | VERIFY_REGRESSION | סגירת אב רק לאחר יתר שערי Notes/Nextcloud. התרומה upstream #399 נשארת תלויה במתחזק; אין לטעון למיזוג שלא בוצע. שימור ראיות 1.5.1 והפצת המועמד החדש בנפרד. |
| [גל 3 — דוח ותוכנית: סנכרון פתקים במנות, Live Activity והתאוששות באמצעות iTorahShortcutsKit](https://app.asana.com/0/0/1220997607355509) | 2 | השיחה הראשית — שילוב וקבלה | VERIFY_REGRESSION | סגירת האב רק אחרי שערי S03–S07/S09/S11. ההוראה הנוכחית מאשרת את המשך הביצוע; האישור ההיסטורי לתכנון בלבד אינו חסם. בדיקות פיזיות לא זמינות נשארות פתוחות. |

## Source and environment evidence

Canonical edits are on Google Cloud `development-server`; files are owned by
`ubuntu` (UID 1000). Pinned SSH is required. The local Desktop working directory
from this chat does not exist, so commands use an explicit existing Windows
directory and the verified remote workspaces.

- Normal candidate: `/mnt/development/projects/notebook-sync-controls-20261201`,
  clean source `1e6abbfbd22de34eef7d9ee634ec7a50000662ba`.
- Acceptance documentation: `/mnt/development/projects/notebook-152-acceptance-guide-20261201`,
  clean initial source `68c49aca99d52691843bde10a622011aaaf48738`.
- Rich experiment: `/mnt/development/projects/notebook-managed-rich-20261201`,
  source `9ee9e3274ca9785a65a4ad5bea52889a9a69a58d` with 15 existing local paths
  requiring preservation and completion.
- Logical recovery UI: `62ea10c0a7c6dc704cf2af3857524d874a3aace0`, clean.
- Mac live toolchain: Xcode 27.0 (`27A266a`); approximately 108 GiB free at preflight.
- Google live free space: approximately 6.7 GiB at preflight. Another active Desktop
  chat owns host cleanup. These observations are not admission thresholds or claims
  that any space was recovered by this execution.

The prior **30/30 native tests on 1e6** (23 SDK and 7 host) and successful exact-source
Mac build are reusable evidence for their unchanged inputs. They are not new
executions and do not prove the unexecuted final Shortcut or iPad behavior.
Historical timeout/failure records retain their original outcomes.

## Explicit external acceptance

The owner answered in this chat that **no physical device is available now**.
S11, actual iPad permission/automation/background/lock tests and the configured
Nextcloud File Provider cases therefore remain open. The existing
[26-case physical checklist](Physical-iPad-Acceptance-1.5.2.md) already specifies
the execution, isolation, evidence and restoration steps; it is not a test result.

A synthetic WebDAV test is not actual Nextcloud File Provider acceptance.
No new account, password, provider configuration or permission is assumed.
No personal Notes or existing user data may be used as a fixture.

P1 spans Pinkha/Anytype. After the coordinator raised the earlier HQ top-level-chat
rule, the owner explicitly instructed this conversation to use Codex built-in
subagents and continue. For this request that later instruction overrides the
owner's earlier top-level-only restriction. The Astra lane now owns the remaining
P1 implementation in both repositories and the necessary isolated runtime work.
Authentication, signatures, ACL, TLS, synthetic stores, preservation and release
isolation remain required. No extra Desktop chat is needed for this assignment.

The first Notebook increment is accepted: tested product source
`cc3d9d6c77da167db7f714d7e9309d297c935f35`, published source and report
`17efb292791d0c0f0bc5f94e47ba0e74c0b43735`. All 49 component/editor checks and
a generic iOS NotebookKit build passed. The 171,734-byte evidence bundle with
SHA-256 `26ebb0f7a66ea7159c90fb759ad5cf0afd01a172050bacedb5251aacdb29cc04`
was verified in the encrypted archive. This does not close P1's remaining full
product/identity/assets/network/migration/device acceptance.

## Closing rules

Record exact full source SHA, command, tested surface, outcome and receipt hashes
for each newly accepted gate. Reuse valid prior evidence. Archive and upload
outcomes must remain separate from actual system and physical-device acceptance.
Do not close an open task until all its own acceptance requirements are met.

The last delivery verified at dispatch remains 1.5.1 / 2026120101.
The 1.5.2 / 2026120102 delivery is still pending until the release worker provides
actual upload COMPLETE, build VALID and existing tester group IN_BETA_TESTING.


## Delivery and expanded execution milestone

Notebook **1.5.2 / 2026120102** was verified in App Store Connect at
2026-12-01 12:38:35 UTC: upload COMPLETE without errors/warnings, processing VALID,
and existing internal tester group **בדיקה** IN_BETA_TESTING. The build/upload
UUID is `f214c95f-b344-4bb9-9b1d-703903d35902`, from exact source
`1e6abbfbd22de34eef7d9ee634ec7a50000662ba`. The signed IPA is 34,015,379 bytes,
SHA-256 `82ca9ad219c5f1f3ed6636b43fa86385cbcff86bed0b4b912261cbf57f5aa3d6`.
The signed Shortcut ZIP has SHA-256
`e3eebbdb42e97438c02c47c832a96b13680094aed958f0c4ef5ff16ee34b290b`.

The first native checkpoint action failed due to an older same-version QA app's
LaunchServices registration. After exact-app registration, the native workflow
returned the existing completed 2/2 session/receipt. Replay after app relaunch
and 307.75 seconds preserved all ledger/session/Markdown/PDF/PNG bytes. The initial
failed run remains FAILED; the resolution did not change product source.
Normal-app control, ActivityKit and interruption acceptance is still in progress.

P1 now has two independent source lanes under the later explicit user permission:

| Agent | Actual model | Current responsibility |
| --- | --- | --- |
| notebook_release | GPT-6.2 Sol High | Normal 1.5.2 delivery and remaining feasible native control/interruption acceptance |
| notebook_shared_storage | GPT-6.2 Astra High | Cross-app P1 integration, original runtime, mounted application and network/migration gates |
| p1_managed_assets | GPT-6.2 Sol High | Additive authenticated managed assets, bounded streaming/hash/ACL/CAS/ACK and focused Go/Swift tests |

The third lane acknowledged exclusive ownership after an independent API and file
contract was frozen. Live Google observations were about 11 GB free disk and
13.7 GB available RAM. Its targeted x86_64 Go work uses Google. Astra owns the one
integrated Apple runtime build; the new lane must not duplicate it. Host cleanup
continues to belong to another Desktop chat.

Astra reports the baseline 8c5a921 original unified simulator runtime compiled and
passed ABI/member/export/single-Go-runtime audit, and 16 host workflows plus four
transport checks passed on their separately recorded sources. These do not prove
new asset source or full mounted two-app acceptance, which remain in progress.
The owner still has no physical device available. No original open task has been
closed merely from TestFlight availability or partial P1 acceptance.
