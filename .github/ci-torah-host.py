"""Temporary, for CI: has the native test hosts take TorahInspectorKit from prepare-corpus.py's checkout, as every other
package of the build does then. Their own reference is to its repository, and one package can't come from both."""
import pathlib, re
for platform in ("macOS", "iOS"):
    path = pathlib.Path(f"Packages/NotebookTorahIntegration/NativeTests/{platform}/NotebookTorahNativeHost.xcodeproj/project.pbxproj")
    text = path.read_bytes().decode().replace("\r\n", "\n")
    text, count = re.subn(
        r'"isa" = "XCRemoteSwiftPackageReference";\s*"repositoryURL" = "https://github.com/davidpovarsky/TorahInspectorKit.git";\s*"requirement" = \{.*?\};',
        '"isa" = "XCLocalSwiftPackageReference";\n\t\t\t"relativePath" = "../../../../.build/torah/TorahInspectorKit";', text, flags=re.S)
    assert count == 1, platform
    path.write_bytes(text.encode())
