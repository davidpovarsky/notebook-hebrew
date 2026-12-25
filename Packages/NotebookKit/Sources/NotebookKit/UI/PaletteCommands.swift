#if os(macOS)
import AppKit
#else
import UIKit
#endif
import SwiftUI

/// A command in ⌘K: what the menus and the ⋯ menu do, found by typing a few letters of it.
struct PaletteCommand: Identifiable {
    var id: String
    var title: String
    var symbol: String
    var section: String
    /// The keys that do it without ⌘K, shown as key caps.
    var keys: [String] = []
    /// Other words it is found by: "delete" finds Move to Trash.
    var keywords: [String] = []
    var run: () -> Void

    /// How well it matches what was typed, by its title or one of its other words.
    func score(_ query: String) -> Int? {
        ([title] + keywords).compactMap { fuzzyScore(query, $0) }.max()
    }
}

/// What ⌘K needs from the window it is in, which differs between the Mac and the iPad.
struct PaletteActions {
    var openSettings: (_ tab: String?) -> Void
    var newFolder: () -> Void
    var addLocation: () -> Void
}

/// How well `text` matches `query`, as search ranks names: what was typed in it, or loosely, its letters in order or
/// a letter wrong (`FuzzyMatch`). Nil when it doesn't.
func fuzzyScore(_ query: String, _ text: String) -> Int? {
    guard let query = SearchCorpus.Query(query) else { return 0 }
    return SearchCorpus.score(SearchIndex.fold(text), query)
}

