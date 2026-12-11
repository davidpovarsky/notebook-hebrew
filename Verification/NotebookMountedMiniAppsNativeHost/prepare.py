"""Build an isolated UIKit app-host graph for the whole original adapter suite.

Only this isolated verification graph and three new whole cases are authored.
Notebook/Hanlin implementation, manifests and the original eleven tests are unchanged.
"""
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HANLIN = ROOT / "Vendor/Hanlin"
sys.path.insert(0, str(HANLIN / "Scripts/CI/IntegrationValidation"))
from project_graph import parse_project
from extract_target import render

BASE = "80630aa1c4f958004445bf492bfed22c3c5218a3"
HANLIN_PIN = "4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0"
SCHEME = "NotebookMountedMiniAppsNativeHost"
TEST_TARGET = "NotebookMountedMiniAppsNativeTests"
PROJECT = SCHEME + ".xcodeproj"
ORIGINAL = HANLIN / "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj"
HOST_SOURCE = "Vendor/Hanlin/Scripts/CI/ComposerValidation/native_host/ComposerNativeUnitHost.swift"
TEST_SOURCE = "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookInlineMiniAppsTests.swift"
MAIN_LOCK = "Verification/NotebookInlineMiniAppsNativeHost/NotebookInlineMiniAppsNativeHost.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
APP_LOCK = "Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
APP_LOCK_SHA = "eaff266c5d9f37a388e8923c22011a2f990285eb0845957d2785f462e3c32a4c"
MOUNTED_SOURCE = "Verification/NotebookMountedMiniAppsNativeHost/NotebookMountedEditorMiniAppsTests.swift"
LOCK_SHA = "819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f"
TEST_SHA = "74182c6ff5ee00bd7b0af0d93eb1fc329167ba1756af7f1cbeb8bdec04f3df76"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def identifier(name):
    return hashlib.sha256(("NotebookMountedMiniAppsNativeHost:" + name).encode()).hexdigest()[:24].upper()

