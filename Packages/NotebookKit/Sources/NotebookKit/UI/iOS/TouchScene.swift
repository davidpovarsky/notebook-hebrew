#if os(iOS)
import SwiftUI
import UIKit

/// The app's window on iPhone and iPad, and the menus of an iPad's menu bar and hardware keyboard. The app target only
/// has to show this scene.
public struct NotebookScene: Scene {
    private let workspaceExtensions: [NotebookWorkspaceExtension]
    private let settingsContributions: [NotebookSettingsContribution]
    @State private var workspace = Workspace.shared

    public init(workspaceExtension: NotebookWorkspaceExtension? = nil,
                settingsContributions: [NotebookSettingsContribution] = []) {
        self.init(workspaceExtensions: workspaceExtension.map { [$0] } ?? [],
                  settingsContributions: settingsContributions)
    }

    /// Existing native actions and surfaces, in a stable caller-defined order.
    /// Each chosen action captures its own selection only when it is invoked.
    public init(workspaceExtensions: [NotebookWorkspaceExtension],
                settingsContributions: [NotebookSettingsContribution] = []) {
        self.workspaceExtensions = workspaceExtensions
        self.settingsContributions = settingsContributions
        // Before a tap on a reminder's notification, which can be what started the app, reaches it.
        ReminderNotifications.activate()
        // Before the first frame, which would otherwise show the welcome screen until the locations are read.
        Workspace.shared.start()
    }

    public var body: some Scene {
        WindowGroup {
            TouchRootView(workspace: workspace)
                .modifier(NotebookWorkspaceExtensionModifier(hosts: workspaceExtensions, workspace: workspace))
                .environment(\.notebookSettingsContributions, settingsContributions)
                #if ITORAH_BOARD
                .notebookBoardSheet()
                #endif
                .notebookBoards()
                .onAppear {
                    #if DEBUG
                    DebugRemote.startIfRequested(workspace: workspace)
                    #endif
                }
                .onOpenURL { url in
                    if !QuickCapture.open(url) { workspace.openFromOutside(url) }
                }
                .continuesSpotlight(workspace)
        }
        .commands { TouchCommands(workspace: workspace) }
        // Reminders set on another device: iOS doesn't wake the app for them, but gives it time now and then.
        .backgroundTask(.appRefresh(Workspace.reminderRefreshTask)) {
            await Workspace.shared.refreshRemindersInBackground()
        }
    }
}

/// The welcome screen until there is a location; then the iPhone's screens, or the iPad's sidebar and page. An iPad
/// window as narrow as a phone gets the phone's screens.
struct TouchRootView: View {
    @Bindable var workspace: Workspace
    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.scenePhase) private var scenePhase
    @State private var embeddedBackgroundSave = NotebookEmbeddedBackgroundSave()

    var body: some View {
        Group {
            // Files kept on their own are enough to show: Nextcloud, say, gives Notebook no folders.
            if workspace.locations.isEmpty && workspace.keptFiles.isEmpty {
                TouchWelcomeView(workspace: workspace)
            } else if sizeClass == .compact {
                PhoneBrowser(workspace: workspace)
            } else {
                PadBrowser(workspace: workspace)
            }
        }
        .tint(Color.theme(Theme.accent))
        .modifier(AppleNotesSyncLifecycle(workspace: workspace))
        .modifier(NextcloudForegroundSync(workspace: workspace))
        .copiedCapsule(workspace)
        .onChange(of: sizeClass, initial: true) { _, size in workspace.showsPhoneScreens = size == .compact }
        .quickLookPreview($workspace.quickLookURL)
        .alert(conflictTitle, isPresented: Binding(get: { workspace.note?.conflict != nil }, set: { _ in }), presenting: workspace.conflictQuestion) { question in
            Button(String(localized: "Keep Both", bundle: .module)) { workspace.resolveConflict(.keepBoth, for: question) }
            Button(String(localized: "Keep This Version", bundle: .module)) { workspace.resolveConflict(.keepThis, for: question) }
            Button(String(localized: "Use the Other Version", bundle: .module)) { workspace.resolveConflict(.takeOther, for: question) }
        } message: { question in
            Text(String(localized: "It changed on \(question.conflict.source) while you were editing it here. Keep both to have the other version as a copy next to it.", bundle: .module))
        }
        .onChange(of: scenePhase) { _, phase in
            // Out of sight, iOS may end Notebook once it is suspended, or you may swipe it away: a note that can't be
            // written keeps what was typed in Notebook's folder at once.
            NoteDocument.mayBeEnded = phase != .active
            switch phase {
            case .background:
                embeddedBackgroundSave.request(workspace: workspace, backgroundTime: true)
                workspace.scheduleReminderRefresh()
            case .inactive:
                embeddedBackgroundSave.request(workspace: workspace, backgroundTime: true)
            case .active:
                workspace.refresh()
                // Back in front: a note that couldn't be written is tried again, and a copy kept meanwhile goes once
                // it is. Unacknowledged embedded input still joins its original controller before persistence.
                workspace.note?.saveNow()
                if workspace.editor.needsEmbeddedContentDrain {
                    embeddedBackgroundSave.request(workspace: workspace, backgroundTime: false)
                }
            @unknown default: break
            }
        }
    }

    private var conflictTitle: String {
        String(localized: "“\(workspace.currentTitle)” was changed somewhere else.", bundle: .module)
    }
}

