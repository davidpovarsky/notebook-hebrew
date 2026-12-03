#if os(iOS)
import SwiftUI
import CoreTransferable
import UIKit

// The iPhone's and the iPad's menus are the system's own, built from the same entries as the Mac's glass ones, with a
// symbol beside each entry: touched and held on a row, and from the bars' buttons such as ⋯ and Attach. A finger slides
// over them from entry to entry and picks the one it lets go on, and the system lifts a row and blurs the app, as in
// Files and Notes.

/// A button that opens its menu, as the bars' ⋯ and Attach do: the system's, with the entries the Mac shows in glass.
/// Touched and held, a finger can slide down to an entry and let go on it.
struct AppMenuButton<Label: View>: View {
    @MenuContent var entries: () -> [MenuEntry]
    @ViewBuilder var label: Label

    var body: some View {
        Menu { SystemMenuItems(make: entries) } label: { label }
    }
}

/// The same menu laid over a view in a list's section header, such as a location's name, and opened with a tap or by
/// touching and holding it. SwiftUI's `Menu` and `.contextMenu` there open with a tap at most: the header takes the touch
/// and hold first and does nothing with it, so it has to be a UIKit button, whose own menu gets the touch first.
struct HeaderMenuButton: UIViewRepresentable {
    /// What VoiceOver reads for it, as the view under it is hidden from VoiceOver.
    let label: String
    @MenuContent var entries: () -> [MenuEntry]

    func makeUIView(context: Context) -> UIButton {
        let button = UIButton(type: .custom)
        button.showsMenuAsPrimaryAction = true
        return button
    }

    func updateUIView(_ button: UIButton, context: Context) {
        button.accessibilityLabel = label
        let entries = entries
        // Made when it opens, so it says what is true then, such as whether the folder is a favourite.
        button.menu = UIMenu(children: [UIDeferredMenuElement.uncached { [weak button] done in
            done(MainActor.assumeIsolated { SystemMenuElements.elements(of: entries(), from: button) })
        }])
    }
}

/// Entries as UIKit's menus take them, laid out as `SystemMenuItems` lays them out for SwiftUI's.
@MainActor
enum SystemMenuElements {
    static func elements(of entries: [MenuEntry], from source: UIView?) -> [UIMenuElement] {
        SystemMenuItems.groups(of: MenuEntry.tidy(entries)).map { group in
            UIMenu(title: group.title ?? "", options: .displayInline, children: group.entries.compactMap { element($0, from: source) })
        }
    }

    private static func element(_ entry: MenuEntry, from source: UIView?) -> UIMenuElement? {
        let image = SystemMenuItems.image(of: entry.icon)
        var attributes: UIMenuElement.Attributes = entry.isEnabled ? [] : .disabled
        if entry.isDestructive { attributes.insert(.destructive) }
        switch entry.kind {
        case .action(let action):
            let shares = entry.shares
            return UIAction(title: entry.title, subtitle: entry.value, image: image, attributes: attributes, state: entry.isChecked ? .on : .off) { _ in
                MainActor.assumeIsolated { shares.isEmpty ? action() : share(shares, from: source) }
            }
        case .submenu(let make):
            if let instead = entry.insteadOfSubmenu {
                return UIAction(title: entry.title, subtitle: entry.value, image: image, attributes: attributes) { _ in
                    MainActor.assumeIsolated { instead() }
                }
            }
            guard entry.isEnabled else { return UIAction(title: entry.title, subtitle: entry.value, image: image, attributes: attributes) { _ in } }
            return UIMenu(title: entry.title, subtitle: entry.value, image: image, children: [UIDeferredMenuElement.uncached { done in
                done(MainActor.assumeIsolated { elements(of: make(), from: source) })
            }])
        case .divider, .title:
            return nil
        }
    }

    /// The share sheet, coming from where the menu was, as SwiftUI's `ShareLink` brings it up.
    private static func share(_ urls: [URL], from source: UIView?) {
        guard let source, let presenter = source.window?.rootViewController?.topmostPresented else { return }
        let sheet = UIActivityViewController(activityItems: urls, applicationActivities: nil)
        sheet.popoverPresentationController?.sourceView = source
        sheet.popoverPresentationController?.sourceRect = source.bounds
        presenter.present(sheet, animated: true)
    }
}

