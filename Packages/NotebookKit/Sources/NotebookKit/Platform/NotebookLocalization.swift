import Foundation

/// The app's selected language, with the user's region and numbering conventions.
/// File names, Markdown syntax and saved date tokens never pass through this layer.
public enum NotebookLocalization {
    public static var language: String {
        Bundle.main.preferredLocalizations.first(where: { $0 != "Base" })
            ?? Bundle.module.preferredLocalizations.first
            ?? "en"
    }

    public static var locale: Locale {
        Locale(identifier: language + "_" + (Locale.current.region?.identifier ?? "US"))
    }

    public static var isRightToLeft: Bool {
        Locale.Language(identifier: language).characterDirection == .rightToLeft
    }
}
