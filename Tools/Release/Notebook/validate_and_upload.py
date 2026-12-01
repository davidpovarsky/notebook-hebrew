import sys, os, json, subprocess, time, jwt, urllib.request, urllib.parse, urllib.error, datetime
from pathlib import Path

from release_config import release_context
sha = sys.argv[1]
root, VERSION, BUILD = release_context(sha)
assert len(sha) == 40 and all(c in "0123456789abcdef" for c in sha)
val_dir = root / "validation" / sha[:12]
ipa_path = Path(json.loads((val_dir / "ipa-verification.json").read_text())["ipaPath"])
unpacked_app = ipa_path.parent / "unpacked/Payload/Notebook.app"

# 1. Run bundle localization audit
audit_res = subprocess.run([
    "/usr/bin/python3", str(root / "audit_app_bundle.py"),
    str(unpacked_app), sha, "export-ipa-r2"
], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
print("AUDIT:", audit_res.stdout.strip())
audit=json.loads((val_dir / "export-ipa-r2-bundle-localization.json").read_text())
assert audit["allHaveEnglishAndHebrew"]
assert len(list(unpacked_app.glob("PlugIns/*.appex"))) == 4
assert all(not table.get("parseError") for row in audit["bundles"] for table in row["tables"])

# 2. Validate app with altool
val_cmd = [
    "xcrun", "altool", "--validate-app",
    "-f", str(ipa_path),
    "--type", "ios",
    "--apiKey", os.environ["ASC_KEY_ID"],
    "--apiIssuer", os.environ["ASC_ISSUER_ID"],
    "--output-format", "json"
]
val_res = subprocess.run(val_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(val_dir / "altool-validate-r1.log").write_text(val_res.stdout)
print("VALIDATE EXIT:", val_res.returncode)
print("VALIDATE OUT:", val_res.stdout[:2000])
if val_res.returncode: raise SystemExit(val_res.returncode)

# 3. If validation passed, upload app with altool
if val_res.returncode == 0:
    up_cmd = [
        "xcrun", "altool", "--upload-app",
        "-f", str(ipa_path),
        "--type", "ios",
        "--apiKey", os.environ["ASC_KEY_ID"],
        "--apiIssuer", os.environ["ASC_ISSUER_ID"],
        "--output-format", "json"
    ]
    up_res = subprocess.run(up_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (val_dir / "altool-upload-r1.log").write_text(up_res.stdout)
    print("UPLOAD EXIT:", up_res.returncode)
    print("UPLOAD OUT:", up_res.stdout[:2000])

if up_res.returncode: raise SystemExit(up_res.returncode)
