"""Explicit macOS Xcode binding for the original five action and three composer application-hosted cases."""
from pathlib import Path
from collections import Counter
import json, os, plistlib, re, subprocess, time
from ci_support import SOURCE_SHA, context, sha, save, now, checked_output
from product_retention import product_manifest

HOST = "NotebookMiniAppsActionNativeHost"
TARGET = "NotebookMiniAppsActionNativeTests"
MODULE = "NotebookInlineMiniAppsTests"
TEST_CLASSES = ("NotebookMiniAppActionOwnershipTests", "NotebookMiniAppComposerLifecycleTests")
PROJECT_REL = "Packages/NotebookHanlinMiniApps/NativeTests/macOS/" + HOST + ".xcodeproj"
SEED_REL = PROJECT_REL + "/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
SEED_SHA = "af310a76bacc76462ec56ce03593c27b9deab00aab35553740f352df337a2bdd"
HERE = Path(__file__).resolve().parent

def seed_metadata(root, source, *, require_resolved=False):
    original = HERE / "original-Package.resolved"
    assert sha(original) == SEED_SHA
    actual = Path(source) / SEED_REL
    seed_value = json.loads(original.read_bytes())
    actual_value = json.loads(actual.read_bytes())
    assert len(seed_value["pins"]) == 23
    # Only Xcode's generated root metadata is allowed to differ. All dependency
    # entries, schema version and other values stay exactly equal to the donor.
    assert {k:v for k,v in actual_value.items() if k != "originHash"} == {
        k:v for k,v in seed_value.items() if k != "originHash"}
    if actual.read_bytes() != original.read_bytes():
        if actual_value.get("originHash") != seed_value.get("originHash"):
            assert re.fullmatch(r"[0-9a-f]{64}", actual_value.get("originHash", ""))
        assert (Path(root) / "RESOLVE-COMMAND.json").is_file()
        recipe = json.loads((Path(root) / "RESOLVE-COMMAND.json").read_text())
        assert recipe["seedSHA256"] == SEED_SHA and recipe["manualLockMutation"] is False
        assert recipe["command"] == xcode_command(root, "resolve")
        commands = [json.loads(line) for line in (Path(root)/"OWNED-CHILDREN.jsonl").read_text().splitlines()]
        actual_resolves = [row for row in commands if row["kind"]=="exited" and row["command"]==recipe["command"]]
        assert len(actual_resolves)==1 and actual_resolves[0]["returnCode"]==0
        assert actual_resolves[0]["reaped"] and actual_resolves[0]["identityQualified"]
    frozen = Path(root) / "RESOLVE-RESULT.json"
    if frozen.exists() or require_resolved:
        recorded = json.loads(frozen.read_text())
        assert recorded["lockSHA256"] == sha(actual), "Resolved project lock changed after resolution"
        assert recorded["pins"] == actual_value["pins"]
    return {"seedSHA256": SEED_SHA, "actualSHA256": sha(actual),
            "byteIdentical": actual.read_bytes() == original.read_bytes(),
            "pinsExact": True, "pinCount": 23,
            "seedOriginHash": seed_value.get("originHash"),
            "actualOriginHash": actual_value.get("originHash"),
            "originHashChangedOnlyByOriginalResolver": actual.read_bytes() != original.read_bytes()}

def xcode_command(root, action):
    c = context(root)
    project = Path(c["source"]) / PROJECT_REL
    plan = json.loads((Path(root) / "storage-plan.json").read_text())
    assert all(plan[k] == str(Path(root) / k) for k in ("derived", "packages", "sources"))
    common = ["/usr/bin/xcodebuild", "-project", str(project), "-scheme", HOST,
              "-configuration", "Debug", "-destination", "platform=macOS,arch=arm64",
              "-disableAutomaticPackageResolution", "-onlyUsePackageVersionsFromResolvedFile",
              "-skipPackageUpdates", "-derivedDataPath", plan["derived"],
              "-clonedSourcePackagesDirPath", plan["sources"], "-packageCachePath", plan["packages"]]
    if action == "resolve":
        return common + ["-resolvePackageDependencies"]
    if action == "settings":
        # Xcode man: showBuildSettings does not execute an action; test selects
        # the unchanged scheme TestAction so host and test settings are present.
        return common + ["-showBuildSettings", "-json", "test"]
    assert action == "build"
    return common + ["ARCHS=arm64", "-jobs", "1", "-parallel-testing-enabled", "NO",
                     "-resultBundlePath", str(Path(root) / "Build.xcresult"), "build-for-testing"]

