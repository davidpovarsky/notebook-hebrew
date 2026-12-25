import Foundation

/// The names Notebook gives its assistant and the library it reads, each in one place.
///
/// To rename one, change it in `Resources/Localization/en.lproj/Names.strings` and `he.lproj/Names.strings`: sentences
/// take the name from here, with a `%@` in the translation tables, and never spell it. The table is apart from
/// `Localizable.strings`, which `Tools/Localization/generate.py` writes.
public enum NotebookNames {
    /// The AI assistant.
    public static var assistant: String { name("assistant") }
    /// The library of books on the device.
    public static var library: String { name("library") }
    /// The app that downloads the library and keeps it.
    public static var libraryApp: String { name("libraryApp") }
    /// Notebook, as the Home Screen has it.
    public static var app: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String
            ?? Bundle.main.object(forInfoDictionaryKey: "CFBundleName") as? String ?? "Notebook"
    }

    static let bundle = Bundle.module

    private static func name(_ key: String) -> String { bundle.localizedString(forKey: key, value: nil, table: "Names") }
}
