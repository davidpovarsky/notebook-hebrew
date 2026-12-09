# Original Torah Inspector in Notebook — application composition

Source baseline before composition: `464500535974492dfb7ca86b049dd598ea2a305f`.
This is an integration candidate. Native app/provider/UI acceptance is NOT_RUN.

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
the prior 24-pin lock remains its prior receipt until that happens.

## Remaining gates

| Gate | Current evidence |
| --- | --- |
| Focused source/graph review | Two original actions, separate bindings and original provider composition; no alternative engine |
| Actual application resolution and compilation | NOT_RUN for this new graph |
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
