# Original Torah Inspector in Notebook — application composition

Source baseline before composition: `464500535974492dfb7ca86b049dd598ea2a305f`.
This is an integration candidate. Exact806 compilation passed; actual app launch/provider/UI acceptance is NOT_RUN.

## Application behavior

The main Notebook target links the existing NotebookTorahIntegration package.
NotebookApp retains its original NotebookMiniAppsHost and a separate original
NotebookWorkspaceTorahHost. Both are passed to NotebookScene's ordered native
extension collection. The same Workspace, NoteDocument, editor, toolbar and
iOS More menu remain in use; each action captures its own one-use native binding.

The Torah host retains the original NotebookSefariaSourceOwner, PinkhaKit
workspace/transport and TorahInspectorKit Sheet. Construction does not send a
request. Only an explicit typed reference lookup reaches the original online
provider. Selected note text is not copied into the query or uploaded on mount.

The Inspector's actual Insert action is the local user's insertion gesture.
The app's authorization callback captures a fresh original native binding and
compares the requested local file URL by exact UTF-8, saved modification, UTF-16
range and exact selected text. It retires the temporary comparison binding on
every exit. It does not compare the newly generated transient UUID or treat a
file URL as a Unified Documents ID.

The original Torah host retains its own independent binding. Its existing checks
run before and after the authorization callback and source/quotation validation.
Only the original native replacement path applies the edit; original read-only
and writable-file checks, NoteDocument save/conflict/recovery and Undo remain.
That edit is a draft, not a durable-save or source-relation acknowledgement.

## Original dependencies

The new original `Vendor/UnifiedDocuments` Gitlink is exact b849ee4f, retaining
the accepted original PinkhaKit/SharedTorah graph, fc4b0aca Inspector and
a2a44d34 Maktabah default. Explicit verified native checkout overrides still work.
The original SDK itself is unchanged. Existing Hanlin and Apple Notes pins,
shortcut/ledger code, App Intents resource packaging, signing and entitlements
are unchanged. The new application graph requires genuine resolver admission;
the prior 24-pin lock remains preserved as its prior receipt. The actual27-pin
resolver result below now freezes the new application graph.

## Remaining gates

| Gate | Current evidence |
| --- | --- |
| Focused source/graph review | Two original actions, separate bindings and original provider composition; no alternative engine |
| Actual application dependency resolution | PASS at0aec7c4e: raw exit0,27 exact clean checkout identities; all prior24 records unchanged |
| Actual application compilation | PASS at80630aa1: raw exit0, original27 pins, normal simulator signatures and resources |
| Original macOS ownership six | FAIL at847d31a: six foreground preconditions failed; substantive cases not qualified |
| Original iOS ownership companion | Separate pending gate; cannot relabel macOS failures |
| Real Sefaria lookup, Inspector presentation and citation insertion | NOT_RUN in the integrated application |
| Simultaneous MiniApps/Torah action routing and EN/HE visuals | NOT_RUN |
| Shared corpus, native artifact, App Group and source relation | Original owner/device gates remain open |
| Canonical Hanlin AI/shared conversation | Original factory still pending; no fabricated local context |
| Shared document enrollment/write | Unactivated; original lifetime and encryption gates remain |
| Distribution | No product/main ref or TestFlight change from this source composition |

On source-owner initialization failure the original host retains the error for
its existing native alert surface. The app does not substitute a provider or
silently advertise an AI, corpus or shared write capability.


## Actual native resolver admission

The original managed Xcode27.2 application resolver ran on Mac1 from frozen
0aec7c4e9656e2a9393de6df77b0bdc9903b493a and exited0 in161.809s. Across3370
recorded source files/modes/symlinks, the only changed input was the application's
Package.resolved. Root independently verified all10 mirrored files by size/SHA256,
the original command/exit, every literal lock record and all27 clean checkout
HEADs in the admission receipt. No URL normalization or handwritten pin was used.

The old24 records remain byte-for-byte equal as JSON records, including original
Hanlin streaming-Markdown, SwiftSoup2.14.4, Shortcuts and recovered uim. Only the
expected original Maktabah a2a44d34d312fa2eb229a6b4e003ed88b068faad,
TorahInspectorKit fc4b0aca347e6ad9f9172231b3f06d0fba184fea and zstd1.5.7
f8745da6ff1ad1e7bab384bd1f9d742439278e99 records were added. The generated
originHash changed with the real graph; it was not manually reconstructed.

Previous lock SHA256:
819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f.
Actual new lock SHA256:
eaff266c5d9f37a388e8923c22011a2f990285eb0845957d2785f462e3c32a4c.
Resolver raw log SHA256:
7afef82d16b8266491662597bcfaf4e48c741f3f93d408f3439d021ec4c8b63f.

Receipts are retained under Evidence/Notebook-Torah-App-Resolver-20261209.
The full before/after lock and workspace state mirrors remain in the original
source-bound evidence directory. This commit admits the actual generated lock
for the next clean native compile; it does not turn earlier401/732 build evidence
into acceptance of this newer app composition. No native UI, provider request,
renderer activation or distribution occurred in the resolver.


## Exact806 signed application compilation

The resolved composition was frozen at `80630aa1c4f958004445bf492bfed22c3c5218a3`
and built in the original Mac1 Aqua/gui501 context with process-scoped
Xcode27.2 (27B52). Actual managed xcodebuild exited0 in157.931s; the complete
run closed at03:18:27Z. No resolver rerun, source substitution or disabled
signing override was used. All3393 recorded source entries, six original
symlinks, the literal27-pin lock and27 clean checkout identities stayed unchanged.

Root independently checked all18 mirrored raw receipts by size/SHA256, the
actual command and exit, identical before/after recorded checkouts, six strict
simulator signature verifications (app, original NotebookKit and four extensions),
deep verification and the458-file retained product. Original generated AppIntents
match the embedded bytes; original privacy/resources and actual single-scene
Info.plist were verified. No runtime permission setting was relaxed.

Executable SHA256: `12627169df58dce631ab3bf5492a5b3b3aad40ee7bc36ea9f471c6efdbf9489a`.
RUN SHA256: `40960c00d4d83fb75b904632b7bf2ee97a75eca517167217a4da8570897199c4`.
Raw build log SHA256: `8112c18991e41234d258f3986ae16b9680d9b280adc878671c522b5bd383cd07`.
Compact original receipts and a separate root review are under
`Evidence/Notebook-Torah-App-Build-20261209`. Full raw log/source/xcresult remain
in their recorded evidence locations. The original metadata-preserving retained
app copy was rechecked against458 file bytes/modes and all signatures. Its
encrypted archive has not yet been uploaded.

This qualifies compilation and ordinary simulator signing for exact806 only.
The1.5.2/2026120702 values are unchanged test-product metadata, not a release.
Actual app launch, visible Inspector/provider behavior, MiniApps routing and
mounted persistence remain separate gates. No product/main ref or TestFlight
version was changed.