def location_key(value):
    return value.rstrip('/').removesuffix('.git').lower()

def verify_dependencies(root, source, plan):
    seed_metadata(root, source)
    root = Path(root).resolve(strict=True)
    assert all(plan[k] == str(root / k) for k in ("sources", "packages", "derived"))
    for key in ("sources", "packages"):
        private = root / key
        assert private.is_dir() and not private.is_symlink() and private.resolve() == private
    expected = {p["identity"]:p for p in json.loads((HERE/"original-Package.resolved").read_text())["pins"]}
    assert len(expected) == 23
    by_location = {location_key(pin["location"]):identity for identity,pin in expected.items()}
    assert len(by_location) == 23
    token = str(os.getpid()) + "-" + str(time.time_ns())
    capture_name = "DEPENDENCY-PROVENANCE-" + token + ".json"
    validation_name = "DEPENDENCY-VALIDATION-" + token + ".json"
    report = {"schema":1, "at":now(), "sourceSHA":SOURCE_SHA, "seedSHA256":SEED_SHA,
              "status":"COLLECTING", "expectedIdentities":sorted(expected), "errors":[],
              "checkouts":[], "packageRepositories":[], "sourceRepositories":[]}
    def persist():
        save(root, capture_name, report)
    def query(record, name, args):
        command = ["/usr/bin/env", "GIT_NO_LAZY_FETCH=1", "GIT_OPTIONAL_LOCKS=0",
                   "/usr/bin/git", "--no-optional-locks", "-C", record["path"], *args]
        value = {"command":command}
        try:
            value.update(stdout=checked_output(command, timeout=20), exitCode=0)
        except (OSError, subprocess.SubprocessError) as error:
            value["error"] = repr(error)
            report["errors"].append({"path":record["path"], "query":name, "error":repr(error)})
        record.setdefault("git", {})[name] = value
        return value.get("stdout")
    def value(record, key):
        return record["git"][key]["stdout"].strip()
    def entries(folder, label):
        report[label+"Folder"] = str(folder)
        if not folder.is_dir() or folder.is_symlink() or folder.resolve().parent != folder.parent.resolve():
            report["errors"].append({"folder":str(folder), "error":"Missing or symlinked private dependency folder"})
            persist()
            return []
        values = sorted(folder.iterdir())
        report[label+"Entries"] = [{"name":p.name, "directory":p.is_dir(), "symlink":p.is_symlink()} for p in values]
        return values
    def private_record(path, folder):
        record = {"path":str(path), "name":path.name}
        if not path.is_dir() or path.is_symlink() or path.resolve().parent != folder.resolve():
            report["errors"].append({"path":str(path), "error":"Dependency path is not a direct private directory"})
            record["invalidPath"] = True
        return record
    def local_path(value):
        if isinstance(value,str) and Path(value).is_absolute():
            path = Path(value)
            if str(path)==value and path.resolve()==path and not path.is_symlink():
                return str(path)
        return None

    # Retain the exact original workspace-state bytes and every dependency's
    # metadata before applying any URL/pin guard. A first mismatch must not erase
    # the remaining22 observations. No reconstruction of the prior failed VM.
    workspace_path = Path(plan["sources"]) / "workspace-state.json"
    workspace = None
    try:
        assert workspace_path.is_file() and not workspace_path.is_symlink()
        raw = workspace_path.read_bytes()
        raw_name = "DEPENDENCY-WORKSPACE-" + token + ".json"
        (root/raw_name).write_bytes(raw)
        report["workspace"] = {"path":str(workspace_path), "rawReceipt":raw_name, "sha256":sha(root/raw_name)}
        workspace = json.loads(raw)
    except (OSError, ValueError, AssertionError) as error:
        report["errors"].append({"path":str(workspace_path), "error":repr(error)})
    persist()
    folder = Path(plan["sources"]) / "checkouts"
    for path in entries(folder, "checkout"):
        record = private_record(path,folder)
        record["identity"] = path.name.lower()
        if not record.get("invalidPath"):
            for key,args in [("head",["rev-parse","HEAD"]),
                             ("status",["status","--porcelain=v1","--untracked-files=all"]),
                             ("origin",["config","--get","remote.origin.url"]),
                             ("headAfter",["rev-parse","HEAD"])]:
                query(record,key,args)
        report["checkouts"].append(record)
        persist()

    # The accepted original UIKit cache_snapshot route verifies the remote URL
    # on the bare package repository, then cat-file checks the exact pinned
    # commit. Its4-pin binding is explicitly widened to this same original23-pin
    # graph; normalization is the original location_key without new URL aliases.
    package_folder = Path(plan["packages"]) / "repositories"
    for path in entries(package_folder, "packageRepository"):
        if not path.is_dir() and not path.is_symlink():
            continue  # Original cache_snapshot ignores ordinary non-directory entries.
        record = private_record(path,package_folder)
        if not record.get("invalidPath"):
            query(record,"bare",["rev-parse","--is-bare-repository"])
            origin = query(record,"origin",["config","--get","remote.origin.url"])
            identity = by_location.get(location_key(origin.strip())) if origin is not None else None
            record["candidateIdentity"] = identity
            if identity is not None:
                query(record,"commit",["cat-file","-e",expected[identity]["state"]["revision"]+"^{commit}"])
        report["packageRepositories"].append(record)
        persist()
    package_by_path = {r["path"]:r.get("candidateIdentity") for r in report["packageRepositories"]}
    source_folder = Path(plan["sources"]) / "repositories"
    for path in entries(source_folder, "sourceRepository"):
        if not path.is_dir() and not path.is_symlink():
            continue
        record = private_record(path,source_folder)
        if not record.get("invalidPath"):
            query(record,"bare",["rev-parse","--is-bare-repository"])
            origin = query(record,"origin",["config","--get","remote.origin.url"])
            identity = None
            if origin is not None:
                origin = origin.strip()
                identity = by_location.get(location_key(origin)) or package_by_path.get(local_path(origin))
            record["candidateIdentity"] = identity
            if identity is not None:
                query(record,"commit",["cat-file","-e",expected[identity]["state"]["revision"]+"^{commit}"])
        report["sourceRepositories"].append(record)
        persist()
    report.update(status="COLLECTED", collectedAt=now())
    persist()
    qualification = {"schema":1, "at":now(), "sourceSHA":SOURCE_SHA, "status":"UNQUALIFIED",
                     "capture":capture_name, "captureSHA256":sha(root/capture_name)}
    try:
        assert not report["errors"], ("Incomplete dependency observations", capture_name, report["errors"])
        assert len(report["checkouts"]) == len(expected) == 23
        remote = [r for r in workspace["object"]["dependencies"] if r["packageRef"]["kind"]=="remoteSourceControl"]
        assert len(remote)==23
        workspace_by_identity = {}
        for dependency in remote:
            reference = dependency["packageRef"]
            identity = reference["identity"]
            assert identity in expected and identity not in workspace_by_identity, ("Unexpected/duplicate workspace dependency", identity)
            pin = expected[identity]
            assert dependency["state"]["name"]=="sourceControlCheckout" and dependency.get("basedOn") is None
            assert dependency["state"]["checkoutState"]==pin["state"], ("Workspace revision/state mismatch", identity)
            assert location_key(reference["location"])==location_key(pin["location"]), ("Workspace remote URL mismatch", identity, reference["location"], pin["location"])
            subpath = dependency["subpath"]
            assert isinstance(subpath,str) and subpath not in ("",".","..") and Path(subpath).name==subpath
            workspace_by_identity[identity] = dependency
        assert set(workspace_by_identity)==set(expected)
        def bare_map(records, label):
            assert len(records)==23, (label,len(records))
            found = {}
            for record in records:
                identity = record.get("candidateIdentity")
                assert identity in expected and identity not in found, ("Unexpected/duplicate "+label,record)
                assert value(record,"bare")=="true", ("Non-bare "+label,record)
                assert record["git"]["commit"]["exitCode"]==0
                found[identity]=record
            assert set(found)==set(expected)
            return found
        package_repositories = bare_map(report["packageRepositories"],"package repository")
        source_repositories = bare_map(report["sourceRepositories"],"source repository")
        found = []
        for record in report["checkouts"]:
            identity = record["identity"]
            assert identity in expected and identity not in {r["identity"] for r in found},record
            pin = expected[identity]
            dependency = workspace_by_identity[identity]
            assert Path(record["path"])==folder/dependency["subpath"], ("Workspace checkout path mismatch",identity)
            revision,status,origin = value(record,"head"),record["git"]["status"]["stdout"],value(record,"origin")
            assert revision==pin["state"]["revision"] and not status, (identity,revision,status)
            assert value(record,"headAfter")==revision, ("Checkout HEAD changed",identity)
            package_repo,source_repo = package_repositories[identity],source_repositories[identity]
            package_origin,source_origin = value(package_repo,"origin"),value(source_repo,"origin")
            assert location_key(package_origin)==location_key(pin["location"]), ("Bare package remote mismatch",identity,package_origin)
            source_remote = location_key(source_origin)==location_key(pin["location"])
            assert source_remote or local_path(source_origin)==package_repo["path"], ("Bare source origin escaped original package repository",identity,source_origin)
            direct = location_key(origin)==location_key(pin["location"])
            assert direct or local_path(origin)==source_repo["path"], ("Checkout origin escaped original source repository",identity,origin)
            found.append({"identity":identity,"path":record["path"],"revision":revision,"status":status,
                          "location":pin["location"],"expectedPin":pin,"workspaceLocation":dependency["packageRef"]["location"],
                          "checkoutOrigin":origin,"originRoute":"direct-remote" if direct else "private-source-bare",
                          "sourceRepository":source_repo["path"],"sourceRepositoryOrigin":source_origin,
                          "packageRepository":package_repo["path"],"packageRepositoryOrigin":package_origin})
        assert {r["identity"] for r in found}==set(expected)
        qualification.update(status="VERIFIED", dependencyCount=23, dependencies=found,
                             workspaceSHA256=report["workspace"]["sha256"],
                             exactPinnedHEADsAndCleanCheckouts=True, originalRemoteURLProvenance=True)
        return found
    except BaseException as error:
        qualification["error"] = repr(error)
        raise
    finally:
        qualification["endedAt"] = now()
        save(root,validation_name,qualification)

