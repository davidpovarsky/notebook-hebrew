# Native Notebook composition handoff

Source baseline: `401b4711605f8b98896b1261cdc45e6c4fb14e61`.
The original optional package, Sefaria provider and native Inspector are retained.
This handoff does not activate the product or qualify a provider/corpus/UI gate.

## Retained original public-source owner

`NotebookWorkspaceTorahHost.installSefariaIfNeeded` now forwards the existing
`NotebookSefariaSourceOwner.runtime` parameters: configuration, additional host
authority, insertion authorization, canonical AI capability and draft receipt.
All defaults preserve browsing-only behavior. The original owner is still
retained by the host and invalidated on replacement. Construction makes no
network request, and an already installed shared/custom runtime is untouched.
Capabilities must be supplied at the first installation; this convenience
method does not silently replace an existing authority to add a capability.

Only an explicit source lookup sends the typed reference through the original
PinkhaKit Sefaria workspace/transport. Selected note text is not a query merely
because this extension is mounted. Without a real shared conversation factory,
leave makeAI at its existing nil default. No local UUID, private account history,
new HTTP client, copied Inspector or separate document store is introduced.

## Current-note insertion authority

The application owner must supply the real authorization callback. An original
Inspector Insert action is the user gesture; its authorization must be limited
to the current native note/selection. A local URL is not a Unified Documents ID
and must not be treated as an execution token. The callback can obtain a fresh
`Workspace.captureNativeSelection()` capability from the same Workspace, compare
its original file, saved modification, selected range and exact selected text
with the requested selection, and invalidate that transient check afterward.
The retained original host still validates its own captured binding before and
after authorization, transfer verification and source quote verification. Only
its one-use `replaceSelection` applies the native draft, with the original
read-only/file-write checks and original NoteDocument saving/conflict flow.
The draft callback is not a durable-save or shared source-relation receipt.

## Neutral extension composition gap at the baseline

The app currently passes only MiniApps.workspaceExtension. The neutral
`decoratingRoot` API retains one invocation; decorating that root with a Torah
surface alone would not expose the second real native action. The minimal Kit
composition is an ordered array of existing extensions in NotebookScene, with
the singleton initializer retained. Decorate the same Workspace/editor once
through each original root. Render each original action once in the existing
Mac toolbar group and iOS More menu. Each selected action performs its own fresh
native capture; never fan one captured binding out to all consumers.

The app/composition owner retains MiniApps and Torah hosts and configures the
original Sefaria owner before providing these two extensions. Main app/project
activation remains with the central owner. Native FileWindow, actual online
source, full Inspector visuals, shared AI/corpus, signed App Groups, physical
acceptance and original PRO-03 release retain their separate acceptance gates.

## Evidence boundary

This forwarding change is source-only and NOT_RUN. The original Workspace
ownership six-case gate is independently frozen at fixture847d31a, awaiting its
standard macOS app-host execution. The old nine session passes remain scoped
to unchanged production source and the accepted dependency graph; they are not
relabeled as proof of this new opt-in composition API.


## Implemented neutral composition API

The separate Kit follow-up implements the ordered collection without changing
`NotebookWorkspaceExtension.perform(in:)` or its native capture/binding. Both
platform Scene definitions now accept:

```swift
NotebookScene(workspaceExtensions: [
    miniApps.workspaceExtension,
    torah.workspaceExtension
])
```

The existing `NotebookScene()` and `NotebookScene(workspaceExtension:)` APIs
remain source-compatible and delegate to the same startup behavior. Empty
composition leaves the native content unchanged; one extension keeps its prior
action and accessibility identifier. Multiple extensions decorate the same
root in caller order and each has one entry in the existing Mac toolbar group
and iOS More menu. Mac accessibility identifiers are distinct by the stable
array position. The original iOS MenuContent builder already supports this
ordered loop. No additional toolbar, editor, scene, dispatcher or document
owner is created, and composition itself never captures a selection.

Each button/menu callback closes over only its selected extension and calls
that extension's unchanged `perform(in:)` at invocation. It does not create,
cache or distribute a shared binding to the other hosts. The app retains the
actual hosts in a stable scene composition; their existing owner retirement
contracts still apply when it replaces a provider. Original TouchScene
background-save lease and all later lifecycle/keyboard code are byte-identical.

This change is NOT_RUN in a native app. The central product owner still needs
the actual two-action composition, Mac/iOS visual/routing acceptance and an
explicit current-note insertion callback. The independently frozen847 native
six-case gate does not qualify this later collection API or product activation.
No implementation-mirroring test is counted as an acceptance result.
