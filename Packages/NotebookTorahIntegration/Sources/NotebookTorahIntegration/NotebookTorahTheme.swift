import NotebookKit
import SwiftUI
import TorahInspectorUI

@MainActor
public extension TorahInspectorConfiguration {
    /// The inspector with Notebook's own look; the tools are the kit's default ones.
    static let notebook = TorahInspectorConfiguration(theme: .notebook)
}

@MainActor
public extension TorahInspectorTheme {
    /// Notebook's colours, type, cards, buttons and fields, all from `NotebookPanelStyle`.
    static let notebook = TorahInspectorTheme(
        primaryText: NotebookPanelStyle.text,
        secondaryText: NotebookPanelStyle.textSecondary,
        accent: NotebookPanelStyle.accent,
        background: NotebookPanelStyle.background,
        elevatedSurface: NotebookPanelStyle.cardFill,
        divider: NotebookPanelStyle.separator,
        components: NotebookTorahComponents.all
    ) { value, role in
        NotebookTorahComponents.text(value, role: role)
    }
}

/// How each part of the inspector is drawn with the original's components.
@MainActor
enum NotebookTorahComponents {
    static var all: TorahInspectorComponents {
        var components = TorahInspectorComponents(
            text: { text($0) },
            icon: { icon($0) },
            button: { AnyView(NotebookTorahButton(context: $0)) },
            container: { container($0) },
            searchField: { AnyView(NotebookTorahSearchField(context: $0)) },
            date: { NotebookPanelStyle.date($0) },
            rowSpacing: NotebookPanelStyle.cardSpacing,
            // The side margins of the Format panel and of Customize Folder.
            contentInsets: EdgeInsets(top: 14, leading: 20, bottom: 20, trailing: 20)
        )
        // On iPhone and iPad the kit's own tabs already are the original's segmented picker, with the right margins in
        // each place. The Mac would write the picker's title beside it, which the original hides.
        #if os(macOS)
        components.toolTabs = { AnyView(NotebookTorahTabs(context: $0)) }
        #endif
        return components
    }

    // MARK: Text

    static func text(_ context: TorahInspectorTextContext) -> AnyView {
        switch context.style {
        case .sourceBody, .expandedSource, .commentary:
            // Sources are for reading, so they are set as the notes beside them, in the page's quieter text colour.
            let isPrimary = context.color == NotebookPanelStyle.text
            return AnyView(NotebookPageText(context.value, color: isPrimary ? NotebookPanelStyle.textBody : context.color))
        default:
            return AnyView(Text(context.value).font(font(for: context.style)).foregroundStyle(context.color))
        }
    }

    /// Without a colour: the kit sets it around the text where it asks for a role alone.
    static func text(_ value: String, role: TorahInspectorTextRole) -> AnyView {
        switch role {
        case .sourceBody: AnyView(NotebookPageText(value))
        case .heading: AnyView(Text(value).font(font(for: .heading)))
        case .caption: AnyView(Text(value).font(font(for: .caption)))
        case .body, .button: AnyView(Text(value).font(font(for: .body)))
        }
    }

    /// Nil takes the font around the text: a button's, or that of a `ContentUnavailableView`.
    static func font(for style: TorahInspectorTextStyle) -> Font? {
        switch style {
        case .navigationTitle: NotebookPanelStyle.barTitle
        case .panelTitle: NotebookPanelStyle.panelTitle
        case .heading: .headline
        case .rowTitle: NotebookPanelStyle.detail.weight(.semibold)
        case .body: .body
        case .message: NotebookPanelStyle.detail
        case .notice: .footnote
        // Under a card's name the original has one size, `caption`.
        case .caption, .footnote: .caption
        case .captionStrong, .footnoteStrong: .caption.weight(.semibold)
        default: nil
        }
    }

    // MARK: Icons