@MainActor
extension Workspace {
    /// Every command that does something now, in the order ⌘K lists them: the file that is open, making things, going
    /// places, the window, settings.
    func paletteCommands(_ actions: PaletteActions) -> [PaletteCommand] {
        var list: [PaletteCommand] = []
        let settings = NotebookSettings.shared

        if let url = currentURL {
            let section = currentTitle
            let isNote = note != nil
            let isLoaded = note?.isLoaded == true
            if isLoaded {
                list.append(PaletteCommand(id: "rename", title: String(localized: "Rename", bundle: .module), symbol: "pencil", section: section, keywords: ["title"]) { [self] in
                    editor.focusTitle()
                })
            }
            list.append(PaletteCommand(id: "move", title: String(localized: "Move To…", bundle: .module), symbol: "folder", section: section, keywords: ["folder"]) { [self] in
                palette = .move(url)
            })
            list.append(PaletteCommand(id: "duplicate", title: String(localized: "Duplicate", bundle: .module), symbol: "plus.square.on.square", section: section, keywords: ["copy"]) { [self] in
                duplicate(url)
            })
            let favorite = isFavorite(url)
            list.append(PaletteCommand(id: "favorite", title: favorite ? String(localized: "Remove from Favorites", bundle: .module) : String(localized: "Add to Favorites", bundle: .module),
                                       symbol: favorite ? "star.slash" : "star", section: section, keywords: ["star", "pin"]) { [self] in
                toggleFavorite(url)
            })
            if isNote {
                list.append(PaletteCommand(id: "remind", title: String(localized: "Remind Me…", bundle: .module), symbol: "bell", section: section, keywords: ["reminder", "notification"]) { [self] in
                    askForReminder(url)
                })
            }
            if isLoaded || currentPDF != nil {
                list.append(PaletteCommand(id: "draw", title: isDrawingInFront ? String(localized: "Stop Drawing", bundle: .module) : String(localized: "Drawing", bundle: .module), symbol: "pencil.tip.crop.circle", section: section,
                                           keywords: ["sketch", "pencil", "handwriting", "markup", "annotate"]) { [self] in
                    toggleDrawing()
                })
            }
            if isLoaded, note != nil, editor.hasBoards {
                list.append(PaletteCommand(id: "board", title: String(localized: "Insert Board", bundle: .module), symbol: "rectangle.on.rectangle.angled", section: section,
                                           keywords: ["whiteboard", "canvas", "shapes", "sketch"]) { [self] in
                    editor.insertBoard()
                })
            }
            list.append(PaletteCommand(id: "copy-file", title: String(localized: "Copy File", bundle: .module), symbol: "doc.on.doc", section: section, keys: ["⇧", "⌘", "C"],
                                       keywords: ["clipboard", "pasteboard"]) { [self] in
                copyFile(url)
            })
            list.append(PaletteCommand(id: "link", title: String(localized: "Copy Link", bundle: .module), symbol: "link", section: section) { [self] in copyLink(url) })
            #if os(macOS)
            list.append(PaletteCommand(id: "finder", title: String(localized: "Show in Finder", bundle: .module), symbol: "finder", section: section, keywords: ["reveal"]) { [self] in
                revealInFinder(url)
            })
            if isLoaded {
                list.append(PaletteCommand(id: "export-pdf", title: String(localized: "Export as PDF…", bundle: .module), symbol: "doc.richtext", section: section, keys: ["⌥", "⌘", "E"]) { [self] in
                    export(as: .pdf)
                })
                list.append(PaletteCommand(id: "export-png", title: String(localized: "Export as PNG Image…", bundle: .module), symbol: "photo", section: section, keywords: ["picture"]) { [self] in
                    export(as: .png)
                })
                list.append(PaletteCommand(id: "print", title: String(localized: "Print…", bundle: .module), symbol: "printer", section: section, keys: ["⌘", "P"]) { [self] in
                    printNote()
                })
            } else {
                list.append(PaletteCommand(id: "open-in", title: String(localized: "Open in Its App", bundle: .module), symbol: "arrow.up.forward.app", section: section) { [self] in
                    openOnItsOwn(url)
                })
            }
            #endif
            #if os(macOS)
            list.append(PaletteCommand(id: "trash", title: String(localized: "Move to Trash", bundle: .module), symbol: "trash", section: section, keys: ["⌘", "⌫"], keywords: ["delete", "remove"]) { [self] in
                trashAfterAsking(url)
            })
            #else
            // As the ⋯ menu says it: there is no Trash here, and no ⌘⌫, which deletes text in a note.
            if isLoaded {
                list.append(PaletteCommand(id: "print", title: String(localized: "Print…", bundle: .module), symbol: "printer", section: section, keys: ["⌘", "P"]) { [self] in
                    NoteExporter.print(editor, title: currentTitle)
                })
            }
            list.append(PaletteCommand(id: "trash", title: String(localized: "Delete", bundle: .module), symbol: "trash", section: section, keywords: ["trash", "remove"]) { [self] in
                trashAfterAsking(url)
            })
            #endif
        }

        if note?.isLoaded == true {
            let format = String(localized: "Format", bundle: .module)
            let styles: [(FormatCommand, [String])] = [
                (.title, ["⇧", "⌘", "T"]), (.heading, ["⇧", "⌘", "H"]), (.subheading, ["⇧", "⌘", "J"]), (.body, ["⇧", "⌘", "B"]),
                (.checklist, ["⇧", "⌘", "L"]), (.bulletedList, ["⇧", "⌘", "7"]), (.numberedList, ["⇧", "⌘", "9"]), (.quote, ["⌘", "'"]),
                (.bold, ["⌘", "B"]), (.italic, ["⌘", "I"]), (.strikethrough, ["⇧", "⌘", "X"]), (.highlight, ["⌃", "⌘", "H"]),
                (.code, ["⌘", "E"]), (.link, ["⌘", "L"]),
            ]
            for (command, keys) in styles {
                list.append(PaletteCommand(id: "format-\(command.name)", title: command.name, symbol: command.symbol, section: format, keys: keys,
                                           keywords: ["format", "style"]) { [self] in
                    editor.perform(command)
                })
            }
        }

        let new = String(localized: "New", bundle: .module)
        if !locations.isEmpty {
            list.append(PaletteCommand(id: "new-note", title: String(localized: "New Note", bundle: .module), symbol: "square.and.pencil", section: new, keys: ["⌘", "N"]) { [self] in
                #if os(iOS)
                newNoteOfSetKind()
                #else
                newNote()
                #endif
            })
            #if os(iOS)
            list.append(PaletteCommand(id: "new-handwritten-note", title: String(localized: "New Handwritten Note", bundle: .module), symbol: "pencil.and.scribble", section: new, keys: ["⌥", "⌘", "N"],
                                       keywords: ["pdf", "paper", "draw", "pencil", "notebook", "goodnotes"]) { [self] in
                newHandwrittenNote()
            })
            #endif
            list.append(PaletteCommand(id: "new-folder", title: String(localized: "New Folder", bundle: .module), symbol: "folder.badge.plus", section: new, keys: ["⇧", "⌘", "N"]) {
                actions.newFolder()
            })
            list.append(PaletteCommand(id: "import-apple-notes", title: String(localized: "Import from Apple Notes…", bundle: .module), symbol: "square.and.arrow.down.on.square", section: new,
                                       keywords: ["markdown", "export", "move", "notes"]) { [self] in
                #if os(macOS)
                chooseAppleNotesExport()
                #else
                appleNotesImportFolder = selectedFolder ?? folderForNewNote
                #endif
            })
        }
        list.append(PaletteCommand(id: "add-location", title: String(localized: "Open Folder…", bundle: .module), symbol: "plus.rectangle.on.folder", section: new,
                                   keywords: ["icloud", "add", "location"]) {
            actions.addLocation()
        })
        #if os(macOS)
        list.append(PaletteCommand(id: "open", title: String(localized: "Open…", bundle: .module), symbol: "arrow.up.forward.square", section: new, keys: ["⌘", "O"], keywords: ["file"]) {
            FileWindows.shared.choose()
        })
        #endif

        let go = String(localized: "Go", bundle: .module)
        if !showsTodos || todosFolder != nil, NotebookSettings.shared.showsTodos {
            list.append(PaletteCommand(id: "todos", title: String(localized: "To-dos", bundle: .module), symbol: "checklist", section: go, keys: ["⇧", "⌘", "R"],
                                       keywords: ["reminders", "tasks", "checklist", "today", "due"]) { [self] in showTodos() })
        }
        if canGoBack {
            list.append(PaletteCommand(id: "back", title: String(localized: "Back", bundle: .module), symbol: "chevron.backward", section: go, keys: ["⌘", "["]) { [self] in goBack() })
        }
        if canGoForward {
            list.append(PaletteCommand(id: "forward", title: String(localized: "Forward", bundle: .module), symbol: "chevron.forward", section: go, keys: ["⌘", "]"]) { [self] in goForward() })
        }

        let view = String(localized: "View", bundle: .module)
        #if os(iOS)
        let hasColumns = !showsPhoneScreens
        #else
        let hasColumns = true
        #endif
        if hasColumns {
            list.append(PaletteCommand(id: "sidebar", title: isSidebarVisible ? String(localized: "Hide Sidebar", bundle: .module) : String(localized: "Show Sidebar", bundle: .module), symbol: NotebookLocalization.isRightToLeft ? "sidebar.right" : "sidebar.left", section: view,
                                       keys: ["⌃", "⌘", "S"]) { [self] in
                withAnimation(Theme.spring) { isSidebarVisible.toggle() }
            })
            #if os(macOS)
            // On the Mac's To-dos the inspector is the month beside the list.
            list.append(PaletteCommand(id: "outline", title: inspectorTitle, symbol: inspectorSymbol, section: view,
                                       keys: ["⌃", "⌘", "I"], keywords: showsTodos ? ["inspector", "month", "dates"] : ["inspector", "headings"]) { [self] in
                toggleInspector()
            })
            #else
            list.append(PaletteCommand(id: "outline", title: isOutlineVisible ? String(localized: "Hide Outline", bundle: .module) : String(localized: "Show Outline", bundle: .module), symbol: NotebookLocalization.isRightToLeft ? "sidebar.left" : "sidebar.right", section: view,
                                       keys: ["⌃", "⌘", "I"], keywords: ["inspector", "headings"]) { [self] in
                withAnimation(Theme.spring) { isOutlineVisible.toggle() }
            })
            #endif
        }
        if hasHiddenFolders {
            list.append(PaletteCommand(id: "hidden", title: showsAllHiddenFolders ? String(localized: "Hide Hidden Folders", bundle: .module) : String(localized: "Show Hidden Folders", bundle: .module),
                                       symbol: showsAllHiddenFolders ? "eye.slash" : "eye", section: view, keys: ["⇧", "⌘", "."]) { [self] in
                withAnimation { toggleAllHiddenFolders() }
            })
        }
        list.append(PaletteCommand(id: "only-notes", title: settings.showsOnlyNotes ? String(localized: "Show All Files", bundle: .module) : String(localized: "Show Only Notes", bundle: .module), symbol: "doc.text",
                                   section: view, keywords: ["sidebar", "filter"]) {
            settings.showsOnlyNotes.toggle()
        })
        let folder = folderInView
        for order in FileOrder.allCases where order != settings.fileOrders.order(of: folder) {
            list.append(PaletteCommand(id: "sort-\(order.rawValue)", title: String(localized: "Sort by \(order.title)", bundle: .module), symbol: "arrow.up.arrow.down", section: view,
                                       keywords: ["order", "sidebar", "newest", "recent"]) {
                settings.fileOrders.set(order, for: folder)
            })
        }
        list.append(PaletteCommand(id: "bigger", title: String(localized: "Bigger Text", bundle: .module), symbol: "textformat.size.larger", section: view, keys: ["⌘", "+"],
                                   keywords: ["zoom", "font", "size"]) {
            settings.changeTextSize(by: 1)
        })
        list.append(PaletteCommand(id: "smaller", title: String(localized: "Smaller Text", bundle: .module), symbol: "textformat.size.smaller", section: view, keys: ["⌘", "−"],
                                   keywords: ["zoom", "font", "size"]) {
            settings.changeTextSize(by: -1)
        })

        let settingsSection = String(localized: "Settings", bundle: .module)
        for face in Typography.Face.allCases where face != settings.typography.face {
            list.append(PaletteCommand(id: "face-\(face.rawValue)", title: String(localized: "Typeface: \(face.name)", bundle: .module), symbol: "textformat", section: settingsSection,
                                       keywords: ["font"]) {
                settings.typography.face = face
            })
        }
        for spacing in Typography.Spacing.allCases where spacing != settings.typography.spacing {
            list.append(PaletteCommand(id: "spacing-\(spacing.rawValue)", title: String(localized: "Line Spacing: \(spacing.name)", bundle: .module), symbol: "text.line.spacing",
                                       section: settingsSection) {
                settings.typography.spacing = spacing
            })
        }
        for width in Typography.Width.allCases where width != settings.typography.width {
            list.append(PaletteCommand(id: "width-\(width.rawValue)", title: String(localized: "Line Width: \(width.name)", bundle: .module), symbol: "arrow.left.and.right.text.vertical",
                                       section: settingsSection) {
                settings.typography.width = width
            })
        }
        list.append(PaletteCommand(id: "pictures", title: settings.readsTextInPictures ? String(localized: "Stop Finding Text in Pictures", bundle: .module) : String(localized: "Find Text in Pictures", bundle: .module),
                                   symbol: "text.viewfinder", section: settingsSection, keywords: ["ocr", "handwriting", "scan", String(localized: "live text", bundle: .module)]) {
            settings.readsTextInPictures.toggle()
        })
        #if os(macOS)
        list.append(PaletteCommand(id: "app-icon", title: String(localized: "App Icon…", bundle: .module), symbol: "book.closed", section: settingsSection, keywords: ["leather", "dock"]) {
            actions.openSettings("icon")
        })
        list.append(PaletteCommand(id: "settings", title: String(localized: "Settings…", bundle: .module), symbol: "gearshape", section: settingsSection, keys: ["⌘", ","],
                                   keywords: ["preferences"]) {
            actions.openSettings(nil)
        })
        #else
        list.append(PaletteCommand(id: "settings", title: String(localized: "Settings", bundle: .module), symbol: "gearshape", section: settingsSection, keywords: ["preferences"]) {
            actions.openSettings(nil)
        })
        #endif
        return list
    }
}
