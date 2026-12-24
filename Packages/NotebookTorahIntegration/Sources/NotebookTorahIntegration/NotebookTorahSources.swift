import Foundation
import NotebookKit
import TorahInspectorCore
import TorahInspectorUI

/// Installs the library on the device and Sefaria in the app's one Torah host, and again when another library folder
/// is connected. It keeps the owner, whose closures hold it weakly.
@MainActor
public final class NotebookTorahSources {
    private let host: NotebookWorkspaceTorahHost
    private let authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion?
    private let makeAI: NotebookWorkspaceTorahRuntime.MakeAI
    private(set) var owner: NotebookSharedTorahSourceOwner

    public init(host: NotebookWorkspaceTorahHost,
                authorizeInsertion: NotebookWorkspaceTorahRuntime.AuthorizeInsertion? = nil,
                makeAI: @escaping NotebookWorkspaceTorahRuntime.MakeAI = { _ in nil }) throws {
        self.host = host
        self.authorizeInsertion = authorizeInsertion
        self.makeAI = makeAI
        owner = try NotebookSharedTorahSourceOwner()
        install()
    }

    public var settingsContribution: NotebookSettingsContribution {
        NotebookSettingsContribution(id: "notebook.torah.library",
            title: String(localized: "Maayanot Library", bundle: .module), systemImage: "books.vertical") { [self] dismiss in
                NotebookTorahLibrarySettings(sources: self, onDone: { dismiss() })
            }
    }

    #if os(macOS)
    func connect(_ folder: URL) throws {
        try NotebookTorahCorpus.connect(folder)
        let replacement = try NotebookSharedTorahSourceOwner()
        owner.invalidate()
        owner = replacement
        install()
    }
    #endif

    private func install() {
        host.install(owner.runtime(authorizeInsertion: authorizeInsertion, makeAI: makeAI,
                                   onLibraryAppMissing: { [weak host] in host?.libraryAppIsMissing() }))
    }
}
