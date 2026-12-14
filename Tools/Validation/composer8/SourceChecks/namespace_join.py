"""Source-only join of the existing GUI/close/retention/workflow locators. Never launches Apple work."""
from pathlib import Path
import ast, json, re, subprocess, sys

CONTROL = "Tools/Validation/composer8"
WORKFLOW = ".github/workflows/notebook-composer8.yml"
PREDECESSOR = "a06897b4e85c18e017dbd97ebfc5a294c6ff7963"
SOURCE = "3e87dfad136ee74914293e0b8d6a0b3667e67fda"

def assignment(tree, name, *, dictionary_key=None):
    values = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            if dictionary_key is None or (isinstance(node.value, ast.Dict)
                and any(isinstance(k, ast.Constant) and k.value == dictionary_key for k in node.value.keys)):
                values.append(node.value)
    assert len(values) == 1, (name, len(values))
    return values[0]

def value(node, environment):
    # Evaluate only inspected locator expressions, never module bodies.
    allowed = {ast.Expression, ast.Constant, ast.Name, ast.Load, ast.BinOp, ast.Add,
               ast.Div, ast.Call, ast.Subscript, ast.List, ast.Tuple, ast.Dict, ast.Slice}
    assert all(type(n) in allowed for n in ast.walk(ast.Expression(node))), ast.dump(node)
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            assert isinstance(n.func, ast.Name) and n.func.id in {"str", "Path"}
            assert not n.keywords
    return eval(compile(ast.Expression(node), "<locator-source-check>", "eval"),
                {"__builtins__": {}, "Path": Path, "str": str}, environment)

