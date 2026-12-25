#if os(macOS)
import AppKit
#else
import UIKit
#endif
import NotebookCapture
import SwiftUI

#if os(iOS)
/// Colours of the app that embeds the editor. One app has one accent, so it is set once, before the first
/// `NotebookEditorSession`. Left nil, Notebook keeps its own ink blue with white on it.
@MainActor
public enum NotebookEditorAppearance {
    nonisolated(unsafe) public internal(set) static var accent: UIColor?
    nonisolated(unsafe) public internal(set) static var onAccent: UIColor?

    /// The note's text, on the host's own page colour. Left nil, Notebook's blue-grey ink.
    nonisolated(unsafe) public internal(set) static var text: UIColor?
    /// The tools of the bar above the keyboard. Left nil, they are drawn like text.
    nonisolated(unsafe) public internal(set) static var barTools: UIColor?

    public static func use(accent: UIColor?, onAccent: UIColor?, text: UIColor? = nil, barTools: UIColor? = nil) {
        self.accent = accent
        self.onAccent = onAccent
        self.text = text
        self.barTools = barTools
    }
}
#endif

/// Design tokens, the same as in Issues. Every colour has a light and a dark value.
public enum Theme {
    #if os(macOS)
    /// The page a note is written on: the system's text background, white or dark grey.
    static let panel = NSColor.textBackgroundColor
    static let separator = NSColor.separatorColor
    #else
    /// The page a note is written on: white, or black in the dark, as in Notes.
    static let panel = UIColor.systemBackground
    static let separator = UIColor.separator
    #endif
    static let panelBorder = NSColor(light: 0xE3E4E8, dark: 0x343437)
    static let card = NSColor(light: 0xFFFFFF, dark: 0x262628)
    static let cardBorder = NSColor(light: 0xE6E7EB, dark: 0x343437)
    static let hover = NSColor(light: 0xE8E9ED, dark: 0x2A2A2D)
    static let selected = NSColor(light: 0xE3E4E8, dark: 0x303033)
    static let control = NSColor(light: 0xE7E8EC, dark: 0x2A2A2D)
    static let popover = NSColor(light: 0xFFFFFF, dark: 0x2A2A2C)
    static let popoverBorder = NSColor(light: 0xDDDEE3, dark: 0x3A3A3D)
    static let popoverSelected = NSColor(light: 0xEEEFF2, dark: 0x38383B)
    static let keycap = NSColor(light: 0xD0D2D8, dark: 0x4A4A4E)

    private static let ink = NSColor(light: 0x1A1B1E, dark: 0xE8E9EB)
    private static let inkSecondary = NSColor(light: 0x5F636B, dark: 0x9A9FA8)
    private static let inkTertiary = NSColor(light: 0x6E727B, dark: 0x7C818A)
    private static let inkBody = NSColor(light: 0x2E3035, dark: 0xC9CCD1)
    private static let inkFaint = NSColor(light: 0xA3A7AF, dark: 0x5A5E66)
    #if os(iOS)
    // The quieter shades are the host's text colour thinned, so they keep the hue of its page.
    static var text: UIColor { NotebookEditorAppearance.text ?? ink }
    static var textSecondary: UIColor { NotebookEditorAppearance.text?.withAlphaComponent(0.7) ?? inkSecondary }
    static var textTertiary: UIColor { NotebookEditorAppearance.text?.withAlphaComponent(0.6) ?? inkTertiary }
    static var textBody: UIColor { NotebookEditorAppearance.text ?? inkBody }
    /// Markdown punctuation shown next to the caret.
    static var faint: UIColor { NotebookEditorAppearance.text?.withAlphaComponent(0.4) ?? inkFaint }
    static var barTools: Color { NotebookEditorAppearance.barTools.map { Color($0) } ?? .primary }
    #else
    static let text = ink
    static let textSecondary = inkSecondary
    static let textTertiary = inkTertiary
    static let textBody = inkBody
    /// Markdown punctuation shown next to the caret.
    static let faint = inkFaint
    #endif

    #if os(macOS)
    /// The accent colour chosen in System Settings, or Notebook's ink blue (`AccentColor`) when it is set to Multicolour.
    static let accent = NSColor.controlAccentColor
    #else
    /// Notebook's ink blue (`AccentColor`), the app's accent colour (the system has no accent of its own to choose on
    /// iPhone and iPad).
    static var accent: UIColor { NotebookEditorAppearance.accent ?? notebookAccent }
    private static let notebookAccent = UIColor(named: "AccentColor") ?? NSColor(light: 0x34508F, dark: 0x93ABE3)
    /// Symbols and text on a button filled with the accent.
    static var onAccent: UIColor { NotebookEditorAppearance.onAccent ?? .white }
    #endif
    static let positive = NSColor(light: 0x2F9B67, dark: 0x4CB782)
    static let warning = NSColor(light: 0xB8791C, dark: 0xE5A84B)
    static let red = NSColor(light: 0xD64545, dark: 0xEB6A6A)
    static let blue = NSColor(light: 0x2F86B5, dark: 0x5AB0D8)
    static let purple = NSColor(light: 0x6E56CF, dark: 0xA08CF2)

