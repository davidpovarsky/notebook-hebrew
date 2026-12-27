#if os(macOS)
import AppKit
import SwiftUI

/// The app's window, its settings and its menus. The app target only has to show this scene.
public struct NotebookScene: Scene {
    private let workspaceExtensions: [NotebookWorkspaceExtension]
    private let settingsContributions: [NotebookSettingsContribution]
    @State private var workspace = Workspace.shared
    @State private var settings = NotebookSettings.shared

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
        AppIconTip.configure()
        ReminderNotifications.activate()
    }

    public var body: some Scene {
        Window(String(localized: "Notebook", bundle: .module), id: "main") {
            RootView()
                .modifier(NotebookWorkspaceExtensionModifier(hosts: workspaceExtensions, workspace: workspace))
                #if ITORAH_BOARD
                .notebookBoardSheet()
                #endif
                .notebookBoards()
                .onAppear {
                    workspace.start()
                    AppIconStore.shared.start()
                    #if DEBUG
                    DebugRemote.startIfRequested(workspace: workspace)
                    #endif
                }
                .modifier(AppleNotesSyncLifecycle(workspace: workspace))
        }
        .windowToolbarStyle(.unified)
        .defaultSize(width: 1280, height: 820)
        // Open at every launch, also when it was closed as Notebook quit, which it no longer does by itself.
        .defaultLaunchBehavior(.presented)
        .commands {
            CommandGroup(replacing: .appInfo) {
                Button(String(localized: "About Notebook", bundle: .module)) { Acknowledgements.showAbout() }
                if AppReview.writeReviewURL != nil {
                    Button(String(localized: "Rate Notebook on the App Store…", bundle: .module)) { AppReview.openAppStore() }
                }
            }
            CommandGroup(replacing: .importExport) {
                Button { workspace.chooseAppleNotesExport() } label: { Label(String(localized: "Import from Apple Notes…", bundle: .module), systemImage: "square.and.arrow.down.on.square") }
                    .disabled(workspace.locations.isEmpty)
                Menu {
                    Button { workspace.export(as: .pdf) } label: { Label(String(localized: "PDF…", bundle: .module), systemImage: "doc.richtext") }
                        .keyboardShortcut("e", modifiers: [.command, .option])
                    Button { workspace.export(as: .png) } label: { Label(String(localized: "PNG Image…", bundle: .module), systemImage: "photo") }
                } label: {
                    Label(String(localized: "Export As", bundle: .module), systemImage: "square.and.arrow.up.on.square")
                }
                .disabled(!workspace.hasVisibleNote)
            }
            CommandGroup(after: .pasteboard) {
                Divider()
                // The file itself, as ⌘C in the Finder: the one selected in the sidebar while it has the keyboard, else
                // the file open in the window in front, whatever it is.
                Button { if let file = workspace.fileToCopy { workspace.copyFile(file) } else { NotebookKit.beep() } } label: {
                    Label(String(localized: "Copy File", bundle: .module), systemImage: "doc.on.doc")
                }
                .keyboardShortcut("c", modifiers: [.command, .shift])
                .disabled(workspace.fileInFront == nil && !workspace.isMainWindowInFront)
                Button { workspace.attachFiles() } label: { Label(String(localized: "Attach File…", bundle: .module), systemImage: "paperclip") }
                    .keyboardShortcut("a", modifiers: [.command, .shift])
                    .disabled(!workspace.hasNoteInFront)
                // To the text that has the keyboard, so it never goes in the note while you type a title or a search.
                Button { if !NSApp.sendAction(#selector(MarkdownTextView.pasteWithFormatting(_:)), to: nil, from: nil) { NotebookKit.beep() } } label: {
                    Label(String(localized: "Paste with Formatting", bundle: .module), systemImage: "doc.on.clipboard")
                }
                .disabled(!workspace.hasNoteInFront)
            }
            CommandGroup(replacing: .textEditing) {
                TextCommands(workspace: workspace, settings: settings)
            }
            CommandGroup(replacing: .printItem) {
                Button { workspace.printNote() } label: { Label(String(localized: "Print…", bundle: .module), systemImage: "printer") }
                    .keyboardShortcut("p", modifiers: .command)
                    .disabled(!workspace.hasVisibleNote)
            }
            CommandGroup(replacing: .newItem) {
                Button { workspace.inMainWindow { workspace.newNote() } } label: { Label(String(localized: "New Note", bundle: .module), systemImage: "square.and.pencil") }
                    .keyboardShortcut("n", modifiers: .command)
                    .disabled(workspace.locations.isEmpty)
                Button { workspace.inMainWindow { workspace.newFolder() } } label: { Label(String(localized: "New Folder", bundle: .module), systemImage: "folder.badge.plus") }
                    .keyboardShortcut("n", modifiers: [.command, .shift])
                    .disabled(workspace.locations.isEmpty)
                Button { FileWindows.shared.choose() } label: { Label(String(localized: "Open…", bundle: .module), systemImage: "arrow.up.forward.square") }
                    .keyboardShortcut("o", modifiers: .command)
                // Shows another folder in the sidebar, next to Open… as in other apps that open folders.
                Button { workspace.chooseLocation(iCloud: false) } label: { Label(String(localized: "Open Folder…", bundle: .module), systemImage: "plus.rectangle.on.folder") }
                Menu {
                    ForEach(workspace.recentURLs.prefix(10), id: \.self) { url in
                        let kind = FileKind(url: url, isDirectory: false)
                        Button { workspace.inMainWindow { workspace.open(url) } } label: {
                            Label(kind == .note ? url.deletingPathExtension().lastPathComponent : url.lastPathComponent, systemImage: kind.symbol)
                        }
                    }
                    Divider()
                    Button(String(localized: "Clear Menu", bundle: .module)) { workspace.clearRecents() }
                        .disabled(workspace.recentURLs.isEmpty)
                } label: {
                    Label(String(localized: "Open Recent", bundle: .module), systemImage: "clock")
                }
                Divider()
                // The file of the window you are working in, a note's own window or this one, as in Notes.
                // Dimmed with Settings in front or the main window closed: no file to act on.
                let file = workspace.fileInFront
                if let file, AppleNotesNoteCommands.isAvailable(for: file) {
                    Menu(ANSyncText.text("Apple Notes")) {
                        Button(ANSyncText.text("Create a copy in Apple Notes")) {
                            AppleNotesNoteCommands.queueCopy(of: file, workspace: workspace)
                        }
                        Button(ANSyncText.text("Append to the original note")) {
                            AppleNotesNoteCommands.promptAppend(to: file, workspace: workspace)
                        }
                    }
                    .disabled(!workspace.hasNoteInFront || AppleNotesSyncService.shared.isRunning)
                }
                MoveToMenu(workspace: workspace, url: file)
                    .disabled(file == nil)
                Button { if let file { workspace.duplicate(file) } } label: { Label(String(localized: "Duplicate", bundle: .module), systemImage: "plus.square.on.square") }
                    .keyboardShortcut("d", modifiers: .command)
                    .disabled(file == nil)
                Button { workspace.renameInFront() } label: { Label(String(localized: "Rename", bundle: .module), systemImage: "pencil") }
                    .disabled(!workspace.hasNoteInFront)
                // Without ⌘⌫, which deletes to the start of the line as you type; the sidebar takes it.
                Button { if let file { workspace.trashAfterAsking(file) } } label: { Label(String(localized: "Move to Trash", bundle: .module), systemImage: "trash") }
                    .disabled(file == nil)
                if workspace.revertNote != nil {
                    Menu {
                        Button(String(localized: "Last Opened", bundle: .module)) { workspace.revertToLastOpened() }
                            .disabled(!workspace.canRevertToLastOpened)
                        Divider()
                        Button(String(localized: "Browse All Versions…", bundle: .module)) { workspace.browseVersions() }
                    } label: {
                        Label(String(localized: "Revert To", bundle: .module), systemImage: "clock.arrow.circlepath")
                    }
                }
            }
            // The window's own sidebar item, bound to the same state as the toolbar button.
            CommandGroup(replacing: .sidebar) {
                Button {
                    workspace.inMainWindow { withAnimation(Theme.spring) { workspace.isSidebarVisible.toggle() } }
                } label: {
                    Label(workspace.isSidebarVisible ? String(localized: "Hide Sidebar", bundle: .module) : String(localized: "Show Sidebar", bundle: .module), systemImage: NotebookLocalization.isRightToLeft ? "sidebar.right" : "sidebar.left")
                }
                .keyboardShortcut("s", modifiers: [.command, .control])
                .disabled(workspace.locations.isEmpty)
                // The outline, or on To-dos the month beside it.
                Button {
                    workspace.inMainWindow { workspace.toggleInspector() }
                } label: {
                    Label(workspace.inspectorTitle, systemImage: workspace.inspectorSymbol)
                }
                .keyboardShortcut("i", modifiers: [.command, .control])
                .disabled(workspace.locations.isEmpty || workspace.showsFavorites)
                Divider()
                SortByPicker(folder: workspace.folderInView)
                Toggle(isOn: $settings.foldersFirst) { Label(String(localized: "Keep Folders on Top", bundle: .module), systemImage: "folder") }
                Toggle(isOn: $settings.showsOnlyNotes) { Label(String(localized: "Show Only Notes", bundle: .module), systemImage: "doc.text") }
                Toggle(isOn: $settings.dimsOtherFiles) { Label(String(localized: "Dim Files That Aren’t Notes", bundle: .module), systemImage: "sun.min") }
                // The Finder's shortcut for its hidden files.
                Button { workspace.toggleAllHiddenFolders() } label: {
                    Label(workspace.showsAllHiddenFolders ? String(localized: "Hide Hidden Folders", bundle: .module) : String(localized: "Show Hidden Folders", bundle: .module),
                          systemImage: workspace.showsAllHiddenFolders ? "eye.slash" : "eye")
                }
                .keyboardShortcut(".", modifiers: [.command, .shift])
                .disabled(!workspace.hasHiddenFolders)
                Divider()
                Button { settings.changeTextSize(by: 1) } label: { Label(String(localized: "Bigger", bundle: .module), systemImage: "textformat.size.larger") }
                    .keyboardShortcut("+", modifiers: .command)
                Button { settings.changeTextSize(by: -1) } label: { Label(String(localized: "Smaller", bundle: .module), systemImage: "textformat.size.smaller") }
                    .keyboardShortcut("-", modifiers: .command)
                Button { settings.typography.size = 15 } label: { Label(String(localized: "Actual Size", bundle: .module), systemImage: "textformat.size") }
                    .keyboardShortcut("0", modifiers: .command)
            }
            CommandMenu(String(localized: "Go", bundle: .module)) {
                // ⌘F finds in the note, as in Notes, whose search of its list is ⌥⌘F too. Search is ⌘K's, as Search at
                // the top of the sidebar is.
                Button { workspace.inMainWindow { workspace.openSearch() } } label: { Label(String(localized: "Search…", bundle: .module), systemImage: "magnifyingglass") }
                    .keyboardShortcut("f", modifiers: [.command, .option])
                Button { workspace.inMainWindow { workspace.togglePalette() } } label: { Label(String(localized: "Command Palette…", bundle: .module), systemImage: "command") }
                    .keyboardShortcut("k", modifiers: .command)
                    .disabled(workspace.locations.isEmpty)
                if settings.showsTodos {
                    Button { workspace.inMainWindow { workspace.showTodos() } } label: { Label(String(localized: "To-dos", bundle: .module), systemImage: "checklist") }
                        .keyboardShortcut("r", modifiers: [.command, .shift])
                        .disabled(workspace.locations.isEmpty)
                }
                Divider()
                Button { workspace.inMainWindow { workspace.goBack() } } label: { Label(String(localized: "Back", bundle: .module), systemImage: "chevron.backward") }
                    .keyboardShortcut("[", modifiers: .command)
                    .disabled(!workspace.canGoBack)
                Button { workspace.inMainWindow { workspace.goForward() } } label: { Label(String(localized: "Forward", bundle: .module), systemImage: "chevron.forward") }
                    .keyboardShortcut("]", modifiers: .command)
                    .disabled(!workspace.canGoForward)
            }
            CommandMenu(String(localized: "Format", bundle: .module)) {
                formatButton(.bold, #selector(MarkdownTextView.toggleBoldface(_:)), "b", .command)
                formatButton(.italic, #selector(MarkdownTextView.toggleItalics(_:)), "i", .command)
                formatButton(.strikethrough, #selector(MarkdownTextView.toggleStrikethrough(_:)), "x", [.command, .shift])
                // In a PDF too: the text selected on its pages.
                Button { workspace.highlight() } label: { Label(FormatCommand.highlight.name, systemImage: FormatCommand.highlight.symbol) }
                    .keyboardShortcut("h", modifiers: [.command, .control])
                    .disabled(!workspace.canHighlight)
                formatButton(.code, #selector(MarkdownTextView.toggleInlineCode(_:)), "e", .command)
                formatButton(.link, #selector(MarkdownTextView.addLink(_:)), "l", .command)
                Divider()
                formatButton(.title, #selector(MarkdownTextView.makeTitle(_:)), "t", [.command, .shift])
                formatButton(.heading, #selector(MarkdownTextView.makeHeading(_:)), "h", [.command, .shift])
                formatButton(.subheading, #selector(MarkdownTextView.makeSubheading(_:)), "j", [.command, .shift])
                formatButton(.body, #selector(MarkdownTextView.makeBody(_:)), "b", [.command, .shift])
                Divider()
                formatButton(.checklist, #selector(MarkdownTextView.makeChecklist(_:)), "l", [.command, .shift])
                Button { NSApp.sendAction(#selector(MarkdownTextView.markChecked(_:)), to: nil, from: nil) } label: {
                    Label(String(localized: "Mark as Checked", bundle: .module), systemImage: "checkmark.circle")
                }
                .keyboardShortcut("u", modifiers: [.command, .shift])
                .disabled(!workspace.hasNoteInFront)
                formatButton(.bulletedList, #selector(MarkdownTextView.makeBulletedList(_:)), "7", [.command, .shift])
                formatButton(.numberedList, #selector(MarkdownTextView.makeNumberedList(_:)), "9", [.command, .shift])
                formatButton(.quote, #selector(MarkdownTextView.makeQuote(_:)), "'", .command)
                // As in Notes: a table, and with the caret in one, its rows and columns.
                Menu {
                    formatButton(.table, #selector(MarkdownTextView.insertTable(_:)), "t", [.command, .option], name: String(localized: "Insert Table", bundle: .module))
                    Divider()
                    tableButton(String(localized: "Add Row Above", bundle: .module), "arrow.up", #selector(MarkdownTextView.addTableRowAbove(_:)), .upArrow)
                    tableButton(String(localized: "Add Row Below", bundle: .module), "arrow.down", #selector(MarkdownTextView.addTableRowBelow(_:)), .downArrow)
                    tableButton(String(localized: "Add Column Left", bundle: .module), "arrow.left", #selector(MarkdownTextView.addTableColumnLeft(_:)), .leftArrow)
                    tableButton(String(localized: "Add Column Right", bundle: .module), "arrow.right", #selector(MarkdownTextView.addTableColumnRight(_:)), .rightArrow)
                    Divider()
                    // Numbers' keys.
                    tableButton(String(localized: "Delete Row", bundle: .module), "minus.rectangle", #selector(MarkdownTextView.deleteTableRow(_:)), .delete, [.command, .option])
                    tableButton(String(localized: "Delete Column", bundle: .module), "minus.rectangle.portrait", #selector(MarkdownTextView.deleteTableColumn(_:)), .delete, [.command, .control])
                    tableButton(String(localized: "Delete Table", bundle: .module), "trash", #selector(MarkdownTextView.deleteTable(_:)))
                } label: {
                    Label(String(localized: "Table", bundle: .module), systemImage: "tablecells")
                }
                Divider()
                Button { workspace.toggleDrawing() } label: {
                    Label(workspace.isDrawingInFront ? String(localized: "Stop Drawing", bundle: .module) : String(localized: "Drawing", bundle: .module), systemImage: "pencil.tip.crop.circle")
                }
                // The main window's: a note's own window has no pens to draw with. A PDF is drawn on too.
                .disabled(!workspace.isMainWindowInFront || (workspace.note == nil && workspace.currentPDF == nil))
                if NotebookBoards.isAvailable {
                    Button { workspace.editor.insertBoard() } label: {
                        Label(String(localized: "Board", bundle: .module), systemImage: "rectangle.on.rectangle.angled")
                    }
                    .disabled(!workspace.isMainWindowInFront || workspace.note == nil)
                }
                Divider()
                formatButton(.indent, #selector(MarkdownTextView.indentLines(_:)), "]", [.command, .option], name: String(localized: "Increase Indent", bundle: .module))
                formatButton(.outdent, #selector(MarkdownTextView.outdentLines(_:)), "[", [.command, .option], name: String(localized: "Decrease Indent", bundle: .module))
            }
            // The main window, also once it was closed, as Window › Notes in Notes.
            CommandGroup(before: .windowList) {
                MainWindowItem()
                Divider()
            }
        }

        Settings {
            SettingsView(workspace: workspace)
                .environment(\.notebookSettingsContributions, settingsContributions)
        }
    }

    /// Format › Table's rows and columns, there while the caret is in a table typed in as a grid; ⌥⌘ and an arrow add
    /// rows and columns, as in Notes.
    @ViewBuilder
    private func tableButton(_ title: String, _ symbol: String, _ action: Selector, _ key: KeyEquivalent? = nil,
                             _ modifiers: EventModifiers = [.command, .option]) -> some View {
        let button = Button { workspace.sendToNote(action) } label: { Label(title, systemImage: symbol) }
            .disabled(workspace.activeEditor()?.editor.caretContext.isInTable != true)
        if let key { button.keyboardShortcut(key, modifiers: modifiers) } else { button }
    }

    private func formatButton(_ command: FormatCommand, _ action: Selector, _ key: Character, _ modifiers: EventModifiers, name: String? = nil) -> some View {
        Button { NSApp.sendAction(action, to: nil, from: nil) } label: { Label(name ?? command.name, systemImage: command.symbol) }
            .keyboardShortcut(KeyEquivalent(key), modifiers: modifiers)
            .disabled(!workspace.hasNoteInFront)
    }
}

/// Edit › Find, Spelling and Grammar, Transformations and Speech, as every Mac text app has them. Find finds in the
/// note (Go › Search, ⌥⌘F, finds in every note); Substitutions are left out, as Markdown needs its quotes and
/// dashes.
private struct TextCommands: View {
    let workspace: Workspace
    @Bindable var settings: NotebookSettings

    var body: some View {
        let hasNote = workspace.hasNoteInFront
        Menu {
            Button(String(localized: "Find…", bundle: .module)) { workspace.find(.showFindInterface) }
                .keyboardShortcut("f", modifiers: .command)
            Button(String(localized: "Find and Replace…", bundle: .module)) { workspace.find(.showReplaceInterface) }
                .keyboardShortcut("f", modifiers: [.command, .shift])
            Button(String(localized: "Find Next", bundle: .module)) { workspace.find(.nextMatch) }
                .keyboardShortcut("g", modifiers: .command)
            Button(String(localized: "Find Previous", bundle: .module)) { workspace.find(.previousMatch) }
                .keyboardShortcut("g", modifiers: [.command, .shift])
            // Without ⌘E, which is Code.
            Button(String(localized: "Use Selection for Find", bundle: .module)) { workspace.find(.setSearchString) }
            Button(String(localized: "Jump to Selection", bundle: .module)) { workspace.jumpToSelection() }
                .keyboardShortcut("j", modifiers: .command)
        } label: {
            Label(String(localized: "Find", bundle: .module), systemImage: "magnifyingglass")
        }
        .disabled(!hasNote)
        Menu {
            Button(String(localized: "Show Spelling and Grammar", bundle: .module)) { workspace.sendToNote(#selector(NSText.showGuessPanel(_:))) }
                .keyboardShortcut(":", modifiers: .command)
            Button(String(localized: "Check Document Now", bundle: .module)) { workspace.sendToNote(#selector(NSText.checkSpelling(_:))) }
                .keyboardShortcut(";", modifiers: .command)
            Divider()
            Toggle(String(localized: "Check Spelling While Typing", bundle: .module), isOn: $settings.checksSpelling)
            Toggle(String(localized: "Check Grammar With Spelling", bundle: .module), isOn: $settings.checksGrammar)
            Toggle(String(localized: "Correct Spelling Automatically", bundle: .module), isOn: $settings.correctsSpelling)
        } label: {
            Label(String(localized: "Spelling and Grammar", bundle: .module), systemImage: "textformat.abc.dottedunderline")
        }
        Menu {
            Button(String(localized: "Make Upper Case", bundle: .module)) { NSApp.sendAction(#selector(NSResponder.uppercaseWord(_:)), to: nil, from: nil) }
            Button(String(localized: "Make Lower Case", bundle: .module)) { NSApp.sendAction(#selector(NSResponder.lowercaseWord(_:)), to: nil, from: nil) }
            Button(String(localized: "Capitalize", bundle: .module)) { NSApp.sendAction(#selector(NSResponder.capitalizeWord(_:)), to: nil, from: nil) }
        } label: {
            Label(String(localized: "Transformations", bundle: .module), systemImage: "textformat")
        }
        .disabled(!hasNote)
        Menu {
            Button(String(localized: "Start Speaking", bundle: .module)) { workspace.sendToNote(#selector(NSTextView.startSpeaking(_:))) }
            Button(String(localized: "Stop Speaking", bundle: .module)) { workspace.sendToNote(#selector(NSTextView.stopSpeaking(_:))) }
        } label: {
            Label(String(localized: "Speech", bundle: .module), systemImage: "waveform")
        }
        .disabled(!hasNote)
    }
}

/// Window › Notebook: brings the main window to the front, and opens it again after it was closed.
private struct MainWindowItem: View {
    @Environment(\.openWindow) private var openWindow

    var body: some View {
        Button(String(localized: "Notebook", bundle: .module)) { openWindow(id: "main") }
    }
}

/// Settings, in the system's tabbed window: where notes live, how they are set, what the sidebar shows, the app icon.
struct SettingsView: View {
    let workspace: Workspace
    @AppStorage("settingsTab") private var tab = "general"

    var body: some View {
        TabView(selection: $tab) {
            Tab(String(localized: "General", bundle: .module), systemImage: "gearshape", value: "general") { GeneralSettings(workspace: workspace) }
            Tab(String(localized: "Text", bundle: .module), systemImage: "textformat", value: "text") { TextSettings() }
            Tab(String(localized: "Sidebar", bundle: .module), systemImage: NotebookLocalization.isRightToLeft ? "sidebar.right" : "sidebar.left", value: "sidebar") { SidebarSettings() }
            Tab(String(localized: "App Icon", bundle: .module), systemImage: "book.closed", value: "icon") { AppIconSettings() }
            Tab(String(localized: "Apple Notes Sync", bundle: .module), systemImage: "arrow.triangle.2.circlepath", value: "appleNotesSync") {
                AppleNotesSyncSettings(workspace: workspace).formStyle(.grouped)
            }
        }
        .frame(width: 540, height: 460)
    }
}

struct GeneralSettings: View {
    let workspace: Workspace

    var body: some View {
        Form {
            Section(String(localized: "Folders", bundle: .module)) {
                ForEach(workspace.locations) { location in
                    HStack {
                        Image(systemName: location.isICloudDrive ? "icloud" : "folder")
                            .foregroundStyle(Color.theme(Theme.accent))
                        VStack(alignment: .leading, spacing: 1) {
                            Text(location.name)
                            Text(location.path).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1).truncationMode(.middle)
                        }
                        Spacer()
                        Button(String(localized: "Remove", bundle: .module)) { workspace.removeLocation(location.id) }
                    }
                }
                Button(String(localized: "Open Folder…", bundle: .module)) { workspace.chooseLocation(iCloud: false) }
            }
            Section(String(localized: "Notes", bundle: .module)) {
                let folder = workspace.defaultFolder
                LabeledContent(String(localized: "Default folder", bundle: .module)) {
                    if folder != nil {
                        DefaultFolderPopUp(workspace: workspace, folder: folder)
                            .fixedSize()
                    } else {
                        Text(String(localized: "Open a folder first", bundle: .module)).foregroundStyle(.secondary)
                    }
                }
                Text(String(localized: "Notes made with ⌘N go next to the note you have open, or into the folder you selected in the sidebar. Without either, they go to \(folder.map(workspace.place(of:)) ?? String(localized: "the default folder", bundle: .module)).", bundle: .module))
                    .font(.system(size: 12))
                    .foregroundStyle(.secondary)
                Toggle(String(localized: "Delete notes left empty", bundle: .module), isOn: Bindable(NotebookSettings.shared).deletesEmptyNotes)
                Text(String(localized: "A note you leave or quit with no text in it, or only spaces, goes to the Trash, unless it has a reminder or is a favourite.", bundle: .module))
                    .font(.system(size: 12))
                    .foregroundStyle(.secondary)
                Toggle(String(localized: "Ask before deleting notes", bundle: .module), isOn: Bindable(NotebookSettings.shared).asksBeforeDeletingNotes)
                Text(String(localized: "Notebook asks before a note with something in it goes to the Trash. Empty notes go right away.", bundle: .module))
                    .font(.system(size: 12))
                    .foregroundStyle(.secondary)
            }
            DatesSetting()
            Section(String(localized: "Search", bundle: .module)) {
                LabeledContent(String(localized: "Indexed", bundle: .module)) {
                    Text(workspace.index.isBuilding ? String(localized: "Reading your files…", bundle: .module) : String(localized: "\(workspace.index.count) files", bundle: .module))
                        .foregroundStyle(.secondary)
                }
                Toggle(String(localized: "Find text in pictures and handwriting", bundle: .module), isOn: Bindable(NotebookSettings.shared).readsTextInPictures)
                Text(String(localized: "Notebook reads the words in pictures, scanned PDFs and drawings on this Mac, in the background, so search finds them.", bundle: .module))
                    .font(.system(size: 12))
                    .foregroundStyle(.secondary)
            }
            NotebookSettingsContributionRows()
        }
        .formStyle(.grouped)
    }
}
#endif
