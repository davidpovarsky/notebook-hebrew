from native_common import *
import plistlib, sys, re

def main():
    ev = ROOT / "evidence-bft-02"
    ev.mkdir(exist_ok=False)
    need, margin = map(float, sys.argv[1:3])
    result = {"status": "NOT_RUN", "notebookSHA": NOTEBOOK_SHA, "hanlinSHA": HANLIN_SHA,
              "startedAt": utc(), "nativeTests": "NOT_RUN", "declaredMethods": 14, "executedMethods": 0}
    try:
        admission = json.loads((ROOT / "evidence-resolve-01/RESULT.json").read_text())
        assert admission["status"] == "PASS_EXACT_DEPENDENCY_ADMISSION"
        assert json.loads((ROOT / "evidence-resolve-01/PHYSICAL-CLOSURE.json").read_text())["closed"]
        preflight(ev, need, margin)
        deps = checkouts()
        assert len(deps) == 24 and all(x["matches"] for x in deps)
        save(ev, "CHECKOUTS-BEFORE.json", deps)
        reference = json.loads((ROOT / "inputs/ORIGINAL-A2UI-RESULT.json").read_text())
        assert reference["revision"] == "3ed9601862ecc78027e20ac80ad8b1b98a5d9079"
        a2ui = next(Path(x["path"]) for x in deps if x["identity"] == "a2ui")
        for path, expected in reference["inputs"].items():
            assert sha(a2ui / path) == expected, path
        generator = SRC / "Vendor/Hanlin/Scripts/CI/stage_a2ui_schemas.py"
        assert sha(generator) == "dbd8d4f9ec21c113ba2dbb23c05959d10d0ded75ce7bfa302221a711d2bae8b1"
        generation = phase(ev, "original-a2ui-schemas", [
            "/opt/homebrew/opt/python@3.12/libexec/bin/python3", str(generator),
            "--source-packages-path", str(SOURCES), "--derived-data-path", str(DERIVED),
            "--evidence", str(ev / "original-a2ui-schemas")], 180)
        assert generation["exitCode"] == 0 and not generation["timedOut"]
        generated = json.loads((ev / "original-a2ui-schemas/result.json").read_text())
        assert generated["inputs"] == reference["inputs"]
        assert generated["revision"] == reference["revision"] and generated["compiler"] == reference["compiler"]
        assert set(generated["outputs"]) == set(reference["outputs"])
        for name, item in generated["outputs"].items():
            assert sha(item["path"]) == item["sha256"] == reference["outputs"][name]["sha256"]
        save(ev, "A2UI-OUTPUT-EQUIVALENCE.json", {
            "allTwelveOriginalInputsEqual": True, "originalGeneratorSHA256": sha(generator),
            "bothGeneratedOutputsByteEqual": True, "originalReceipt": str(ROOT / "inputs/ORIGINAL-A2UI-RESULT.json"),
            "outputs": generated["outputs"], "sourceCheckoutsUnmodified": True})
        settings_run = phase(ev, "build-settings",
            wrapper(need, margin) + STRICT + ["-showBuildSettings", "-json", "build-for-testing"], 240)
        assert settings_run["exitCode"] == 0 and not settings_run["timedOut"]
        text = (ev / "build-settings.log").read_text(errors="replace")
        found = []
        decoder = json.JSONDecoder()
        for index, char in enumerate(text):
            if char != "[":
                continue
            try:
                parsed, _ = decoder.raw_decode(text[index:])
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, list) and parsed and all(isinstance(x, dict) and "buildSettings" in x for x in parsed):
                found.append(parsed)
        assert len(found) == 1, len(found)
        settings = {x["target"]: x["buildSettings"] for x in found[0]}
        assert set(settings) == {SCHEME, TARGET}, list(settings)
        for name, item in settings.items():
            # Generic destinations ignore ONLY_ACTIVE_ARCH; ARCHS still selects the exact slice.
            # Apple build-settings-reference / ONLY_ACTIVE_ARCH; original binary lipo checks remain.
            assert item["ARCHS"] == "arm64"
            assert item["ONLY_ACTIVE_ARCH"] == "NO" and item["CURRENT_ARCH"] == "undefined_arch"
            assert item["PLATFORM_NAME"] == "iphonesimulator"
            assert item["IPHONEOS_DEPLOYMENT_TARGET"] == "27.0" and item["SWIFT_VERSION"] == "6.0"
            assert item["CODE_SIGN_STYLE"] == "Automatic" and item["CODE_SIGNING_ALLOWED"] == "YES"
            assert item["CODE_SIGNING_REQUIRED"] == "YES"
        assert settings[SCHEME]["ENABLE_USER_SCRIPT_SANDBOXING"] == "NO"
        app_path = Path(settings[SCHEME]["TARGET_BUILD_DIR"]) / settings[SCHEME]["FULL_PRODUCT_NAME"]
        assert settings[TARGET]["TEST_HOST"] == str(app_path / SCHEME)
        assert settings[TARGET]["BUNDLE_LOADER"] == settings[TARGET]["TEST_HOST"]
        save(ev, "BUILD-SETTINGS.json", found[0])
        execution = phase(ev, "build-for-testing", wrapper(need, margin) + STRICT + [
            "-parallel-testing-enabled", "NO", "-resultBundlePath", str(ev / "Build.xcresult"),
            "-showBuildTimingSummary", "-only-testing:" + TARGET, "build-for-testing"], 900)
        result["execution"] = execution
        if execution["exitCode"] != 0 or execution["timedOut"]:
            log = (ev / "build-for-testing.log").read_text(errors="replace")
            result["compilerDiagnostics"] = [line for line in log.splitlines()
                                              if ": error:" in line or "error: " in line][-80:]
            raise RuntimeError("Original build-for-testing failed; original log and xcresult retained")
        products = DERIVED / "Build/Products"
        built = products / "Debug-iphonesimulator"
        app = built / (SCHEME + ".app")
        assert app == app_path
        framework = app / "Frameworks/NotebookKit.framework"
        tests = list(app.rglob(TARGET + ".xctest"))
        assert app.is_dir() and framework.is_dir() and len(tests) == 1
        signatures, artifacts = [], []
        for path in [app, framework, tests[0]]:
            checked = subprocess.run(["/usr/bin/codesign", "--verify", "--strict", "--verbose=3", str(path)],
                                     capture_output=True, text=True, timeout=30)
            signatures.append({"path": str(path), "kind": "strict", "exitCode": checked.returncode,
                               "stdout": checked.stdout, "stderr": checked.stderr})
            assert checked.returncode == 0
            info = plistlib.loads((path / "Info.plist").read_bytes())
            binary = path / info["CFBundleExecutable"]
            arch = subprocess.check_output(["/usr/bin/lipo", "-archs", str(binary)], text=True, timeout=10).strip()
            assert arch == "arm64", arch
            artifacts.append({"path": str(path), "bundleID": info["CFBundleIdentifier"],
                              "executableSHA256": sha(binary), "infoSHA256": sha(path / "Info.plist"), "architecture": arch})
        checked = subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", "--verbose=3", str(app)],
                                 capture_output=True, text=True, timeout=30)
        signatures.append({"path": str(app), "kind": "deep-strict", "exitCode": checked.returncode,
                           "stdout": checked.stdout, "stderr": checked.stderr})
        assert checked.returncode == 0
        save(ev, "SIGNATURES.json", signatures)
        metadata = []
        for name in ["extract.actionsdata", "extract.packagedata"]:
            original = built / "NotebookKit.appintents/Metadata.appintents" / name
            embedded = framework / "Metadata.appintents" / name
            assert original.is_file() and embedded.is_file() and sha(original) == sha(embedded)
            metadata.append({"name": name, "generated": str(original), "embedded": str(embedded),
                             "sha256": sha(original), "bytes": original.stat().st_size})
        privacy = SRC / "Packages/NotebookKit/PrivacyInfo.xcprivacy"
        assert sha(framework / "PrivacyInfo.xcprivacy") == sha(privacy)
        bundles = []
        for name in ["NotebookKit_NotebookKit.bundle", "SwiftMath_SwiftMath.bundle"]:
            path = framework / name
            records = [{"path": str(p.relative_to(path)), "sha256": sha(p), "bytes": p.stat().st_size}
                       for p in sorted(path.rglob("*")) if p.is_file() and not p.is_symlink()]
            assert path.is_dir() and records
            bundles.append({"path": str(path), "files": records})
        script_sha = sha(SRC / "Config/notebookkit-resources.sh")
        assert script_sha == "fa8b698d3df63e2a63b871c5634fcc79e74e87730d6f2ff70e736ff6a7042971"
        save(ev, "FRAMEWORK-RESOURCES.json", {"originalScriptSHA256": script_sha, "appIntents": metadata,
                                             "privacySHA256": sha(privacy), "bundles": bundles})
        descriptors = list(products.glob(SCHEME + "*.xctestrun"))
        assert len(descriptors) == 1
        descriptor = descriptors[0]
        descriptor_bytes = descriptor.read_bytes()
        contents = plistlib.loads(descriptor_bytes)
        (ev / "GENERATED.xctestrun").write_bytes(descriptor_bytes)
        save(ev, "DESCRIPTOR.json", {"path": str(descriptor), "sha256": sha(descriptor), "contents": contents,
                                     "modified": False, "admission": "Runtime separately gated; original descriptor unchanged"})
        bundle_manifest = []
        for p in sorted(app.rglob("*")):
            if p.is_symlink():
                bundle_manifest.append({"path": str(p.relative_to(app)), "mode": oct(p.lstat().st_mode & 0o777),
                                        "symlink": os.readlink(p)})
            elif p.is_file():
                bundle_manifest.append({"path": str(p.relative_to(app)), "mode": oct(p.stat().st_mode & 0o777),
                                        "bytes": p.stat().st_size, "sha256": sha(p)})
        save(ev, "APP-BUNDLE-MANIFEST.json", {"app": str(app), "files": bundle_manifest})
        after = verify_inputs()
        deps_after = checkouts()
        assert not after["changed"] and sha(LOCK) == LOCK_SHA
        assert len(deps_after) == 24 and all(x["matches"] for x in deps_after)
        save(ev, "CHECKOUTS-AFTER.json", deps_after)
        result.update(status="PASS_BFT_SIGNATURES_RESOURCES", sourceAfter=after, artifacts=artifacts,
                      descriptorPath=str(descriptor), descriptorSHA256=sha(descriptor),
                      signatures="PASS", resources="PASS")
    except BaseException as error:
        result.update(status="FAIL_PRELAUNCH", error=repr(error), traceback=traceback.format_exc())
    finally:
        result.update(finishedAt=utc(), freeAfterBytes=shutil.disk_usage(ROOT).free,
                      lockAfterSHA256=sha(LOCK), sourceAfter=verify_inputs())
        save(ev, "RESULT.json", result)
        print(json.dumps(result), flush=True)
    raise SystemExit(0 if result["status"] == "PASS_BFT_SIGNATURES_RESOURCES" else 1)

if __name__ == "__main__":
    main()
