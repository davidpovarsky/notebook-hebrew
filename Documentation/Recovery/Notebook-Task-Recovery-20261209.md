# Notebook task recovery — 2026-12-09

## Snapshot and scope

The live Notebook project query returned **47 tasks: 22 completed and 25 open**, with no next page. This agrees with the user's starting count but was obtained again from the existing project. No task was completed or reassigned by this lane. [Project](https://app.asana.com/0/1220940805360104/list).

All 47 project task detail records were obtained across the recovery lanes; the MiniApps lane owns the two MiniApps records. This lane also retrieved the linked UD G1/G3/G4/G5/G6/G7 and Torah parent, and read the six QL04 children; the comment-window limitation below also applies to linked tasks. Parent rollups can contain newer receipts than child notes. The connector caps comments at 50: shared-storage task1221023840458267, UD master task1221057340293893 and UD-G4 task1221057624104943 reached that cap. Earlier lifetime comments beyond the returned window are **not claimed recovered**. Subtask metadata and hand-written dependencies were recovered as available; a missing formal dependency field is not proof of no dependency.

This document records the recovery snapshot and E-lane handoff, not completion of Notebook. The classifications below identify remaining action. REUSE_ACCEPTED means keep evidence bound to its original source, inputs, dependencies and scope; VERIFY_REGRESSION means only affected or previously unperformed acceptance; IMPLEMENT_GAP means original approved code/integration is absent; FIX_REPRODUCED means an observed failure needs a bounded correction; BLOCKED_EXTERNAL means a specific owner, system capability or dependency remains necessary. They are not invented Asana statuses.

## Actual release baseline to preserve

Latest recorded release is **Notebook 1.5.2 / 2026120702**. Signed source is `40dd34903ed4021a661a54eb41ef8564e96d286d`; maintained product source is `8cd13b0615b518b6c94afe83f7ff478a07c76187`. ASC build `774ac6cb-438f-4932-b331-c7320f935ccb` was recorded COMPLETE, VALID and IN_BETA_TESTING in existing internal group `87e4847f-6797-4b45-af74-739901d9e8df`. S11 remains open for physical acceptance. This audit reads the existing original receipt; root owns any fresh ASC query.

IPA38,513,366bytes SHA256 `98fb9f1a9bcc662ff738512e4ebe5558af4682915b06df8a887c3b2b0f3fdfde`; xcarchive ZIP50,863,110bytes SHA256 `d63737eb20a8a037d2c2e02c84efa521503894d3b734f015013694b2ee764ecf`. Existing encrypted artifact verification is recorded; the small final evidence ZIP had a separately recorded Drive quota issue.

