import sys, os, json, shutil, subprocess, plistlib, zipfile, hashlib, datetime
from pathlib import Path

from release_config import release_context
sha = sys.argv[1]
root, VERSION, BUILD = release_context(sha)
assert len(sha) == 40 and all(c in "0123456789abcdef" for c in sha)
archives_dir = root / "archives" / sha[:12]
unsigned_archive = archives_dir / "NotebookUnsigned.xcarchive"
signed_archive = archives_dir / "NotebookSigned.xcarchive"
export_dir = root / "export" / sha[:12]

assert unsigned_archive.exists(), f"Missing unsigned archive: {unsigned_archive}"
assert not signed_archive.exists(), "Preserve existing archive; use a new attempt path"

app = signed_archive / "Products/Applications/Notebook.app"
prof_dir = root / "provisioning-appstore"
ent_dir = root / "required-entitlements"
identity = os.environ["APPLE_CODESIGN_SHA1"]
keychain = str(Path.home() / "Library/Keychains/apple-signing.keychain-db")
valid_identities = subprocess.check_output(["/usr/bin/security", "find-identity", "-v", "-p", "codesigning", keychain], text=True)
assert identity in valid_identities, "Installed distribution identity is not valid in the authorized keychain"
team_id = os.environ["APPLE_TEAM_ID"]

# Xcode's exporter discovers identities from its execution session. An identity
# usable by explicit codesign --keychain can still be invisible to headless Xcode.
# Check before creating a signed archive so a context failure leaves no partial attempt.
default_identities = subprocess.check_output(
    ["/usr/bin/security", "find-identity", "-v", "-p", "codesigning"], text=True)
assert identity.lower() in default_identities.lower(), (
    "The installed distribution identity is not visible to this export session. "
    "Run this tool through the existing signed-in user's GUI execution context."
)
shutil.copytree(unsigned_archive, signed_archive, symlinks=True)

# 1. Sign frameworks and bundles inside Notebook.app
for fw in sorted((app / "Frameworks").glob("*.framework")):
    subprocess.run(["/usr/bin/codesign", "--force", "--sign", identity, "--keychain", keychain, "--timestamp", str(fw)], check=True)

# 2. Embed profiles and sign all 4 extensions
ext_map = {
    "NotebookWidgets.appex": "com.davidpovarsky.NotebookHebrew.Widgets",
    "NotebookShare.appex": "com.davidpovarsky.NotebookHebrew.Share",
    "NotebookQuickLook.appex": "com.davidpovarsky.NotebookHebrew.QuickLook",
    "NotebookThumbnail.appex": "com.davidpovarsky.NotebookHebrew.Thumbnail",
}

for appex_name, bid in ext_map.items():
    appex = app / "PlugIns" / appex_name
    assert appex.exists(), f"Missing extension: {appex}"
    prof = prof_dir / f"{bid}.mobileprovision"
    shutil.copyfile(prof, appex / "embedded.mobileprovision")
    # Prepare extension entitlements with application-identifier and team-identifier
    base_ent = plistlib.loads((ent_dir / f"{bid}.plist").read_bytes())
    base_ent["application-identifier"] = f"{team_id}.{bid}"
    base_ent["com.apple.developer.team-identifier"] = team_id
    base_ent["keychain-access-groups"] = [f"{team_id}.{bid}"]
    base_ent["get-task-allow"] = False
    tmp_ent = archives_dir / f"ent-{bid}.plist"
    tmp_ent.write_bytes(plistlib.dumps(base_ent))
    subprocess.run([
        "/usr/bin/codesign", "--force", "--sign", identity, "--keychain", keychain, "--timestamp",
        "--entitlements", str(tmp_ent), str(appex)
    ], check=True)

# 3. Embed main profile and sign Notebook.app
main_bid = "com.davidpovarsky.NotebookHebrew"
shutil.copyfile(prof_dir / f"{main_bid}.mobileprovision", app / "embedded.mobileprovision")
main_ent = plistlib.loads((ent_dir / f"{main_bid}.plist").read_bytes())
main_ent["application-identifier"] = f"{team_id}.{main_bid}"
main_ent["com.apple.developer.team-identifier"] = team_id
main_ent["keychain-access-groups"] = [f"{team_id}.{main_bid}"]
main_ent["get-task-allow"] = False
main_ent["beta-reports-active"] = True
tmp_main_ent = archives_dir / f"ent-{main_bid}.plist"
tmp_main_ent.write_bytes(plistlib.dumps(main_ent))

subprocess.run([
    "/usr/bin/codesign", "--force", "--sign", identity, "--keychain", keychain, "--timestamp",
    "--entitlements", str(tmp_main_ent), str(app)
], check=True)