/// Keeps the original native input/save operation owned across scene changes.
/// Expiring background time ends only the OS lease. It never cancels a write,
/// retires its renderer or turns an unknown persistence result into an ACK.
@MainActor
private final class NotebookEmbeddedBackgroundSave {
    private var task: Task<Void, Never>?
    private var lease: UIBackgroundTaskIdentifier = .invalid
    private var leaseGeneration: UInt64 = 0
    private var requestedAgain = false

    func request(workspace: Workspace, backgroundTime: Bool) {
        // Before this returns, as in the original: iOS may suspend Notebook before a task gets its turn.
        if task == nil, workspace.savesWithoutEmbeddedContent { return workspace.saveAll() }
        requestedAgain = true
        if backgroundTime, lease == .invalid {
            leaseGeneration &+= 1
            let generation = leaseGeneration
            lease = UIApplication.shared.beginBackgroundTask(withName: "Save Notebook Note") { [weak self] in
                Task { @MainActor in self?.endLease(expectedGeneration: generation) }
            }
        }
        guard task == nil else { return }
        task = Task { @MainActor in
            defer {
                task = nil
                endLease()
            }
            repeat {
                requestedAgain = false
                do {
                    try await workspace.saveAllWithEmbeddedContent()
                } catch {
                    // A newer scene request arrived while the save was suspended.
                    // Honor it under the same lease before reporting a terminal failure.
                    if requestedAgain { continue }
                    // The existing native draft/recovery and original input
                    // controller remain available for an explicit or foreground retry.
                    workspace.reportEmbeddedContentFailure(error)
                    return
                }
            } while requestedAgain
        }
    }

    private func endLease(expectedGeneration: UInt64? = nil) {
        // An old expiration callback can be delivered after a new save began.
        // It owns only the lease captured when that callback was registered.
        guard expectedGeneration == nil || expectedGeneration == leaseGeneration,
              lease != .invalid else { return }
        let current = lease
        lease = .invalid
        UIApplication.shared.endBackgroundTask(current)
    }
}

/// The iPad's menu bar and keyboard shortcuts, as on the Mac, so that what ⌘K shows next to a command works here too.
/// Bold and italic are the text view's own (⌘B, ⌘I).
struct TouchCommands: Commands {
    let workspace: Workspace