def decode_build_settings(text):
    # Keep raw merged diagnostics. Accept exactly one complete Xcode target
    # settings array, without requiring stderr warnings to be valid JSON.
    decoder = json.JSONDecoder()
    candidates = []
    for offset,char in enumerate(text):
        if char!="[":
            continue
        try:
            value,length=decoder.raw_decode(text[offset:])
        except json.JSONDecodeError:
            continue
        if (isinstance(value,list) and value and all(isinstance(r,dict) and
                isinstance(r.get("target"),str) and isinstance(r.get("buildSettings"),dict) for r in value)):
            candidates.append((value,offset,length))
    assert len(candidates)==1,("Expected exactly one actual Xcode settings array",len(candidates))
    return candidates[0]

def validate_build_settings(root, text):
    c = context(root)
    data, json_offset, json_length = decode_build_settings(text)
    by_target = {r["target"]:r["buildSettings"] for r in data}
    assert HOST in by_target and TARGET in by_target
    host, test = by_target[HOST], by_target[TARGET]
    products = Path(root) / "derived/Build/Products/Debug"
    executable = products / (HOST + ".app") / "Contents/MacOS" / HOST
    assert test["PRODUCT_MODULE_NAME"] == MODULE
    assert test["TEST_HOST"] == str(executable) and test["BUNDLE_LOADER"] == str(executable)
    assert test["ENABLE_TESTABILITY"] == "YES"
    sdk_path = checked_output(["/usr/bin/xcrun","--sdk","macosx","--show-sdk-path"]).strip()
    assert Path(test["SDKROOT"]).is_absolute()
    assert Path(test["SDKROOT"]).resolve(strict=True)==Path(sdk_path).resolve(strict=True)
    assert host["PRODUCT_BUNDLE_IDENTIFIER"] == "com.itorah.notebook.miniapps-action-host.9a2a7bf0"
    assert test["PRODUCT_BUNDLE_IDENTIFIER"] == host["PRODUCT_BUNDLE_IDENTIFIER"] + ".tests"
    assert host["PRODUCT_NAME"] == HOST and host["PRODUCT_MODULE_NAME"] == HOST
    assert str(Path(c["source"]) / PROJECT_REL) == host["PROJECT_FILE_PATH"]
    result = {"at":now(),"host":host,"test":test,"originalTestHostBinding":True,
              "settingsJSONOffset":json_offset,"settingsJSONLength":json_length,"actualSDKPath":sdk_path}
    save(root, "ACTUAL-HOST-BUILD-SETTINGS.json", result)
    return result

