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
        let current = Locale.current
        let chosen = Locale.Language(identifier: language)
        // The user's own locale also has what is set apart from the region, such as 24-hour time, which one made from a
        // language and a region loses.
        if current.language.languageCode == chosen.languageCode { return current }
        var components = Locale.Components(locale: current)
        components.languageComponents = Locale.Language.Components(identifier: language)
        components.languageComponents.region = current.region ?? Locale.Region("US")
        components.hourCycle = current.hourCycle
        return Locale(components: components)
    }

    public static var isRightToLeft: Bool {
        Locale.Language(identifier: language).characterDirection == .rightToLeft
    }
}