    var body: some Commands {
        CommandGroup(replacing: .newItem) {
            Button { workspace.newNoteOfSetKind() } label: { Label(String(localized: "New Note", bundle: .module), systemImage: "square.and.pencil") }
                .keyboardShortcut("n", modifiers: .command)
                .disabled(workspace.locations.isEmpty)
            Button { workspace.newHandwrittenNote() } label: { Label(String(localized: "New Handwritten Note", bundle: .module), systemImage: "pencil.and.scribble") }
                .keyboardShortcut("n", modifiers: [.command, .option])
                .disabled(workspace.locations.isEmpty)
            Button { workspace.newFolderRequest += 1 } label: { Label(String(localized: "New Folder", bundle: .module), systemImage: "folder.badge.plus") }
                .keyboardShortcut("n", modifiers: [.command, .shift])
                .disabled(workspace.locations.isEmpty)
            Divider()
            Button { FileOpener.choose(for: workspace) } label: { Label(String(localized: "Open File…", bundle: .module), systemImage: "doc.badge.plus") }
                .keyboardShortcut("o", modifiers: .command)
        }
        CommandGroup(replacing: .printItem) {
            Button { NoteExporter.print(workspace.editor, title: workspace.currentTitle) } label: { Label(String(localized: "Print…", bundle: .module), systemImage: "printer") }
                .keyboardShortcut("p", modifiers: .command)
                .disabled(workspace.note?.isLoaded != true)
        }
        // The system's own reach only what has the focus; these reach the changes to files too (`Workspace+Undo`).
        CommandGroup(replacing: .undoRedo) {
            Button { workspace.undo() } label: { Label(String(localized: "Undo", bundle: .module), systemImage: "arrow.uturn.backward") }
                .keyboardShortcut("z", modifiers: .command)
            Button { workspace.redo() } label: { Label(String(localized: "Redo", bundle: .module), systemImage: "arrow.uturn.forward") }
                .keyboardShortcut("z", modifiers: [.command, .shift])
        }
        // After the system's Show Sidebar (⌃⌘S), as on the Mac.
        CommandGroup(after: .sidebar) {
            Button {
                withAnimation(Theme.spring) { workspace.isOutlineVisible.toggle() }
            } label: {
                Label(workspace.isOutlineVisible ? String(localized: "Hide Outline", bundle: .module) : String(localized: "Show Outline", bundle: .module), systemImage: NotebookLocalization.isRightToLeft ? "sidebar.left" : "sidebar.right")
            }
            .keyboardShortcut("i", modifiers: [.command, .control])
            // The iPhone's screens, in a window as narrow as a phone, have it in the note's ⋯ menu instead.
            .disabled(workspace.currentURL == nil || workspace.showsTodos || workspace.showsPhoneScreens)
            // The Finder's shortcut for its hidden files.
            Button { withAnimation { workspace.toggleAllHiddenFolders() } } label: {
                Label(workspace.showsAllHiddenFolders ? String(localized: "Hide Hidden Folders", bundle: .module) : String(localized: "Show Hidden Folders", bundle: .module),
                      systemImage: workspace.showsAllHiddenFolders ? "eye.slash" : "eye")
            }
            .keyboardShortcut(".", modifiers: [.command, .shift])
            .disabled(!workspace.hasHiddenFolders)
            Divider()
            Button { NotebookSettings.shared.changeTextSize(by: 1) } label: { Label(String(localized: "Bigger", bundle: .module), systemImage: "textformat.size.larger") }
                .keyboardShortcut("+", modifiers: .command)
            Button { NotebookSettings.shared.changeTextSize(by: -1) } label: { Label(String(localized: "Smaller", bundle: .module), systemImage: "textformat.size.smaller") }
                .keyboardShortcut("-", modifiers: .command)
            Button { NotebookSettings.shared.typography.size = Typography().size } label: { Label(String(localized: "Actual Size", bundle: .module), systemImage: "textformat.size") }
                .keyboardShortcut("0", modifiers: .command)
        }
        // ⌘F finds in the note, as on the Mac and in Notes, and Search is ⌥⌘F. UIKit's own Find menu still reaches only
        // a note with the keyboard, and takes ⌥⌘F for its Find and Replace while you type. Never dimmed: the menu bar
        // doesn't hear of a note loading.
        CommandGroup(after: .pasteboard) {
            // The file that is open, whatever it is, as ⌘C copies a file in Files.
            Button { if let url = workspace.currentURL { workspace.copyFile(url) } } label: { Label(String(localized: "Copy File", bundle: .module), systemImage: "doc.on.doc") }
                .keyboardShortcut("c", modifiers: [.command, .shift])
                .disabled(workspace.currentURL == nil || workspace.showsTodos)
            Button { workspace.editor.findInNote() } label: { Label(String(localized: "Find…", bundle: .module), systemImage: "magnifyingglass") }
                .keyboardShortcut("f", modifiers: .command)
            Button { workspace.editor.findInNote(replacing: true) } label: { Label(String(localized: "Find and Replace…", bundle: .module), systemImage: "arrow.left.arrow.right") }
                .keyboardShortcut("f", modifiers: [.command, .shift])
            // To the text that has the keyboard, so it never goes in the note while you type a title or a search.
            Button { _ = UIApplication.shared.sendAction(#selector(MarkdownTextView.pasteWithFormatting(_:)), to: nil, from: nil, for: nil) } label: {
                Label(String(localized: "Paste with Formatting", bundle: .module), systemImage: "doc.on.clipboard")
            }
        }
        CommandMenu(String(localized: "Go", bundle: .module)) {
            Button { workspace.searchRequest += 1 } label: { Label(String(localized: "Search", bundle: .module), systemImage: "magnifyingglass") }
                .keyboardShortcut("f", modifiers: [.command, .option])
            Button { workspace.togglePalette() } label: { Label(String(localized: "Command Palette", bundle: .module), systemImage: "command") }
                .keyboardShortcut("k", modifiers: .command)
                .disabled(workspace.locations.isEmpty && workspace.keptFiles.isEmpty)
            if NotebookSettings.shared.showsTodos {
                Button { workspace.showTodos() } label: { Label(String(localized: "To-dos", bundle: .module), systemImage: "checklist") }
                    .keyboardShortcut("r", modifiers: [.command, .shift])
                    .disabled(workspace.locations.isEmpty)
            }
            Button { workspace.goBack() } label: { Label(String(localized: "Back", bundle: .module), systemImage: "chevron.backward") }
                .keyboardShortcut("[", modifiers: .command)
                .disabled(!workspace.canGoBack)
            Button { workspace.goForward() } label: { Label(String(localized: "Forward", bundle: .module), systemImage: "chevron.forward") }
                .keyboardShortcut("]", modifiers: .command)
                .disabled(!workspace.canGoForward)
        }
        // In the system's Format menu, after its Bold and Italic, which the text view turns into Markdown. The keys
        // themselves reach the note through its text view (`FormatShortcut`).
        CommandGroup(after: .textFormatting) {
            ForEach(Array(FormatShortcut.groups.enumerated()), id: \.offset) { index, group in
                if index > 0 { Divider() }
                ForEach(group, id: \.name) { shortcut in format(shortcut) }
            }
        }
    }

    private func format(_ shortcut: FormatShortcut) -> some View {
        Button { workspace.editor.perform(shortcut) } label: { Label(shortcut.name, systemImage: shortcut.symbol) }
            .keyboardShortcut(KeyEquivalent(shortcut.key), modifiers: shortcut.modifiers)
            .disabled(workspace.note == nil)
    }
}

/// The first screen: where your notes are. Notebook reads the folders you pick; it keeps no notes of its own.
struct TouchWelcomeView: View {
    let workspace: Workspace
    @State private var picksFolder = false

