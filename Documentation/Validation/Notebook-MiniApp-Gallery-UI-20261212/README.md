# Original MiniApps gallery UI acceptance

This leaf adds three real UI cases to the existing `NotebookHanlinPromptUITests` class and the existing `NotebookUITests` target. All three are **NOT_RUN**. No compiler, simulator, Mac, CI dispatch, provider, model, runtime, or storage implementation is introduced here.

The source base is Notebook `4865dfb48e8311837b59f0d519ad08819304ab42`: the actual original Library composition and its real Application injection. The complete original four-case prompt source `a8385285` is preserved byte for byte after removing only the two new source blocks. Its existing setup, keyboard route, exact-one queries, finite waits, failure screenshots/hierarchy and target-app teardown are unchanged.

## Actual new cases

| Case | Native actions and independent observations |
| --- | --- |
| `testNativeGalleryInsertsBeforeAIAndPreservesCustomTitle` | Open a real demo note, enter Add Mini App, type a custom title, choose the original TextStudio catalog item, and insert through the actual Library callback. No AI route is opened. Activate the actual native TextStudio input, type unique text, Close through the original flush, then reopen and compare the public instance UUID, title and exact text. Original note text remains present. |
| `testNativeGalleryBackAndCancelPreserveTitleAndRichDraft` | Enter and leave the original Library with Back. Preserve the typed title. Create real RichDocument text with the original Add content/template controls; assert that native-app choice is disabled. Inspect the same text through the original Edit text control, choose Keep Editing after Cancel, and verify both title and text again. Explicitly discard the uninserted draft and compare the note to its original bytes. |
| `testNativeGalleryInstancesRemainDistinctAfterReopeningBothNotes` | Create independent native instances in the real Weekend and Errands notes, with different titles and typed content. Capture their actual public Close-control UUIDs and require inequality. Close both through the original input/save frontier, terminate the owned app, and relaunch the same library without the first-launch demo-seeding argument. Reopen each note and require its original UUID, title and exact independently expected text. |

The instance case covers two separate native notes and an actual app relaunch. It does not claim the same-note two-instance UI or two-window scenario. The native staging/identity/transition cohorts retain their separate scopes and acceptance status.

## Original controls and route

The UI runner uses the shipping Notebook app and its existing iPad scheme. It talks through XCTest automation; it never invokes a host callback directly or constructs a session, source binding, provider or MiniApp owner. The current original Library must expose exactly the supported `nativeapp.textstudio` item for this native insertion route. Missing, ambiguous, disabled or unavailable controls fail with the existing retained UI evidence; they are not skipped or replaced.

The cases use existing public controls:

- Notebook's More → Add Mini App, title field, gallery choice and Back controls.
- Original Library row `hanlin-miniapp-nativeapp.textstudio` and `hanlin-miniapps-open`.
- Original RichDocument Add content, text template, native content editor, Add confirmation and Edit text/Cancel controls.
- Actual TextStudio native `miniapps.textstudio.editor`.
- Original inline `notebook-miniapp-close-<instance UUID>` with the rendered title in its accessibility value. This is a public presentation identity, not a new authority accessor.

The target and scheme already discover this file. The documented original route is `xcodebuild test -project Notebook.xcodeproj -scheme NotebookUITests -destination "platform=iOS Simulator,name=Notebook iPad"`. A coordinated execution may select exactly the three method names above through the existing original build/test route. This document is not a build, device or resource admission.

## Source references

- Notebook original prompt route: `19aed235830f8241ba59ed18eb6bc50e183ef03a:NotebookUITests/NotebookHanlinPromptUITests.swift`, SHA256 `a8385285a25579deea0e65b4149818a8c17eef97702b6e10aaeb95370d9487ad`.
- Actual Host gallery: `4865dfb48e8311837b59f0d519ad08819304ab42:Packages/NotebookHanlinMiniApps/Sources/NotebookMiniAppsHost/NotebookMiniAppsHost.swift`, SHA256 `eec9445684b4c69b86665d0e811064b63f1a72ad534fe0d37f6fb6597b6ff9a2`.
- Hanlin `6f1bd7c78a28053fb540edc9068ad02d0d6db56f`, original Library Git blob `643d6807e758855fbe3bc71078ffb7045002fda3`.
- Same Hanlin commit, `Packages/HanlinPresentationSDK/Sources/HanlinChatUI/HanlinRichDocumentView.swift`, Git blob `de38227d2a0b8dc5f148664c43a55981039c4188`.
- Same Hanlin commit, `Packages/HanlinTextStudioMiniApp/Sources/HanlinTextStudioMiniApp/NativeAppTextStudioViews.swift`, Git blob `c610ea584169804628ad9a2b65370ef182fc96c9`.

## Execution prerequisites and limits

Execution requires the coherent real Application/Core/TextStudio/Presentation product graph, original SDK install/check and signed app build, a genuinely owned iPad simulator, legitimate UI automation permission and the original resource/custody/closure gates. Historical selected-SDK or compiler receipts do not qualify this newer full app.

These three gallery cases do not visit Sefaria, open AI, choose a model or supply credentials. The four original prompt cases retain their own original Application/model/provider and live-source prerequisites. Absence of visible AI controls is a UI observation and the absence of an invoked AI action; it is not a measured HTTP count.

Actual accessibility exposure, original Library navigation/Back visibility, native keyboard behavior and end-to-end persistence still require execution. The fixture pins the original English/landscape iPad route; it makes no Hebrew/RTL, dark/light or full platform visual acceptance claim. No product or project/scheme file is changed by this test leaf.
