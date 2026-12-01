#if canImport(SwiftUI)
import Foundation
import ImageIO
import SwiftUI
import UniformTypeIdentifiers

/// Uses only the mounted workspace owner's typed asset operations. Local
/// selection stays private and uploads require a separate consent action.
@MainActor
public struct ManagedNotebookAssetPicker: View {
    public typealias List = @Sendable (String, String?) async throws -> ManagedNotebookAssetPage
    public typealias Attach = @Sendable (ManagedNotebookAssetUpload) async throws -> ManagedNotebookAssetReference
    public typealias Read = @Sendable (ManagedNotebookAssetReference) async throws -> Data

    private struct Selection: Sendable {
        let url: URL
        let version: String
        let mutationID: UUID

        var name: String { url.lastPathComponent }
        var mime: String {
            UTType(filenameExtension: url.pathExtension)?.preferredMIMEType?.lowercased() ?? "application/octet-stream"
        }
    }

    private let objectID: String
    private let nativeVersion: String
    private let canAttach: Bool
    private let list: List
    private let attach: Attach
    private let read: Read

    @Environment(\.locale) private var locale
    @State private var showPicker = false
    @State private var showConsent = false
    @State private var pending: Selection?
    @State private var assets: [ManagedNotebookAssetReference] = []
    @State private var cursor: String?
    @State private var opened: ManagedNotebookAssetReference?
    @State private var preview: CGImage?
    @State private var work: Task<Void, Never>?
    @State private var operation: UUID?
    @State private var status: String?

