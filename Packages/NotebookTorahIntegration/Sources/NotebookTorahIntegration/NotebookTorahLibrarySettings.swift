import NotebookKit
import SwiftUI
import TorahInspectorCore
import UniformTypeIdentifiers

/// Whether the shared library is there and what is in it. Maayanot downloads and updates it.
@MainActor
struct NotebookTorahLibrarySettings: View {
    private enum Check {
        case running
        case done(TorahCorpusAvailability)
        case failed(String)
    }

    let sources: NotebookTorahSources
    let onDone: () -> Void
    @State private var check = Check.running
    @State private var attempt = 0
    #if os(macOS)
    @State private var choosesFolder = false
    #else
    @Environment(\.openURL) private var openURL
    @State private var maayanotIsMissing = false
    #endif

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    status
                } footer: {
                    Text("The books, their links and the search index are read from the library \(NotebookNames.libraryApp) keeps on this device. Notebook makes no copy of its own.", bundle: .module)
                }
                Section { actions }
            }
            .formStyle(.grouped)
            .navigationTitle(Text(NotebookNames.library))
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button(action: onDone) { Text("Done", bundle: .module) }
                }
            }
        }
        #if os(macOS)
        .frame(minWidth: 440, minHeight: 320)
        .fileImporter(isPresented: $choosesFolder, allowedContentTypes: [.folder]) { result in
            do {
                try sources.connect(result.get())
                attempt += 1
            } catch {
                check = .failed(error.localizedDescription)
            }
        }
        #else
        .alert(Text("\(NotebookNames.libraryApp) isn't installed on this device.", bundle: .module), isPresented: $maayanotIsMissing) {}
        #endif
        .task(id: attempt) { await refresh() }
    }

    @ViewBuilder private var status: some View {
        switch check {
        case .running:
            HStack {
                Text("Checking the library…", bundle: .module)
                Spacer()
                ProgressView().controlSize(.small)
            }
        case .failed(let reason):
            Label(reason, systemImage: "exclamationmark.triangle")
        case .done(let availability):
            if let generation = availability.generation {
                row(Text("Version", bundle: .module), generation.databaseReleaseTag)
                row(Text("Books and links", bundle: .module), generation.databaseBytes.formatted(.byteCount(style: .file)))
                row(Text("Search", bundle: .module), NotebookTorahCorpus.hasSearchEngine
                    ? String(localized: "\(Int(clamping: generation.indexDocuments)) indexed lines", bundle: .module)
                    : String(localized: "Not in this version of Notebook", bundle: .module))
            }
            if let error = availability.error {
                Label(NotebookTorahCorpusError(error).localizedDescription, systemImage: "exclamationmark.triangle")
            }
        }
    }

    @ViewBuilder private var actions: some View {
        #if os(macOS)
        Button { choosesFolder = true } label: { Text("Choose Library Folder…", bundle: .module) }
        #else
        Button {
            openURL(NotebookTorahLibrarySettings.maayanot) { accepted in maayanotIsMissing = !accepted }
        } label: { Text("Open \(NotebookNames.libraryApp)", bundle: .module) }
        #endif
        Button { attempt += 1 } label: { Text("Check Again", bundle: .module) }
    }

    private func row(_ title: Text, _ value: String) -> some View {
        LabeledContent { Text(value) } label: { title }
    }

    private func refresh() async {
        check = .running
        do {
            let availability = try await sources.owner.corpusAvailability()
            try Task.checkCancellation()
            check = .done(availability)
        } catch {
            guard !Task.isCancelled else { return }
            check = .failed(NotebookTorahCorpusError.message(for: error) ?? error.localizedDescription)
        }
    }

    #if !os(macOS)
    /// APP_URL_SCHEME of Maayanot's iOS target.
    static let maayanot = URL(string: "maktabah://")!
    #endif
}