Sources: [S11, latest story1221232947933900](https://app.asana.com/0/0/1220975988582793), [0702 release receipt](https://github.com/davidpovarsky/notebook-hebrew/blob/8cd13b0615b518b6c94afe83f7ff478a07c76187/Documentation/QA/Notebook-Stale-Trigger-2026120702.md), [TestFlight](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios).

The0702 change fixes the real0701 stale trigger failure: original trigger JSON reaches prepare; a valid same-session lower epoch yields read-only wait; scheduled receipts retire when epoch changes even with unchanged committed count. Strict prepare/commit fencing remains.27 SDK + 7 bridge controls passed in their documented cohort; final removal of the empty/manual route has its separate syntax result. Do not turn this into a claim of full physical multi-batch success.

The current172-action signed shortcut is unchanged between0701/0702, SHA256 `7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794`, minimum app build0701. There is no basis to require a new installation merely for0702. Existing sync ledger and installed user data must not be reset.

## Apple Notes acceptance map

| Work | Reusable or shipped evidence | Remaining acceptance |
|---|---|---|
| S01/S02 | Recorded completed contract/source IDs and batch model | Reopen only on a relevant change |
| S03 | Durable ledger before ACK, identical replay, SDK checkpoint without external file;30 native controls at1e6 included two checkpoint cases; Mac relaunch+307.75s replay retained identical files | Exact current system chain, force quit/reboot/permission loss, pause after ACK, no data loss/duplicates |
| S04 | Lease/fencing, cancel/drain and explicit resume controls; stale heartbeat is not proof of dead work | Real competing automations/manual triggers, delayed ACK/system timeout and UI controls |
| S05 | Original iTorahShortcutsKit; original28 SDK controls and later three cross-lease retry budget controls | Real notification→authorized automation→Receive/Run→ACK with actual input; background/lock; queued is not completion |
| S06 | Real OS Activity active→stale at100/201 plus tested lease-sensitive publication | Resume action, duplicate rejection, progress/paused/stale/error/completed screenshots, RTL/LTR/dark/light/accessibility and applicable device surfaces |
| S07 | Original operation IDs/replay/outbox and unknown-outcome safeguards | Supported Apple Notes create/append/delete flows and interruptions; no unsupported arbitrary overwrite or false no-write result |
| S08 | Historical clean settings complete; newer simplified destination/UI and remote signed catalog shipped | Current user-visible import/progress; actual iCloud share URLs and install/update behavior without duplicate automations |
| S09 | Original10k writer/readback, accepted parser/cache/PDF and component-soak receipts | Full native app/window/gesture/interrupt/cross-device and physical matrix |
| S10 | Historical signing and actual TestFlight delivery complete | Each later release has its own source, signatures and ASC receipts |
| S11 |0702 delivery complete | Physical iPad acceptance remains open, independent from authorized internal beta publication |
| S12 | WebArchive-first original byte preservation and bounded importer/catalog tests; controlled Mac two-note Markdown/WebArchive/PNG import and identical replay | The physical0606 rich export failed Apple's GetFileOfType; subsequent real three-note batchSize1 chain was permission-blocked before prepare. No current full native multi-batch or339-note physical corpus PASS |

The earlier disappearing external checkpoint was actually observed even without Notebook/Notes intent and was replaced with the original SDK ledger checkpoint. It must not be presented as a still-required external-file design. The old LaunchServices catalog mismatch was separately diagnosed by registering the exact app; its failed attempt remains part of history. Preserve later original evidence instead of reopening these repaired causes.

[S03](https://app.asana.com/0/0/1220975988549833) · [S04](https://app.asana.com/0/0/1220992686258883) · [S05](https://app.asana.com/0/0/1220994928125428) · [S06](https://app.asana.com/0/0/1220994928146852) · [S07](https://app.asana.com/0/0/1220975988539945) · [S09](https://app.asana.com/0/0/1220994928146599) · [S12](https://app.asana.com/0/0/1221156165948819) · [shortcut catalog](https://app.asana.com/0/0/1221117167899861).

## Original editor, shared documents and Torah

Original NotebookEditor source exists in NotebookKit with native AppKit/UIKit EditorController and per-pane NotebookEditorSession. Prior accepted cohorts total23 distinct original SDK controls with different exact sources, including draft/CAS/unknown pending and title failure recovery. They are not a single current whole-app run. Original adapter cohorts contain14 distinct controls. Original NotesSync destination cohorts overlap;23 and15 must not be summed into38.

Preserve sourceID fix `7162a75e0c8d5783959aac69b7e049fea2c61165`: optional actual source identity keeps exact UTF8, v2 only when real identity exists, legacy v1 replay hashing retained. Five focused controls passed; raw log SHA256 `fd9c2443585903aabc995908968e998e6cd47aef9ae9c68cba0b69464472f00b`. The isolated manifest successor `7f6ccbf478b7fef145953cdb0d1226956f2366aa` includes7162; the P2 manifest base022 must not silently substitute for the combined source.

The newest concrete shared-writable boundary is documented on the adapter task, story1221197941300045 (December6). Original Anytype `b849ee4f42dac6a8c0ff6202f88f8ed46d8bb599` /UnifiedDocumentsSDK0.1.6 exposes `AnyNativeManagedWorkspace.performEditorOperation`, `register(revoke:drain:)` and `AnyNativePresentationSession.managedEditorWorkspace`. Its managed borrower must not outlive the admitted operation; drain must cover accepted await work. Notebook7162 retains raw store/queue through NotebookUnifiedClient. A current-identity check does not drain that work, and local cancelEditing does not resolve pending/unknown commit. Keep the original unavailable guard until the original coherent lifetime seam is available; do not create a parallel store, journal or authority.

The latest Otzaria G5 comment records original host close-recovery sourcec40a081c integrated72a11731 with14 main cases+4 guards on Mac, explicitly component/Foundation scope. This does not accept live original SDK/AppGroup/UI/three-app behavior. The original V2 source route preserves section/segment identity while exact selected words remain locally retained; complete cross-app exact-word navigation is still open.

Torah source includes `d05a7099dad771c9faf2ea959080638f76b85a3a` scene lifetime and `4345785d5dbaf808ff89c4e191aff0c9ab86c670` original registry/unified search. Four newer root-replacement tests were authored, not run; earlier12 remain separate. Original corpus availability, real source providers and real Hanlin receiver/history are still required.

[Editor SDK](https://app.asana.com/0/0/1221057628639131) · [adapter](https://app.asana.com/0/0/1221060790513059) · [source binding](https://app.asana.com/0/0/1221060790677031) · [G5](https://app.asana.com/0/0/1221057322526987) · [Torah consumer](https://app.asana.com/0/0/1221075583537340).

## MiniApps and shared AI evidence boundaries

The MiniApps sibling lane read the completed research and implementation tasks. Research at38c750a4 covers22 Pinto checks and14 synthetic contract controls; it is not native runtime proof. Original bridge/picker controls total10 distinct cases including Unicode. The original package contains a mount hook; product8cd has no actual inline renderer integration. The user-requested calculator/form/chart/board/flashcards/tracker/calendar acceptance remains a real implementation and product-testing gate.

The original HanlinConversationView factory atNotebook7162 is a legitimate shared-component hook, but a nil default, missing actual shared ChatRecords context or unaccepted host lifecycle cannot count as shared-history product support. Earlier shared-store/presentation/P3 component controls keep their exact scope. Real issuer/HTTPS/ChatGPT, authenticated common identity, rich document/runtime pins and installed-app gates remain with the original owners.

[MiniApps implementation](https://app.asana.com/0/0/1221060611704925) · [research](https://app.asana.com/0/0/1220996333778069) · [Hanlin master](https://app.asana.com/0/0/1221075880840442).

## Quality evidence to reuse

QL04's original308c9a11 portable parser/cache lane produced90,048 outcomes,42,036 exact resource validations and4,512 expected malformed/unsafe refusals, with explicit Linux/task-concurrency scope. The archived packet is1,770,405bytes SHA256 `f4f309a1222f2958b790d6123162ae010bb093909ac5afacb098f7ba50b8c036`; fresh restore verified54 payloads.2/3/4 workers are not2/3/4 actual app windows.

The same parent has a later native PDF/Pencil data round trip:64 PDFs/160pages/319strokes/7,975 points, with original unbundled-reader crashes preserved and the correctly identified test bundle succeeding without PDF changes. This is not UI or physical Pencil input. Later parent story1221150237950467 records24h component acceptance (1,441 cycles,138,336 time,69,163 PDF,17,292 archive checks) at the same original source; older child descriptions still say long soaks open. These refer to different scope/update dates and must not trigger a duplicate24h run or be called full-app acceptance.

[QL04](https://app.asana.com/0/0/1221095794107967). Its six child records remain open:1221095673759065,1221095720528459,1221095715590686,1221095795547422,1221095720551662,1221095795501240.

## E-lane work actually completed in this recovery

The approved original Nextcloud pause/resume source was absent from product8cd. Isolated branch `fix/notebook-nextcloud-pause-20261209-f19b6fc7` restores it at `d72940a476bbbd1304ac65b60bc7c9e832d7ceb1`. Manager/UI/tests exactly match P2 donor02227624; manager owns its synchronization Task until it actually drains, cooperative pause blocks competing starts, parent cancellation reaches the owned task, and pause persists until explicit resume.

Two original lifecycle XCTest controls ran once on Mac1/Swift6.4/Xcode27 against this exact current product graph and passed.394 source files were verified unchanged before/after. This lane did not repeat the unchanged19 engine/WebDAV controls. The exact engine/client/old test Git blobs match base, donor and candidate. Source, raw receipts and acceptance limits are in [Nextcloud-Controls-20261209.md](../QA/Nextcloud-Controls-20261209.md). Full app UI/account/FileProvider/device gates remain separate.

A separate **FIX_REPRODUCED** was observed in the existing localization generator: `generate.py --check` already failed four base-product files because25 later Apple Notes keys were appended outside source JSON, including two nonidentity English values. The Nextcloud patch preserved all four trailing regions byte-for-byte while adding its three keys. Root owns repair of the source table/generator drift; E must not overwrite later Apple Notes resources.

## Ownership and next handoff

Parent conversation `conv-f19b6fc77c8943949985c2d70c6f8cf0` owns external coordination, Asana and release decisions. E owns only the isolated Nextcloud branch and native receipt. No live worktree, original evidence, installed app, ledger, shortcut or signing state was replaced by E.

Original Hanlin mailbox [1220548022593831](https://app.asana.com/0/0/1220548022593831) uses one Asana subtask per substantive handoff/question with exact owner/source/paths/SHA/results/decision, followed by replies in the same thread. Root has the live owner coordination. Original shared-document release gate is [G7](https://app.asana.com/0/0/1221057340948111); historical ownership is not released merely by age. Root owns current ACK or transfer before a shared merge/release.

## All 47 project tasks

| Task | Name | Recorded state | Recovery classification | Decision / scope |
|---|---|---|---|---|
| [1221156165948819](https://app.asana.com/0/0/1221156165948819) | S12 — WebArchive-first: ייצוא עשיר, Markdown, מצורפים וכיווניות | Open | VERIFY_REGRESSION | Shipping WebArchive-first source and controlled import evidence exist; physical rich export and full current multi-batch chain remain open. |
| [1221127777563746](https://app.asana.com/0/0/1221127777563746) | Upstream — משוב Lukas 03.12: סנכרון fork ותרומות RTL מדורגות | Open | BLOCKED_EXTERNAL | Lukas ACK for new upstream changes; PR425 remains open. Current upstream was checked by source lane. |
| [1221127934575617](https://app.asana.com/0/0/1221127934575617) | S08 — עיצוב מחדש: סנכרון Apple Notes פשוט ויעד אוטומטי | Open | VERIFY_REGRESSION | Current simplified UI shipped; preserve auto destination and verify actual import/progress. |
| [1221126210872293](https://app.asana.com/0/0/1221126210872293) | P1 — אימוץ Pinto: תצוגת פתק עשירה בלחיצה ממושכת (Native Context Menu Preview) | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1221117167899861](https://app.asana.com/0/0/1221117167899861) | S08 follow-up — התקנה ועדכון קיצורי Apple Notes דרך iCloud ללא בנייה מחדש | Open | BLOCKED_EXTERNAL | Signed remote catalog works; actual iCloud share URLs and full device installation/update acceptance remain open. |
| [1221075583537340](https://app.asana.com/0/0/1221075583537340) | P2-04N — Notebook consumer and editor integration | Open | IMPLEMENT_GAP | Original Torah/unified-search consumer source is available on dedicated branches; current product does not include that integration. |
| [1221060611704925](https://app.asana.com/0/0/1221060611704925) | [PRO-01 SDK] Hanlin MiniApps — שילוב מקורי בעורך ובמסמך משותף | Open | IMPLEMENT_GAP | Original MiniApps bridge is source-delivered; inline native editor/runtime product integration and persistent-state acceptance are missing. |
| [1221060790513059](https://app.asana.com/0/0/1221060790513059) | [PRO-01 SDK] NotebookUnifiedDocuments — מתאם העורך המקורי לחוזה המשותף | Open | BLOCKED_EXTERNAL | Original managed borrower/drain contract needs coherent Notebook operation lifetime; raw adapter retention cannot be enabled as shared writable. |
| [1221060790677031](https://app.asana.com/0/0/1221060790677031) | [PRO-01 SDK] NotesSyncKit — יעד משותף, native source binding ושחזור ACK | Open | IMPLEMENT_GAP | Source binding fix7162 and accepted original bridge evidence exist; product/shared-store assembly remains open. |
| [1221057425264044](https://app.asana.com/0/0/1221057425264044) | UD-G2 \| PRO-01 — NotebookEditor SDK מקורי ו-NotesSyncKit לצרכנים | Open | IMPLEMENT_GAP | Original editor SDK cohorts exist; product assembly and original cross-app acceptance remain open. |
| [1221023840458267](https://app.asana.com/0/0/1221023840458267) | P1 — Notebook × Pinkha × אוצריא: Unified Documents SDK ואחסון Managed משותף | Open | BLOCKED_EXTERNAL | Original shared store/permissions/managed lifetime and three-app gates remain open; no unencrypted activation. |
| [1220975988582793](https://app.asana.com/0/0/1220975988582793) | S11 — קבלת גרסת TestFlight באייפד פיזי וסגירת שערי המשימה | Open | BLOCKED_EXTERNAL | TestFlight0702 delivery is accepted; physical iPad/system acceptance remains separate. |
| [1220975988549833](https://app.asana.com/0/0/1220975988549833) | S03 — אחסון checkpoint עמיד, ACK ו-replay בטוח | Open | VERIFY_REGRESSION | Durable ledger/checkpoint/replay accepted in original cohorts; system interruption and exact current shortcut chain remain. |
| [1220975988539945](https://app.asana.com/0/0/1220975988539945) | S07 — דו-כיווניות בטוחה במנות ושימור outbox | Open | VERIFY_REGRESSION | Original outbound/unknown-result safeguards exist; real supported create/append/delete workflow and interruptions remain. |
| [1220994928125428](https://app.asana.com/0/0/1220994928125428) | S05 — שילוב iTorahShortcutsKit וטריגר התראה להמשך | Open | BLOCKED_EXTERNAL | Original SDK/budget evidence reusable; physical notification/automation/Receive/Run/ACK chain and platform permissions remain. |
| [1220997607419440](https://app.asana.com/0/0/1220997607419440) | S08 — מסך הגדרות נקי, קיצור מינימלי ומדריך התקנה | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220994928146852](https://app.asana.com/0/0/1220994928146852) | S06 — Live Activity אינטראקטיבי ואנימציות התקדמות | Open | VERIFY_REGRESSION | OS Activity plus semantic publication evidence exists; actual Resume, duplicate guard and visual/accessibility matrix remain. |
| [1220996270837837](https://app.asana.com/0/0/1220996270837837) | S01 — מיפוי המימוש, גרסת בסיס וחוזה SDK משותף | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220997607409051](https://app.asana.com/0/0/1220997607409051) | S02 — חלוקה למנות של עד 100 פתקים ומזהי מקור | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220992686258883](https://app.asana.com/0/0/1220992686258883) | S04 — תזמור סבבים, pause/resume, heartbeat ונעילת ריצה | Open | VERIFY_REGRESSION | Original lease/cancel/resume engine evidence exists; actual concurrent automations and system interruptions remain. |
| [1220996270837386](https://app.asana.com/0/0/1220996270837386) | S10 — בנייה, חתימה, TestFlight ומסירה מאומתת | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220994928146599](https://app.asana.com/0/0/1220994928146599) | S09 — מטריצת בדיקות עומסים, הפרעות וקבלת מכשיר | Open | VERIFY_REGRESSION | Accepted10k/parser/PDF/soak cohorts reusable only within exact bindings; full native/product/device matrix remains. |
| [1220973303235490](https://app.asana.com/0/0/1220973303235490) | Git — תחזוקת fork, הפרדת התאמות והגשת PR למקור | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973251738856](https://app.asana.com/0/0/1220973251738856) | תשתית ביצוע — מקום פנוי ותיעוד Heartbeat | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973364503539](https://app.asana.com/0/0/1220973364503539) | ממשק — חלוניות תזכורת ותוכן עניינים ב־iPad | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973251742148](https://app.asana.com/0/0/1220973251742148) | Nextcloud — חיבור WebDAV אופציונלי וסנכרון בטוח | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973251738915](https://app.asana.com/0/0/1220973251738915) | Apple Notes — קיצור, אוטומציות ופעולות דו־כיווניות נתמכות | Open | VERIFY_REGRESSION | Legacy parent remains open with S03-S12 chain; preserve shipped ledger and current shortcut fixes. |
| [1220973324134992](https://app.asana.com/0/0/1220973324134992) | אחסון — תיקון יצירת פתקים, הרשאות וסיבות כשל | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973374452024](https://app.asana.com/0/0/1220973374452024) | Nextcloud — קבצים בודדים, פתיחה מרובה ושגיאות ספק | Open | VERIFY_REGRESSION | Pause/resume recovered at d729 and two native controls now PASS; actual FileProvider/multiselect/server acceptance still open. |
| [1220973251749661](https://app.asana.com/0/0/1220973251749661) | קבלה והפצה — בדיקות native, IPA ו־TestFlight חדשים | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973324126088](https://app.asana.com/0/0/1220973324126088) | Apple Notes — ייבוא מצטבר, זהויות והתנגשויות | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220973323922384](https://app.asana.com/0/0/1220973323922384) | גל 2 — תיקוני אחסון וחלוניות, סנכרון פתקים ו־Nextcloud, תרומה למקור והפצה | Open | VERIFY_REGRESSION | Rollup has accepted fixes and open actual-system/integration children; not globally complete. |
| [1221057340293893](https://app.asana.com/0/0/1221057340293893) | MASTER — איחוד מסמכים ועורכים מקוריים: אוצריא × Notebook × Pinkha \| PRO-01/02/03 | Open | BLOCKED_EXTERNAL | Original SDK publishers and three installed apps must satisfy shared lifetime/identity/storage gates. |
| [1221075880840442](https://app.asana.com/0/0/1221075880840442) | MASTER — Hanlin × iTorah: Unified AI, TorahInspector, Shared Conversations & External MCP | Open | IMPLEMENT_GAP | Original shared AI components exist; product wiring, real shared history/issuer/ChatGPT and cross-app gates remain. |
| [1221095794107967](https://app.asana.com/0/0/1221095794107967) | QL-04 — Notebook: performance, stress & stability | Open | VERIFY_REGRESSION | Portable/native component evidence is accepted within scope; app UI, Pencil gestures, real windows and whole-product performance remain. |
| [1220940976015994](https://app.asana.com/0/0/1220940976015994) | תיקון RTL בממשק ובעורך | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941129176588](https://app.asana.com/0/0/1220941129176588) | תרגום מלא לעברית ושילוב משאבי לוקליזציה | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941013132110](https://app.asana.com/0/0/1220941013132110) | השלמת עברית בהרחבות וביכולות המערכת | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220997607355509](https://app.asana.com/0/0/1220997607355509) | גל 3 — דוח ותוכנית: סנכרון פתקים במנות, Live Activity והתאוששות באמצעות iTorahShortcutsKit | Open | VERIFY_REGRESSION | S01/S02/historicalS08/S10 done; open descendant acceptance is not closed by a release. |
| [1221057628639131](https://app.asana.com/0/0/1221057628639131) | [PRO-01] Notebook Document Editor SDK — העורך המקורי להטמעה ותשתית המסמכים המאוחדת | Open | IMPLEMENT_GAP | Original editor, adapter and MiniApps source delivery exists; active product integration and three-app acceptance remain. |
| [1220940805369658](https://app.asana.com/0/0/1220940805369658) | חתימה, ארכיון ו־IPA מאומת | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941129199546](https://app.asana.com/0/0/1220941129199546) | בדיקות קבלה בעברית ובאנגלית על iPhone ו־iPad | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941013148018](https://app.asana.com/0/0/1220941013148018) | העלאה ל־TestFlight ואימות עיבוד Apple | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941013139693](https://app.asana.com/0/0/1220941013139693) | שכפול המקור והקמת מאגר Notebook Hebrew | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220941013111293](https://app.asana.com/0/0/1220941013111293) | מיפוי מלא של טקסטים וכיווניות | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220996333108422](https://app.asana.com/0/0/1220996333108422) | גל 4 — סקירת Pinto Notes: אימוץ רכיבים ויכולות AI, ייבוא, היסטוריה ושיתוף | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
| [1220996333778069](https://app.asana.com/0/0/1220996333778069) | P1 — מחקר עומק בעדיפות גבוהה: MiniApps אינטראקטיביות בתוך פתקים באמצעות Hanlin SDK | Complete | REUSE_ACCEPTED | Retain the recorded completed scope; this does not accept later product changes. |
