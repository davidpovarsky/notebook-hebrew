"""Focused original UIKit context9 binding around the unchanged original UIKit host driver.

Nine original accessibility, pending-focus and export-copy context cases.
All27 pre-existing host methods and helpers are reconstructed exactly below.
"""
from pathlib import Path
from collections import Counter
import json
import hashlib
import re

def verify_source(m, manifest_sha):
    assert m.sha(m.ROOT / "SOURCE-MANIFEST-CONTEXT9.json") == manifest_sha
    value = m.source_snapshot(m.ROOT, m.MANIFEST)
    assert value["entryCount"] == 450 and not value["mismatches"], value["mismatches"]
    assert m.sha(m.BASELINE) == m.sha(m.PROJECT_LOCK) == m.LOCK_SHA
    return value

def expected_ledger(m, expected_sha):
    path = m.CONTROL / "EXPECTED-UIKIT-CONTEXT9.json"
    assert m.sha(path) == expected_sha
    expected = json.loads(path.read_text())
    assert expected["sourceSHA"] == m.SOURCE_SHA and expected["count"] == 9
    assert expected["target"] == m.TEST_TARGET == "NotebookEditorSDKNativeTests"
    case_ids = []
    for fixture in expected["fixtures"]:
        source = m.ROOT / fixture["path"]
        assert m.sha(source) == fixture["sha256"]
        declared = re.findall(r"^\s*func (test\w+)\(\)", source.read_text(), re.MULTILINE)
        assert declared == fixture["allDeclaredMethods"]
        assert all(name in declared for name in fixture["selectedMethods"])
        case_ids.extend(fixture["class"] + "/" + name for name in fixture["selectedMethods"])
    for fixture in expected["preservedFixtures"]:
        assert m.sha(m.ROOT / fixture["path"]) == fixture["sha256"]
    export = expected["preservedBeforeExportContext"]
    body = (m.ROOT / export["path"]).read_text()
    assert body.count(export["startMarker"]) == body.count(export["endMarker"]) == 1
    first = body.index(export["startMarker"])
    last = body.index(export["endMarker"], first)
    assert hashlib.sha256(body[first:last].encode()).hexdigest() == export["insertedSectionSHA256"]
    body = body[:first] + body[last:]
    assert hashlib.sha256(body.encode()).hexdigest() == export["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", body, re.MULTILINE) == export["originalDeclaredMethods"]
    assert export["preservedHostMethods"] == 27
    focus = expected["preservedBeforePendingFocus"]
    assert focus["path"] == export["path"]
    assert body.count(focus["startMarker"]) == body.count(focus["endMarker"]) == 1
    first = body.index(focus["startMarker"])
    last = body.index(focus["endMarker"], first)
    assert hashlib.sha256(body[first:last].encode()).hexdigest() == focus["insertedSectionSHA256"]
    body = body[:first] + body[last:]
    assert hashlib.sha256(body.encode()).hexdigest() == focus["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", body, re.MULTILINE) == focus["originalDeclaredMethods"]
    assert focus["preservedHostMethods"] == 24
    accessibility = expected["preservedBeforeWritingAccessibility"]
    assert accessibility["path"] == focus["path"]
    assert body.count(accessibility["startMarker"]) == body.count(accessibility["endMarker"]) == 1
    first = body.index(accessibility["startMarker"])
    last = body.index(accessibility["endMarker"], first)
    assert hashlib.sha256(body[first:last].encode()).hexdigest() == accessibility["insertedSectionSHA256"]
    body = body[:first] + body[last:]
    assert hashlib.sha256(body.encode()).hexdigest() == accessibility["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", body, re.MULTILINE) == accessibility["originalDeclaredMethods"]
    assert accessibility["preservedHostMethods"] == 21
    workspace = expected["preservedBeforeWorkspaceRestoration"]
    assert workspace["path"] == accessibility["path"]
    assert body.count(workspace["startMarker"]) == body.count(workspace["endMarker"]) == 1
    first = body.index(workspace["startMarker"])
    last = body.index(workspace["endMarker"], first)
    assert hashlib.sha256(body[first:last].encode()).hexdigest() == workspace["insertedSectionSHA256"]
    body = body[:first] + body[last:]
    assert hashlib.sha256(body.encode()).hexdigest() == workspace["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", body, re.MULTILINE) == workspace["originalDeclaredMethods"]
    assert workspace["preservedHostMethods"] == 17
    scroll = expected["preservedBeforeScrollRestoration"]
    assert scroll["path"] == workspace["path"]
    assert body.count(scroll["startMarker"]) == body.count(scroll["endMarker"]) == 1
    first = body.index(scroll["startMarker"])
    last = body.index(scroll["endMarker"], first)
    assert hashlib.sha256(body[first:last].encode()).hexdigest() == scroll["insertedSectionSHA256"]
    body = body[:first] + body[last:]
    assert hashlib.sha256(body.encode()).hexdigest() == scroll["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", body, re.MULTILINE) == scroll["originalDeclaredMethods"]
    assert scroll["preservedHostMethods"] == 15
    # Continue the original historical byte-preservation checks on that exact prior fixture.
    preserved = expected["preservedOriginalHostFixture"]
    assert preserved["path"] == scroll["path"]
    assert body.count(preserved["startMarker"]) == body.count(preserved["endMarker"]) == 1
    start = body.index(preserved["startMarker"])
    end = body.index(preserved["endMarker"], start)
    assert hashlib.sha256(body[start:end].encode()).hexdigest() == preserved["insertedSectionSHA256"]
    assert body.count(preserved["addedImport"]) == 1
    original = (body[:start] + body[end:]).replace(preserved["addedImport"], "", 1)
    assert hashlib.sha256(original.encode()).hexdigest() == preserved["originalSHA256"]
    assert re.findall(r"^\s*func (test\w+)\(\)", original, re.MULTILINE) == preserved["originalDeclaredMethods"]
    outside = expected["preservedOutsideArrow"]
    assert body.count(outside["signature"]) == 1
    first = body.index(outside["signature"])
    last = body.index(outside["endMarker"], first) + len(outside["endMarker"])
    assert hashlib.sha256((body[:first] + body[last:]).encode()).hexdigest() == outside["withoutArrowSHA256"]
    assert outside["preservedHostMethods"] == 14
    assert len(case_ids) == len(set(case_ids)) == 9
    assert case_ids == expected["caseIdentifiers"]
    assert expected["invocations"] == [m.TEST_TARGET + "/" + name for name in case_ids]
    return expected