    static let code = NSColor(light: 0xF5F5F7, dark: 0x262628)
    static let codeBorder = NSColor(light: 0xE8E8EB, dark: 0x313134)
    static let inlineCode = NSColor(light: 0xEFEFF2, dark: 0x2E2E31)
    static let tableHeader = NSColor(light: 0xEDEEF2, dark: 0x333336)
    static let tableStripe = NSColor(light: 0xF4F5F8, dark: 0x2A2A2D)
    /// Behind `==highlighted==` text.
    static let highlight = NSColor(light: 0xFCEFA1, dark: 0x6B5A12)
    static let searchMark = NSColor(hex: 0xF0B429, alpha: 0.38)


    // Dropdowns on glass, as Issues draws them: neutral greys, which the glass's own colour shows through, a field a
    // shade darker than the glass, and the lit row a tint of the accent.
    static let menuText = NSColor(light: 0x1D1D1F, dark: 0xF2F2F4)
    static let menuTextSecondary = NSColor(light: 0x5E5E63, dark: 0xAEAEB4)
    static let menuTextTertiary = NSColor(light: 0x6E6E73, dark: 0x8E8E95)
    static let menuField = NSColor.dynamic { isDark in isDark ? NSColor.white.withAlphaComponent(0.08) : NSColor.black.withAlphaComponent(0.05) }
    static let menuHighlight = NSColor.dynamic { isDark in accent.withAlphaComponent(isDark ? 0.24 : 0.14) }
    /// Under a menu's glass on iPhone and iPad, so a picture behind it never makes its rows hard to read.
    static let menuBackdrop = NSColor.dynamic { isDark in isDark ? NSColor(white: 0.11, alpha: 0.62) : NSColor(white: 1, alpha: 0.55) }

    // The capsules under a to-do being edited, as Reminders draws them: barely darker than the page, darker under the
    // pointer and while their dropdown is open.
    static let chip = NSColor.dynamic { isDark in isDark ? NSColor.white.withAlphaComponent(0.075) : NSColor.black.withAlphaComponent(0.035) }
    static let chipHover = NSColor.dynamic { isDark in isDark ? NSColor.white.withAlphaComponent(0.11) : NSColor.black.withAlphaComponent(0.06) }
    static let chipOpen = NSColor.dynamic { isDark in isDark ? NSColor.white.withAlphaComponent(0.15) : NSColor.black.withAlphaComponent(0.09) }

    static let spring = Animation.spring(response: 0.3, dampingFraction: 0.82)
    static let quick = Animation.easeOut(duration: 0.14)
    /// Text easing into a new look while you type: bold thickening, a heading growing, marks fading.
    static let textStyleDuration: TimeInterval = 0.18
    /// Markdown marks unfolding next to the caret and folding away behind it.
    static let markRevealDuration: TimeInterval = 0.16
    /// The buttons for where the caret is, coming and going in the bar above the keyboard.
    static let keyboardBarSpring: (duration: TimeInterval, bounce: CGFloat) = (0.32, 0.16)
}

extension NSColor {
    /// A colour that follows the appearance it is drawn in.
    convenience init(light: UInt32, dark: UInt32) {
        #if os(macOS)
        self.init(name: nil) { appearance in
            let isDark = appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua
            return NSColor(hex: isDark ? dark : light)
        }
        #else
        self.init { traits in
            UIColor(hex: traits.userInterfaceStyle == .dark ? dark : light)
        }
        #endif
    }

    /// A colour made for the appearance it is drawn in, dark or not.
    static func dynamic(_ color: @escaping @Sendable (_ isDark: Bool) -> NSColor) -> NSColor {
        #if os(macOS)
        NSColor(name: nil) { appearance in color(appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua) }
        #else
        UIColor { traits in color(traits.userInterfaceStyle == .dark) }
        #endif
    }

    convenience init(hex: UInt32, alpha: CGFloat = 1) {
        #if os(macOS)
        self.init(
            srgbRed: CGFloat((hex >> 16) & 0xFF) / 255,
            green: CGFloat((hex >> 8) & 0xFF) / 255,
            blue: CGFloat(hex & 0xFF) / 255,
            alpha: alpha
        )
        #else
        self.init(
            red: CGFloat((hex >> 16) & 0xFF) / 255,
            green: CGFloat((hex >> 8) & 0xFF) / 255,
            blue: CGFloat(hex & 0xFF) / 255,
            alpha: alpha
        )
        #endif
    }

