"""Temporary, for CI: takes iTorahShortcutsKit out of the runner's checkout, never out of a commit.

The package is private and this repository's jobs have no access to it. The app links it on iOS only, for the Apple Notes
transport, so the Mac app is the same without it and the iOS app has everything but that transport.
"""
import json, pathlib, re

def change(path, edit):
    path = pathlib.Path(path)
    before = path.read_bytes().decode()
    after = edit(before)
    assert after != before, path
    path.write_bytes(after.encode())

def project(text):
    lines, kept, inside = text.splitlines(keepends=True), [], False
    for line in lines:
        # The two objects of its own span several lines; every other mention is one line in a list.
        if inside:
            inside = line.strip() != "};"
            continue
        if re.match(r"\s*(F2000000000000000000000[123]|F9000000000000000000000[12]) ", line):
            inside = line.rstrip().endswith("= {")
            continue
        kept.append(line)
    result = "".join(kept)
    assert not inside and "iTorahShortcutsKit" not in result and result.count("{") == result.count("}")
    return result

def resolved(text):
    pins = json.loads(text)
    pins["pins"] = [pin for pin in pins["pins"] if pin["identity"] != "itorahshortcutskit"]
    return json.dumps(pins, indent=2) + "\n"

def intent(text):
    text = text.replace("\r\n", "\n")
    text, first = re.subn(r"        #if os\(iOS\)\n        NotesSyncHostIntegration.*?        #endif\n", "", text, flags=re.S)
    text, second = re.subn(r"#if os\(iOS\)\n/// Accept Associated Content.*?\n#endif\n", "", text, flags=re.S)
    assert (first, second) == (1, 1)
    return text

change("Notebook.xcodeproj/project.pbxproj", project)
change("Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved", resolved)
change("Notebook/AppleNotesSyncIntent.swift", intent)
change("Notebook/HostBindings.swift", lambda _: "")
change("Notebook/NotesSyncHostIntegration.swift", lambda _: "#if os(iOS)\n@MainActor enum NotesSyncHostIntegration { static func install() {} }\n#endif\n")
change("Notebook/WindowActions.swift", lambda _: "#if os(iOS)\n@MainActor final class AppWindowMonitor { static let shared = AppWindowMonitor(); func start() {} }\n#endif\n")
print("without iTorahShortcutsKit: the iOS app has no Apple Notes transport in this build")