def descriptor_layout(products, target):
    products = Path(products).resolve(strict=True)
    app = (products / "Debug" / (HOST + ".app")).resolve(strict=True)
    app_binary = app / "Contents/MacOS" / HOST
    assert target["BlueprintName"] == TARGET and target["ProductModuleName"] == MODULE
    assert not target.get("IsUITestBundle", False)
    assert not target.get("UseDestinationArtifacts", False)
    assert not target.get("UITargetAppPath")
    assert not target.get("SkipTestIdentifiers"), "Generated descriptor skips original cases"
    def expand(value, host_directory):
        assert isinstance(value, str)
        path = value.replace("__TESTROOT__", str(products)).replace("__TESTHOST__", str(host_directory))
        assert "__" not in path, ("Unknown original descriptor placeholder", value)
        result = Path(path).resolve(strict=True)
        assert result.is_relative_to(products)
        return result
    host_path = expand(target["TestHostPath"], app)
    assert host_path in (app, app_binary), ("Descriptor selected a non-application test host", host_path)
    host_directory = host_path if host_path.is_dir() else host_path.parent
    test_bundle = expand(target["TestBundlePath"], host_directory)
    allowed = ((products/"Debug"/(TARGET+".xctest")).resolve(),
               (app/"Contents/PlugIns"/(TARGET+".xctest")).resolve())
    assert test_bundle in allowed and test_bundle.is_dir(), test_bundle
    if target.get("TestHostBundleIdentifier"):
        assert target["TestHostBundleIdentifier"] == "com.itorah.notebook.miniapps-action-host.9a2a7bf0"
    return app, test_bundle

