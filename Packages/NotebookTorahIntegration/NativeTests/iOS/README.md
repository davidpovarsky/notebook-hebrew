# Additional native iOS Torah ownership fixture

This standard application-hosted XCTest project compiles the SAME six
NotebookWorkspaceTorahOwnershipTests methods as the Mac fixture. Only the
platform fixture differs: it requires a real foreground UIWindowScene, uses
a genuine UIWindow with the original Workspace.editor as its controller,
waits for the original NoteDocument and editor to load, establishes the real
text-view first responder and selection, and invokes the unchanged native
binding. The six scenario bodies and provider fixtures are byte-identical to
the frozen Mac source 847d31a. The native application, foreground scene,
Workspace and binding are real. Provider responses remain the same explicit
data fixtures; no live-provider acceptance is claimed. The fixture restores
the previous key window after its own window retires.

This is ADDITIONAL iOS coverage. The Mac app-host result at 847d31a remains
FAIL: 0 passed / 6 failed / 0 skipped before scenario execution because the system did
not make the real application active. UIKit results must never close or replace
that Mac gate. The original nine session tests remain separately reusable.

Use the shared NotebookTorahNativeHost scheme on an actual coordinated iOS 27.0
simulator destination. The target supports iPhone and iPad. The original
NOTEBOOK_UNIFIED_DOCUMENTS_ROOT must name the verified anytype-swift b849 source,
with the genuine PinkhaSharedTorah relative links and PinkhaKit targets.
Resolve the exact seven accepted dependency pins. Use the original managed
storage and GUI launch workflow with a dedicated profile; this project does
not grant a concurrent compiler, simulator or GUI lease.

The fixture preserves normal automatic local simulator signing,
TEST_HOST/BUNDLE_LOADER, the real application host and the original shared
LLDB scheme route. Before executing, verify the strict signatures, unmodified
xctestrun descriptor, source and dependency manifests. Reconcile all six actual
xcresult identities and arguments. No signing/foreground/permission overrides
or substituted assertions are allowed.

The original iOS build at `a1539322bfd05381e6d0f4455a1159b38b8898cb` ran
on 9 December 2026 and failed with exit 65 before test execution. The fixture
attempted to assign Notebook's `EditorController` (an `NSObject`) as the
window's `UIViewController`. Its exact result and unchanged seven-pin admission
are retained in `BUILD-FAILURE-20261209.json`.

The 10 December fixture correction uses a real `UIViewController` whose view
is the SAME `workspace.editor.view`. All six scenario bodies and foreground,
window, document, first-responder and native-binding assertions are unchanged.
The correction has not yet completed a native build or test run. Six scenarios,
signatures and resource admission remain NOT_RUN for the corrected source.
No live corpus, source service, production Inspector visual, physical-device,
full app, shared-AI or release acceptance is claimed by this fixture.

## Original dynamic framework and resources

The fixture follows the original main app's NotebookKit resource phase and
CodeSignOnCopy Embed Frameworks phase, in that order. It invokes the SAME
Config/notebookkit-resources.sh bytes, with only the project-relative path
rebased. The original script requires and copies the real generated AppIntents
metadata, moves the actual NotebookKit and SwiftMath resource bundles, and
copies the original privacy manifest before the embedded framework is signed.

The app target uses the original resource-build script setting from
Config/Shared.xcconfig. It does not import production bundle identifiers,
App Groups, runtime entitlements or signing exceptions. The source script is
unchanged. The serialized phase command was decoded and compared with the
original command after path rebasing, including its real trailing newline.

Native admission must verify the strict app, embedded NotebookKit framework
and XCTest signatures; real resource bundles, privacy manifest and generated
AppIntents metadata; the unmodified descriptor; and original dependency pins.
These are required gates, not claimed results. Graph/build/runtime remain
NOT_RUN for this source.