extension MenuEntry {
    /// Share, which the system's menus hand to the share sheet themselves, coming from where the menu was.
    static func share(_ urls: [URL]) -> MenuEntry {
        MenuEntry(String(localized: "Share", bundle: .module), "square.and.arrow.up") {}.with { $0.shares = urls }
    }
}

// MARK: - Context menus

extension View {
    /// The view's menu, touched and held or clicked with the pointer's other button: the system's own, with the same
    /// entries and symbols as the Mac's in glass. The system lifts the view out over the blurred app, lets the finger
    /// slide to an entry and pick it, or drag the view away. `cornerRadius` rounds the lifted view where it isn't a
    /// list's row, as its own corners are.
    @ViewBuilder
    func appContextMenu(cornerRadius: CGFloat? = nil, @MenuContent _ entries: @escaping () -> [MenuEntry]) -> some View {
        if let cornerRadius {
            contentShape(.contextMenuPreview, RoundedRectangle(cornerRadius: cornerRadius, style: .continuous))
                .contextMenu { SystemMenuItems(make: entries) }
        } else {
            contextMenu { SystemMenuItems(make: entries) }
        }
    }

    /// The same, lifting `preview` out in the view's place.
    func appContextMenu<Preview: View>(@MenuContent _ entries: @escaping () -> [MenuEntry],
                                         @ViewBuilder preview: () -> Preview) -> some View {
        contextMenu { SystemMenuItems(make: entries) } preview: { preview() }
    }
}

/// A menu and optional file drag on the existing list cell, keeping SwiftUI navigation,
/// selection and swipe handling. Hosting the row again would lose its navigation environment.
struct ListRowContextMenu: UIViewRepresentable {
    let makePreview: UIContextMenuContentPreviewProvider
    let onPreviewCommit: () -> Void
    var dragURL: URL? = nil
    @MenuContent var entries: () -> [MenuEntry]

    func makeUIView(context: Context) -> ListRowMenuAnchor { ListRowMenuAnchor() }

    func updateUIView(_ view: ListRowMenuAnchor, context: Context) {
        view.menu.entries = entries
        view.menu.makePreview = makePreview
        view.menu.onPreviewCommit = onPreviewCommit
        view.menu.dragURL = dragURL
        view.attachToRow()
    }

    static func dismantleUIView(_ view: ListRowMenuAnchor, coordinator: ()) { view.detach() }
}

/// The background finds its cell without covering the row or intercepting any touches.
/// Only these interactions belong to us; never remove the list's own interactions.
@MainActor
final class ListRowMenuAnchor: UIView {
    let menu = ViewMenu()
    private lazy var interaction = UIContextMenuInteraction(delegate: menu)
    private var dragInteraction: UIDragInteraction?

    init() {
        super.init(frame: .zero)
        isUserInteractionEnabled = false
        isAccessibilityElement = false
        backgroundColor = .clear
    }

    required init?(coder: NSCoder) { fatalError() }

    override func didMoveToSuperview() {
        super.didMoveToSuperview()
        attachToRow()
    }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        attachToRow()
    }

    override func layoutSubviews() {
        super.layoutSubviews()
        attachToRow()
    }

    func attachToRow() {
        guard window != nil else { detach(); return }
        var ancestor = superview
        while let view = ancestor {
            let row: UIView?
            if let cell = view as? UICollectionViewCell {
                row = cell.contentView
            } else if let cell = view as? UITableViewCell {
                row = cell.contentView
            } else {
                row = nil
            }
            if let row {
                if interaction.view !== row {
                    detach()
                    row.addInteraction(interaction)
                }
                // Co-located native interactions let UIKit coordinate menu selection and dragging.
                if menu.dragURL != nil {
                    let drag = dragInteraction ?? UIDragInteraction(delegate: menu)
                    if dragInteraction == nil {
                        // Let the row's long-press menu activate before lifting a file.
                        if #available(iOS 27.0, *) { drag.liftBehavior = .extended }
                        // Let another recognized gesture cancel the file lift instead of failing.
                        drag.allowsSimultaneousRecognitionDuringLift = true
                        drag.isEnabled = true
                        dragInteraction = drag
                    }
                    if drag.view !== row {
                        drag.view?.removeInteraction(drag)
                        row.addInteraction(drag)
                    }
                } else if let drag = dragInteraction {
                    drag.view?.removeInteraction(drag)
                }
                return
            }
            ancestor = view.superview
        }
        detach()
    }

    func detach() {
        interaction.view?.removeInteraction(interaction)
        if let drag = dragInteraction { drag.view?.removeInteraction(drag) }
    }
}