def verify_built_host(root, *, admission=False):
    products = Path(root) / "derived/Build/Products"
    descriptors = sorted(products.glob("*.xctestrun"))
    assert len(descriptors) == 1, ("Ambiguous original descriptor", descriptors)
    descriptor = descriptors[0]
    value = plistlib.loads(descriptor.read_bytes())
    targets = [t for conf in value.get("TestConfigurations", []) for t in conf.get("TestTargets", [])]
    if not targets:
        targets = [v for k,v in value.items() if k != "__xctestrun_metadata__" and
                   isinstance(v,dict) and "TestBundlePath" in v]
    assert len(targets) == 1
    app, test = descriptor_layout(products, targets[0])
    signatures, binaries = [], []
    for bundle, expected_name, expected_id in [
        (app, HOST, "com.itorah.notebook.miniapps-action-host.9a2a7bf0"),
        (test, TARGET, "com.itorah.notebook.miniapps-action-host.9a2a7bf0.tests")]:
        info_path = bundle / "Contents/Info.plist"
        info = plistlib.loads(info_path.read_bytes())
        assert info["CFBundleExecutable"] == expected_name and info["CFBundleIdentifier"] == expected_id
        executable = bundle / "Contents/MacOS" / info["CFBundleExecutable"]
        assert executable.is_file() and not executable.is_symlink()
        architecture = checked_output(["/usr/bin/lipo","-archs",str(executable)]).strip()
        assert architecture == "arm64"
        command = ["/usr/bin/codesign","--verify","--strict","--verbose=3",str(bundle)]
        completed = subprocess.run(command,capture_output=True,text=True,timeout=30)
        signatures.append({"command":command,"exitCode":completed.returncode,"stdout":completed.stdout,"stderr":completed.stderr})
        assert completed.returncode == 0
        binaries.append({"bundle":str(bundle),"executable":str(executable),"sha256":sha(executable),
                         "bytes":executable.stat().st_size,"bundleID":info["CFBundleIdentifier"],
                         "infoSHA256":sha(info_path),"architecture":architecture})
    command = ["/usr/bin/codesign","--verify","--deep","--strict","--verbose=3",str(app)]
    completed = subprocess.run(command,capture_output=True,text=True,timeout=30)
    signatures.append({"command":command,"exitCode":completed.returncode,"stdout":completed.stdout,"stderr":completed.stderr})
    assert completed.returncode == 0
    # Keep the original empty PBX resource phases. Inspect the actual SwiftPM
    # products instead of copying the UIKit packaging script into this macOS host.
    bundles = sorted(p for p in (products/"Debug").rglob("*.bundle") if p.is_dir() and not p.is_symlink())
    required = {"NotebookKit_NotebookKit.bundle","SwiftMath_SwiftMath.bundle",
                "NotebookHanlinMiniApps_NotebookMiniAppsHost.bundle"}
    assert required.issubset({p.name for p in bundles}), [str(p) for p in bundles]
    resources = [{"path":str(p),"name":p.name,"files":product_manifest(p)} for p in bundles]
    assert all(x["files"] for x in resources)
    frameworks = sorted(p for p in app.rglob("*.framework") if p.is_dir() and not p.is_symlink())
    framework_records = [{"path":str(p),"files":product_manifest(p)} for p in frameworks]
    result = {"sourceSHA":SOURCE_SHA,"descriptor":{"path":str(descriptor),"sha256":sha(descriptor),
               "format":value.get("__xctestrun_metadata__"),"targets":targets,"modified":False},
              "app":str(app),"testBundle":str(test),"binaries":binaries,"signatures":signatures,
              "resources":resources,"frameworks":framework_records,"appFiles":product_manifest(app),
              "testBundleFiles":product_manifest(test),"actualResourceLocationsPreserved":True,
              "runtimeLoading":"NOT_PROVEN_BY_BFT","notebookkitResourcesScriptInjected":False}
    if admission:
        original = json.loads((Path(root)/"BUILT-HOST.json").read_text())
        assert {k:v for k,v in result.items() if k!="signatures"} == {k:v for k,v in original.items() if k!="signatures"}
        save(root, "HOST-ADMISSION.json", result)
    else:
        save(root, "BUILT-HOST.json", result)
    return result

