"""Source-only checks for the two-class native oracle and unchanged original controls."""
from pathlib import Path
from collections import Counter
import ast, copy, hashlib, importlib.util, json, os, subprocess, sys, datetime
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
ROOT = TOOLS.parents[2]
PREDECESSOR = "8f14cb43fa32be30a8ff8db5f88c3b431d7bd356"
sys.path.insert(0, str(TOOLS))
import xcode_support as x
manifest = json.loads((TOOLS / "manifest.json").read_text())
names = [name.split(".", 1)[1] for name in manifest["testNames"]]
assert len(names) == len(set(names)) == 8
checks = []
def record(name, value):
    checks.append({"name": name, "status": "PASS", "detail": value})
def raw(names, outcomes=None):
    lines = []
    for index, name in enumerate(names):
        cls, method = name.split("/", 1)
        start = "Test Case '-[NotebookInlineMiniAppsTests." + cls + " " + method + "]' "
        lines.append(start + "started.")
        lines.append(start + (outcomes or {}).get(index, "passed") + " (0.001 seconds).")
    return "\n".join(lines) + "\n"
summary = {"passedTests": 8, "failedTests": 0, "skippedTests": 0, "totalTestCount": 8}
tree = {"testNodes": [{"nodeType": "Test Case", "nodeIdentifier": "NotebookInlineMiniAppsTests." + n + "()", "result": "Passed"} for n in names]}
good = x.qualify_xcresult(summary, tree, raw(names), names)
assert good["exactCaseCount"] == 8
record("synthetic exact8 joins both original test classes", {"count": 8, "syntheticOnly": True, "classes": list(x.TEST_CLASSES)})
def refuses(label, s, t, log):
    try:
        x.qualify_xcresult(s, t, log, names)
    except (AssertionError, ValueError) as error:
        record(label, {"refused": type(error).__name__, "syntheticOnly": True})
    else:
        raise AssertionError("False acceptance: " + label)
duplicate = copy.deepcopy(tree); duplicate["testNodes"].append(copy.deepcopy(duplicate["testNodes"][0]))
refuses("duplicate case is refused", summary, duplicate, raw(names))
missing = copy.deepcopy(tree); missing["testNodes"].pop()
refuses("missing case is refused", summary, missing, raw(names))
failed = dict(summary, passedTests=7, failedTests=1)
refuses("failed actual summary is refused", failed, tree, raw(names, {7: "failed"}))
refuses("skipped native line is refused", summary, tree, raw(names, {7: "skipped"}))
wrong_module = copy.deepcopy(tree); wrong_module["testNodes"][0]["nodeIdentifier"] = "ForeignTests." + names[0]
refuses("foreign result module is refused", summary, wrong_module, raw(names))
refuses("foreign raw module is refused", summary, tree, raw(names).replace("NotebookInlineMiniAppsTests.", "ForeignTests.", 1))
wrong_class = copy.deepcopy(tree); wrong_class["testNodes"][0]["nodeIdentifier"] = "NotebookInlineMiniAppsTests.ForeignTests/" + names[0].split("/", 1)[1]
refuses("foreign test class is refused", summary, wrong_class, raw(names))
swapped = copy.deepcopy(tree); swapped["testNodes"][0]["nodeIdentifier"] = "NotebookMiniAppComposerLifecycleTests/" + names[0].split("/", 1)[1]
refuses("a method moved to the other allowed class is refused", summary, swapped, raw(names))
refuses("duplicate raw start is refused", summary, tree, raw(names) + raw(names[:1]).splitlines()[0] + "\n")
old = "Test Case '-[NotebookInlineMiniAppsTests.NotebookInlineNativeStagingTests testOriginalAuthoringStagesConsecutiveRevisionsAndOnlyOuterFlushPersists]' started.\n"
refuses("previously accepted unrelated native case is refused", summary, tree, raw(names) + old)
for identity in names:
    assert x.case_method(identity) == identity
    assert x.case_method("NotebookInlineMiniAppsTests." + identity + "()") == identity
    assert x.case_method("NotebookInlineMiniAppsTests/" + identity) == identity
record("original XCTest identity forms retain full class and method", {"identities": 24, "classCollisionAvoided": True})

env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
def prior(path):
    return subprocess.check_output(["git", "show", PREDECESSOR + ":" + path], cwd=ROOT, env=env, timeout=20)