/// A view in a list's row next to others with menus of their own, such as one of Recent's cards. A list lifts its whole
/// row for a menu touched and held anywhere in it (`appContextMenu`), so every card would come out for the one held.
/// Hosted apart from the list, the view has a menu of its own, the system's, which lifts it alone, with its own
/// corners, and leaves the others in place; SwiftUI's own menus don't open there. As big as `content` is. Out of the
/// list's reach, `content` gets neither its environment nor its navigation links: what it needs comes in as arguments,
/// and its buttons open screens through the workspace.
struct HostedWithMenu<Content: View>: UIViewControllerRepresentable {
    let cornerRadius: CGFloat
    /// The appearance of the screen around it, which the hosted view doesn't follow by itself: given by the view that
    /// shows it, which reads it, so that a switch between light and dark updates this one.
    var colorScheme: ColorScheme?
    var makePreview: UIContextMenuContentPreviewProvider? = nil
    var onPreviewCommit: (() -> Void)? = nil
    @MenuContent var entries: () -> [MenuEntry]
    @ViewBuilder var content: Content

    func makeCoordinator() -> ViewMenu { ViewMenu() }

    func makeUIViewController(context: Context) -> UIHostingController<HostedContent<Content>> {
        let host = UIHostingController(rootView: HostedContent(content: content, colorScheme: scheme(in: context)))
        host.view.backgroundColor = .clear
        // In a row, not at the screen's edges: keeping clear of the bars and the keyboard is the list's.
        host.safeAreaRegions = []
        host.view.addInteraction(UIContextMenuInteraction(delegate: context.coordinator))
        return host
    }

    func updateUIViewController(_ host: UIHostingController<HostedContent<Content>>, context: Context) {
        // Light or dark as the screen around it: left to itself, the hosted view kept the appearance it was made in when
        // the phone switched, a dark card on a light screen. Both the view's traits and SwiftUI's environment, which
        // didn't follow the traits alone.
        let scheme = scheme(in: context)
        let style: UIUserInterfaceStyle = scheme == .dark ? .dark : .light
        if host.overrideUserInterfaceStyle != style { host.overrideUserInterfaceStyle = style }
        host.rootView = HostedContent(content: content, colorScheme: scheme)
        context.coordinator.entries = entries
        context.coordinator.cornerRadius = cornerRadius
        context.coordinator.makePreview = makePreview
        context.coordinator.onPreviewCommit = onPreviewCommit
    }

    func sizeThatFits(_ proposal: ProposedViewSize, uiViewController host: UIHostingController<HostedContent<Content>>, context: Context) -> CGSize? {
        host.sizeThatFits(in: CGSize(width: proposal.width ?? .infinity, height: .infinity))
    }

    private func scheme(in context: Context) -> ColorScheme {
        colorScheme ?? context.environment.colorScheme
    }
}

/// A `HostedWithMenu`'s view, in the appearance of the screen around it.
struct HostedContent<Content: View>: View {
    let content: Content
    let colorScheme: ColorScheme

    var body: some View {
        content.environment(\.colorScheme, colorScheme)
    }
}

