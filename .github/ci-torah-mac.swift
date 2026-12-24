// Temporary, for CI: goes through the Torah panel in the Mac app by the accessibility interface and takes pictures.
// ci-torah-mac <Notebook.app> <pictures folder>
import AppKit
import ApplicationServices

let app = URL(fileURLWithPath: CommandLine.arguments[1]), out = URL(fileURLWithPath: CommandLine.arguments[2])
var failures = 0
var root: AXUIElement!

func attribute(_ element: AXUIElement, _ name: String) -> AnyObject? {
    var value: AnyObject?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}
func words(_ element: AXUIElement) -> [String] {
    [kAXTitleAttribute, kAXDescriptionAttribute, kAXValueAttribute, kAXHelpAttribute].compactMap { attribute(element, $0) as? String }
}
func identifier(_ element: AXUIElement) -> String { attribute(element, "AXIdentifier") as? String ?? "" }
func role(_ element: AXUIElement) -> String { attribute(element, kAXRoleAttribute) as? String ?? "" }
func search(_ matches: (AXUIElement) -> Bool) -> AXUIElement? {
    var queue = [root!], seen = 0
    while !queue.isEmpty, seen < 6000 {
        let next = queue.removeFirst(); seen += 1
        if matches(next) { return next }
        queue += attribute(next, kAXChildrenAttribute) as? [AXUIElement] ?? []
    }
    return nil
}
func find(_ what: String, _ seconds: Double = 20, _ matches: (AXUIElement) -> Bool) -> AXUIElement? {
    let end = Date().addingTimeInterval(seconds)
    repeat {
        if let found = search(matches) { return found }
        RunLoop.current.run(until: Date().addingTimeInterval(0.4))
    } while Date() < end
    print("error: not found: \(what)"); failures += 1
    var there: [String] = []
    _ = search { if !words($0).isEmpty { there.append(role($0) + " " + words($0).joined(separator: "/").prefix(60)) }; return false }
    print("  there is: " + there.prefix(120).joined(separator: " | "))
    return nil
}
func id(_ start: String, _ seconds: Double = 20) -> AXUIElement? { find(start, seconds) { identifier($0).hasPrefix(start) } }
func named(_ name: String, roles: [String] = ["AXButton", "AXRadioButton", "AXMenuItem", "AXPopUpButton"]) -> AXUIElement? {
    find(name) { roles.contains(role($0)) && words($0).contains(name) }
}
func press(_ element: AXUIElement?) {
    guard let element else { return }
    let result = AXUIElementPerformAction(element, kAXPressAction as CFString)
    if result != .success { print("error: press \(result.rawValue) \(identifier(element)) \(words(element))"); failures += 1 }
    pause(1)
}
/// With the mouse: the app's own glass menus open and choose by the click itself.
func click(_ element: AXUIElement?) {
    guard let element, let at = attribute(element, kAXPositionAttribute), let of = attribute(element, kAXSizeAttribute) else { return }
    var place = CGPoint.zero, size = CGSize.zero
    AXValueGetValue(at as! AXValue, .cgPoint, &place); AXValueGetValue(of as! AXValue, .cgSize, &size)
    click(at: CGPoint(x: place.x + size.width / 2, y: place.y + size.height / 2))
}
func click(at middle: CGPoint) {
    for type in [CGEventType.mouseMoved, .leftMouseDown, .leftMouseUp] {
        CGEvent(mouseEventSource: nil, mouseType: type, mouseCursorPosition: middle, mouseButton: .left)?.post(tap: .cghidEventTap)
        pause(0.15)
    }
    pause(1)
}
func pause(_ seconds: Double) { RunLoop.current.run(until: Date().addingTimeInterval(seconds)) }
func type(_ text: String, into field: AXUIElement?) {
    guard let field else { return }
    AXUIElementSetAttributeValue(field, kAXFocusedAttribute as CFString, true as CFBoolean)
    pause(0.5)
    for character in text {
        let units = Array(String(character).utf16)
        for down in [true, false] {
            let event = CGEvent(keyboardEventSource: nil, virtualKey: character == "\n" ? 36 : 0, keyDown: down)
            if character != "\n" { event?.keyboardSetUnicodeString(stringLength: units.count, unicodeString: units) }
            event?.post(tap: .cghidEventTap)
        }
        pause(0.03)
    }
    pause(0.5)
}
func picture(_ name: String) {
    let task = Process()
    task.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
    task.arguments = ["-x", out.appendingPathComponent(name + ".png").path]
    try? task.run(); task.waitUntilExit()
}
func run(hebrew: Bool, dark: Bool) throws {
    let prefix = "mac-\(hebrew ? "he" : "en")-\(dark ? "dark" : "light")-"
    let folder = FileManager.default.temporaryDirectory.appendingPathComponent("torah-\(UUID().uuidString)")
    let library = folder.appendingPathComponent("Notes"), commands = folder.appendingPathComponent("commands")
    try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
    let link = "https://www.sefaria.org/Genesis.1.1"
    let note = hebrew ? "הכנה לשבת" : "Weekly portion"
    let notes = hebrew
        ? ["למה פותחת התורה בבריאה": "[בראשית א׳, א׳](\(link))\n\nרש״י שואל למה לא התחילה התורה במצווה הראשונה.\n", note: "להתחיל מ[בראשית א׳, א׳](\(link)) ולהשוות לתהילים.\n"]
        : ["Why the Torah opens with creation": "[Genesis 1:1](\(link))\n\nRashi asks why it doesn’t begin with the first commandment.\n", note: "Start from [Genesis 1:1](\(link)) and compare with Psalms.\n"]
    for (name, text) in notes { try text.write(to: library.appendingPathComponent(name + ".md"), atomically: true, encoding: .utf8) }
    // The Mac's remote runs only what is added after the app started; what is in the file by then it skips.
    try Data().write(to: commands)
    func remote(_ lines: String) throws {
        let handle = try FileHandle(forWritingTo: commands)
        handle.seekToEndOfFile(); handle.write(Data((lines + "\n").utf8)); try handle.close()
    }
    let process = Process()
    process.executableURL = app.appendingPathComponent("Contents/MacOS/Notebook")
    process.arguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", hebrew ? "הספרייה שלי" : "Library", "-NotebookTips", "hide",
                         "-AppleLanguages", hebrew ? "(he)" : "(en)", "-AppleLocale", hebrew ? "he_IL" : "en_US", "-debugCommandFile", commands.path]
        + (hebrew ? ["-AppleTextDirection", "YES", "-NSForceRightToLeftWritingDirection", "YES"] : []) // As on a Mac set to Hebrew.
    try process.run()
    defer { process.terminate(); process.waitUntilExit() }
    root = AXUIElementCreateApplication(process.processIdentifier)
    pause(6)
    NSRunningApplication(processIdentifier: process.processIdentifier)?.activate()
    pause(2)
    // The runner's screen is 1024 by 768, and the window opens wider than that.
    try remote("window 1000 660")
    pause(1)
    if let window = (attribute(root, kAXWindowsAttribute) as? [AXUIElement])?.first {
        var corner = CGPoint(x: 10, y: 35)
        AXUIElementSetAttributeValue(window, kAXPositionAttribute as CFString, AXValueCreate(.cgPoint, &corner)!)
    }
    try remote("appearance \(dark ? "dark" : "light")\nopen \(note).md")
    pause(3)
    picture(prefix + "note")
    // English names leave no room for the toolbar's last buttons in a window this narrow, so the outline is put away.
    if !hebrew, !dark { click(at: CGPoint(x: 984, y: 61)); pause(1) } // The next start remembers it.
    let title = hebrew ? "מקורות תורה" : "Torah Sources"
    click(named(hebrew ? "עוד" : "More"))
    picture(prefix + "menu")
    click(find(title, 10) { words($0).contains(title) })
    pause(1)
    picture(prefix + "lookup")
    type("Genesis 1:1", into: find("the lookup's field") { role($0) == "AXTextField" && (words($0) + [attribute($0, "AXPlaceholderValue") as? String ?? ""]).contains(hebrew ? "מראה מקום או ספר" : "Reference or book") })
    picture(prefix + "lookup-filled")
    press(named(hebrew ? "פתח" : "Open"))
    guard let segment = id("torah-reader-segment-", 60) else { picture(prefix + "failed"); return }
    pause(2)
    picture(prefix + "source")
    // Opening a verse took the accessibility call about six seconds: what does the app do then?
    let sample = Process()
    sample.executableURL = URL(fileURLWithPath: "/usr/bin/sample")
    sample.arguments = ["\(process.processIdentifier)", "8", "-file", out.appendingPathComponent(prefix + "sample.txt").path]
    if !dark { try? sample.run(); pause(1) }
    let before = Date()
    press(segment)
    print("the verse opened in \(Date().timeIntervalSince(before) - 1) s")
    press(named(hebrew ? "מפרשים" : "Commentaries"))
    let group = id("torah-inspector-commentary-group-", 60)
    picture(prefix + "commentaries")
    press(group); pause(2)
    picture(prefix + "commentaries-open")
    press(named(hebrew ? "קישורים" : "Links")); pause(4)
    picture(prefix + "links")
    press(named(hebrew ? "הערות" : "Notes")); _ = id("torah-inspector-note-")
    picture(prefix + "notes")
    press(named(hebrew ? "במסמכים" : "In Documents")); _ = id("torah-inspector-related-row-")
    picture(prefix + "documents")
    press(id("torah-inspector-search-entry"))
    type("אור לגויים\n", into: id("torah-unified-search-query"))
    _ = id("torah-unified-search-result-", 45); pause(1)
    picture(prefix + "search")
    press(id("torah-inspector-close")); pause(2)
    try remote("settings general")
    pause(3)
    press(id("notebook-settings-contribution-notebook.torah.library")); pause(3)
    picture(prefix + "library-settings")
}

print("trusted: \(AXIsProcessTrusted())")
for hebrew in [true, false] { for dark in [false, true] { try run(hebrew: hebrew, dark: dark) } }
print("failures: \(failures)")
exit(failures == 0 ? 0 : 1)