    var body: some View {
        ScrollView {
            VStack(spacing: 0) {
                Image(uiImage: Self.appIcon)
                    .resizable()
                    .frame(width: 96, height: 96)
                    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
                    .padding(.top, 36)
                    .padding(.bottom, 20)
                    .accessibilityHidden(true)
                Text(String(localized: "Your notes live in your folders", bundle: .module))
                    .font(.largeTitle.bold())
                    .multilineTextAlignment(.center)
                    .padding(.bottom, 12)
                Text(String(localized: "Notebook opens the folders you already use. Notes are Markdown files next to your PDFs and photos.", bundle: .module))
                    .font(.body)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                    .padding(.bottom, 36)
                VStack(alignment: .leading, spacing: 22) {
                    point("folder", String(localized: "Plain files", bundle: .module), String(localized: "Every note is a .md file. Move it in Files, open it anywhere.", bundle: .module))
                    point("magnifyingglass", String(localized: "Find anything", bundle: .module), String(localized: "Search finds names, notes, PDFs and text in pictures.", bundle: .module))
                    point("icloud", String(localized: "On every device", bundle: .module), String(localized: "iCloud Drive keeps your iPhone, iPad and Mac in step.", bundle: .module))
                }
                .padding(.bottom, 24)
            }
            .frame(maxWidth: 480)
            .padding(.horizontal, 28)
            .frame(maxWidth: .infinity)
        }
        // A bar, as the system's are: what scrolls under the buttons fades out instead of showing through them.
        .scrollEdgeEffectStyle(.soft, for: .bottom)
        .safeAreaBar(edge: .bottom) {
            VStack(spacing: 12) {
                Button { picksFolder = true } label: {
                    Label(String(localized: "Choose a Folder", bundle: .module), systemImage: "folder")
                        .font(.headline)
                        .frame(maxWidth: 360)
                        .padding(.vertical, 6)
                }
                .buttonStyle(.glassProminent)
                .controlSize(.large)
                Button(String(localized: "Keep Notes on This \(UIDevice.current.userInterfaceIdiom == .pad ? "iPad" : "iPhone")", bundle: .module)) {
                    workspace.addLocation(Workspace.onDeviceFolder)
                }
                .font(.subheadline)
                Button(String(localized: "Try Sample Notes", bundle: .module)) { workspace.addSampleNotes(in: Workspace.onDeviceFolder) }
                    .font(.subheadline)
                // For an app that gives single files but no folders, such as Nextcloud.
                Button(String(localized: "Open a File", bundle: .module)) { FileOpener.choose(for: workspace) }
                    .font(.subheadline)
                Text(String(localized: "Pick iCloud Drive to have the notes you write on your Mac here too.", bundle: .module))
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
            .padding(.horizontal, 28)
            .padding(.bottom, 12)
            .padding(.top, 8)
        }
        .folderImporter(isPresented: $picksFolder, workspace: workspace)
    }

    /// The app's icon, as the Home Screen shows it.
    static var appIcon: UIImage {
        let icons = Bundle.main.object(forInfoDictionaryKey: "CFBundleIcons") as? [String: Any]
        let primary = icons?["CFBundlePrimaryIcon"] as? [String: Any]
        let name = (primary?["CFBundleIconFiles"] as? [String])?.last ?? primary?["CFBundleIconName"] as? String ?? "AppIcon"
        return UIImage(named: name) ?? UIImage(systemName: "book.closed.fill") ?? UIImage()
    }

    private func point(_ symbol: String, _ title: String, _ text: String) -> some View {
        HStack(alignment: .top, spacing: 14) {
            Image(systemName: symbol)
                .font(.title2)
                .foregroundStyle(.tint)
                .frame(width: 32)
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.headline)
                Text(text).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            }
        }
    }
}

