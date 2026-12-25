import Foundation

/// A board in a note. As with a drawing, the note points at a picture in `.assets`, `![Board](.assets/Name.png)`,
/// which every Markdown app shows; next to it, `Name.board` keeps what is on the board, so Notebook can go on working
/// on it. Whenever the board changes, the picture is made again from it.
///
/// This part knows only the files, so pictures take their boards along in builds without the board editor too.
enum BoardFile {
    static let fileExtension = "board"

    /// Where the board a picture shows is kept: next to it, with the same name.
    static func url(for picture: URL) -> URL {
        picture.deletingPathExtension().appendingPathExtension(fileExtension)
    }

    /// Whether a picture is a board Notebook can open: its file is there, or in iCloud.
    static func isBoard(_ picture: URL) -> Bool {
        guard picture.pathExtension.lowercased() == "png" else { return false }
        let board = url(for: picture)
        let inCloud = board.deletingLastPathComponent().appendingPathComponent(".\(board.lastPathComponent).icloud")
        return FileManager.default.fileExists(atPath: board.path) || FileManager.default.fileExists(atPath: inCloud.path)
    }
}