def case_method(identifier):
    assert isinstance(identifier, str)
    value = identifier.removesuffix("()")
    match = re.fullmatch(r"(?:(?:NotebookInlineMiniAppsTests[./])?(NotebookMiniAppActionOwnershipTests|NotebookMiniAppComposerLifecycleTests)/)(test\w+)", value)
    if not match:
        raise ValueError("Unknown or foreign XCTest identity: " + value)
    return match.group(1) + "/" + match.group(2)

def qualify_xcresult(summary, tree, log_text, methods):
    expected = Counter(methods)
    assert len(expected) == len(methods) == 8 and all(count == 1 for count in expected.values())
    assert summary["passedTests"] == 8 and summary["failedTests"] == summary["skippedTests"] == 0
    if "totalTestCount" in summary:
        assert summary["totalTestCount"] == 8
    cases = []
    def walk(node):
        if isinstance(node, dict):
            if node.get("nodeType") == "Test Case":
                identity = node.get("nodeIdentifier") or node.get("testIdentifier")
                cases.append({"identity":identity,"method":case_method(identity),"result":node.get("result")})
            for value in node.values():
                if isinstance(value,(list,dict)):
                    walk(value)
        elif isinstance(node,list):
            for child in node:
                walk(child)
    assert isinstance(tree,dict) and isinstance(tree.get("testNodes"),list)
    walk(tree["testNodes"])
    assert Counter(row["method"] for row in cases) == expected
    assert all(row["result"]=="Passed" for row in cases)
    raw = observed_cases(log_text)
    assert not raw["rejected"] and Counter(raw["started"])==expected and Counter(raw["passed"])==expected
    return {"exactCaseCount":8,"cases":cases,"startedExactlyOnce":True,"passedExactlyOnce":True,
            "skipped":0,"unexpectedCases":[],"testCaseLines":raw["testCaseLines"]}

def observed_cases(text):
    started, passed, rejected, lines = [], [], [], []
    pattern = re.compile(r"Test Case '-\[(?:(\w+)\.)?(\w+) (\w+)\]' (started|passed|failed|skipped)")
    for line in text.splitlines():
        match = pattern.search(line)
        if not match:
            continue
        module, case_class, method, outcome = match.groups()
        lines.append(line)
        assert module in (None,MODULE) and case_class in TEST_CLASSES, line
        method=case_class+"/"+method
        if outcome=="started":
            started.append(method)
        elif outcome=="passed":
            passed.append(method)
        else:
            rejected.append({"method":method,"outcome":outcome})
    return {"started":started,"passed":passed,"rejected":rejected,"testCaseLines":lines}
