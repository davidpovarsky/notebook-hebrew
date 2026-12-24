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

/// Rows within the original settings form.
@MainActor
struct NotebookSettingsContributionRows: View {
    @Environment(\.notebookSettingsContributions) private var contributions

    var body: some View {
        if !contributions.isEmpty {
            Section {
                ForEach(contributions) { NotebookSettingsContributionRow(contribution: $0) }
            }
        }
    }
}

/// Each row has a sheet of its own: a form gives a modifier on a section to every row in it, so with one sheet for all,
/// two rows present it at once and iOS closes it as it opens. A removed contribution takes its row and sheet along.
@MainActor
private struct NotebookSettingsContributionRow: View {
    let contribution: NotebookSettingsContribution
    @State private var isPresented = false

    var body: some View {
        Button {
            isPresented = true
        } label: {
            Label(contribution.title, systemImage: contribution.systemImage)
        }
        .accessibilityIdentifier("notebook-settings-contribution-\(contribution.id)")
        .sheet(isPresented: $isPresented) {
            NotebookSettingsContributionContent(id: contribution.id)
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
