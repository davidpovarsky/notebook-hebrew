import SwiftUI
import UniformTypeIdentifiers

@MainActor
struct ManagedNotebookTextImport: View {
    let receive: @MainActor (ManagedNotebookTextTransfer) -> Void
    @State private var choosing = false
    @State private var failed = false
    @State private var reading = false

    var body: some View {
        Button {
            choosing = true
        } label: {
            Label(String(localized: "Import a Markdown or AsciiDoc copy", bundle: .module), systemImage: "doc.badge.plus")
        }
        .disabled(reading)
        .accessibilityIdentifier("managed.creation.import-file")
        .fileImporter(isPresented: $choosing, allowedContentTypes: ManagedNotebookTextTransfer.extensions.compactMap {
            UTType(filenameExtension: $0, conformingTo: .plainText)
        }) { result in
            guard case .success(let selection) = result else { return }
            reading = true
            Task {
                defer { reading = false }
                do {
                    let value = try await Task.detached { try ManagedNotebookTextTransfer.readSelection(selection) }.value
                    receive(value)
                } catch { failed = true }
            }
        }
        .alert(String(localized: "Choose a UTF-8 Markdown or AsciiDoc file up to 64 KiB.", bundle: .module),
               isPresented: $failed) {}
    }
}

@MainActor
struct ManagedNotebookTextExport: View {
    let transfer: ManagedNotebookTextTransfer
    @State private var choosing = false
    @State private var failed = false

    var body: some View {
        Button {
            choosing = true
        } label: {
            Label(String(localized: "Export text file copy", bundle: .module), systemImage: "square.and.arrow.up")
        }
        .accessibilityIdentifier("managed.editor.export-text-file")
        .fileExporter(isPresented: $choosing, document: ManagedNotebookTextFile(transfer),
                      contentType: UTType(filenameExtension: (transfer.name as NSString).pathExtension,
                                          conformingTo: .plainText) ?? .plainText,
                      defaultFilename: transfer.name) { result in
            if case .failure(let error) = result, (error as NSError).code != NSUserCancelledError { failed = true }
        }
        .alert(String(localized: "The text file copy could not be exported.", bundle: .module), isPresented: $failed) {}
    }
}
