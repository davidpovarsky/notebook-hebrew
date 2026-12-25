#if os(iOS)
import SwiftUI
import UIKit
import NotebookCapture

/// One foreground decision. A second tap, or a late callback after cancel, cannot write.
@MainActor
final class SelectionDraft {
    let markdown: String
    private var pending = true

    init?(selection: String, source: URL) {
        guard !selection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              source.baseURL == nil, ["https", "http"].contains(source.scheme?.lowercased() ?? ""), source.host?.isEmpty == false,
              source.user == nil, source.password == nil,
              !source.absoluteString.contains(where: { "<>\r\n".contains($0) }) else { return nil }
        markdown = selection + "\n\n<" + source.absoluteString + ">"
    }

    func cancel() -> Bool {
        guard pending else { return false }
        pending = false
        return true
    }

    func confirm(using create: @MainActor (String) async -> URL?) async -> URL? {
        guard pending else { return nil }
        pending = false
        return await create(markdown)
    }
}

extension QuickCapture {
    /// Present only in the requesting scene. A busy presenter keeps its current draft.
    /// A nil result means cancellation or no confirmed native URL.
    @discardableResult
    public static func reviewSelection(_ selection: String, source: URL,
                                       from presenter: UIViewController,
                                       completion: @escaping @MainActor (URL?) -> Void) -> Bool {
        guard let window = presenter.viewIfLoaded?.window, window.isKeyWindow,
              window.windowScene?.activationState == .foregroundActive,
              window.rootViewController === presenter, presenter.presentedViewController == nil,
              !presenter.isBeingDismissed, !presenter.isBeingPresented,
              let draft = SelectionDraft(selection: selection, source: source) else { return false }
        let sheet = UIHostingController(rootView: SelectionReview(draft: draft, completion: completion))
        sheet.isModalInPresentation = true
        presenter.present(sheet, animated: true)
        return true
    }
}

@MainActor
private struct SelectionReview: View {
    let draft: SelectionDraft
    let completion: @MainActor (URL?) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var saving = false
    @State private var failed = false

    var body: some View {
        NavigationStack {
            ScrollView {
                Text(verbatim: draft.markdown)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding()
            }
            .navigationTitle(String(localized: "New Note", bundle: .module))
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(String(localized: "Cancel", bundle: .module), systemImage: "xmark") {
                        guard draft.cancel() || failed else { return }
                        failed = false
                        dismiss()
                        completion(nil)
                    }
                    .labelStyle(.iconOnly)
                    .disabled(saving)
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button(String(localized: "Save", bundle: .module), systemImage: "checkmark") {
                        guard !saving, !failed else { return }
                        saving = true
                        Task {
                            let url = await draft.confirm { await Workspace.shared.newNoteFromOutside(text: $0) }
                            guard let url else {
                                failed = true
                                saving = false
                                return
                            }
                            dismiss()
                            completion(url)
                        }
                    }
                    .labelStyle(.iconOnly)
                    .disabled(saving || failed)
                }
            }
            .safeAreaInset(edge: .bottom) {
                if failed { Text(NewNoteIntentError.notMade.localizedStringResource).foregroundStyle(.red) }
            }
        }
    }
}
#endif