def case_identity(identifier):
    assert isinstance(identifier, str)
    value = identifier.removesuffix("()")
    match = re.fullmatch(r"(?:(?:NotebookEditorSDKNativeTests[./])?)(EditorSDKUIKitHostIdentityTests)/(test\w+)", value)
    if not match:
        raise ValueError("Unknown or foreign XCTest identity: " + value)
    return match.group(1) + "/" + match.group(2)

def qualify_xcresult(summary, tree, log_text, case_ids):
    """Original strict tree/raw-log agreement, bound to the one original UIKit test class."""
    expected = Counter(case_ids)
    assert len(expected) == len(case_ids) == 9 and all(count == 1 for count in expected.values())
    assert summary["passedTests"] == 9 and summary["failedTests"] == summary["skippedTests"] == 0
    if "totalTestCount" in summary:
        assert summary["totalTestCount"] == 9
    cases = []
    def walk(node):
        if isinstance(node, dict):
            if node.get("nodeType") == "Test Case":
                identity = node.get("nodeIdentifier") or node.get("testIdentifier")
                cases.append({"identity": identity, "case": case_identity(identity), "result": node.get("result")})
            for value in node.values():
                if isinstance(value, (list, dict)):
                    walk(value)
        elif isinstance(node, list):
            for child in node:
                walk(child)
    assert isinstance(tree, dict) and isinstance(tree.get("testNodes"), list)
    walk(tree["testNodes"])
    assert Counter(row["case"] for row in cases) == expected
    assert all(row["result"] == "Passed" for row in cases)
    started, passed, rejected = [], [], []
    pattern = re.compile(r"Test Case '-\[(?:(\w+)\.)?(\w+) (\w+)\]' (started|passed|failed|skipped)")
    observed_lines = []
    for line in log_text.splitlines():
        match = pattern.search(line)
        if not match:
            continue
        module, case_class, method, outcome = match.groups()
        observed_lines.append(line)
        assert module in (None, "NotebookEditorSDKNativeTests")
        identity = case_class + "/" + method
        assert identity in expected, ("Unexpected XCTest case", identity)
        if outcome == "started":
            started.append(identity)
        elif outcome == "passed":
            passed.append(identity)
        else:
            rejected.append({"case": identity, "outcome": outcome})
    assert not rejected and Counter(started) == expected and Counter(passed) == expected
    return {"exactCaseCount": 9, "cases": cases, "startedExactlyOnce": True,
            "passedExactlyOnce": True, "skipped": 0, "unexpectedCases": [],
            "testCaseLines": observed_lines}

