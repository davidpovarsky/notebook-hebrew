"""Build an isolated UIKit app-host graph for the whole original adapter suite.

Only verification metadata is generated. Notebook and Hanlin implementation,
package manifests and the original test file remain unchanged.
"""
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
raw_root = os.environ.get("NOTEBOOK_HANLIN_RAW_ROOT")
assert raw_root and Path(raw_root).is_absolute(), "Bind the exact original raw Hanlin checkout explicitly."
HANLIN = Path(raw_root).resolve(strict=True)
assert not os.environ.get("NOTEBOOK_HANLIN_SDK_ROOT"), "This original consumer route uses the raw nested packages."
BASE = "3030bc06d1a5ff23dabd8fc3c8f4fd3a09397c57"
HANLIN_PIN = "e56f8ef72f94cf532d12acf0b8f0256c279bad22"
HANLIN_TREE = "add071786418a4d55d6ed8be11dc2d08c82b78a2"
RAW_ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1")
for expression, expected in [("HEAD", HANLIN_PIN), ("HEAD^{tree}", HANLIN_TREE)]:
    actual = subprocess.check_output(["git", "-C", str(HANLIN), "rev-parse", expression],
                                     text=True, timeout=10, env=RAW_ENV).strip()
    assert actual == expected, (expression, actual, expected)
# Authenticate original code before importing it, and the original host/graph
# inputs before generating metadata. A clean HEAD alone does not prove file bytes.
RAW_INPUTS = [
    "Scripts/CI/IntegrationValidation/project_graph.py",
    "Scripts/CI/IntegrationValidation/extract_target.py",
    "Scripts/ProductSplit/extension_inventory.py",
    "Scripts/CI/ComposerValidation/native_host/ComposerNativeUnitHost.swift",
    "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj/project.pbxproj",
    "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj/xcshareddata/xcschemes/ComposerNativeHost.xcscheme",
    "Packages/HanlinPresentationSDK/Package.swift",
    "Packages/HanlinMiniAppsBridge/Package.swift",
    "Packages/HanlinPlatform/Package.swift",
    "Packages/HanlinAgentSDK/Package.swift",
]
for path in RAW_INPUTS:
    expected = subprocess.check_output(["git", "-C", str(HANLIN), "show", HANLIN_PIN + ":" + path],
                                       timeout=10, env=RAW_ENV)
    actual = (HANLIN / path).read_bytes()
    assert actual == expected, ("Original raw input changed", path)
sys.path.insert(0, str(HANLIN / "Scripts/CI/IntegrationValidation"))
from project_graph import parse_project
from extract_target import render
SCHEME = "NotebookInlineMiniAppsNativeHost"
TEST_TARGET = "NotebookInlineMiniAppsNativeTests"
PROJECT = SCHEME + ".xcodeproj"
ORIGINAL = HANLIN / "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj"
HOST_SOURCE = "Vendor/Hanlin/Scripts/CI/ComposerValidation/native_host/ComposerNativeUnitHost.swift"
TEST_SOURCE = "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookInlineMiniAppsTests.swift"
HISTORICAL_LOCK_SHA = "819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f"
TEST_SHA = "74b9a706a670759b6aa4eb3dbbe2acf7e0c9e07e33a16bc56a2022c0415cf0e6"
ACTION_TEST_SOURCE = "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookMiniAppActionOwnershipTests.swift"
ACTION_TEST_SHA = "85c8367cb6c18855b7e60d69bd92683682773b11f7e99dc7a35f2634125e8dd5"
WEB_TEST_SOURCE = "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookMiniAppWebLinkTests.swift"
WEB_TEST_SHA = "e9ae005829c569365828faa59deca5d6cae06ef98208ef0a6d93c67fbec05b00"
NATIVE_BINDING_SOURCE = "Packages/NotebookKit/Sources/NotebookKit/EditorSDK/NotebookWorkspaceEditBinding.swift"
NATIVE_BINDING_SHA = "99c887f8e87a0a947f8cb49c10bf01a7a3d62a25e2f619381a222c61d236c64c"
CURRENT_PRODUCT_LOCK = "Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
CURRENT_PRODUCT_LOCK_SHA = "1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def identifier(name):
    return hashlib.sha256(("NotebookInlineMiniAppsNativeHost:" + name).encode()).hexdigest()[:24].upper()

def original_path(path):
    prefix = "Vendor/Hanlin/"
    return HANLIN / path[len(prefix):] if path.startswith(prefix) else ROOT / path

