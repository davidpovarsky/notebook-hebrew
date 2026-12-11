"""Build an isolated UIKit app-host graph for the whole original adapter suite.

Only this isolated verification graph and three new whole cases are authored.
The optional installed-SDK binding reuses Notebook's original unified selector.
Implementation and all eleven adapter / three mounted test bodies are unchanged.
"""
from pathlib import Path
from copy import deepcopy
import argparse
import hashlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HANLIN = ROOT / "Vendor/Hanlin"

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
TEST_SHA = "4539af98a299e4c1c8926470faa83bca851eb295830afbe60b606558a15e0789"
SDK_LOCK_SHA = "407178ca68c7afaec62d505ce52cdcc0ccad8264ddf3be9fd041f99654d40725"
SDK_RECEIPT_SHA = "bcbcd0a26a7acf2a65e1c9df90a853ae3f18b05b3ead7ace5e23b5e60d2fcd99"
SDK_APP_LOCK_SHA = "1aa0548b051f41eb79b1b3bb5892c98f30b99fef176756fd695de21dd8eb4108"
MOUNTED_SHA = "60be4afb0f718ec335ad849a00f6978ac5c6d4c6487c4412f07527094bbf8a53"
# Original 617/921dac helpers are byte-identical at selected b318.
ORIGINAL_HELPERS = {
    "Scripts/CI/IntegrationValidation/project_graph.py": "a80e03c068c6b54a2a53cd6ac1b6aaf5489004f2f436c83aaa726e6586ff4310",
    "Scripts/CI/IntegrationValidation/extract_target.py": "5842d5b3004d266bd40607cfe4bd44a9a076908efae42534d385554b6eddecf3",
    "Scripts/ProductSplit/extension_inventory.py": "969011d17099fada7c7010528579ec8b3a256b8c7bb25fcfd609789e800068a8",
    "Scripts/CI/ComposerValidation/native_host/ComposerNativeUnitHost.swift": "5e927de5426a858fc6faebed0556a4b8ede949ef3eb689b1f6d7f6173bf1a20e",
    "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj/project.pbxproj": "9443466ee77dac5545cc112957379ccd1ccc116673571eeac4d767e29b2773a4",
    "Scripts/CI/ComposerValidation/native_host/review/ComposerNativeHost.xcodeproj/xcshareddata/xcschemes/ComposerNativeHost.xcscheme": "5c834a5ae4e67261dbe71a9a1afc7fc4328555e6296a1df31d8ac1784de91a97",
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def identifier(name):
    return hashlib.sha256(("NotebookMountedMiniAppsNativeHost:" + name).encode()).hexdigest()[:24].upper()

def generate(sdk_root=None, sdk_lock=None, hanlin_source=None, resolved_lock=None, output=None):
    selected = (sdk_root, sdk_lock, hanlin_source, resolved_lock, output)
    unified = any(value is not None for value in selected)
    assert not unified or all(value is not None for value in selected), "Supply all five installed-SDK inputs."
    output = Path(output).resolve() if unified else HERE
    source_root = Path(hanlin_source).resolve() if unified else HANLIN
    original = source_root / ORIGINAL.relative_to(HANLIN)
    host_source = source_root / Path(HOST_SOURCE).relative_to("Vendor/Hanlin")
    seed_lock = Path(resolved_lock).resolve() if unified else ROOT / MAIN_LOCK
    app_lock = seed_lock if unified else ROOT / APP_LOCK
    binding = None
    if unified:
        assert output.parent == HERE.parent and output != HERE and not output.exists(), "Use a fresh sibling verification output."
        sdk_root, sdk_lock = Path(sdk_root).resolve(), Path(sdk_lock).resolve()
        assert digest(sdk_lock) == SDK_LOCK_SHA and digest(seed_lock) == SDK_APP_LOCK_SHA
        receipt_path = sdk_root / ".hanlin-sdk/installation.json"
        assert digest(receipt_path) == SDK_RECEIPT_SHA
        profile, receipt = json.loads(sdk_lock.read_text()), json.loads(receipt_path.read_text())
        assert receipt["state"] == "installed" and receipt["packageName"] == "HanlinSDK"
        assert profile["revision"] == receipt["revision"] and profile["products"] == receipt["products"]
        assert {"HanlinMiniAppsBridge", "HanlinMiniAppsPicker", "HanlinPresentationKit", "HanlinRichUI"} <= set(profile["products"])
        assert all(digest(sdk_root / p) == sha for p, sha in receipt["generatedSHA256"].items())
        assert all(digest(source_root / p) == sha for p, sha in ORIGINAL_HELPERS.items())
        assert digest(ROOT / MOUNTED_SOURCE) == MOUNTED_SHA
        assert digest(ROOT / "Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController+EmbeddedContent.swift") == "5a0c6005811c7659989d236b1646af7f0420a9af258511ecff7504855a728508", "Use the original accepted transition ownership source."
        environment_root = os.environ.get("NOTEBOOK_HANLIN_SDK_ROOT")
        assert environment_root and Path(environment_root).resolve() == sdk_root, "Use the same SDK environment for prepare, resolve and build."
        binding = {
            "root": str(sdk_root), "profile_lock": str(sdk_lock), "profile_sha256": SDK_LOCK_SHA,
            "installation_receipt": str(receipt_path), "installation_sha256": SDK_RECEIPT_SHA,
            "generated_sha256": receipt["generatedSHA256"], "revision": profile["revision"],
            "products": profile["products"], "original_helper_root": str(source_root),
            "original_helpers_sha256": ORIGINAL_HELPERS,
            "required_build_environment": {"NOTEBOOK_HANLIN_SDK_ROOT": str(sdk_root)},
            "scope": "Existing original b318 profile only; public consumer source candidate, no SDK generation or native acceptance.",
        }
    else:
        assert not os.environ.get("NOTEBOOK_HANLIN_SDK_ROOT"), "Explicit SDK mode requires its profile, lock and separate output."
        assert digest(seed_lock) == LOCK_SHA and digest(app_lock) == APP_LOCK_SHA
    assert digest(ROOT / TEST_SOURCE) == TEST_SHA
    seed_pins = {p["identity"]: p for p in json.loads(seed_lock.read_text())["pins"]}
    app_pins = {p["identity"]: p for p in json.loads(app_lock.read_text())["pins"]}
    assert len(seed_pins) == (20 if unified else 24) and len(app_pins) == (20 if unified else 27)
    assert all(app_pins.get(key) == pin for key, pin in seed_pins.items())
    sys.path.insert(0, str(source_root / "Scripts/CI/IntegrationValidation"))
    from project_graph import parse_project
    from extract_target import render

    def recorded_path(path):
        try:
            return str(path.relative_to(ROOT))
        except ValueError:
            return str(path)

    def project_path(path):
        return os.path.relpath(path, output)

    mounted_methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / MOUNTED_SOURCE).read_text(), re.MULTILINE)
    assert len(mounted_methods) == 3 and len(set(mounted_methods)) == 3
    methods = re.findall(r"^\s*func (test\w+)\(", (ROOT / TEST_SOURCE).read_text(), re.MULTILINE)
    assert len(methods) == 11 and len(set(methods)) == 11
    public_factory_methods = [name for name in methods if name == 'testPublicFactoryCreatesOriginalPresentationsAndFencesOnlyTheRevokedInstance']
    unchanged_methods = [name for name in methods if name not in public_factory_methods]
    assert len(public_factory_methods) == 1 and len(unchanged_methods) == 10
    shared_config = ROOT / "Config/Shared.xcconfig"
    resource_sandbox = re.search(r"^ENABLE_USER_SCRIPT_SANDBOXING\s*=\s*(\w+)\s*$", shared_config.read_text(), re.MULTILINE)
    assert resource_sandbox and resource_sandbox.group(1) == "NO"
    graph = parse_project((original / "project.pbxproj").read_text())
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
        reference, build = identifier(recorded_path(path)), identifier(recorded_path(path) + ":build")
        objects[reference] = {"isa": "PBXFileReference", "lastKnownFileType": "sourcecode.swift",
                              "path": project_path(path), "sourceTree": "SOURCE_ROOT"}
        objects[build] = {"isa": "PBXBuildFile", "fileRef": reference}
        group["children"].append(reference)
        phase = next(objects[x] for x in target["buildPhases"] if objects[x]["isa"] == "PBXSourcesBuildPhase")
        phase["files"].append(build)
        inputs.append({"path": recorded_path(path), "sha256": digest(path), "target": target["name"]})
    source(host_source, app)
    source(ROOT / TEST_SOURCE, tests)
    source(ROOT / MOUNTED_SOURCE, tests)

    presentation_package = "HanlinSDK" if unified else "HanlinPresentationSDK"
    presentation_root = sdk_root if unified else HANLIN / "Packages/HanlinPresentationSDK"
    packages = {}
    for name, path in [
        ("NotebookHanlinMiniApps", ROOT / "Packages/NotebookHanlinMiniApps"),
        ("NotebookKit", ROOT / "Packages/NotebookKit"),
        (presentation_package, presentation_root),
    ]:
        key = identifier("package:" + name)
        packages[name] = key
        objects[key] = {"isa": "XCLocalSwiftPackageReference", "relativePath": project_path(path)}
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
        ("HanlinPresentationKit", presentation_package),
        ("HanlinRichUI", presentation_package),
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
    root_prefix = project_path(ROOT) + "/"
    resource["inputPaths"] = [x.replace("$(SRCROOT)/", "$(SRCROOT)/" + root_prefix) for x in resource["inputPaths"]]
    # The original parser preserves the PBX quoted-string newline escape.
    # Feed the serializer an actual newline so Xcode executes the original
    # command, not a path with a literal trailing "n".
    assert resource["shellScript"].endswith("\\n")
    resource["shellScript"] = resource["shellScript"][:-2] + "\n"
    resource["shellScript"] = resource["shellScript"].replace("$SRCROOT/Config/", "$SRCROOT/" + root_prefix + "Config/")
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

    destination = output / PROJECT
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "project.pbxproj").write_text("// !$*UTF8*$!\n" + render(graph) + "\n")
    scheme = ET.parse(original / "xcshareddata/xcschemes/ComposerNativeHost.xcscheme")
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
        assert lock.read_bytes() == seed_lock.read_bytes(), "Do not overwrite a resolver receipt."
    else:
        lock.write_bytes(seed_lock.read_bytes())
    manifest_paths = [
        ROOT / "Packages/NotebookHanlinMiniApps/Package.swift",
        ROOT / "Packages/NotebookKit/Package.swift",
        ROOT / "Packages/NotesSyncKit/Package.swift",
    ] + ([sdk_root / "Package.swift"] if unified else [
        HANLIN / "Packages/HanlinPresentationSDK/Package.swift",
        HANLIN / "Packages/HanlinMiniAppsBridge/Package.swift",
    ])
    manifest = {
        "purpose": "Public consumer candidate: four affected positive identities and ten unchanged original controls; native evidence is separately required",
        "notebook_base_sha": "0d3892b1ff5149685481bbb9155431460bf29cf0" if unified else BASE,
        "original_hanlin_sha": binding["revision"] if unified else HANLIN_PIN,
        "original_fixture": recorded_path(original),
        "original_fixture_sha256": digest(original / "project.pbxproj"),
        "host_route": "Original SwiftUI app source, app target dependency, TEST_HOST/BUNDLE_LOADER and original LLDB TestAction",
        "signing_route": "Standard Xcode Automatic simulator signing; strict app/test/framework signature admission before unchanged-descriptor launch",
        "notebook_dynamic_framework_route": "Original main-app resource script and CodeSignOnCopy embedding, with only source paths rebased",
        "notebook_resource_script": {"path": "Config/notebookkit-resources.sh", "sha256": digest(ROOT / "Config/notebookkit-resources.sh")},
        "notebook_resource_build_context": {"path": "Config/Shared.xcconfig", "sha256": digest(shared_config), "ENABLE_USER_SCRIPT_SANDBOXING": resource_sandbox.group(1), "scope": "Original build-phase setting only; no runtime boundary change; verify actual app build settings before compilation"},
        "test_sources": inputs,
        "package_manifests": [{"path": recorded_path(p), "sha256": digest(p)} for p in manifest_paths],
        "generated_graph_sha256": digest(destination / "project.pbxproj"),
        "generated_scheme_sha256": digest(scheme_path),
        "initial_lock": {"source": recorded_path(seed_lock), "sha256": digest(seed_lock), "pins": len(seed_pins),
                         "policy": "Unmodified original app20 resolver receipt as seed; actual mounted resolution and qualification still required." if unified else "Original admitted lock; preserve/report any strict resolver discrepancy before compilation"},
        "expected_suites": [
            {"id": "unchanged_adapter_10", "class": "NotebookInlineMiniAppsTests", "source": TEST_SOURCE, "sha256": TEST_SHA, "methods": unchanged_methods, "status": "PRIOR_EVIDENCE_REQUIRES_EXACT_VERIFICATION"},
            {"id": "public_factory_1", "class": "NotebookInlineMiniAppsTests", "source": TEST_SOURCE, "sha256": TEST_SHA, "methods": public_factory_methods, "status": "NOT_RUN"},
            {"id": "public_mounted_editor_3", "class": "NotebookMountedPublicMiniAppsTests", "source": MOUNTED_SOURCE, "sha256": digest(ROOT / MOUNTED_SOURCE), "methods": mounted_methods, "status": "NOT_RUN"},
        ],
        "main_app_lock": {"source": recorded_path(app_lock), "sha256": digest(app_lock), "pins": len(app_pins), "identical_subset": True, "app_only_pins": sorted(set(app_pins) - set(seed_pins))},
        "original_editor_view": {"path": "Packages/NotebookKit/Sources/NotebookKit/UI/iOS/DocumentScreen.swift", "sha256": digest(ROOT / "Packages/NotebookKit/Sources/NotebookKit/UI/iOS/DocumentScreen.swift")},
        "original_inline_route": {"path": "Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController+EmbeddedContent.swift", "sha256": digest(ROOT / "Packages/NotebookKit/Sources/NotebookKit/Editor/EditorController+EmbeddedContent.swift")},
        "test_status": "NOT_RUN",
        "factory_activation": True,
        "release_status": "NOT_ACCEPTED: original59, producer Factory10, original mounted14 and four affected public-consumer cases remain separate gates",
    }
    if unified:
        manifest["installed_sdk_binding"] = binding
        manifest["historical_source_vector"] = {"hanlin_sha": HANLIN_PIN, "lock_sha256": LOCK_SHA, "pins": 24,
                                                "status": "Historical 439 BFT evidence remains separate and unchanged."}
    (output / "INPUTS.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (output / "EXPECTED.json").write_text(json.dumps({
        "target": TEST_TARGET, "declared_methods": len(methods) + len(mounted_methods),
        "suites": manifest["expected_suites"],
        "acceptance": "Execute all four affected positive cases without skips or substituted assertions. The ten unchanged controls require authenticated exact-input prior passes or fresh execution; never count the retired negative factory case as a public pass.",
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-root", type=Path, help="Existing original installed HanlinSDK root; never regenerated here.")
    parser.add_argument("--sdk-lock", type=Path, help="Exact original b318 HanlinSDK.lock.json.")
    parser.add_argument("--hanlin-source", type=Path, help="Original immutable parser/render/Composer helper source root.")
    parser.add_argument("--resolved-lock", type=Path, help="Unmodified original app20 Package.resolved receipt used only as seed.")
    parser.add_argument("--output", type=Path, help="Fresh sibling directory under this checkout's Verification.")
    generate(**vars(parser.parse_args()))