/// Native menus and optional row drags: actions and payloads stay tied to the file that opened the preview.
@MainActor
final class ViewMenu: NSObject, UIContextMenuInteractionDelegate, UIDragInteractionDelegate {
    var entries: () -> [MenuEntry] = { [] }
    var cornerRadius: CGFloat = 0
    var makePreview: UIContextMenuContentPreviewProvider?
    var onPreviewCommit: (() -> Void)?
    var dragURL: URL?
    private var displayedPreview: PreviewCommit?

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction,
                                configurationForMenuAtLocation location: CGPoint) -> UIContextMenuConfiguration? {
        #if DEBUG
        traceInteractions(interaction, phase: "configuration")
        #endif
        // A list can reuse its row while the menu is up. Keep both the actions and the
        // preview commit tied to the file that opened this configuration.
        let menu = UIMenu(children: SystemMenuElements.elements(of: entries(), from: interaction.view))
        return UIContextMenuConfiguration(identifier: PreviewCommit(onPreviewCommit, dragURL: dragURL), previewProvider: makePreview) { _ in menu }
    }

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction, configuration: UIContextMenuConfiguration,
                                highlightPreviewForItemWithIdentifier identifier: any NSCopying) -> UITargetedPreview? {
        preview(in: interaction)
    }

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction, configuration: UIContextMenuConfiguration,
                                dismissalPreviewForItemWithIdentifier identifier: any NSCopying) -> UITargetedPreview? {
        preview(in: interaction)
    }

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction, willPerformPreviewActionForMenuWith configuration: UIContextMenuConfiguration, animator: any UIContextMenuInteractionCommitAnimating) {
        guard let commit = (configuration.identifier as? PreviewCommit)?.action else { return }
        #if DEBUG
        traceInteractions(interaction, phase: "commit")
        #endif
        animator.addCompletion { MainActor.assumeIsolated { commit() } }
    }

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction, willDisplayMenuFor configuration: UIContextMenuConfiguration,
                                animator: (any UIContextMenuInteractionAnimating)?) {
        // A displayed preview keeps its original drag payload even if its cell is reused.
        // A configuration cancelled before display must not leave a stale payload behind.
        displayedPreview = configuration.identifier as? PreviewCommit
        #if DEBUG
        traceInteractions(interaction, phase: "will-display")
        #endif
    }

    func contextMenuInteraction(_ interaction: UIContextMenuInteraction, willEndFor configuration: UIContextMenuConfiguration,
                                animator: (any UIContextMenuInteractionAnimating)?) {
        #if DEBUG
        traceInteractions(interaction, phase: "will-end")
        #endif
        guard let ended = configuration.identifier as? PreviewCommit else { return }
        let clear: @MainActor () -> Void = { [weak self] in
            if self?.displayedPreview === ended { self?.displayedPreview = nil }
        }
        if let animator {
            animator.addCompletion { MainActor.assumeIsolated { clear() } }
        } else {
            clear()
        }
    }

    func dragInteraction(_ interaction: UIDragInteraction, itemsForBeginning session: any UIDragSession) -> [UIDragItem] {
        let items = dragItems()
        #if DEBUG
        traceDrag(interaction, phase: "items-for-begin", count: items.count)
        #endif
        return items
    }

    func dragInteraction(_ interaction: UIDragInteraction, itemsForAddingTo session: any UIDragSession,
                         withTouchAt point: CGPoint) -> [UIDragItem] {
        dragItems(excluding: session.items)
    }

    private func dragItems(excluding existing: [UIDragItem] = []) -> [UIDragItem] {
        // Preserve a captured nil, too: a reused row must not make a non-draggable preview draggable.
        let url = if let displayedPreview { displayedPreview.dragURL } else { dragURL }
        guard let url, !existing.contains(where: { ($0.localObject as? URL) == url }) else { return [] }
        let provider = NSItemProvider()
        // Use the same URL Transferable representation as SwiftUI's draggable/dropDestination.
        provider.register(url)
        let item = UIDragItem(itemProvider: provider)
        item.localObject = url
        return [item]
    }

    #if DEBUG
    func dragInteraction(_ interaction: UIDragInteraction, sessionWillBegin session: any UIDragSession) {
        traceDrag(interaction, phase: "session-will-begin", count: session.items.count)
    }

    func dragInteraction(_ interaction: UIDragInteraction, session: any UIDragSession, didEndWith operation: UIDropOperation) {
        traceDrag(interaction, phase: "session-ended operation=\(operation.rawValue)", count: session.items.count)
    }

    private func traceDrag(_ interaction: UIDragInteraction, phase: String, count: Int) {
        guard let file = UserDefaults.standard.string(forKey: "debugCommandFile"), !file.isEmpty else { return }
        func identity(_ object: AnyObject) -> String {
            "\(String(describing: type(of: object)).prefix(180))@\(Unmanaged.passUnretained(object).toOpaque())"
        }
        DebugRemote.log("NATIVE_MENU_DRAG \(phase) time=\(Date().timeIntervalSince1970) interaction=\(identity(interaction)) source=\(interaction.view.map { identity($0) } ?? "none") items=\(count) previewDisplayed=\(displayedPreview != nil)")
    }

    /// Inspect only public interaction state in an explicitly requested debug session.
    /// No labels, note contents or paths; no gesture state or configuration is changed.
    private func traceInteractions(_ interaction: UIContextMenuInteraction, phase: String) {
        guard let file = UserDefaults.standard.string(forKey: "debugCommandFile"), !file.isEmpty,
              let source = interaction.view else { return }
        func identity(_ object: AnyObject) -> String {
            "\(String(describing: type(of: object)).prefix(180))@\(Unmanaged.passUnretained(object).toOpaque())"
        }
        var ancestors: [UIView] = []
        var parent = source.superview
        while let view = parent, ancestors.count < 24 {
            ancestors.append(view)
            parent = view.superview
        }
        let row = ancestors.first { $0 is UICollectionViewCell || $0 is UITableViewCell } ?? source
        var pending = [row]
        var descendants: [UIView] = []
        while descendants.count < 128, let view = pending.popLast() {
            descendants.append(view)
            pending.append(contentsOf: view.subviews)
        }
        var seen = Set<ObjectIdentifier>()
        var lines = ["NATIVE_MENU_TRACE \(phase) time=\(Date().timeIntervalSince1970) source=\(identity(source)) row=\(identity(row))"]
        for view in descendants + ancestors where seen.insert(ObjectIdentifier(view)).inserted {
            let interactions = view.interactions.compactMap { item -> String? in
                if let drag = item as? UIDragInteraction {
                    let lift: String
                    if #available(iOS 27.0, *) {
                        lift = String(drag.liftBehavior.rawValue)
                    } else {
                        lift = "unavailable"
                    }
                    return "drag=\(identity(drag)) enabled=\(drag.isEnabled) lift=\(lift) simultaneous=\(drag.allowsSimultaneousRecognitionDuringLift) delegate=\(drag.delegate.map { identity($0) } ?? "none")"
                }
                if let menu = item as? UIContextMenuInteraction {
                    return "menu=\(identity(menu)) appearance=\(menu.menuAppearance.rawValue) delegate=\(menu.delegate.map { identity($0) } ?? "none")"
                }
                return nil
            }
            guard !interactions.isEmpty || view === source || view === row else { continue }
            let frame = view.convert(view.bounds, to: view.window)
            let gestures = (view.gestureRecognizers ?? []).map {
                "\(identity($0)) enabled=\($0.isEnabled) state=\($0.state.rawValue) touches=\($0.numberOfTouches)"
            }
            lines.append("owner=\(identity(view)) parent=\(view.superview.map { identity($0) } ?? "none") frame=\(frame) \(interactions.joined(separator: " | "))")
            lines.append("gestures=\(gestures.joined(separator: " | "))")
        }
        lines.append("NATIVE_MENU_TRACE_END descendants=\(descendants.count) ancestors=\(ancestors.count) bounded=\(!pending.isEmpty)")
        DebugRemote.log(lines.joined(separator: "\n"))
    }
    #endif

    private final class PreviewCommit: NSObject, NSCopying {
        let action: (() -> Void)?
        let dragURL: URL?
        init(_ action: (() -> Void)?, dragURL: URL?) {
            self.action = action
            self.dragURL = dragURL
        }
        func copy(with zone: NSZone? = nil) -> Any { self }
    }

    private func preview(in interaction: UIContextMenuInteraction) -> UITargetedPreview? {
        guard let view = interaction.view, view.window != nil else { return nil }
        let parameters = UIPreviewParameters()
        parameters.visiblePath = UIBezierPath(roundedRect: view.bounds, cornerRadius: cornerRadius)
        parameters.backgroundColor = .clear
        return UITargetedPreview(view: view, parameters: parameters)
    }
}