def generate():
    destination = HERE / PROJECT
    lock = destination / "project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    assert not lock.exists(), "Do not overwrite an existing natural resolver receipt."
    # The local package's from:1.7.3 range otherwise admits a new math engine.
    # Reproduce the already accepted product pin as an ordinary graph constraint;
    # leave creation of this host's own lock to the original resolver.
    product_lock = ROOT / CURRENT_PRODUCT_LOCK
    assert digest(product_lock) == CURRENT_PRODUCT_LOCK_SHA
    product_pins = json.loads(product_lock.read_text())["pins"]
    math_pins = [pin for pin in product_pins if pin["identity"] == "swiftmath"]
    assert len(math_pins) == 1
    math_pin = math_pins[0]
    assert math_pin == {
        "identity": "swiftmath", "kind": "remoteSourceControl",
        "location": "https://github.com/mgriebling/SwiftMath",
        "state": {"revision": "fa8244ed032f4a1ade4cb0571bf87d2f1a9fd2d7", "version": "1.7.3"},
    }
    assert digest(ROOT / TEST_SOURCE) == TEST_SHA
    methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / TEST_SOURCE).read_text(), re.MULTILINE)
    assert len(methods) == 14 and len(set(methods)) == 14
    assert digest(ROOT / ACTION_TEST_SOURCE) == ACTION_TEST_SHA
    assert digest(ROOT / NATIVE_BINDING_SOURCE) == NATIVE_BINDING_SHA
    action_methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / ACTION_TEST_SOURCE).read_text(), re.MULTILINE)
    assert len(action_methods) == 5 and len(set(action_methods)) == 5
    assert digest(ROOT / WEB_TEST_SOURCE) == WEB_TEST_SHA
    web_methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / WEB_TEST_SOURCE).read_text(), re.MULTILINE)
    assert len(web_methods) == 5 and len(set(web_methods)) == 5
    suites = [
        {"source": TEST_SOURCE, "source_sha256": TEST_SHA, "class": "NotebookInlineMiniAppsTests", "methods": methods},
        {"source": ACTION_TEST_SOURCE, "source_sha256": ACTION_TEST_SHA, "class": "NotebookMiniAppActionOwnershipTests", "methods": action_methods},
        {"source": WEB_TEST_SOURCE, "source_sha256": WEB_TEST_SHA, "class": "NotebookMiniAppWebLinkTests", "methods": web_methods},
    ]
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
            settings["PRODUCT_BUNDLE_IDENTIFIER"] = "com.itorah.notebook.inline-native" + ("" if target is app else ".tests")
            if target is tests:
                settings["TEST_HOST"] = "$(BUILT_PRODUCTS_DIR)/" + SCHEME + ".app/" + SCHEME
                settings["BUNDLE_LOADER"] = "$(TEST_HOST)"
            else:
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
                              "path": os.path.relpath(original_path(path), HERE), "sourceTree": "SOURCE_ROOT"}
        objects[build] = {"isa": "PBXBuildFile", "fileRef": reference}
        group["children"].append(reference)
        phase = next(objects[x] for x in target["buildPhases"] if objects[x]["isa"] == "PBXSourcesBuildPhase")
        phase["files"].append(build)
        inputs.append({"path": path, "sha256": digest(original_path(path)), "target": target["name"]})
    source(HOST_SOURCE, app)
    source(TEST_SOURCE, tests)
    source(ACTION_TEST_SOURCE, tests)
    source(WEB_TEST_SOURCE, tests)

    packages = {}
    for name, path in [
        ("NotebookHanlinMiniApps", "Packages/NotebookHanlinMiniApps"),
        ("NotebookKit", "Packages/NotebookKit"),
        ("HanlinPresentationSDK", "Vendor/Hanlin/Packages/HanlinPresentationSDK"),
    ]:
        key = identifier("package:" + name)
        packages[name] = key
        objects[key] = {"isa": "XCLocalSwiftPackageReference",
                        "relativePath": os.path.relpath(original_path(path), HERE)}
    project["packageReferences"] = list(packages.values())
    math_reference = identifier("current-product-pin:swiftmath")
    objects[math_reference] = {
        "isa": "XCRemoteSwiftPackageReference", "repositoryURL": math_pin["location"],
        "requirement": {"kind": "exactVersion", "version": math_pin["state"]["version"]},
    }
    project["packageReferences"].append(math_reference)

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
        ("NotebookMiniAppsHost", "NotebookHanlinMiniApps"),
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

    # Keep the actual natural23 receipt distinct from historical24 and producer20.
    # This generation writes no lock. Reuse requires an exact current closure
    # proof and fresh lock/checkouts; any changed remote input requires resolution.
    required_environment = {
        "NOTEBOOK_HANLIN_BRIDGE_PACKAGE": str(HANLIN / "Packages/HanlinMiniAppsBridge"),
        "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE": str(HANLIN / "Packages/HanlinPresentationSDK"),
    }
    manifest_paths = [
        "Packages/NotebookHanlinMiniApps/Package.swift",
        "Packages/NotebookKit/Package.swift",
        "Packages/NotesSyncKit/Package.swift",
        "Vendor/Hanlin/Packages/HanlinPresentationSDK/Package.swift",
        "Vendor/Hanlin/Packages/HanlinMiniAppsBridge/Package.swift",
    ]
    manifest = {
        "purpose": "The unchanged original fourteen-method inline-adapter suite, five separate action-ownership methods and five HTTP(S) supplier dispatch methods in the original UIKit host; not mounted editor or release acceptance",
        "notebook_base_sha": BASE,
        "original_hanlin_sha": HANLIN_PIN,
        "original_hanlin_tree": HANLIN_TREE,
        "original_hanlin_root": str(HANLIN),
        "required_package_environment": required_environment,
        "current_product_dependency_constraints": {
            "source_lock_path": CURRENT_PRODUCT_LOCK, "source_lock_sha256": CURRENT_PRODUCT_LOCK_SHA,
            "pins": [math_pin],
            "policy": "Declare the existing product SwiftMath version in the graph; never copy or fabricate this host's natural lock.",
        },
        "original_fixture": os.path.relpath(ORIGINAL, ROOT),
        "original_fixture_sha256": digest(ORIGINAL / "project.pbxproj"),
        "host_route": "Original SwiftUI app source, app target dependency, TEST_HOST/BUNDLE_LOADER and original LLDB TestAction",
        "signing_route": "Standard Xcode Automatic simulator signing; strict app/test/framework signature admission before unchanged-descriptor launch",
        "notebook_dynamic_framework_route": "Original main-app resource script and CodeSignOnCopy embedding, with only source paths rebased",
        "notebook_resource_script": {"path": "Config/notebookkit-resources.sh", "sha256": digest(ROOT / "Config/notebookkit-resources.sh")},
        "test_sources": inputs,
        "package_manifests": [{"path": p, "sha256": digest(original_path(p))} for p in manifest_paths],
        "generated_graph_sha256": digest(destination / "project.pbxproj"),
        "generated_scheme_sha256": digest(scheme_path),
        "initial_lock": {"status": "CURRENT_CLOSURE_RECONCILIATION_REQUIRED", "historical_24_pin_lock_sha256": HISTORICAL_LOCK_SHA,
                         "prior_actual_natural23_sha256": "769399b30af3c74e3ae595b6f219f32b03235e72bc18e7e47e419aac2abc1ee4",
                         "policy": "This generator creates no lock. Reuse actual natural23 only after exact current dependency-closure proof and fresh lock/checkouts; otherwise use original resolution. No historical or producer-only acceptance."},
        "native_binding": {"path": NATIVE_BINDING_SOURCE, "sha256": NATIVE_BINDING_SHA},
        "expected_suites": suites,
        "expected_method_count": 24,
        "test_status": "NOT_RUN",
        "factory_scope": "Original14 plus default-denied ownership5 and five explicit HTTP(S) supplier tests using injected dispatch. These do not accept the public Workspace wrapper, real browser completion, native consuming writes, whole-app mounted authoring or persistence.",
    }
    (HERE / "INPUTS.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (HERE / "EXPECTED.json").write_text(json.dumps({
        "declared_methods": len(methods) + len(action_methods) + len(web_methods),
        "target": TEST_TARGET, "suites": suites,
        "acceptance": "Every original method must execute and pass; no skipped, filtered or substituted assertion",
    }, indent=2) + "\n")
    rebuilt = parse_project((destination / "project.pbxproj").read_text())["objects"]
    assert len([v for v in rebuilt.values() if v.get("isa") == "PBXNativeTarget"]) == 2
    assert len([v for v in rebuilt.values() if v.get("isa") == "XCLocalSwiftPackageReference"]) == 3
    assert rebuilt[math_reference] == objects[math_reference]
    assert rebuilt[graph["rootObject"]]["packageReferences"] == [*packages.values(), math_reference]
    assert tests["dependencies"] and len(inputs) == 4
    assert embed_file["settings"]["ATTRIBUTES"] == ["CodeSignOnCopy"]
    for target in [app, tests]:
        for key in rebuilt[target["buildConfigurationList"]]["buildConfigurations"]:
            settings = rebuilt[key]["buildSettings"]
            assert settings["IPHONEOS_DEPLOYMENT_TARGET"] == "27.0"
            assert settings["SWIFT_VERSION"] == "6.0" and settings["ENABLE_TESTABILITY"] == "YES"
            assert settings["ONLY_ACTIVE_ARCH"] == "YES" and settings["CODE_SIGN_STYLE"] == "Automatic"
            assert "CODE_SIGNING_ALLOWED" not in settings and "CODE_SIGNING_REQUIRED" not in settings
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    generate()