/// Settings, as a sheet: where notes live, how they are set, and what the lists show.
struct TouchSettings: View {
    @Bindable var workspace: Workspace
    @Environment(\.dismiss) private var dismiss
    @State private var addsLocation = false
    @State private var notesSync = NotesSyncPresentation.shared

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    ForEach(workspace.locations) { location in
                        Label {
                            VStack(alignment: .leading, spacing: 1) {
                                Text(location.name)
                                Text(location.place).font(.caption).foregroundStyle(.secondary).lineLimit(1).truncationMode(.middle)
                            }
                        } icon: {
                            Image(systemName: location.isICloudDrive ? "icloud" : "folder")
                        }
                        .swipeActions {
                            Button(String(localized: "Remove", bundle: .module), role: .destructive) { workspace.removeLocation(location.id) }
                                .tint(.red)
                        }
                    }
                    Button { addsLocation = true } label: { Label(String(localized: "Open Folder", bundle: .module), systemImage: "plus") }
                } header: {
                    Text(String(localized: "Folders", bundle: .module))
                } footer: {
                    Text(String(localized: "Notebook shows the folders you open here and works on their files in place. Removing one leaves its files where they are.", bundle: .module))
                }
                Section {
                    NavigationLink { TextSettings().navigationTitle(String(localized: "Text", bundle: .module)) } label: { Label(String(localized: "Text", bundle: .module), systemImage: "textformat") }
                    NavigationLink { SidebarSettings().navigationTitle(String(localized: "Files", bundle: .module)) } label: { Label(String(localized: "Files", bundle: .module), systemImage: "folder") }
                    NavigationLink { WritingBarSettings() } label: { Label(String(localized: "Writing Bar", bundle: .module), systemImage: "keyboard") }
                    if let folder = workspace.defaultFolder {
                        NavigationLink { DefaultFolderList(workspace: workspace) } label: {
                            LabeledContent(String(localized: "Default Folder", bundle: .module), value: workspace.folderName(folder))
                        }
                    } else {
                        LabeledContent(String(localized: "Default Folder", bundle: .module), value: "–")
                    }
                    Toggle(String(localized: "Delete Notes Left Empty", bundle: .module), isOn: Bindable(NotebookSettings.shared).deletesEmptyNotes)
                    Toggle(String(localized: "Ask Before Deleting Notes", bundle: .module), isOn: Bindable(NotebookSettings.shared).asksBeforeDeletingNotes)
                } header: {
                    Text(String(localized: "Notes", bundle: .module))
                } footer: {
                    Text(String(localized: "New notes go into the folder you’re in; made anywhere else, they go to the default folder. A note you leave with no text in it, or only spaces, is deleted, unless it has a reminder or is a favourite, and so is a new handwritten note you leave without writing in it. Notebook asks before deleting a note with something in it; empty notes go right away.", bundle: .module))
                }
                Section {
                    NavigationLink { AppleNotesSyncSettings(workspace: workspace) } label: {
                        Label(String(localized: "Apple Notes Sync", bundle: .module), systemImage: "note.text")
                    }
                    NavigationLink { NextcloudSettingsView(workspace: workspace) } label: {
                        Label("Nextcloud", systemImage: "cloud")
                    }
                } header: {
                    Text(String(localized: "Sync", bundle: .module))
                }
                NotebookSettingsContributionRows()
                DatesSetting()
                TodosSetting()
                Section {
                    Picker(selection: Bindable(NotebookSettings.shared).newNoteKind) {
                        ForEach(NewNoteKind.allCases) { kind in
                            Text(kind.name).tag(kind)
                        }
                    } label: {
                        Label(String(localized: "New Note", bundle: .module), systemImage: "square.and.pencil")
                    }
                    Picker(selection: Bindable(NotebookSettings.shared).paper) {
                        ForEach(PaperStyle.allCases) { paper in
                            Label(paper.name, systemImage: paper.symbol).tag(paper)
                        }
                    } label: {
                        Label(String(localized: "Paper", bundle: .module), systemImage: "doc.richtext")
                    }
                    Picker(selection: Bindable(NotebookSettings.shared).paperSize) {
                        ForEach(PaperSize.allCases) { size in
                            Text(size.name).tag(size)
                        }
                    } label: {
                        Label(String(localized: "Page Size", bundle: .module), systemImage: "ruler")
                    }
                } header: {
                    Text(String(localized: "New Notes", bundle: .module))
                } footer: {
                    Text(String(localized: "New Note makes a typed note, a handwritten one, or asks which. Until you write in a new note, Typed and Handwritten at the top turn it into the other kind. A handwritten note is a PDF you write in with Apple Pencil or your finger, on blank, lined, squared, dotted or Cornell paper; pages you add take the paper of the page before them.", bundle: .module))
                }
                Section {
                    LabeledContent(String(localized: "Indexed", bundle: .module)) {
                        Text(workspace.index.isBuilding ? String(localized: "Reading your files…", bundle: .module) : String(localized: "\(workspace.index.count) files", bundle: .module))
                    }
                    Toggle(String(localized: "Find Text in Pictures", bundle: .module), isOn: Bindable(NotebookSettings.shared).readsTextInPictures)
                } header: {
                    Text(String(localized: "Search", bundle: .module))
                } footer: {
                    Text(String(localized: "Notebook reads the words in pictures, scanned PDFs and handwriting on this device, in the background, so search finds them.", bundle: .module))
                }
                if let reviewURL = AppReview.writeReviewURL {
                    Section {
                        Link(destination: reviewURL) {
                            Label(String(localized: "Rate Notebook on the App Store", bundle: .module), systemImage: "star")
                        }
                    } footer: {
                        Text(String(localized: "A rating or a few words in the App Store help others find Notebook.", bundle: .module))
                    }
                }
                Section {
                    LabeledContent(String(localized: "Version", bundle: .module), value: Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "")
                    NavigationLink(String(localized: "Acknowledgements", bundle: .module)) { AcknowledgementsView() }
                }
            }
            .navigationDestination(isPresented: $notesSync.opensSettings) { AppleNotesSyncSettings(workspace: workspace) }
            .navigationTitle(String(localized: "Settings", bundle: .module))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button(String(localized: "Done", bundle: .module)) { dismiss() }
                }
            }
            .folderImporter(isPresented: $addsLocation, workspace: workspace)
        }
        .onDisappear { notesSync.opensSettings = false }
    }
}
/// Which tools the bar above the keyboard has, and in what order.
struct WritingBarSettings: View {
    @Bindable private var settings = NotebookSettings.shared
    /// Closes the list where it is a sheet of its own, opened from the bar.
    var done: (() -> Void)?

