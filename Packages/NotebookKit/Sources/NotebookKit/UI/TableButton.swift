import SwiftUI

/// Table in the toolbar, as in Notes: a table to type in; with the caret in one, that table's menu, to add and delete
/// its rows and columns.
struct TableButton: View {
    let editor: EditorController

    var body: some View {
        if editor.caretContext.isInTable {
            AppMenuButton {
                editor.tableEntries()
            } label: {
                Label(String(localized: "Table", bundle: .module), systemImage: "tablecells")
            }
            .help(String(localized: "Table", bundle: .module))
        } else {
            Button { editor.beginEditing(then: .table) } label: { Label(String(localized: "Table", bundle: .module), systemImage: "tablecells") }
                .help(editor.syntax == .markdown ? String(localized: "Table (⌥⌘T)", bundle: .module) : String(localized: "Tables in AsciiDoc notes are typed", bundle: .module))
                .disabled(editor.syntax != .markdown)
        }
    }
}