/// Entries as the system's menus show them: the groups between lines as sections, a section's name over its group, a
/// submenu as a menu in the menu. Made when the menu opens.
private struct SystemMenuItems: View {
    let make: () -> [MenuEntry]

    var body: some View {
        let groups = Self.groups(of: MenuEntry.tidy(make()))
        ForEach(groups.indices, id: \.self) { index in
            Section {
                ForEach(groups[index].entries.indices, id: \.self) { item(groups[index].entries[$0]) }
            } header: {
                if let title = groups[index].title { Text(title) }
            }
        }
    }

    /// The entries between the lines and under the sections' names.
    static func groups(of entries: [MenuEntry]) -> [(title: String?, entries: [MenuEntry])] {
        var groups: [(title: String?, entries: [MenuEntry])] = [(nil, [])]
        for entry in entries {
            switch entry.kind {
            case .divider: groups.append((nil, []))
            case .title: groups.append((entry.title, []))
            case .action, .submenu: groups[groups.count - 1].entries.append(entry)
            }
        }
        return groups.filter { !$0.entries.isEmpty }
    }

    @ViewBuilder
    private func item(_ entry: MenuEntry) -> some View {
        switch entry.kind {
        case .action(let action):
            if !entry.shares.isEmpty {
                ShareLink(items: entry.shares) { label(entry) }
            } else if entry.isChecked {
                // Ticked, as the system ticks a menu's entries.
                Toggle(isOn: Binding(get: { true }, set: { _ in action() })) { label(entry) }
                    .disabled(!entry.isEnabled)
            } else {
                Button(role: entry.isDestructive ? .destructive : nil, action: action) { label(entry) }
                    .disabled(!entry.isEnabled)
            }
        case .submenu(let make):
            if let instead = entry.insteadOfSubmenu {
                Button(action: instead) { label(entry) }
                    .disabled(!entry.isEnabled)
            } else {
                Menu { SystemMenuItems(make: make) } label: { label(entry) }
                    .disabled(!entry.isEnabled)
            }
        case .divider, .title:
            EmptyView()
        }
    }