# Update archive Info.plist SigningIdentity and Team
arch_info_path = signed_archive / "Info.plist"
arch_info = plistlib.loads(arch_info_path.read_bytes())
arch_info["ApplicationProperties"]["SigningIdentity"] = os.environ["APPLE_CODESIGN_IDENTITY"]
arch_info["ApplicationProperties"]["Team"] = team_id
arch_info_path.write_bytes(plistlib.dumps(arch_info))

# Verify deep strict signature on NotebookSigned.xcarchive
subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", "--verbose=2", str(app)], check=True)

# 4. Write manual ExportOptions-AppStore-Manual.plist
export_opts = {
    "destination": "export",
    "manageAppVersionAndBuildNumber": False,
    "method": "app-store-connect",
    "signingCertificate": "Apple Distribution",
    "signingStyle": "manual",
    "stripSwiftSymbols": True,
    "teamID": team_id,
    "provisioningProfiles": {
        "com.davidpovarsky.NotebookHebrew": "NotebookHebrew AppStore 20261129 Notebook",
        "com.davidpovarsky.NotebookHebrew.Widgets": "NotebookHebrew AppStore 20261129 Widgets",
        "com.davidpovarsky.NotebookHebrew.Share": "NotebookHebrew AppStore 20261129 Share",
        "com.davidpovarsky.NotebookHebrew.QuickLook": "NotebookHebrew AppStore 20261129 QuickLook",
        "com.davidpovarsky.NotebookHebrew.Thumbnail": "NotebookHebrew AppStore 20261129 Thumbnail",
    }
}
export_opts_path = archives_dir / "ExportOptions-AppStore-Manual.plist"
export_opts_path.write_bytes(plistlib.dumps(export_opts))

assert not export_dir.exists(), "Preserve existing export; use a new attempt path"
export_dir.mkdir(parents=True, exist_ok=True)

exp_cmd = [
    "xcodebuild", "-exportArchive",
    "-archivePath", str(signed_archive),
    "-exportPath", str(export_dir),
    "-exportOptionsPlist", str(export_opts_path)
]
exp_res = subprocess.run(exp_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(root / "validation" / sha[:12] / "export-ipa-r1.log").write_text(exp_res.stdout)

ipas = list(export_dir.glob("*.ipa"))
if exp_res.returncode != 0 or not ipas:
    print("xcodebuild -exportArchive exit:", exp_res.returncode)
    print(exp_res.stdout)
    raise RuntimeError("xcodebuild -exportArchive failed")

ipa_path = ipas[0]
# 5. Unpack IPA and verify all 5 bundles
unpack_dir = export_dir / "unpacked"
if unpack_dir.exists():
    shutil.rmtree(unpack_dir)
with zipfile.ZipFile(ipa_path, "r") as zf:
    zf.extractall(unpack_dir)

unpacked_app = unpack_dir / "Payload/Notebook.app"
subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", "--verbose=2", str(unpacked_app)], check=True)

verification = {
    "verifiedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "sourceSHA": sha,
    "unsignedArchivePreserved": unsigned_archive.exists(),
    "signedArchive": str(signed_archive),
    "ipaPath": str(ipa_path),
    "ipaSize": ipa_path.stat().st_size,
    "ipaSHA256": hashlib.sha256(ipa_path.read_bytes()).hexdigest(),
    "bundles": []
}

for b in [unpacked_app] + sorted((unpacked_app / "PlugIns").glob("*.appex")):
    info = plistlib.loads((b / "Info.plist").read_bytes())
    ent_out = subprocess.check_output(["/usr/bin/codesign", "--display", "--entitlements", "-", "--xml", str(b)])
    signed_ent = plistlib.loads(ent_out)
    assert info.get("CFBundleShortVersionString") == VERSION
    assert info.get("CFBundleVersion") == BUILD
    prof_out = subprocess.check_output(["/usr/bin/openssl", "cms", "-verify", "-noverify", "-inform", "DER", "-in", str(b / "embedded.mobileprovision")], stderr=subprocess.DEVNULL)
    prof_plist = plistlib.loads(prof_out)
    assert prof_plist["ExpirationDate"].replace(tzinfo=datetime.timezone.utc) > datetime.datetime.now(datetime.timezone.utc)
    assert prof_plist.get("TeamIdentifier") == [team_id]
    verification["bundles"].append({
        "bundle": b.name,
        "CFBundleIdentifier": info.get("CFBundleIdentifier"),
        "CFBundleShortVersionString": info.get("CFBundleShortVersionString"),
        "CFBundleVersion": info.get("CFBundleVersion"),
        "profileName": prof_plist.get("Name"),
        "profileUUID": prof_plist.get("UUID"),
        "profileTeam": prof_plist.get("TeamIdentifier"),
        "signedEntitlements": signed_ent
    })

ver_path = root / "validation" / sha[:12] / "ipa-verification.json"
ver_path.write_text(json.dumps(verification, indent=2) + "\n")
print(json.dumps(verification, indent=2))