    private var others: [WritingTool] {
        WritingTool.allCases.filter { $0.isAvailable && !settings.writingBarTools.contains($0) }
    }

    var body: some View {
        List {
            Section {
                ForEach(settings.writingBarTools) { tool in
                    Label(tool.name, systemImage: tool.symbol)
                }
                .onMove { settings.writingBarTools.move(fromOffsets: $0, toOffset: $1) }
                .onDelete { settings.writingBarTools.remove(atOffsets: $0) }
            } header: {
                Text(String(localized: "In the Bar", bundle: .module))
            } footer: {
                Text(String(localized: "The bar shows as many as fit; swipe it for the next page.", bundle: .module))
            }
            if !others.isEmpty {
                Section(String(localized: "More Tools", bundle: .module)) {
                    ForEach(others) { tool in
                        Button {
                            withAnimation { settings.writingBarTools.append(tool) }
                        } label: {
                            HStack(spacing: 14) {
                                Image(systemName: "plus.circle.fill")
                                    .symbolRenderingMode(.multicolor)
                                    .foregroundStyle(.green)
                                    .font(.title3)
                                Label(tool.name, systemImage: tool.symbol)
                                    .foregroundStyle(.primary)
                            }
                        }
                        .accessibilityLabel(String(localized: "Add \(tool.name)", bundle: .module))
                    }
                }
            }
            Section {
                Button(String(localized: "Reset to Default", bundle: .module)) {
                    withAnimation { settings.writingBarTools = WritingTool.standard }
                }
                .disabled(settings.writingBarTools == WritingTool.standard)
            }
        }
        .environment(\.editMode, .constant(.active))
        .navigationTitle(String(localized: "Writing Bar", bundle: .module))
        .navigationBarTitleDisplayMode(done == nil ? .automatic : .inline)
        .toolbar {
            if let done {
                ToolbarItem(placement: .confirmationAction) {
                    Button(String(localized: "Done", bundle: .module), action: done)
                }
            }
        }
    }
}
#endif
