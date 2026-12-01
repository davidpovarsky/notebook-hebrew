# Wave 4 — Pinto source review and Notebook adoption decisions

Completed **2026-12-01 UTC** on the Google development server.
Asana: [1220996333108422](https://app.asana.com/0/1220940805360104/1220996333108422)

## Decision

Adopt selected Pinto contracts around Notebook's existing implementation: revision-bound agent edits, import previews with explicit losses, and provenance attached to current history. Develop MiniApps through the existing Hanlin SDK, as specified in the [companion decision](MiniApps-Hanlin-SDK-20261201.md). Do not transplant Pinto's editor, database, synchronization or encryption service.

המחקר הושלם על שרת הפיתוח של Google. ל־Notebook כבר יש עריכה, היסטוריה ושמירת קונפליקטים. ההמלצה היא להרחיב את המנגנונים הקיימים ולשתף רכיבי Hanlin. הוכחות המחקר עברו; שילוב באפליקציה ובדיקות במכשיר הם שלבי פיתוח נפרדים.

This research deliverable contains actual source inspections, immutable pins, comparison, executable evidence, license distinctions and follow-on acceptance gates. It does not assert native acceptance, implemented product features or a new TestFlight release.

## 1. Pinned sources and licenses

| Repository | Inspected revision | Observed root license |
|---|---|---|
| [Pinto](https://github.com/pinto-notes/pinto-notes/tree/46590fa571998a843f4f2f400fec06b9a29fe57b) | 46590fa571998a843f4f2f400fec06b9a29fe57b | MIT, copyright 2026 Emil Wagman |
| [Notebook Hebrew](https://github.com/davidpovarsky/notebook-hebrew/tree/01d1aa7508ce61e111c3c7ff436ee9d3e94f9f77) | 01d1aa7508ce61e111c3c7ff436ee9d3e94f9f77 | GPLv3, with specific elk-swift additional permission |
| [Hanlin](https://github.com/davidpovarsky/hanlin-ai/tree/a74db6bea4de55e8da9393acde86d8897df6a345) | a74db6bea4de55e8da9393acde86d8897df6a345 | MIT, copyright 2026 Hylic.AI |

The [source manifest](Evidence-20261201/source-manifest.json) maps all cited paths to pinned URLs and SHA-256 values. Findings concern these source revisions, not unverified live deployments. Pinto was a separate read-only checkout. Hanlin's active worktree was read at its fixed revision. No upstream implementation was vendored.

Root MIT licenses do not relicense bundled npm assets/dependencies. Retain appropriate notices if copying later. Notebook's NotesSyncKit NOTICE explicitly says its extraction was not separately relicensed; it retains the GPLv3 license. Its elk-swift exception is specific, not a general proprietary-host permission. Moving implementation between repositories is not a license change.

“Observed” means source inspection; “exercised” means the linked test actually ran. Existing upstream test names or source comments are not substituted for receipts.

## 2. Capability comparison

| Area | Pinto observation | Notebook baseline/gap | Decision / maintenance |
|---|---|---|---|
| Agent tools | Twelve file-shaped MCP tools over notes/files/apps | General Pinto/Hanlin gateway not found in inspected NotebookKit source | Adapt scoped contract; medium |
| Safe edits | Session stamp, exact replacement, row lock | NoteDocument coordinated writes, unsaved recovery and conflict copies | Extend existing writer; medium |
| Imports | Apple Notes, ENEX, Keep, Markdown/zip adapters | Existing Apple Notes import/sync and file opening | Add source parsers; preserve NotesSyncKit |
| History | Actor attribution, revision grouping, diff/restore | NoteHistory, VersionChanges, version UI and restore already exist | Add provenance; small/medium |
| Editor/tables | TextKit 2, tables/slash commands/callouts | TextKit 1 with source-preserving table/image/note/math/drawing objects | Extend current editor; no wholesale replacement |
| Subnotes/links | Virtual hierarchy resolving underlying IDs | File links, note embeds and folders exist | Preserve identity across rename/move |
| Templates | Structure/app/layout/declared needs, excludes table rows | Portable local template/export approach | Local templates first |
| MiniApps | Compiled web projects, WebKit, JSON data, inline/full-note | No Hanlin imports at frozen baseline | Canonical Hanlin adapter; medium/high |
| Collaboration | Automerge, encrypted updates/presence, outbox/cursor, roles | File conflict copies are not real-time collaboration | Defer; very high |
| Share links | Sealed snapshot with fragment-held secret | Static file export is smaller first step | Optional separate service |
| Encryption | Device-only and gated recoverable-key modes; MCP processing | Existing storage needs its own threat model | No generic E2EE substitution |
| SDK reuse | Pinto tightly coupled to SwiftData/Supabase | NotesSyncKit/Hanlin canonical ownership exists | Small adapters, no duplicate engines |

Costs are engineering judgments, not measured schedules. Medium means persistent format/permission work; high adds runtime/backend operations; very high adds shared identity, convergence and distributed upgrades.

## 3. MCP and agent safety

The actual FILE_TOOLS array in supabase/functions/mcp/files_tools.ts declares **search, list, fetch, create, edit, write, move, delete, history, restore, pin and see_app**. Search supports ranking/regex, snippets/content/count, paths/subnotes, date filters and paging. Fetch covers notes, app files/data and attachments, including paged/extracted/raw content. Edit is exact-text replacement; write handles full content/file payloads. These are virtual file semantics over database objects, not arbitrary filesystem authority.

markRead stores session/item/stamp in mcp_reads. mustHaveRead rejects a missing read or changed stamp with a one-day validity window. full obtains notes using SELECT ... FOR UPDATE. App files/JSON use keyed content stamps; attachment edits bind fetched versions. edit refuses locked notes and checks the current revision. Scope annotations distinguish notes:read and notes:write, but those scopes alone are not per-note/folder grants. Search filters are not authorization. Database races, RLS and end-to-end attachment access were not exercised.

oauth.ts implements S256 PKCE, registered redirect handling, resource checks, transactional one-time code exchange, refresh rotation and reuse revocation. token() opens an approved key wrap for token issuance and wipes the byte array afterward. This is server processing of key/plaintext material. No production grant, credential or token endpoint was used.

see_app previews an app or runs bounded interactions on a throwaway copy; real-data behavior is conditional. Its handler explicitly rejects shared notes because shared notes do not yet have apps. Do not promise this combined feature from separate source capabilities.

### Recommended Notebook contract

Bind operations to stable documentID, canonical-byte revision, caller/grant and operationID. Require expectedRevision plus a narrow change. Route writes through NoteDocument/Workspace; never bypass the open editor. A stale base returns a conflict and new read handle rather than silently replacing the body. Idempotency protects retries; stable IDs protect renames. Store before/after hashes and references to existing history.

Start with read/search/history and proposal-only edits. Write acceptance must cover concurrent typing, stale bases, retry duplication, moved notes, out-of-grant attachments and protected snippets/errors. Treat note content as untrusted input even if it contains instructions for an assistant. This contract does not require copying Pinto's Supabase database, account system, OAuth service or key custody.

## 4. Imports: coverage and losses

| Source | Actual file/functions | Useful behavior / limitations |
|---|---|---|
| Apple Notes | AppleNotesImporter.run; AppleNoteStore.open/listItems/links | HTML/optional plain text, folder order/pictures and skipped-note summary. Optional database metadata requires existing Full Disk Access and is unavailable in sandboxed App Store builds. Locked notes skipped; AppleScript is macOS-specific |
| Evernote | EvernoteImport.swift: inspect/run, ENEXFeed | Streaming ENEX, cancellation and resources; export import, not live sync |
| Keep | KeepImport.swift: KeepNote.read, run/body | Takeout JSON, checklists, labels, pin/archive options/assets. Color, drawings and reminders are reported losses; trash excluded |
| Bear | MarkdownImport.swift export path | Common Markdown/TextBundle-style exports; native Bear database/backup coverage not established |
| Obsidian | MarkdownImporter.inspect/Tree; MarkdownNote.rewriteLinks | Relative files, aliases/frontmatter, wiki links. Note embeds become links; canvases/settings/history do not become equivalent interactive content |
| Markdown/text | MarkdownNote.parse/frontMatter; ImportWriter | Folder/zip/file conversion, title/date fallbacks and unknown metadata retention |

All import files are under Pane/Model in the manifest. ImportPipeline.swift supplies shared previews, options/loss counters and writer behavior. Its title/creation-date duplicate heuristic is useful but insufficient for exact identity across changed titles, colliding dates or multiple sources.

A Notebook adapter should stage source namespace/stable sourceID, original metadata/text, attachment hashes/references, warnings and unsupported features. Parse and preview before passing accepted records to existing save/import authority. Preserve originals and review collisions. Do not import SwiftData ModelContext/Folder/Note storage or Supabase limits as a second data layer.

Use a focused fixture corpus: Hebrew/English, nested folders, duplicate names, timestamps, tables, checklist states, relative and missing assets. Each source gets a separate truthful coverage statement. These native importers were inspected, not executed. Existing NotesSyncKit Apple Notes batch/ACK/replay/fencing remains canonical.

## 5. History, editor and templates

Notebook already has file-backed NoteHistory with local/cloud roots, retention, move/restore support; VersionChanges and its UI display differences. NoteDocument provides saveNow, keepCopyBeforeRestoring, keepUnsaved, coordinated writes against a base and keepBoth. “Add history” would misdescribe the gap.

Pinto's NoteHistory.swift has VersionAuthor, HistoryGrouping, HistoryDiff, NoteHistoryStore and SupabaseHistoryStore. Add corresponding provenance to existing Notebook revisions: human/agent/import actor, invocation, time, before/after hashes, affected range, reason and relevant permission record. Content stays canonical; metadata failure must not lose text. Restore creates a new revision retaining what it replaced.

Notebook EditorController explicitly describes TextKit 1. EditorObject preserves Markdown while drawing tables, images, drawings, files, note embeds, math and Mermaid. Pinto DecoratedLayoutFragment/DecoratingLayoutDelegate use NSTextLayoutFragment/NSTextLayoutManagerDelegate. Copying the editor would alter selection, undo, accessibility and layout assumptions.

A slash menu is a bounded extension over current format commands. The bounded NotebookKit Swift-source search found no slash-command implementation, while tables and formatting already exist. Preserve RTL, keyboard navigation, VoiceOver and undo.

SharedTemplate in Pinto ShareLinks.swift retains structure, app/layout and declared key/host names, excluding table rows and key values. Code/assets can still contain private values, so inspect the entire export before publication. Local reusable templates do not require a public catalog.

## 6. Collaboration and encryption

CollabSession uses Automerge splices, sealed presence/updates and stable caret anchors. SharedDocument persists a compacted document, appended tail, pending outbox and server cursor. ShareController exposes owner/editor/viewer roles and its source released flag is true. This establishes implementation, not live multi-user acceptance on the pin.

Collaboration adds membership, revocation, key rotation, server transport/storage, convergence and upgrades. File conflict copies and the existing sync ledger are valuable but are not CRDT coediting. Defer until there is a service owner and a concrete need.

SealedLink derives its snapshot key from a secret in the URL fragment. A holder can retain decrypted data; revoking the link cannot recall a downloaded copy. SharedTemplate is intentionally public structure. Static export is a smaller first step.

Encryption conclusions must distinguish:

1. Older e2ee-design.md describes device-held account keys.
2. recoverable-key.md describes standard/strict protection but begins “built, not live.” key/logic.ts requires KEY_COPY plus an external sealing secret. When enabled, standard mode can retain a server-recoverable copy; strict mode does not. **Production flag state was not verified.**
3. Approved MCP requests use token-wrapped data keys on the server. An encryption promise depends on workflow and adversary.

Do not claim every live Pinto account has a server copy, or that all source-supported modes categorically exclude operator access. No cryptography was ported or exercised with real user data.

## 7. Executed evidence

| Experiment | Result | Established scope |
|---|---|---|
| Actual app_project.ts via Node v24.22.0 | **22 PASS, 0 FAIL** | Paths, canonical serialization, Hebrew text, exact/ambiguous/literal edits, paging, caps, imports, static lint |
| Synthetic artifact contract via Python standard library | **14 PASS, 0 FAIL** | Two instances, stale candidates retained, injected interruption, restore, unknown fields, fallback/export, hashes, traversal/symlinks, quotas, staged migration |
| Pure source probe network calls | **0** | No compiler/render/API service |

[Pinto receipt](Evidence-20261201/pinto-source-probe.json), [artifact receipt](Evidence-20261201/miniapp-artifact-contract.json), [synthetic export](Evidence-20261201/portable-example.json), [scripts and rerun instructions](../../Tools/Research/README.md).

Actual upstream app_project.ts SHA-256: 396ce522954e111525ecb0ab99aef66613a84a5cf3dd77ea326d349d12366c16.

One PASS deliberately demonstrates that computed network access is not detected by static lint. The expression was not executed. This proves lint is insufficient as a sandbox; it does not prove a WKWebView escape.

Not run: native builds/UI/imports, live MCP/OAuth/RLS, cryptographic penetration tests, collaboration convergence, physical devices or distribution acceptance. The local single-process fixture does not prove cross-process locking, power loss or cloud ordering. No runtime performance numbers are claimed.

## 8. Proposed next tasks

| Priority | Task / canonical owner | Acceptance |
|---|---|---|
| P1 | Revision-bound gateway / document owner | Concurrent/stale edits preserved; idempotent retry; rename and attachment grants correct |
| P1 | Agent/import provenance / NoteHistory owner | Existing restore/retention preserved; metadata failure cannot lose text |
| P1 | MiniApp instance contract / Hanlin SDK + Notebook adapter | Companion native/portability gates; no cloned runtime |
| P2 | Import preview/loss report / existing import owner | Metadata/source identity retained; repeated import safe |
| P2 | ENEX/Keep/Markdown adapters | Source-specific fixtures, assets and loss counters |
| P2 | Slash menu / existing editor owner | RTL, VoiceOver, keyboard and undo on iPad/Mac |
| P3 | Local templates/static bundles / export owner | No personal data/credentials; readable fallback |
| Deferred | Hosted MCP, collaboration, public catalog / explicit service owner | Operations, permission, recovery, policy and native evidence |

These are follow-on implementation proposals. The research scope is complete; it does not silently ship these features. The companion contains detailed canonical SDK topology, proposed APIs, portable schema, Apple primary sources and phased go/no-go decisions. Retain one owner per write/test seam and exact source evidence.