def execute_test(m, plan, bft, bft_folder, expected, env):
    # Original host, signatures, descriptor, simulator admission and owned
    # process lifecycle are called directly, with their original timeouts.
    app, descriptor_path, manifest = m.test_host_admission(plan, bft, bft_folder, env)
    owner = m.simulator_admission(env)
    simulator = owner["udid"]
    result = {"status": "NOT_RUN", "executedCases": 0, "simulator": simulator}
    try:
        if owner["initialState"] == "Shutdown":
            code, _ = m.run_owned(["/usr/bin/xcrun", "simctl", "boot", simulator],
                                  m.ROOT, env, 60, phase="boot")
            assert code == 0
        code, _ = m.run_owned(["/usr/bin/xcrun", "simctl", "bootstatus", simulator, "-b"],
                              m.ROOT, env, 180, phase="bootstatus")
        assert code == 0
        command = ["/usr/bin/xcodebuild", "test-without-building", "-xctestrun", str(descriptor_path),
                   "-destination", "platform=iOS Simulator,id=" + simulator,
                   "-destination-timeout", "60", "-parallel-testing-enabled", "NO",
                   "-maximum-concurrent-test-simulator-destinations", "1",
                   "-resultBundlePath", str(m.EV / "Tests.xcresult")]
        command += ["-only-testing:" + name for name in expected["invocations"]]
        m.save("TEST-COMMAND.json", {"sourceSHA": m.SOURCE_SHA, "command": command,
               "exactInvocations": expected["invocations"], "expectedTests": 9,
               "actualSceneGate": "Original foreground NotebookEditorSession/EditorController and EditorContainer; original accessibility handlers, queued focus, export-copy restyle and real PDF/thumbnail outputs; nine exact cases"})
        code, closure = m.run_owned(command, m.ROOT / "source", env, 360, phase="test")
        result.update(exitCode=code, ownTestPhaseClosure=closure)
        for kind in ["summary", "tests"]:
            command = ["/usr/bin/xcrun", "xcresulttool", "get", "test-results", kind,
                       "--path", str(m.EV / "Tests.xcresult")]
            extract_code, _ = m.run_owned(command, m.ROOT, env, 60, phase="extract-" + kind)
            result["extract-" + kind + "-exit"] = extract_code
            raw = (m.EV / ("extract-" + kind + ".log")).read_bytes()
            (m.EV / ("XCRESULT-" + kind + ".json")).write_bytes(raw)
        text = (m.EV / "test.log").read_text(errors="replace")
        result["executedCases"] = len(re.findall(r"Test Case '-\[.*?\]' started", text))
        if result["executedCases"] == 0:
            result["status"] = "NOT_RUN"
        else:
            result["status"] = "NATIVE_RESULT_REQUIRES_READBACK"
        if code == 0 and result["extract-summary-exit"] == result["extract-tests-exit"] == 0:
            summary = json.loads((m.EV / "XCRESULT-summary.json").read_text())
            tree = json.loads((m.EV / "XCRESULT-tests.json").read_text())
            qualification = qualify_xcresult(summary, tree, text, expected["caseIdentifiers"])
            m.save("EXACT9-QUALIFICATION.json", qualification)
            result.update(status="NATIVE9_PASS_AWAITING_ROOT_PHYSICAL_CLOSURE", qualification=qualification)
        elif result["executedCases"] > 0:
            result["status"] = "FAIL"
    finally:
        # Preserve actual partial/zero execution before shutdown, exactly as the
        # original unit driver does. An observer failure cannot become a PASS.
        if (m.EV / "test.log").is_file():
            lines = (m.EV / "test.log").read_text(errors="replace")
            result["executedCases"] = len(re.findall(r"Test Case '-\[.*?\]' started", lines))
            result["testLogSHA256"] = m.sha(m.EV / "test.log")
            if result["status"] == "NOT_RUN" and result["executedCases"]:
                result["status"] = "PARTIAL_OR_UNQUALIFIED_EXECUTION"
        m.save("TEST-OBSERVATION-PRE-CLOSURE.json", result)
        try:
            code, closure = m.run_owned(["/usr/bin/xcrun", "simctl", "shutdown", simulator],
                                        m.ROOT, env, 60, phase="shutdown")
            result["shutdownExitCode"] = code
            result["shutdownPhaseClosure"] = closure
            assert code == 0, "Root must resolve incomplete owned simulator shutdown"
        finally:
            m.save("TEST-OBSERVATION.json", result)
        assert m.sha(descriptor_path) == bft["descriptor"]["sha256"]
        assert m.bundle_manifest(app) == manifest["files"]
    return result
