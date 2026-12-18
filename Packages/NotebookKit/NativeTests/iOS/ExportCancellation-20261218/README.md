# iOS PDF cancellation and clean restart

Source 0217ab7c35230e2792ce2f1509ee0411fce12496 on PR32 2ec65e4b022915d2d8eabddd6f62be8e01123db7.
Owner notebook_unified_export, [rich export](https://app.asana.com/0/0/1221156165948819/f).
Scaleway Mac, Xcode 27.2 (27B52), arm64 iPhone 17 simulator iOS 27.2, C61C45FE-6A98-42E2-8867-B37680691D54.
[One XCTest passed](test.txt) with exit 0. Log SHA-256 1a3d681b27ed4d79ce1f6e6caa4c26f339f605ed3f72b1f67025f48de2755027.
Bundle executable SHA-256 4e58dc5d299c0606cd5a335852b387229147e84d7fe827b6f054489afc293edb.

The fixture cancels after page one, checks nil and an empty destination, then starts again from scratch. It verifies one multipage PDF and unchanged Markdown and PNG bytes after both attempts. It checks task cancellation, not a user-facing cancel action or embedded source data.

The focused bundle compiled the modified renderer and test together against preserved PR32 36cba181 objects. The original renderer hash matched the baseline. The full app and checked-in host scheme were not rebuilt. No app call to readExportAssetPage was found on PR32. Device acceptance still needs an authorized native consumer, interruption after a nonterminal asset page, relaunch, zero partial output, restart against a verified snapshot and exactly one complete Markdown and attachment set, plus iPad Files and share-sheet checks.

## Focused invocation

From ~/builds/nb-export-20261218 with a simulator test bundle Info.plist, original resource bundles and the isolated simulator identifier in udid.

```sh
export DEVELOPER_DIR=/Applications/Xcode_27.2.app/Contents/Developer
p=~/builds/notebook-manager-pr32-navigation-20261218/qa-preserved-36cba181/Products/Debug-iphonesimulator
k=Packages/NotebookKit
src=$k/Sources/NotebookKit/Editor/NoteExporter+UIKit.swift
t=$k/Tests/NotebookKitTests/NoteExporterCancellationTests.swift
pbx=$k/NativeTests/iOS/NotebookEditorSDKNativeHost.xcodeproj/project.pbxproj
plutil -lint "$pbx"
sdk=$(xcrun --sdk iphonesimulator --show-sdk-path)
dev=$(xcrun --sdk iphonesimulator --show-sdk-platform-path)/Developer
xcrun swiftc -frontend -parse -target arm64-apple-ios27.0-simulator -sdk "$sdk" "$src" "$t"
{ echo '@testable import NotebookKit'; cat "$src"; sed '/@testable import NotebookKit/d' "$t"; } > Probe.swift
a=ExportQA.xctest; mkdir -p "$a"
objs=()
for name in NotebookKit NotebookCapture NotesSyncKit NotesRichImport BeautifulMermaid SwiftMath SwiftSoup ElkSwift CQuickJS; do if test -f "$p/$name.o"; then objs+=("$p/$name.o"); fi; done
xcrun --sdk iphonesimulator swiftc -module-name ExportQA -swift-version 5 -sdk "$sdk" -target arm64-apple-ios27.0-simulator -module-cache-path "$PWD/cache" -F "$dev/Library/Frameworks" -I "$dev/usr/lib" -I "$p" -F "$p" -L "$dev/usr/lib" -Xlinker -rpath -Xlinker "$dev/Library/Frameworks" -Xlinker -rpath -Xlinker "$dev/usr/lib" -Xlinker -bundle Probe.swift "${objs[@]}" -o "$a/ExportQA" > link.log 2>&1 || { grep "referenced from" link.log | head -12; tail -3 link.log; exit 1; }
export SIMCTL_CHILD_DYLD_FRAMEWORK_PATH="$dev/Library/Frameworks:$dev/Library/PrivateFrameworks"
export SIMCTL_CHILD_DYLD_LIBRARY_PATH="$dev/usr/lib"
export SIMCTL_CHILD_DYLD_FALLBACK_FRAMEWORK_PATH="$dev/Library/Frameworks:$dev/Library/PrivateFrameworks"
xcrun simctl spawn "$(cat udid)" "$dev/Library/Xcode/Agents/xctest" "$PWD/ExportQA.xctest" > test.log 2>&1 || { head -20 test.log; exit 1; }
tail -15 test.log
shasum -a 256 test.log
```
