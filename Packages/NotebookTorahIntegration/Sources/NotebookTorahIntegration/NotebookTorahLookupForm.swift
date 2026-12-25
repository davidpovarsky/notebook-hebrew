import SwiftUI

/// Asks for the source to open, laid out as Remind Me (`ReminderForm`): on iPhone and iPad a form with its buttons in the
/// bar, on the Mac a form with a title over it and the buttons under it.
struct NotebookTorahLookupForm: View {
    let host: NotebookWorkspaceTorahHost
    let presentation: NotebookTorahLookupPresentation

    private static var title: String { String(localized: "Torah Source", bundle: .module) }

    private var canOpen: Bool {
        !host.isResolving && !presentation.query().trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    var body: some View {
        #if os(macOS)
        VStack(alignment: .leading, spacing: 0) {
            Text(Self.title)
                .font(.headline)
                .accessibilityAddTraits(.isHeader)
                .padding(.horizontal, 20)
                .padding(.top, 16)
            form
                .formStyle(.grouped)
                .scrollDisabled(true)
                .fixedSize(horizontal: false, vertical: true)
            HStack {
                Spacer()
                cancelButton.keyboardShortcut(.cancelAction)
                Button(String(localized: "Open", bundle: .module)) { open() }
                    .keyboardShortcut(.defaultAction)
                    .disabled(!canOpen)
            }
            .padding(.horizontal, 20)
            .padding(.bottom, 16)
        }
        .frame(width: 340)
        #else
        NavigationStack {
            form
                .navigationTitle(Self.title)
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) { cancelButton }
                    ToolbarItem(placement: .confirmationAction) {
                        Button(String(localized: "Open", bundle: .module), role: .confirm) { open() }
                            .disabled(!canOpen)
                    }
                }
        }
        .presentationDetents([.medium, .large])
        #endif
    }

    private var form: some View {
        Form {
            if let options = host.runtime?.sourceOptions, !options.isEmpty {
                Section {
                    Picker(String(localized: "Source provider", bundle: .module),
                           selection: Binding(get: presentation.sourceID, set: presentation.setSourceID)) {
                        ForEach(options) { Text($0.title).tag($0.id) }
                    }
                    .disabled(host.isResolving)
                }
            }
            Section {
                HStack(spacing: 10) {
                    field
                    if host.isResolving { ProgressView().controlSize(.small) }
                }
            } footer: {
                if let note {
                    Text(note)
                        // A Mac form leaves a footer in the size and colour of its rows.
                        #if os(macOS)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        #endif
                }
            }
        }
    }

    private var field: some View {
        let name = String(localized: "Reference or book", bundle: .module)
        return TextField(name, text: Binding(get: presentation.query, set: presentation.setQuery), prompt: Text(name))
            .labelsHidden()
            .autocorrectionDisabled()
            #if os(iOS)
            .submitLabel(.go)
            #endif
            .disabled(host.isResolving)
            .onSubmit { open() }
    }

    private var cancelButton: some View {
        Button(String(localized: "Cancel", bundle: .module), role: .cancel) { presentation.cancel() }
    }

    /// Where the reference goes, said before it is sent.
    private var note: String? {
        if let selected = host.runtime?.sourceOptions.first(where: { $0.id == host.selectedSourceID }) {
            return selected.isOnline
                ? String(localized: "Only this typed reference will be sent to the selected online source.", bundle: .module)
                : String(localized: "Read from the installed shared Otzaria corpus on this device.", bundle: .module)
        }
        return host.runtime?.onlineSourceName.map {
            String(localized: "This reference will be requested from \($0) online.", bundle: .module)
        }
    }

    /// Return with nothing typed does nothing, as in Remind Me.
    private func open() {
        guard canOpen else { return }
        presentation.resolve()
    }
}