    /// Its title, what a submenu has chosen under it, as Sort By has the order in Files, and its symbol. Two texts and a
    /// picture, which a menu takes as title, subtitle and symbol; a `Label` would lose the subtitle.
    @ViewBuilder
    private func label(_ entry: MenuEntry) -> some View {
        Text(entry.title)
        if let value = entry.value { Text(value) }
        switch entry.icon {
        case .none: EmptyView()
        case .symbol(let name): Image(systemName: name)
        case .tinted(let name, let color):
            // The system's menus draw symbols in the text's colour, unless they have their own.
            Image(uiImage: UIImage(systemName: name)?.withTintColor(UIColor(color), renderingMode: .alwaysOriginal) ?? UIImage())
        case .emoji(let emoji): Image(uiImage: Self.picture(of: emoji))
        }
    }

    /// The symbol or emoji beside an entry, for UIKit's menus.
    static func image(of icon: MenuEntry.Icon) -> UIImage? {
        switch icon {
        case .none: nil
        case .symbol(let name): UIImage(systemName: name)
        case .tinted(let name, let color): UIImage(systemName: name)?.withTintColor(UIColor(color), renderingMode: .alwaysOriginal)
        case .emoji(let emoji): picture(of: emoji)
        }
    }

    /// An emoji as a picture, which is all the system's menus take beside an entry.
    private static func picture(of emoji: String) -> UIImage {
        let text = emoji as NSString
        let attributes: [NSAttributedString.Key: Any] = [.font: UIFont.systemFont(ofSize: 17)]
        return UIGraphicsImageRenderer(size: text.size(withAttributes: attributes)).image { _ in
            text.draw(at: .zero, withAttributes: attributes)
        }
    }
}
#endif