    /// Only where the original has a symbol of its own for the same thing; the kit's others are SF Symbols already.
    static func symbol(for icon: TorahInspectorIcon) -> String? {
        switch icon {
        case .add: "plus"
        // The folder's arrow on the home screen: towards the text's end, and down once unfolded.
        case .expand: "chevron.forward"
        case .collapse: "chevron.down"
        case .warning: "exclamationmark.triangle"
        // A note is a document in Notebook (`FileKind`), not a sheet of its own kind.
        case .document(let document) where document.iconName == nil: "doc.text"
        default: nil
        }
    }

    static func icon(_ icon: TorahInspectorIcon) -> AnyView? {
        guard let symbol = symbol(for: icon) else { return nil }
        switch icon {
        case .expand, .collapse:
            return AnyView(Image(systemName: symbol).font(.footnote.weight(.semibold)))
        default:
            return AnyView(Image(systemName: symbol))
        }
    }

    // MARK: Containers

    static func container(_ context: TorahInspectorContainerContext) -> AnyView {
        switch context.kind {
        case .topic:
            return AnyView(context.content.notebookChip())
        case .source where context.isNested:
            // A row of its group's card. An open one is not tinted: the original shows that by the arrow alone.
            return AnyView(VStack(alignment: .leading, spacing: NotebookPanelStyle.cardSpacing) {
                Divider()
                context.content
            })
        case .note:
            // The kit stacks notes without a gap, so each brings its half.
            return AnyView(context.content.notebookCard().padding(.vertical, NotebookPanelStyle.cardSpacing / 2))
        default:
            return AnyView(context.content.notebookCard())
        }
    }
}

/// The original's buttons in a page: prominent as Restore in Version History, else borderless as Retry Download. Its
/// glass buttons are for bars and floating controls.
private struct NotebookTorahButton: View {
    let context: TorahInspectorButtonContext

    var body: some View {
        switch context.prominence {
        case .primary:
            button
                .buttonStyle(.borderedProminent)
                #if os(iOS)
                .controlSize(.large)
                #endif
        case .secondary:
            button.buttonStyle(.borderless)
        }
    }

    private var button: some View {
        Button(action: context.action) {
            if let icon = context.icon, let symbol = NotebookTorahComponents.symbol(for: icon) {
                Label(context.title, systemImage: symbol)
            } else {
                Text(context.title)
            }
        }
    }
}

#if os(macOS)
/// The segmented picker of Customize Folder.
private struct NotebookTorahTabs: View {
    let context: TorahInspectorToolTabsContext

    var body: some View {
        // The kit names the control for VoiceOver.
        Picker("", selection: context.selection) {
            ForEach(context.items) { Text($0.title).tag($0.id) }
        }
        .pickerStyle(.segmented)
        .labelsHidden()
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
    }
}
#endif

/// Fork-only, drawn as the original's two search fields that stand in a panel. Neither can be used itself: the one on
/// top of a to-do's date sheet and the one in the Mac's glass menu are parts of those views. `.searchable` needs a
/// toolbar, which the kit keeps, and Customize Folder's `NSSearchField` doesn't send the kit's `onSubmit`.
private struct NotebookTorahSearchField: View {
    let context: TorahInspectorSearchFieldContext

    #if os(macOS)
    private static let spacing: CGFloat = 7
    private static let padding: CGFloat = 10
    private static let height: CGFloat = 32
    private static let shape = AnyShape(RoundedRectangle(cornerRadius: 8, style: .continuous))
    #else
    private static let spacing: CGFloat = 8
    private static let padding: CGFloat = 14
    private static let height: CGFloat = 44
    private static let shape = AnyShape(Capsule())
    #endif

    var body: some View {
        HStack(spacing: Self.spacing) {
            Image(systemName: "magnifyingglass")
                .foregroundStyle(.secondary)
                .accessibilityHidden(true)
            TextField(context.placeholder, text: context.text)
                .textFieldStyle(.plain)
                .autocorrectionDisabled()
                #if os(iOS)
                .submitLabel(.search)
                #endif
                .accessibilityIdentifier(context.accessibilityIdentifier)
        }
        .font(.body)
        .padding(.horizontal, Self.padding)
        .frame(minHeight: Self.height)
        .background(NotebookPanelStyle.searchFill, in: Self.shape)
    }
}