def definitions(source):
    return {n.name: ast.get_source_segment(source, n) for n in ast.parse(source).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
old_ci = prior("Tools/Validation/action5/ci_support.py").decode()
new_ci = (TOOLS / "ci_support.py").read_text()
same = ["capacity", "checked_output", "context", "group_members", "growth", "journal", "now",
        "qualified_group", "run_owned", "same_process", "save", "sha", "terminate_group", "worker_entry"]
a, b = definitions(old_ci), definitions(new_ci)
for name in same: assert a[name] == b[name], name
record("fourteen original custody and capacity definitions byte exact", {"definitions": same})
for name in ["app_process.py", "product_retention.py", "submit_gui_job.py", "original-Package.resolved"]:
    assert (TOOLS / name).read_bytes() == prior("Tools/Validation/action5/" + name), name
record("app lifetime custody retention GUI submit and genuine23 seed unchanged", {"files": 4})
a = definitions(prior("Tools/Validation/action5/xcode_support.py").decode())
b = definitions((TOOLS / "xcode_support.py").read_text())
changed = ["case_method", "qualify_xcresult", "observed_cases"]
unchanged = [name for name in a if name not in changed]
assert set(a) == set(b)
for name in unchanged: assert a[name] == b[name], name
record("original Xcode resolve settings build provenance descriptor and resource functions unchanged", {"definitions": unchanged})
seed = json.loads((TOOLS / "original-Package.resolved").read_text())
assert len(seed["pins"]) == 23
assert hashlib.sha256((TOOLS / "original-Package.resolved").read_bytes()).hexdigest() == "af310a76bacc76462ec56ce03593c27b9deab00aab35553740f352df337a2bdd"
original5 = ROOT / "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookMiniAppActionOwnershipTests.swift"
new3 = ROOT / "Packages/NotebookHanlinMiniApps/Tests/NotebookInlineMiniAppsTests/NotebookMiniAppComposerLifecycleTests.swift"
assert hashlib.sha256(original5.read_bytes()).hexdigest() == "85c8367cb6c18855b7e60d69bd92683682773b11f7e99dc7a35f2634125e8dd5"
assert hashlib.sha256(new3.read_bytes()).hexdigest() == "0c022ba79f3ff4d1cead10db96d8bc192b26c19a6e43683c5e75da385725a0ff"
assert manifest["expectedTests"] == 8 and manifest["sourceFileCount"] == 2154
assert all(__import__("re").fullmatch(manifest["testFilter"], name) for name in manifest["testNames"])
record("original five new three and23 pins are immutable", {"originalFiveUnchanged": True, "newThreeFixedToReviewedSource": True, "manualLockMutation": False})

parser = Path("/mnt/development/projects/hanlin-sdk9de-app-membership-gilad-3ebed39c/Scripts/CI/IntegrationValidation/project_graph.py")
assert hashlib.sha256(parser.read_bytes()).hexdigest() == "a80e03c068c6b54a2a53cd6ac1b6aaf5489004f2f436c83aaa726e6586ff4310"
dependency = parser.parents[2] / "ProductSplit/extension_inventory.py"
assert hashlib.sha256(dependency.read_bytes()).hexdigest() == "969011d17099fada7c7010528579ec8b3a256b8c7bb25fcfd609789e800068a8"
spec = importlib.util.spec_from_file_location("original_pbx_source_parser", parser)
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
path = "Packages/NotebookHanlinMiniApps/NativeTests/macOS/NotebookMiniAppsActionNativeHost.xcodeproj/project.pbxproj"
previous = module.parse_project(prior(path).decode()); current = module.parse_project((ROOT / path).read_text())
po, co = previous["objects"], current["objects"]
assert len(po) == 42 and len(co) == 44
binding = json.loads((ROOT / "Packages/NotebookHanlinMiniApps/NativeTests/macOS/HOST-BINDING.json").read_text())
delta = binding["composerPBXDelta"]; file_id, build_id = delta["fileReference"], delta["buildFile"]
assert set(co) - set(po) == {file_id, build_id} and not set(po) - set(co)
for name, value in po.items():
    if name == delta["sourceGroup"]:
        assert co[name] == dict(value, children=value["children"] + [file_id])
    elif name == delta["testSourcePhase"]:
        assert co[name] == dict(value, files=value["files"] + [build_id])
    else: assert co[name] == value, name
assert co[file_id] == {"isa":"PBXFileReference","lastKnownFileType":"sourcecode.swift",
                      "path":"../../Tests/NotebookInlineMiniAppsTests/NotebookMiniAppComposerLifecycleTests.swift","sourceTree":"SOURCE_ROOT"}
assert co[build_id] == {"isa":"PBXBuildFile","fileRef":file_id}
assert (ROOT / "Packages/NotebookHanlinMiniApps/NativeTests/macOS" / co[file_id]["path"]).resolve() == new3
record("original PBX42 preserved with only two source membership objects", {"oldObjects":42,"currentObjects":44,"changedOldObjects":2,"hostLoaderSigningResourcesProductsAndSchemeUnchanged":True,"ApplePBXAcceptance":"NOT_RUN"})
result = {"schema":1,"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "status":"SOURCE_CONTROL_CHECKS_PASS","checks":checks,
          "source":manifest["sourceSHA"],"manifestSHA256":hashlib.sha256((TOOLS/"manifest.json").read_bytes()).hexdigest(),
          "actualNative":"NOT_RUN","AppleBuild":"NOT_RUN","actualSignals":[]}
(HERE / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"status":result["status"],"checks":len(checks),"actualNative":"NOT_RUN","sha256":hashlib.sha256((HERE/"RESULT.json").read_bytes()).hexdigest()}))
