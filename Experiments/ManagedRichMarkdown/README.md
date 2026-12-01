# Managed document editing in Notebook

Notebook experiment `experiment/managed-rich-markdown-20261201` combines the published durable-draft base `9ee9e3274ca9785a65a4ad5bea52889a9a69a58d`, the Notebook recovery UI patch from `62ea10c0a7c6dc704cf2af3857524d874a3aace0` and native rich editing. The tested product source is `cc3d9d6c77da167db7f714d7e9309d297c935f35`. See [the runtime and identity contract](../ManagedWorkspace/CREATION-RECOVERY-V2.md).

## Behavior

The authenticated workspace supplies the editor with server-rendered Markdown and the native block records. Notebook renders the Markdown with its existing read-only TextKit editor. A single top-level paragraph may hold an entire AsciiDoc document. Selecting AsciiDoc renders that paragraph's original text using Notebook's AsciiDoc parser. This display choice is local. A multi-block document uses the native Markdown projection.

Editing changes only the text of an existing paragraph, heading, list or checklist item, quote, code block or table in an admitted subtree. The client submits the original native version and engine start identifier and verifies the readback. Unknown block kinds and their descendants, disconnected blocks, and cycles are retained. The bound transport has no attachment upload/download or metadata editing operation. The preview declines file resolution, external links, includes, and paste/drop file loading. A hash-addressed attachment requires an authenticated asset capability from the runtime owner.

Creation recovery checks metadata before offering an explicit resume. It requires the same UUID, the original input, renewed consent and a live matching account/Space. Lost or uncertain writes retain the local draft for review. End-to-end identity, authorization and durable ACK production belong to the existing native owner.

## Apple verification

The test run used synthetic documents, Xcode 27.0 (27A266a) and Swift 6.4 on arm64 macOS 27.0. The integrated controller and workspace inputs changed from the older draft and editor commits, so all four affected probes ran on the integrated source.

| Check | Observed result |
| --- | --- |
| Document controller lifecycle, draft review and stale completions | 13 passed |
| Workspace activation, navigation, cancellation and ownership | 13 passed |
| Protected local draft persistence and restart | 6 passed |
| Metadata-only check, consent and explicit original recovery | 7 passed |
| Rich projection, text-only CAS, conflict, unknown records, single-paragraph AsciiDoc and malformed owner | 7 XCTest methods passed |
| Native AppKit/TextKit renderer, Hebrew table, AsciiDoc, denied resource resolution, paste handling and ordinary editor regression | 3 XCTest methods passed, 3 PNGs captured |
| NotebookKit and its dependencies for generic arm64 iOS, unsigned | Xcode build succeeded with iOS SDK 27.0 |
| Generated English/Hebrew resources | 6,005 translations verified in 7 targets |

The test log and screenshot digests are in [results.json](results.json). The private evidence bundle is `notebook-rich-integrated-cc3d9d6-evidence.tar.gz`, 171,734 bytes, SHA-256 `26ebb0f7a66ea7159c90fb759ad5cf0afd01a172050bacedb5251aacdb29cc04`.

### Reproduction on the tested toolchain

From a clean Notebook checkout at the tested source, choose a new absolute evidence directory and an isolated SwiftPM scratch path.

```bash
set -euo pipefail
: "${EVIDENCE:?Set a new absolute evidence directory}"
: "${SCRATCH:?Set an isolated absolute SwiftPM scratch path}"
mkdir "$EVIDENCE"
target="$(uname -m)-apple-macosx27.0"
files=Packages/NotebookKit/Sources/NotebookKit/Files
editor=("$files/ManagedNotebookDocumentClient.swift" "$files/ManagedNotebookDocumentController.swift")
workspace=("${editor[@]}" "$files/ManagedNotebookWorkspaceOperations.swift"
           "$files/ManagedNotebookDraftRecovery.swift" "$files/ManagedNotebookWorkspaceController.swift")
probes=Experiments/ManagedWorkspace
probe() {
  local name="$1"
  shift
  xcrun swiftc -swift-version 6 -target "$target" -parse-as-library "$@" \
    -o "$EVIDENCE/$name" > "$EVIDENCE/$name-compile.log" 2>&1
  "$EVIDENCE/$name" > "$EVIDENCE/$name.log" 2>&1
}
probe workspace "${workspace[@]}" "$probes/ManagedNotebookWorkspaceProbe.swift"
probe durability -DDEBUG "${workspace[@]}" "$files/ManagedNotebookDraftStore.swift" \
  "$files/ManagedNotebookDraftPersistence.swift" "$probes/ManagedNotebookDraftDurabilityProbe.swift"
probe creation "${workspace[@]}" "$probes/ManagedNotebookCreationRecoveryProbe.swift"
probe legacy "${editor[@]}" Experiments/ManagedRichMarkdown/LegacyManagedNotebookEditorProbe.swift
NOTEBOOK_SNAPSHOTS="$EVIDENCE/snapshots" swift test --package-path Packages/NotebookKit \
  --scratch-path "$SCRATCH" --force-resolved-versions --jobs 4 \
  --filter 'ManagedNotebookRich(Document|Preview)Tests' > "$EVIDENCE/swiftpm.log" 2>&1
python3 Tools/Localization/generate.py --check
(cd Packages/NotebookKit && /Users/m1/.local/bin/mac-storage build \
  --workspace "$PWD" --project NotebookRich --profile ios27-package-generic --need-gib 2 -- \
  -scheme NotebookKit -configuration Debug -destination 'generic/platform=iOS' \
  -jobs 3 CODE_SIGNING_ALLOWED=NO build) > "$EVIDENCE/ios-package.log" 2>&1
```

## Remaining product acceptance

| Gate | Evidence still required |
| --- | --- |
| Both mounted applications and stable identity | Create in Notebook, read/edit in Pinkha, reload in Notebook, and exercise the reverse direction with the same account, Space and logical document. Execute the frozen Apple native owner and checked runtime profile. |
| Login and macOS | An approved identity service and recovery model for signing in without a 12-word phrase, plus native macOS runtime assets and a mounted macOS owner. The available owner uses UIKit and requires its existing recovery acknowledgement. |
| Attachments, files and images | Authenticated, hash-verified asset transfer in both apps, including revocation and offline/reconnect. The existing owner exposes document read, block query and conditional text edits. |
| Format and metadata parity | Interoperable format negotiation for whole documents and AsciiDoc mixed with rich structure, verified asset references, tags and links under both native clients. |
| Cross-device, ACL and migration | Real authenticated cross-app and network sessions with two accounts, offline edits, reconnect, restart, retry, concurrent writers, migration and rollback on synthetic stores, plus normal encrypted-document regression on the assembled runtime. |
| Physical iOS behavior | Real-device verification of protected storage after lock, background lifecycle and editor interaction when a device is available. |