def generate():
    assert digest(ROOT / TEST_SOURCE) == TEST_SHA
    assert digest(ROOT / MAIN_LOCK) == LOCK_SHA
    assert digest(ROOT / APP_LOCK) == APP_LOCK_SHA
    seed_pins = {p["identity"]: p for p in json.loads((ROOT / MAIN_LOCK).read_text())["pins"]}
    app_pins = {p["identity"]: p for p in json.loads((ROOT / APP_LOCK).read_text())["pins"]}
    assert len(seed_pins) == 24 and len(app_pins) == 27
    assert all(app_pins.get(key) == pin for key, pin in seed_pins.items())
    mounted_methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / MOUNTED_SOURCE).read_text(), re.MULTILINE)
    assert len(mounted_methods) == 3 and len(set(mounted_methods)) == 3
    methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / TEST_SOURCE).read_text(), re.MULTILINE)
    assert len(methods) == 11 and len(set(methods)) == 11
    shared_config = ROOT / "Config/Shared.xcconfig"
    resource_sandbox = re.search(r"^ENABLE_USER_SCRIPT_SANDBOXING\s*=\s*(\w+)\s*$", shared_config.read_text(), re.MULTILINE)
    assert resource_sandbox and resource_sandbox.group(1) == "NO"
    graph = parse_project((ORIGINAL / "project.pbxproj").read_text())
    objects = graph["objects"]
    app = next(v for v in objects.values() if v.get("isa") == "PBXNativeTarget" and v["name"] == "AI_Hanlin")
    tests = next(v for v in objects.values() if v.get("isa") == "PBXNativeTarget" and v["name"] == "AI_HanlinTests")
    for target, name in [(app, SCHEME), (tests, TEST_TARGET)]:
        target["name"] = target["productName"] = name
        target["packageProductDependencies"] = []
        objects[target["productReference"]]["path"] = name + (".app" if target is app else ".xctest")
        for key in objects[target["buildConfigurationList"]]["buildConfigurations"]:
            settings = objects[key]["buildSettings"]
            settings["PRODUCT_NAME"] = settings["PRODUCT_MODULE_NAME"] = name
            settings["ONLY_ACTIVE_ARCH"] = "YES"
            settings.pop("CODE_SIGNING_ALLOWED", None)
            settings.pop("CODE_SIGNING_REQUIRED", None)
            settings["CODE_SIGN_STYLE"] = "Automatic"
            settings["PRODUCT_BUNDLE_IDENTIFIER"] = "com.itorah.notebook.mounted-native" + ("" if target is app else ".tests")
            if target is tests:
                settings["TEST_HOST"] = "$(BUILT_PRODUCTS_DIR)/" + SCHEME + ".app/" + SCHEME
                settings["BUNDLE_LOADER"] = "$(TEST_HOST)"
            else:
                # Match the ORIGINAL Notebook resource-copy phase context.
                # This setting does not alter the runtime sandbox or media policy.
                settings["ENABLE_USER_SCRIPT_SANDBOXING"] = resource_sandbox.group(1)
                # Same original dynamic-framework lookup as Notebook's iOS app.
                settings["LD_RUNPATH_SEARCH_PATHS"] = ["$(inherited)", "@executable_path/Frameworks"]
        for key in target["buildPhases"]:
            if objects[key]["isa"] in ["PBXSourcesBuildPhase", "PBXFrameworksBuildPhase"]:
                objects[key]["files"] = []
    for value in objects.values():
        if value.get("isa") == "PBXContainerItemProxy":
            value["remoteInfo"] = SCHEME
    project = objects[graph["rootObject"]]
    group = objects[project["mainGroup"]]
    group["children"] = [project["productRefGroup"]]
    for key in list(objects):
        value = objects[key]
        if value.get("isa") == "PBXBuildFile" or (value.get("isa") == "PBXFileReference" and value.get("lastKnownFileType") == "sourcecode.swift"):
            del objects[key]
    inputs = []
    def source(path, target):
        reference, build = identifier(path), identifier(path + ":build")
        objects[reference] = {"isa": "PBXFileReference", "lastKnownFileType": "sourcecode.swift",
                              "path": "../../" + path, "sourceTree": "SOURCE_ROOT"}
        objects[build] = {"isa": "PBXBuildFile", "fileRef": reference}
        group["children"].append(reference)
        phase = next(objects[x] for x in target["buildPhases"] if objects[x]["isa"] == "PBXSourcesBuildPhase")
        phase["files"].append(build)
        inputs.append({"path": path, "sha256": digest(ROOT / path), "target": target["name"]})
    source(HOST_SOURCE, app)
    source(TEST_SOURCE, tests)
    source(MOUNTED_SOURCE, tests)

    packages = {}
    for name, path in [
        ("NotebookHanlinMiniApps", "Packages/NotebookHanlinMiniApps"),
        ("NotebookKit", "Packages/NotebookKit"),
        ("HanlinPresentationSDK", "Vendor/Hanlin/Packages/HanlinPresentationSDK"),
    ]:
        key = identifier("package:" + name)
        packages[name] = key
        objects[key] = {"isa": "XCLocalSwiftPackageReference", "relativePath": "../../" + path}
    project["packageReferences"] = list(packages.values())

    products = {}
    def link(name, package, target):
        product = products.get(name)
        if product is None:
            product = identifier("product:" + name)
            products[name] = product
            objects[product] = {"isa": "XCSwiftPackageProductDependency", "package": packages[package], "productName": name}
        build = identifier(target["name"] + ":" + name + ":link")
        objects[build] = {"isa": "PBXBuildFile", "productRef": product}
        target["packageProductDependencies"].append(product)
        phase = next(objects[x] for x in target["buildPhases"] if objects[x]["isa"] == "PBXFrameworksBuildPhase")
        phase["files"].append(build)
    link("NotebookKit", "NotebookKit", app)
    for name, package in [
        ("NotebookInlineMiniApps", "NotebookHanlinMiniApps"),
        ("NotebookKit", "NotebookKit"),
        ("HanlinPresentationKit", "HanlinPresentationSDK"),
        ("HanlinRichUI", "HanlinPresentationSDK"),
    ]:
        link(name, package, tests)

    # Preserve Notebook's original framework-resource and CodeSignOnCopy route.
    # Only paths are rebased from the isolated verification project to repo root.
    original_graph = parse_project((ROOT / "Notebook.xcodeproj/project.pbxproj").read_text())
    original_objects = original_graph["objects"]
    original_app = next(v for v in original_objects.values() if v.get("isa") == "PBXNativeTarget" and v["name"] == "Notebook")
    resource_phase = next(original_objects[x] for x in original_app["buildPhases"]
                          if original_objects[x].get("isa") == "PBXShellScriptBuildPhase"
                          and original_objects[x].get("name") == "NotebookKit's resources")
    resource = deepcopy(resource_phase)
    resource["inputPaths"] = [x.replace("$(SRCROOT)/", "$(SRCROOT)/../../") for x in resource["inputPaths"]]
    # The original parser preserves the PBX quoted-string newline escape.
    # Feed the serializer an actual newline so Xcode executes the original
    # command, not a path with a literal trailing "n".
    assert resource["shellScript"].endswith("\\n")
    resource["shellScript"] = resource["shellScript"][:-2] + "\n"
    resource["shellScript"] = resource["shellScript"].replace("$SRCROOT/Config/", "$SRCROOT/../../Config/")
    resource_id = identifier("original-notebook-resource-phase")
    objects[resource_id] = resource
    app["buildPhases"].append(resource_id)

    original_embed = next(original_objects[x] for x in original_app["buildPhases"]
                          if original_objects[x].get("isa") == "PBXCopyFilesBuildPhase"
                          and original_objects[x].get("name") == "Embed Frameworks")
    assert len(original_embed["files"]) == 1
    embed_file = deepcopy(original_objects[original_embed["files"][0]])
    assert original_objects[embed_file["productRef"]]["productName"] == "NotebookKit"
    embed_file["productRef"] = products["NotebookKit"]
    embed_file_id, embed_phase_id = identifier("embed-notebookkit"), identifier("original-notebook-embed-phase")
    objects[embed_file_id] = embed_file
    embed_phase = deepcopy(original_embed)
    embed_phase["files"] = [embed_file_id]
    objects[embed_phase_id] = embed_phase
    app["buildPhases"].append(embed_phase_id)

    destination = HERE / PROJECT
    destination.mkdir(exist_ok=True)
    (destination / "project.pbxproj").write_text("// !$*UTF8*$!\n" + render(graph) + "\n")
    scheme = ET.parse(ORIGINAL / "xcshareddata/xcschemes/ComposerNativeHost.xcscheme")
    test_action = scheme.find("TestAction")
    assert test_action.attrib["selectedDebuggerIdentifier"] == "Xcode.DebuggerFoundation.Debugger.LLDB"
    test_action.set("selectedLauncherIdentifier", "Xcode.DebuggerFoundation.Launcher.LLDB")
    test_action.set("shouldUseLaunchSchemeArgsEnv", "NO")
    for reference in scheme.findall(".//BuildableReference"):
        old = reference.attrib["BlueprintName"]
        name = SCHEME if old == "AI_Hanlin" else TEST_TARGET
        reference.attrib["BlueprintName"] = name
        reference.attrib["BuildableName"] = name + (".app" if old == "AI_Hanlin" else ".xctest")
        reference.attrib["ReferencedContainer"] = "container:" + PROJECT
    scheme_dir = destination / "xcshareddata/xcschemes"
    scheme_dir.mkdir(parents=True, exist_ok=True)
    scheme_path = scheme_dir / (SCHEME + ".xcscheme")
    scheme.write(scheme_path, encoding="utf-8", xml_declaration=True)

    lock = destination / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.exists():
        assert lock.read_bytes() == (ROOT / MAIN_LOCK).read_bytes(), "Do not overwrite a resolver receipt."
    else:
        lock.write_bytes((ROOT / MAIN_LOCK).read_bytes())
    manifest_paths = [
        "Packages/NotebookHanlinMiniApps/Package.swift",
        "Packages/NotebookKit/Package.swift",
        "Packages/NotesSyncKit/Package.swift",
        "Vendor/Hanlin/Packages/HanlinPresentationSDK/Package.swift",
        "Vendor/Hanlin/Packages/HanlinMiniAppsBridge/Package.swift",
    ]
    manifest = {
        "purpose": "Two distinct native ledgers: original eleven adapter controls and three whole actual mounted editor/input/persistence cases; NOT_RUN",
        "notebook_base_sha": BASE,
        "original_hanlin_sha": HANLIN_PIN,
        "original_fixture": str(ORIGINAL.relative_to(ROOT)),
        "original_fixture_sha256": digest(ORIGINAL / "project.pbxproj"),
        "host_route": "Original SwiftUI app source, app target dependency, TEST_HOST/BUNDLE_LOADER and original LLDB TestAction",
        "signing_route": "Standard Xcode Automatic simulator signing; strict app/test/framework signature admission before unchanged-descriptor launch",
        "notebook_dynamic_framework_route": "Original main-app resource script and CodeSignOnCopy embedding, with only source paths rebased",
        "notebook_resource_script": {"path": "Config/notebookkit-resources.sh", "sha256": digest(ROOT / "Config/notebookkit-resources.sh")},
        "notebook_resource_build_context": {"path": "Config/Shared.xcconfig", "sha256": digest(shared_config), "ENABLE_USER_SCRIPT_SANDBOXING": resource_sandbox.group(1), "scope": "Original build-phase setting only; no runtime boundary change; verify actual app build settings before compilation"},
        "test_sources": inputs,
        "package_manifests": [{"path": p, "sha256": digest(ROOT / p)} for p in manifest_paths],
        "generated_graph_sha256": digest(destination / "project.pbxproj"),
        "generated_scheme_sha256": digest(scheme_path),
        "initial_lock": {"source": MAIN_LOCK, "sha256": LOCK_SHA, "pins": 24, "policy": "Original admitted lock; preserve/report any strict resolver discrepancy before compilation"},
        "expected_suites": [
            {"id": "original_adapter_11", "class": "NotebookInlineMiniAppsTests", "source": TEST_SOURCE, "sha256": TEST_SHA, "methods": methods, "status": "NOT_RUN"},
            {"id": "mounted_editor_3", "class": "NotebookMountedEditorMiniAppsTests", "source": MOUNTED_SOURCE, "sha256": digest(ROOT / MOUNTED_SOURCE), "methods": mounted_methods, "status": "NOT_RUN"},
        ],
        "main_app_lock": {"source": APP_LOCK, "sha256": APP_LOCK_SHA, "pins": 27, "identical_subset": True, "app_only_pins": sorted(set(app_pins) - set(seed_pins))},
        "original_editor_view": {"path": "Packages/NotebookKit/Sources/NotebookKit/UI/iOS/DocumentScreen.swift", "sha256": digest(ROOT / "Packages/NotebookKit/Sources/NotebookKit/UI/iOS/DocumentScreen.swift")},
        "original_inline_route": {"path": "Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController+EmbeddedContent.swift", "sha256": digest(ROOT / "Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController+EmbeddedContent.swift")},
        "test_status": "NOT_RUN",
        "factory_activation": False,
    }
    (HERE / "INPUTS.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (HERE / "EXPECTED.json").write_text(json.dumps({
        "target": TEST_TARGET, "declared_methods": len(methods) + len(mounted_methods),
        "suites": manifest["expected_suites"],
        "acceptance": "Reconcile original11 and mounted3 independently; every whole case must execute, with no skipped, missing or substituted assertion",
    }, indent=2) + "\n")
    rebuilt = parse_project((destination / "project.pbxproj").read_text())["objects"]
    assert len([v for v in rebuilt.values() if v.get("isa") == "PBXNativeTarget"]) == 2
    assert len([v for v in rebuilt.values() if v.get("isa") == "XCLocalSwiftPackageReference"]) == 3
    assert tests["dependencies"] and len(inputs) == 3
    assert embed_file["settings"]["ATTRIBUTES"] == ["CodeSignOnCopy"]
    for target in [app, tests]:
        for key in rebuilt[target["buildConfigurationList"]]["buildConfigurations"]:
            settings = rebuilt[key]["buildSettings"]
            assert settings["IPHONEOS_DEPLOYMENT_TARGET"] == "27.0"
            assert settings["SWIFT_VERSION"] == "6.0" and settings["ENABLE_TESTABILITY"] == "YES"
            assert settings["ONLY_ACTIVE_ARCH"] == "YES" and settings["CODE_SIGN_STYLE"] == "Automatic"
            assert "CODE_SIGNING_ALLOWED" not in settings and "CODE_SIGNING_REQUIRED" not in settings
            if target is app:
                assert settings["ENABLE_USER_SCRIPT_SANDBOXING"] == resource_sandbox.group(1)
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    generate()
