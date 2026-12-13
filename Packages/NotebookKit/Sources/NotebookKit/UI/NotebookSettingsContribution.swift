import SwiftUI

/// A settings surface supplied by the app, using its existing owners and stores.
/// IDs must be stable and unique within a scene. Opening settings does not
/// capture a note, an editor selection, or a document capability.
@MainActor
public struct NotebookSettingsContribution: Identifiable {
    public nonisolated let id: String
    public let title: String
    public let systemImage: String
    private let makeContent: @MainActor (DismissAction) -> AnyView

    public init<Content: View>(
        id: String,
        title: String,
        systemImage: String,
        @ViewBuilder content: @escaping @MainActor (DismissAction) -> Content
    ) {
        self.id = id
        self.title = title
        self.systemImage = systemImage
        makeContent = { dismiss in AnyView(content(dismiss)) }
    }

    fileprivate func content(dismiss: DismissAction) -> AnyView {
        makeContent(dismiss)
    }
}

private struct NotebookSettingsContributionsKey: EnvironmentKey {
    static let defaultValue: [NotebookSettingsContribution] = []
}

extension EnvironmentValues {
    var notebookSettingsContributions: [NotebookSettingsContribution] {
        get { self[NotebookSettingsContributionsKey.self] }
        set { self[NotebookSettingsContributionsKey.self] = newValue }
    }
}

private struct NotebookSettingsPresentation: Identifiable {
    let id: String
}

/// Rows within the original settings form. The presented state keeps only the
/// row identity, so moving or replacing a contribution cannot retain its old view.
@MainActor
struct NotebookSettingsContributionRows: View {
    @Environment(\.notebookSettingsContributions) private var contributions
    @State private var presented: NotebookSettingsPresentation?

    var body: some View {
        Group {
            if !contributions.isEmpty {
                Section {
                    ForEach(contributions) { contribution in
                        Button {
                            presented = NotebookSettingsPresentation(id: contribution.id)
                        } label: {
                            Label(contribution.title, systemImage: contribution.systemImage)
                        }
                        .accessibilityIdentifier("notebook-settings-contribution-\(contribution.id)")
                    }
                }
            }
        }
        .sheet(item: $presented) { selection in
            NotebookSettingsContributionContent(id: selection.id)
        }
        .onChange(of: contributions.map(\.id), initial: true) { _, ids in
            if let presented, !ids.contains(presented.id) {
                self.presented = nil
            }
        }
    }
}

/// Resolve the current contribution in the presented environment. A removed
/// contribution renders no stale content while its presentation is dismissed.
@MainActor
private struct NotebookSettingsContributionContent: View {
    let id: String
    @Environment(\.notebookSettingsContributions) private var contributions
    @Environment(\.dismiss) private var dismiss

    @ViewBuilder
    var body: some View {
        if let contribution = contributions.first(where: { $0.id == id }) {
            contribution.content(dismiss: dismiss)
        }
    }
}
