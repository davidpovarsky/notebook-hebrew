#!/usr/bin/env python3
"""Prepare the Notebook consumer test host using the original native host files.

This creates a new validation project only. It neither installs a dependency nor
qualifies a native binary. Original application-source checks and actual Apple
build/test admission remain separate.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, xml.etree.ElementTree as ET

UNIFIED_REVISION = "e16c4ddffa7b6e594e50a2296b36556398c902c3"
ASSET_RECOVERY_UNIFIED_REVISION = "3f00685fb75d7b2bee07c2792637ac5c33a227ce"
TORAH_REVISION = "fc4b0aca347e6ad9f9172231b3f06d0fba184fea"
SELECTOR = ("NotebookUnifiedNativeHostTests/NotebookNativeManagedEditorHostedTests/"
            "testOriginalWorkspaceRevokesMountedEditorAndRetainsCommittedCreationAcrossReopen")


TEST_FIXTURES = {
    "managed-editor": (
        "NotebookNativeManagedEditorHostedTests.swift", SELECTOR),
    "managed-assets": (
        "NotebookNativeManagedAssetsHostedTests.swift",
        "NotebookUnifiedNativeHostTests/NotebookNativeManagedAssetsHostedTests/"
        "testOriginalPNGAndPDFExportPreservesBytesAndRefusesRetiredChild"),
    "source-inspection": (
        "NotebookNativeSourceInspectionHostedTests.swift",
        "NotebookUnifiedNativeHostTests/NotebookNativeSourceInspectionHostedTests/"
        "testOriginalSourceInspectionRetainsCommittedIdentityAfterChildRevocation"),
    "asset-recovery": (
        "NotebookNativeAssetRecoveryHostedTests.swift",
        "NotebookUnifiedNativeHostTests/NotebookNativeAssetRecoveryHostedTests/"
        "testAbsentStatusAndFailedRetentionRecoverWithoutFreshAttachment"),
}

def git(root, *args):
    return subprocess.run(["git", *args], cwd=root,
        env=dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1"),
        check=True, capture_output=True, timeout=30).stdout

def digest(data):
    return hashlib.sha256(data).hexdigest()

def checked_source(root, revision, name):
    path = root / name
    original = git(root, "show", revision + ":" + name)
    actual = path.read_bytes()
    if actual != original:
        raise ValueError("Source differs from the selected original commit: " + str(path))
    return actual

def identity(root, expected):
    if not root.is_absolute() or root.is_symlink():
        raise ValueError("A verified absolute original source root is required")
    actual = git(root, "rev-parse", "HEAD^{commit}").decode().strip()
    if actual != expected:
        raise ValueError("Unexpected source HEAD: " + actual)
    return actual

def plist(value, level=0):
    if isinstance(value, dict):
        return "{\n" + "".join("  " * (level + 1) + json.dumps(str(k)) + " = "
            + plist(v, level + 1) + ";\n" for k, v in value.items()) + "  " * level + "}"
    if isinstance(value, list):
        return "(" + ", ".join(plist(v, level) for v in value) + ")"
    if isinstance(value, int):
        return str(value)
    return json.dumps(value)

def prepare(args):
    fixture = getattr(args, "fixture", "managed-editor")
    unified_revision = (ASSET_RECOVERY_UNIFIED_REVISION
        if fixture == "asset-recovery" else UNIFIED_REVISION)
    notebook, unified, torah = [Path(p).resolve(strict=True)
        for p in (args.notebook_root, args.unified_root, args.torah_root)]
    identity(notebook, args.notebook_revision)
    identity(unified, unified_revision)
    identity(torah, TORAH_REVISION)
    output = Path(args.output).absolute()
    if output.exists():
        raise ValueError("The validation output must be new; preserve earlier attempts")
    roots = {
        "NotebookUnifiedNativeHost": notebook / "Packages/NotebookUnifiedNativeHost",
        "NotebookUnifiedDocuments": notebook / "Packages/NotebookUnifiedDocuments",
        "NotebookKit": notebook / "Packages/NotebookKit",
    }
    roots.update({name: unified / "Modules" / name for name in (
        "UnifiedDocumentsSDK", "PinkhaAnyNative", "PinkhaAnyEngine", "PinkhaAnyHost",
        "PinkhaAnyIntegration", "PinkhaAnyRuntime", "PinkhaAnyUI")})
    inputs = {}
    for name, root in roots.items():
        repository = notebook if root.is_relative_to(notebook) else unified
        revision = args.notebook_revision if repository == notebook else unified_revision
        relative = (root / "Package.swift").relative_to(repository).as_posix()
        body = checked_source(repository, revision, relative)
        inputs[str(root / "Package.swift")] = {"bytes": len(body), "sha256": digest(body)}
    test_filename, selector = TEST_FIXTURES[fixture]
    test_relative = ("Packages/NotebookUnifiedNativeHost/Tests/"
        "NotebookUnifiedNativeHostTests/" + test_filename)
    test_body = checked_source(notebook, args.notebook_revision, test_relative)
    inputs[str(notebook / test_relative)] = {"bytes": len(test_body), "sha256": digest(test_body)}
    original_names = {
        "AnyNativeTestHostApp.swift": "NativeApp/TestHost/AnyNativeTestHostApp.swift",
        "NativeTestHost.entitlements": "NativeApp/TestHost/NativeTestHost.entitlements",
        "Info.plist": "NativeApp/Info.plist",
    }
    original = {name: checked_source(unified, unified_revision, path)
        for name, path in original_names.items()}
    for name, body in original.items():
        inputs[str(unified / original_names[name])] = {
            "bytes": len(body), "sha256": digest(body), "originalPath": original_names[name]}
    # Parse the original plist inputs; no entitlements are rewritten or synthesized.
    import plistlib
    plistlib.loads(original["Info.plist"])
    entitlements = plistlib.loads(original["NativeTestHost.entitlements"])
    expected = "$(AppIdentifierPrefix)$(PRODUCT_BUNDLE_IDENTIFIER)"
    if entitlements != {"application-identifier": expected, "keychain-access-groups": [expected]}:
        raise ValueError("Original native host entitlements changed")
    # The original dynamic NotebookKit product needs its original resource
    # finalization before CodeSignOnCopy embeds it in this empty native host.
    # Read the exact selected Git blobs; a sparse consumer checkout need not
    # materialize the product app's Config directory to reuse this script.
    support_paths = {
        "notebookkit-resources.sh": "Config/notebookkit-resources.sh",
        "PrivacyInfo.xcprivacy": "Packages/NotebookKit/PrivacyInfo.xcprivacy",
    }
    support = {}
    for name, relative in support_paths.items():
        body = git(notebook, "show", args.notebook_revision + ":" + relative)
        physical = notebook / relative
        if physical.exists() and physical.read_bytes() != body:
            raise ValueError("Original Notebook resource input changed: " + str(physical))
        support[name] = body
        inputs[str(physical)] = {"bytes": len(body), "sha256": digest(body),
            "originalPath": relative, "gitRevision": args.notebook_revision}
    if digest(support["notebookkit-resources.sh"]) !=             "fa8b698d3df63e2a63b871c5634fcc79e74e87730d6f2ff70e736ff6a7042971":
        raise ValueError("Unexpected original NotebookKit resource script")
    plistlib.loads(support["PrivacyInfo.xcprivacy"])
    objects = {}
    def object_id(label):
        return hashlib.sha1(("NotebookNativeValidation:" + label).encode()).hexdigest()[:24].upper()
    def add(label, kind, **fields):
        key = object_id(label)
        if key in objects:
            raise ValueError("Duplicate project object")
        objects[key] = {"isa": kind, **fields}
        return key
    host = object_id("host")
    unit = object_id("unit")
    project = object_id("project")
    host_ref = add("host-product", "PBXFileReference", explicitFileType="wrapper.application",
        includeInIndex=0, path="NotebookNativeTestHost.app", sourceTree="BUILT_PRODUCTS_DIR")
    unit_ref = add("unit-product", "PBXFileReference", explicitFileType="wrapper.cfbundle",
        includeInIndex=0, path="NotebookUnifiedNativeHostTests.xctest", sourceTree="BUILT_PRODUCTS_DIR")
    host_file = add("host-file", "PBXFileReference", lastKnownFileType="sourcecode.swift",
        path="OriginalHost/AnyNativeTestHostApp.swift", sourceTree="<group>")
    test_file = add("test-file", "PBXFileReference", lastKnownFileType="sourcecode.swift",
        path=os.path.relpath(notebook / test_relative, output), sourceTree="<group>")
    host_build = add("host-build", "PBXBuildFile", fileRef=host_file)
    test_build = add("test-build", "PBXBuildFile", fileRef=test_file)
    products, references, frameworks = [], [], []
    for name, root in roots.items():
        reference = add("package-" + name, "XCLocalSwiftPackageReference",
            relativePath=os.path.relpath(root, output))
        product = add("product-" + name, "XCSwiftPackageProductDependency",
            package=reference, productName=name)
        references.append(reference); products.append(product)
        frameworks.append(add("framework-" + name, "PBXBuildFile", productRef=product))
    def phase(label, kind, files):
        return add(label, kind, buildActionMask=2147483647, files=files,
            runOnlyForDeploymentPostprocessing=0)
    notebook_product = object_id("product-NotebookKit")
    host_notebook = add("host-notebook-framework", "PBXBuildFile", productRef=notebook_product)
    embed_notebook = add("embed-notebook-framework", "PBXBuildFile",
        productRef=notebook_product, settings={"ATTRIBUTES": ["CodeSignOnCopy"]})
    original_resources = add("original-notebook-resources", "PBXShellScriptBuildPhase",
        buildActionMask=2147483647, files=[], inputFileListPaths=[],
        inputPaths=[
            "$(SRCROOT)/OriginalNotebookSupport/notebookkit-resources.sh",
            "$(SRCROOT)/OriginalNotebookSupport/PrivacyInfo.xcprivacy",
            "$(TARGET_BUILD_DIR)/$(UNLOCALIZED_RESOURCES_FOLDER_PATH)/NotebookKit_NotebookKit.bundle",
            "$(TARGET_BUILD_DIR)/$(UNLOCALIZED_RESOURCES_FOLDER_PATH)/SwiftMath_SwiftMath.bundle",
        ], name="NotebookKit's resources", outputFileListPaths=[],
        outputPaths=["$(DERIVED_FILE_DIR)/notebookkit-resources.stamp"],
        runOnlyForDeploymentPostprocessing=0, shellPath="/bin/sh",
        shellScript='/bin/sh "$SRCROOT/OriginalNotebookSupport/notebookkit-resources.sh"\n')
    embed = add("host-embed-frameworks", "PBXCopyFilesBuildPhase",
        buildActionMask=2147483647, dstPath="", dstSubfolderSpec=10,
        files=[embed_notebook], name="Embed Frameworks",
        runOnlyForDeploymentPostprocessing=0)
    host_phases = [phase("host-sources", "PBXSourcesBuildPhase", [host_build]),
        phase("host-frameworks", "PBXFrameworksBuildPhase", [host_notebook]),
        phase("host-resources", "PBXResourcesBuildPhase", []),
        original_resources, embed]
    unit_phases = [phase("unit-sources", "PBXSourcesBuildPhase", [test_build]),
        phase("unit-frameworks", "PBXFrameworksBuildPhase", frameworks),
        phase("unit-resources", "PBXResourcesBuildPhase", [])]
    # These settings retain the original hosted target's Swift/Cxx, keychain and
    # bundle-loader shape. Only the isolated consumer target identities differ.
    common = dict(CLANG_ENABLE_MODULES="YES", SDKROOT="iphoneos",
        IPHONEOS_DEPLOYMENT_TARGET="27.0", SWIFT_VERSION="6.0",
        SWIFT_STRICT_CONCURRENCY="complete")
    platform = dict(TARGETED_DEVICE_FAMILY="1,2",
        SUPPORTED_PLATFORMS="iphoneos iphonesimulator", SUPPORTS_MACCATALYST="NO",
        CODE_SIGN_STYLE="Automatic", GENERATE_INFOPLIST_FILE="YES")
    host_settings = dict(platform, ENABLE_USER_SCRIPT_SANDBOXING="NO",
        PRODUCT_BUNDLE_IDENTIFIER="io.notebook.native.testhost",
        PRODUCT_NAME="$(TARGET_NAME)", PRODUCT_MODULE_NAME="NotebookNativeTestHost",
        INFOPLIST_FILE="OriginalHost/Info.plist",
        INFOPLIST_KEY_CFBundleDisplayName="Notebook Native Test Host",
        INFOPLIST_KEY_UILaunchScreen_Generation="YES",
        INFOPLIST_KEY_UIApplicationSceneManifest_Generation="YES",
        INFOPLIST_KEY_NSLocalNetworkUsageDescription="Run native synchronization integration tests.",
        CODE_SIGN_ENTITLEMENTS="OriginalHost/NativeTestHost.entitlements",
        CODE_SIGN_INJECT_BASE_ENTITLEMENTS="YES",
        CURRENT_PROJECT_VERSION="1", MARKETING_VERSION="0.1.0",
        LD_RUNPATH_SEARCH_PATHS=["$(inherited)", "@executable_path/Frameworks"])
    unit_settings = dict(platform, SWIFT_OBJC_INTEROP_MODE="objcxx",
        CLANG_CXX_LANGUAGE_STANDARD="gnu++20",
        PRODUCT_BUNDLE_IDENTIFIER="io.notebook.native.hostedtests",
        PRODUCT_NAME="$(TARGET_NAME)", PRODUCT_MODULE_NAME="NotebookUnifiedNativeHostTests",
        TEST_HOST="$(BUILT_PRODUCTS_DIR)/NotebookNativeTestHost.app/NotebookNativeTestHost",
        BUNDLE_LOADER="$(TEST_HOST)",
        LD_RUNPATH_SEARCH_PATHS=["$(inherited)", "@executable_path/Frameworks",
            "@loader_path/Frameworks"])
    def configurations(label, settings):
        configs = []
        for mode in ("Debug", "Release"):
            values = dict(settings)
            if label == "project":
                values.update(SWIFT_OPTIMIZATION_LEVEL="-Onone" if mode == "Debug" else "-O",
                    DEBUG_INFORMATION_FORMAT="dwarf" if mode == "Debug" else "dwarf-with-dsym")
                if mode == "Debug":
                    values.update(ENABLE_TESTABILITY="YES",
                        SWIFT_ACTIVE_COMPILATION_CONDITIONS="DEBUG $(inherited)", ONLY_ACTIVE_ARCH="YES")
            configs.append(add(label + "-" + mode, "XCBuildConfiguration",
                name=mode, buildSettings=values))
        return add(label + "-configurations", "XCConfigurationList",
            buildConfigurations=configs, defaultConfigurationIsVisible=0,
            defaultConfigurationName="Debug")
    proxy = add("host-proxy", "PBXContainerItemProxy", containerPortal=project,
        proxyType=1, remoteGlobalIDString=host, remoteInfo="NotebookNativeTestHost")
    dependency = add("host-dependency", "PBXTargetDependency", target=host, targetProxy=proxy)
    add("host", "PBXNativeTarget", name="NotebookNativeTestHost",
        buildConfigurationList=configurations("host", host_settings),
        buildPhases=host_phases, buildRules=[], dependencies=[],
        packageProductDependencies=[notebook_product],
        productName="NotebookNativeTestHost", productReference=host_ref,
        productType="com.apple.product-type.application")
    add("unit", "PBXNativeTarget", name="NotebookUnifiedNativeHostTests",
        buildConfigurationList=configurations("unit", unit_settings),
        buildPhases=unit_phases, buildRules=[], dependencies=[dependency],
        packageProductDependencies=products, productName="NotebookUnifiedNativeHostTests",
        productReference=unit_ref, productType="com.apple.product-type.bundle.unit-test")
    product_group = add("products", "PBXGroup", name="Products",
        children=[host_ref, unit_ref], sourceTree="<group>")
    main_group = add("main-group", "PBXGroup",
        children=[host_file, test_file, product_group], sourceTree="<group>")
    add("project", "PBXProject", attributes={
        "LastUpgradeCheck": "2700", "TargetAttributes": {
            host: {"CreatedOnToolsVersion": "27.0", "SystemCapabilities": {
                "com.apple.Keychain": {"enabled": 1}}},
            unit: {"CreatedOnToolsVersion": "27.0", "TestTargetID": host}}},
        buildConfigurationList=configurations("project", common),
        compatibilityVersion="Xcode 16.0", developmentRegion="he",
        hasScannedForEncodings=0, knownRegions=["en", "he", "Base"],
        mainGroup=main_group, productRefGroup=product_group, projectDirPath="",
        projectRoot="", packageReferences=references, targets=[host, unit])
    document = dict(archiveVersion=1, classes={}, objectVersion=77,
        objects=objects, rootObject=project)
    output.mkdir(parents=True)
    original_dir = output / "OriginalHost"; original_dir.mkdir()
    for name, body in original.items():
        (original_dir / name).write_bytes(body)
    support_dir = output / "OriginalNotebookSupport"; support_dir.mkdir()
    for name, body in support.items():
        (support_dir / name).write_bytes(body)
    project_dir = output / "NotebookUnifiedNativeHost.xcodeproj"; project_dir.mkdir()
    (project_dir / "project.pbxproj").write_text("// !$*UTF8*$!\n" + plist(document) + "\n")
    scheme = ET.Element("Scheme", LastUpgradeVersion="2700", version="1.7")
    build = ET.SubElement(scheme, "BuildAction", parallelizeBuildables="NO",
        buildImplicitDependencies="YES")
    entries = ET.SubElement(build, "BuildActionEntries")
    def ref(parent, identifier, name, product):
        ET.SubElement(parent, "BuildableReference", BuildableIdentifier="primary",
            BlueprintIdentifier=identifier, BuildableName=product,
            BlueprintName=name, ReferencedContainer="container:NotebookUnifiedNativeHost.xcodeproj")
    for identifier, name, product in ((host, "NotebookNativeTestHost", "NotebookNativeTestHost.app"),
            (unit, "NotebookUnifiedNativeHostTests", "NotebookUnifiedNativeHostTests.xctest")):
        entry = ET.SubElement(entries, "BuildActionEntry", buildForTesting="YES",
            buildForRunning="NO", buildForProfiling="NO", buildForArchiving="NO", buildForAnalyzing="YES")
        ref(entry, identifier, name, product)
    action = ET.SubElement(scheme, "TestAction", buildConfiguration="Debug",
        selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB",
        selectedLauncherIdentifier="Xcode.IDEFoundation.Launcher.LLDB",
        shouldUseLaunchSchemeArgsEnv="YES")
    testables = ET.SubElement(action, "Testables")
    testable = ET.SubElement(testables, "TestableReference", skipped="NO", parallelizable="NO")
    ref(testable, unit, "NotebookUnifiedNativeHostTests", "NotebookUnifiedNativeHostTests.xctest")
    schemes = project_dir / "xcshareddata/xcschemes"; schemes.mkdir(parents=True)
    ET.indent(scheme)
    ET.ElementTree(scheme).write(schemes / "NotebookUnifiedNativeHost.xcscheme",
        encoding="utf-8", xml_declaration=True)
    receipt = dict(status="SOURCE_ONLY_NOT_BUILT", notebookRevision=args.notebook_revision,
        unifiedRevision=unified_revision, torahRevision=TORAH_REVISION, selector=selector, fixture=fixture,
        originalHostFiles=original_names, originalNotebookSupportFiles=support_paths,
        originalNotebookResourceScriptSHA256=digest(support["notebookkit-resources.sh"]),
        notebookResourcesFinalizedBeforeSignedEmbed=True, inputs=inputs,
        originalArtifactProfile="verified-unified-managed-complete-rich-v1",
        environment={"NOTEBOOK_UNIFIED_DOCUMENTS_ROOT": str(unified),
            "TORAH_INSPECTOR_KIT_ROOT": str(torah),
            "PINKHA_ANY_NATIVE_ARTIFACT": "verified-unified-managed-complete-rich-v1"},
        project=str(project_dir), sourceOnly=True, appleBuildInvoked=False, nativeInvoked=False)
    (output / "PREPARED.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: receipt[k] for k in (
        "status", "notebookRevision", "unifiedRevision", "torahRevision", "selector", "project")}))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("notebook-root", "notebook-revision", "unified-root", "torah-root", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--fixture", choices=sorted(TEST_FIXTURES), default="managed-editor")
    prepare(parser.parse_args())