    public init(objectID: String, nativeVersion: String, canAttach: Bool,
                list: @escaping List, attach: @escaping Attach, read: @escaping Read) {
        self.objectID = objectID
        self.nativeVersion = nativeVersion
        self.canAttach = canAttach
        self.list = list
        self.attach = attach
        self.read = read
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text(localized("Attachments", "קבצים מצורפים")).font(.headline)
                Spacer()
                Button { load(reset: true) } label: {
                    Label(localized("Refresh attachments", "רענון קבצים מצורפים"), systemImage: "arrow.clockwise").labelStyle(.iconOnly)
                }
                .disabled(operation != nil)
                if canAttach {
                    Button {
                        showPicker = true
                    } label: {
                        Label(localized("Attach file", "צירוף קובץ"), systemImage: "paperclip")
                    }
                    .disabled(operation != nil || pending != nil)
                }
            }
            if let status { Text(status).font(.footnote).foregroundStyle(.secondary) }
            if let pending {
                HStack {
                    Text(pending.name).lineLimit(2)
                    Spacer()
                    Button(localized("Retry attachment", "ניסיון חוזר לצירוף הקובץ")) { showConsent = true }
                        .disabled(!canAttach || operation != nil)
                    Button(localized("Dismiss", "סגירה"), role: .cancel) { self.pending = nil }
                        .disabled(operation != nil)
                }
            }
            ForEach(assets) { asset in
                Button { open(asset) } label: {
                    Label(asset.name, systemImage: "doc")
                }
                .disabled(operation != nil)
            }
            if cursor != nil {
                Button(localized("More attachments", "קבצים מצורפים נוספים")) { load(reset: false) }
                    .disabled(operation != nil)
            }
            if let opened {
                Text(opened.name).font(.subheadline)
                if let preview {
                    Image(decorative: preview, scale: 1)
                        .resizable().scaledToFit().frame(maxHeight: 220)
                        .accessibilityHidden(false)
                        .accessibilityLabel(Text(opened.name))
                }
            }
            if operation != nil { ProgressView().controlSize(.small) }
        }
        .task(id: objectID) {
            clear()
            load(reset: true)
        }
        .onDisappear { clear() }
        .fileImporter(isPresented: $showPicker, allowedContentTypes: [.data], allowsMultipleSelection: false) { result in
            switch result {
            case .success(let urls):
                guard let url = urls.first, canAttach else { return }
                pending = .init(url: url, version: nativeVersion, mutationID: UUID())
                showConsent = true
            case .failure:
                status = localized("The selected file could not be opened.", "לא ניתן היה לפתוח את הקובץ שנבחר.")
            }
        }
        .confirmationDialog(localized("Attach to the managed document?", "לצרף את הקובץ למסמך המנוהל?"), isPresented: $showConsent, titleVisibility: .visible) {
            Button(localized("Attach", "צירוף")) {
                if let pending, canAttach { upload(pending) }
            }
            Button(localized("Cancel", "ביטול"), role: .cancel) { pending = nil }
        } message: {
            Text(localized("The storage server can read this attachment. Files up to 4 MiB are supported.", "שרת האחסון יכול לקרוא את הקובץ המצורף. ניתן לצרף קבצים בגודל של עד 4 מביבייט."))
        }
    }

    private func localized(_ english: String, _ hebrew: String) -> String {
        locale.language.languageCode?.identifier == "he" ? hebrew : english
    }

    private func clear() {
        work?.cancel()
        work = nil
        operation = nil
        pending = nil
        assets = []
        cursor = nil
        opened = nil
        preview = nil
        status = nil
    }

    private func begin(_ perform: @escaping @MainActor (UUID) async -> Void) {
        guard operation == nil else { return }
        let token = UUID()
        operation = token
        status = nil
        work = Task { @MainActor in
            await perform(token)
            guard operation == token else { return }
            work = nil
            operation = nil
        }
    }

    private func load(reset: Bool) {
        let after = reset ? nil : cursor
        begin { token in
            do {
                let page = try await list(objectID, after)
                try page.validate(objectID: objectID, after: after)
                guard operation == token, !Task.isCancelled else { return }
                assets = (reset ? [] : assets) + page.assets
                cursor = page.nextCursor
            } catch {
                guard operation == token, !Task.isCancelled else { return }
                status = localized("Attachments could not be loaded.", "לא ניתן היה לטעון את הקבצים המצורפים.")
            }
        }
    }

    private func upload(_ selected: Selection) {
        begin { token in
            let scoped = selected.url.startAccessingSecurityScopedResource()
            defer { if scoped { selected.url.stopAccessingSecurityScopedResource() } }
            if let size = try? selected.url.resourceValues(forKeys: [.fileSizeKey]).fileSize,
               Int64(size) > ManagedNotebookAssetUpload.maximumBytes {
                pending = nil
                status = localized("The selected file exceeds 4 MiB.", "גודל הקובץ שנבחר עולה על 4 מביבייט.")
                return
            }
            do {
                let request = ManagedNotebookAssetUpload(objectID: objectID, ifVersion: selected.version,
                    mutationID: selected.mutationID, fileURL: selected.url, name: selected.name,
                    mime: selected.mime, consent: true)
                let asset = try await attach(request)
                try asset.validate(objectID: objectID)
                guard operation == token, !Task.isCancelled else { return }
                pending = nil
                status = localized("Attachment verified.", "הקובץ המצורף אומת.")
                // Preserve the keyset cursor. If the receipt belongs beyond
                // the loaded range, the next page will include it naturally.
                if (cursor == nil || asset.fileID <= (cursor ?? "")) && !assets.contains(where: { $0.id == asset.id }) {
                    assets = (assets + [asset]).sorted { $0.fileID < $1.fileID }
                }
            } catch {
                guard operation == token, !Task.isCancelled else { return }
                status = localized("The attachment could not be confirmed. Refresh the list or retry this selection.", "לא ניתן היה לאמת את הצירוף. אפשר לרענן את הרשימה או לנסות לצרף שוב את הקובץ.")
            }
        }
    }

    private func open(_ asset: ManagedNotebookAssetReference) {
        opened = nil
        preview = nil
        begin { token in
            do {
                let bytes = try await read(asset)
                try asset.validate(bytes: bytes, objectID: objectID)
                guard operation == token, !Task.isCancelled else { return }
                opened = asset
                if asset.mime.hasPrefix("image/") { preview = Self.thumbnail(bytes) }
                if preview == nil { status = localized("Attachment contents verified.", "תוכן הקובץ המצורף אומת.") }
            } catch {
                guard operation == token, !Task.isCancelled else { return }
                status = localized("The attachment contents could not be verified.", "לא ניתן היה לאמת את תוכן הקובץ המצורף.")
            }
        }
    }

    private static func thumbnail(_ data: Data) -> CGImage? {
        guard let source = CGImageSourceCreateWithData(data as CFData, nil),
              let props = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let width = props[kCGImagePropertyPixelWidth] as? Int,
              let height = props[kCGImagePropertyPixelHeight] as? Int,
              (1...8192).contains(width), (1...8192).contains(height),
              width * height <= 24_000_000 else { return nil }
        let options: [CFString: Any] = [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 1024
        ]
        return CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary)
    }
}
#endif