def inspect(read, candidate):
    coordinator = ast.parse(read(CONTROL + "/coordinator.py"))
    submit = ast.parse(read(CONTROL + "/submit_gui_job.py"))
    support = ast.parse(read(CONTROL + "/ci_support.py"))
    retention = ast.parse(read(CONTROL + "/product_retention.py"))
    workflow = read(WORKFLOW)
    manifest = json.loads(read(CONTROL + "/manifest.json"))
    checks = []
    def check(name, passed, actual=None):
        checks.append({"name": name, "passed": bool(passed), "actual": actual})
    source = Path("/review/private-source")
    temp = Path("/review/private-runner-temp")
    run_id, attempt = "49181584052", "2"
    run_key = "s" + SOURCE[:12] + "-" + run_id + "-" + attempt
    expected_root = temp / ("notebook-composer8-" + SOURCE[:12] + "-" + run_id + "-" + attempt)
    c = {"source": str(source), "producerSource": str(source / "original-hanlin"),
         "python": "/review/original-python", "runKey": run_key}
    environment = dict(c=c, source=source, temp=temp, SOURCE_SHA=SOURCE,
                       run_id=run_id, attempt=attempt, root=expected_root,
                       DEVELOPER="/Applications/Xcode_27.0.app/Contents/Developer")
    run_root = next(n for n in coordinator.body if isinstance(n, ast.FunctionDef) and n.name == "run_root")
    root_return = next(n.value for n in run_root.body if isinstance(n, ast.Return))
    check("coordinator.private.root", value(root_return, environment) == expected_root)

    sparse = re.findall(r"sparse-checkout: \|\n((?: {12}[^\n]*\n)+)", workflow)
    assert len(sparse) == 2
    patterns = [[line.strip().lstrip("/") for line in block.splitlines()] for block in sparse]
    def covered(path, index=0):
        return any(path == pattern.rstrip("/") or
                   (pattern.endswith("/") and path.startswith(pattern)) for pattern in patterns[index])
    names = ast.literal_eval(assignment(coordinator, "CONTROL_NAMES"))
    required = [CONTROL + "/" + name for name in names] + [WORKFLOW]
    check("control.files.present.and.sparse",
          all(covered(path) and (candidate / path).is_file()
              and not (candidate / path).is_symlink() for path in required), required)
    uncovered = [row["path"] for row in manifest["files"]
                 if not covered(row["path"].removeprefix("original-hanlin/"),
                                1 if row["path"].startswith("original-hanlin/") else 0)]
    check("source.manifest.complete.sparse.coverage", not uncovered,
          {"count": len(manifest["files"]), "uncovered": uncovered})

    item = assignment(coordinator, "item", dictionary_key="label")
    label_expression = assignment(submit, "label")
    program_expression = assignment(submit, "program")
    descriptor = [n.args[0] for n in ast.walk(submit)
                  if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                  and isinstance(n.func.value, ast.Name) and n.func.value.id == "plistlib"
                  and n.func.attr == "dumps"]
    assert len(descriptor) == 1
    for phase in ("build", "test"):
        env = dict(environment, phase=phase, name=run_key + "-" + phase,
                   d=expected_root / "GUI")
        planned = value(item, env)["label"]
        actual_label = value(label_expression, env)
        actual_program = value(program_expression, env)
        env.update(label=actual_label, program=actual_program)
        plist = value(descriptor[0], env)
        expected_label = "com.notebook.qa.composer8." + run_key + "-" + phase
        check(phase + ".label.submit.coordinator.close",
              planned == actual_label == plist["Label"] == expected_label,
              {"planned": planned, "submitted": actual_label})
        expected_script = source / CONTROL / (phase + "_only.py")
        actual_script = Path(actual_program[2])
        check(phase + ".worker.script.present.and.sparse",
              actual_script == expected_script
              and covered(str(actual_script.relative_to(source)))
              and (candidate / actual_script.relative_to(source)).is_file(),
              actual_program)
        check(phase + ".descriptor.program.and.outputs",
              plist["ProgramArguments"] == actual_program
              and actual_program[-1] == str(expected_root)
              and plist["StandardOutPath"] == str(expected_root / "GUI" / (env["name"] + ".stdout"))
              and plist["StandardErrorPath"] == str(expected_root / "GUI" / (env["name"] + ".stderr"))
              and plist["RunAtLoad"] is True)
        check(phase + ".original.sdk.environment",
              plist["EnvironmentVariables"]["NOTEBOOK_HANLIN_BRIDGE_PACKAGE"]
              == c["producerSource"] + "/Packages/HanlinMiniAppsBridge"
              and plist["EnvironmentVariables"]["NOTEBOOK_HANLIN_PRESENTATION_PACKAGE"]
              == c["producerSource"] + "/Packages/HanlinPresentationSDK")

    expected_manifest = source / CONTROL / "manifest.json"
    checked_manifest = value(assignment(support, "manifest_path"), environment)
    copies = [n for n in ast.walk(retention)
              if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
              and isinstance(n.func.value, ast.Name) and n.func.value.id == "shutil"
              and n.func.attr == "copy2" and any(isinstance(x, ast.Constant)
              and isinstance(x.value, str) and x.value.endswith("/manifest.json")
              for x in ast.walk(n.args[0]))]
    assert len(copies) == 1
    retained_manifest = value(copies[0].args[0], environment)
    check("retention.manifest.same.source.and.sparse",
          retained_manifest == checked_manifest == expected_manifest
          and covered(str(retained_manifest.relative_to(source)))
          and (candidate / retained_manifest.relative_to(source)).is_file(),
          {"verified": str(checked_manifest), "retained": str(retained_manifest)})
    artifact_line = next(line.strip() for line in workflow.splitlines()
                         if line.strip().startswith("path: $" + "{{ runner.temp }}"))
    expected_line = ("path: $" + "{{ runner.temp }}/notebook-composer8-" + SOURCE[:12]
                     + "-$" + "{{ github.run_id }}-$" + "{{ github.run_attempt }}/delivery/")
    check("workflow.artifact.private.delivery", artifact_line == expected_line, artifact_line)
    return {"checks": checks, "failed": [c["name"] for c in checks if not c["passed"]],
            "nativeExecution": "NOT_RUN", "sourceOnly": True}

if __name__ == "__main__":
    candidate = Path(sys.argv[1]).resolve(strict=True)
    current = inspect(lambda name: (candidate / name).read_text(), candidate)
    def old_read(name):
        return subprocess.check_output(["git", "-C", str(candidate), "show",
                                        PREDECESSOR + ":" + name], text=True, timeout=15)
    predecessor = inspect(old_read, candidate)
    expected = {"build.label.submit.coordinator.close", "test.label.submit.coordinator.close",
                "build.worker.script.present.and.sparse", "test.worker.script.present.and.sparse",
                "retention.manifest.same.source.and.sparse"}
    result = {"sourceOnly": True, "predecessorSHA": PREDECESSOR,
              "current": current, "predecessor": predecessor,
              "expectedPredecessorFailures": sorted(expected)}
    assert not current["failed"], current["failed"]
    assert set(predecessor["failed"]) == expected, predecessor["failed"]
    print(json.dumps(result, indent=2))