    #if os(macOS)
    var swiftUI: Color { Color(nsColor: self) }
    #else
    var swiftUI: Color { Color(uiColor: self) }
    #endif
}

extension Color {
    #if os(macOS)
    static func theme(_ color: NSColor) -> Color { Color(nsColor: color) }
    #else
    static func theme(_ color: NSColor) -> Color { Color(uiColor: color) }
    #endif
}

extension Font {
    static let ui = Font.system(size: 13)
    static let uiMedium = Font.system(size: 13, weight: .medium)
    static let uiSemibold = Font.system(size: 13, weight: .semibold)
    static let small = Font.system(size: 12)
    static let smallMedium = Font.system(size: 12, weight: .medium)
    static let tiny = Font.system(size: 11)
}

/// Notebook's look for a panel that another package draws inside the app, such as the Torah sources. It only names what
/// the app already uses, so that such a panel follows the app and never brings colours or sizes of its own.
public enum NotebookPanelStyle {
    /// A day as Notebook writes it, in the calendar chosen in Settings.
    public static func date(_ date: Date) -> String { NotebookDates.text(date, .long, locale: NotebookLocalization.locale) }

    public static let text = Color.theme(Theme.text)
    public static let textSecondary = Color.theme(Theme.textSecondary)
    /// The text of a note, a shade quieter than titles.
    public static let textBody = Color.theme(Theme.textBody)
    public static let accent = Color.theme(Theme.accent)
    public static let separator = Color.theme(Theme.separator)
    public static let cardFill = HomeStyle.cardFill
    /// Between two cards.
    public static let cardSpacing = HomeStyle.spacing

    #if os(macOS)
    public static let background = Color.theme(Theme.panel)
    /// The search field of the Mac's menus.
    public static let searchFill = Color.theme(Theme.menuField)
    /// The title over a panel, as Remind Me has it.
    public static let panelTitle = Font.headline
    /// A title in the toolbar.
    public static let barTitle = Font.uiSemibold
    /// A card's name in semibold, and the smaller text beside a title.
    public static let detail = Font.callout
    #else
    /// The grey the home screen's cards are on: on the page's white a card would not show.
    public static let background = Color(.systemGroupedBackground)
    /// The search field on top of a sheet (`TodoSchedulePickers`).
    public static let searchFill = Color(.tertiarySystemFill)
    /// The title over a panel, as the Format panel has it.
    public static let panelTitle = Font.title2.weight(.bold)
    public static let barTitle = Font.headline
    /// A card's name in semibold, and the smaller text beside a title.
    public static let detail = Font.subheadline
    #endif
}

/// Text to read, set as a note is: the typeface, size and line spacing chosen in Settings › Text, in the text's own
/// direction, and larger or smaller with the system's text size.
public struct NotebookPageText: View {
    private let text: String
    private let color: Color
    @Environment(\.layoutDirection) private var layoutDirection
    /// `EditorStyle.textScale` in hundredths. Read here because the editor hears of a new text size on its own, perhaps
    /// after this view is drawn; a hundred, because a scaled 1 would be rounded to a pixel.
    @ScaledMetric(relativeTo: .body) private var hundred: CGFloat = 100

    public init(_ text: String, color: Color = NotebookPanelStyle.textBody) {
        self.text = text
        self.color = color
    }

    public var body: some View {
        let typography = NotebookSettings.shared.typography
        let metrics = Self.metrics(typography, scale: hundred / 100)
        Text(text)
            .font(Font(typography.face.font(metrics.size)))
            .lineSpacing(metrics.lineSpacing)
            .foregroundStyle(color)
            .multilineTextAlignment(.leading)
            .frame(maxWidth: .infinity, alignment: .leading)
            .environment(\.layoutDirection, OutlineTextDirection.direction(of: text, fallback: layoutDirection))
    }

    /// As `EditorStyle` works them out, and the preview in Settings › Text shows them.
    static func metrics(_ typography: Typography, scale: CGFloat) -> (size: CGFloat, lineSpacing: CGFloat) {
        let size = (typography.size * scale).rounded()
        return (size, (size * typography.spacing.factor).rounded() - size * 1.2)
    }
}

public extension View {
    /// A card of the home screen, with text in it: its padding is a code block's, the original's one block of text on a
    /// fill, because the home cards' own is made for pictures.
    func notebookCard() -> some View {
        let shape = RoundedRectangle(cornerRadius: HomeStyle.cardRadius, style: .continuous)
        return frame(maxWidth: .infinity, alignment: .leading)
            .padding(EditorStyle.codePadding)
            .background(HomeStyle.cardFill, in: shape)
            .contentShape(shape)
    }

    /// The capsule of `TodosFolderChip`.
    func notebookChip() -> some View {
        padding(.horizontal, 10)
            .padding(.vertical, 6)
            .background(Color.primary.opacity(0.06), in: .capsule)
    }
}
