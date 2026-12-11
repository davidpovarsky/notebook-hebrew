from native_common import *
import plistlib, sys, re

def main():
    ev = ROOT / "evidence-bft-current14-01"
    ev.mkdir(exist_ok=False)
    need, margin = map(float, sys.argv[1:3])
    result = {"status": "NOT_RUN", "notebookSHA": NOTEBOOK_SHA, "hanlinSHA": HANLIN_SHA,
              "startedAt": utc(), "nativeTests": "NOT_RUN", "declaredMethods": 14, "executedMethods": 0}
    try:
        receipts = {
            "evidence-resolve-sdk-b318-01/RESULT.json": "4a7aeff015a8bd30ce8ee1b5d499f1bb1cb34048b22c855201d4482afaf985b8",
            "evidence-resolve-sdk-b318-01/RESULT-resolve.json": "01c021e238ff530190800dc29c0c8d5447e4badadcdb72f219b190acb8396397",
            "evidence-resolve-sdk-b318-01/PHYSICAL-CLOSURE.json": "13b585d3b5b291b56ad85eec5ddf59902d10c081ac91fc497e6c35b40a8a0580",
            "original-resolver-postread-02/RESULT.json": "5d5c7d48491f21ca1435778e5ff57d58ea49a51d448f8cbe236dd5b402ec2c7a",
            "original-resolver-postread-02/PHYSICAL-CLOSURE.json": "41afb9ea53bd9babf156b19a05008df0730ee21127cee341eb8f3e7551217398",
        }
        for name, expected in receipts.items():
            assert sha(ROOT / name) == expected, name
        original_failed = json.loads((ROOT / "evidence-resolve-sdk-b318-01/RESULT.json").read_text())
        assert original_failed["status"] == "FAIL_RESOLUTION_OR_ADMISSION"
        resolved = json.loads((ROOT / "evidence-resolve-sdk-b318-01/RESULT-resolve.json").read_text())
        assert resolved["phase"] == "resolve" and resolved["exitCode"] == 0 and resolved["timedOut"] is False
        assert json.loads((ROOT / "evidence-resolve-sdk-b318-01/PHYSICAL-CLOSURE.json").read_text())["closed"] is True
        remaining = json.loads((ROOT / "original-resolver-postread-02/RESULT.json").read_text())
        assert remaining["exitCode"] == 0 and remaining["timedOut"] is False
        assert remaining["originalResolvedPhaseSHA256"] == receipts["evidence-resolve-sdk-b318-01/RESULT-resolve.json"]
        assert remaining["originalResolverRepeated"] is False
        admitted = remaining["postread"]
        assert admitted["status"] == "PASS_COMPLETE_ORIGINAL_POSTREAD_WITH_EXISTING_MAKTABAH60_CONTRACT"
        assert admitted["beforeSHA256"] == admitted["afterSHA256"] == LOCK_SHA
        assert admitted["pinChanges"] == {} and admitted["source"]["changed"] == []
        assert len(admitted["checkouts"]) == 20 and all(x["matches"] for x in admitted["checkouts"])
        assert json.loads((ROOT / "original-resolver-postread-02/PHYSICAL-CLOSURE.json").read_text())["closed"] is True
        save(ev, "DEPENDENCY-ADMISSION.json", {"receipts": receipts,
            "originalFailedMetadataReceiptsRetained": True, "originalResolutionRepeated": False,
            "originalResolveExitCode": 0, "remainingCompletePostreadAccepted": True,
            "lockSHA256": LOCK_SHA, "pins": 20, "nativeTests": "NOT_RUN"})
        preflight(ev, need, margin)
        deps = checkouts()
        pins = {p["identity"]: p for p in json.loads(LOCK.read_text())["pins"]}
        assert len(deps) == len(pins) == 20 and {x["identity"] for x in deps} == set(pins)
        assert all(x["matches"] for x in deps)
        save(ev, "CHECKOUTS-BEFORE.json", deps)
        # This exact original installed SDK profile does not declare the legacy A2UI graph.
        # The old439 staging/result remain historical; never generate a second SDK or runtime.
        binding = json.loads((PROJECT.parent / "INPUTS.json").read_text())["installed_sdk_binding"]
        assert binding["revision"] == HANLIN_SHA and Path(binding["root"]) == SDK
        assert binding["profile_sha256"] == sha(SDK.parent.parent / "HanlinSDK.lock.json")
        assert binding["installation_sha256"] == sha(SDK / ".hanlin-sdk/installation.json")
        assert binding["generated_sha256"]["Package.swift"] == sha(SDK / "Package.swift")
        assert binding["generated_sha256"]["docs/agent-sdk/unified-package-manifest.json"] == sha(SDK / "docs/agent-sdk/unified-package-manifest.json")
        assert "a2ui" not in pins
        save(ev, "ORIGINAL-INSTALLED-SDK-GRAPH.json", {
            "revision": HANLIN_SHA, "root": str(SDK), "binding": binding,
            "completeSelectedSourceVerifiedByPreflight": True, "resolvedIdentities": sorted(pins),
            "legacyA2UIStageApplicable": False, "sdkGenerationRepeated": False,
            "explanation": "Actual approved single installed union10 profile and resolved20 replace the historical439 dependency prerequisite only."})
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
        assert len(deps_after) == 20 and {x["identity"] for x in deps_after} == set(pins) and all(x["matches"] for x in deps_after)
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
