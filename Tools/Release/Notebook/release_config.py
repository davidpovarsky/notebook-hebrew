"""Notebook release identity derived from the exact checked-out source."""
import os
import pathlib
import plistlib
import re
import subprocess

SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[3]
if not os.environ.get("NOTEBOOK_RELEASE_ROOT"):
    raise SystemExit("Set NOTEBOOK_RELEASE_ROOT to the folder prepared for this build; see README.md")
RELEASE_ROOT = pathlib.Path(os.environ["NOTEBOOK_RELEASE_ROOT"])

def release_context(sha):
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Expected full source commit SHA")
    head = subprocess.check_output(["git", "-C", str(SOURCE_ROOT), "rev-parse", "HEAD"], text=True).strip()
    if head != sha:
        raise ValueError("Release tooling must run from the requested source commit")
    dirty = subprocess.check_output(["git", "-C", str(SOURCE_ROOT), "status", "--porcelain", "--untracked-files=no"], text=True).strip()
    if dirty:
        raise ValueError("Release tooling requires unchanged tracked source files")
    values = {}
    for line in (SOURCE_ROOT / "Config/Shared.xcconfig").read_text().splitlines():
        match = re.fullmatch(r"(MARKETING_VERSION|CURRENT_PROJECT_VERSION)\s*=\s*([0-9.]+)\s*", line)
        if match:
            values[match[1]] = match[2]
    version = values["MARKETING_VERSION"]
    build = values["CURRENT_PROJECT_VERSION"]
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,2}", version) or not build.isdigit():
        raise ValueError("Invalid release version/build")
    return RELEASE_ROOT, version, build

def profile_name(path):
    raw = subprocess.check_output(["/usr/bin/openssl", "cms", "-verify", "-noverify", "-inform", "DER", "-in", str(path)],
                                  stderr=subprocess.DEVNULL)
    return plistlib.loads(raw)["Name"]

def check_app_entitlements(required):
    """The app is signed with the release root's required-entitlements, not with the source's own file. Whatever the
    source asks for and that one lacks would go missing from the build without a word."""
    config = (SOURCE_ROOT / "Config/Shared.xcconfig").read_text()
    name = re.search(r"^NOTEBOOK_IOS_ENTITLEMENTS\[config=AppStore\]\s*=\s*(\S+)", config, re.M)[1]
    group = re.search(r"^NOTEBOOK_APP_GROUP\[config=AppStore\]\s*=\s*(\S+)", config, re.M)[1]
    for key, value in plistlib.loads((SOURCE_ROOT / name).read_bytes()).items():
        if key not in required:
            raise ValueError(f"required-entitlements lacks {key}, which {name} asks for")
        if isinstance(value, bool) and required[key] != value:
            raise ValueError(f"required-entitlements has another value for {key} than {name}")
        if isinstance(value, list):
            # Names with other build settings in them are only known to Xcode.
            wanted = {item.replace("$(NOTEBOOK_APP_GROUP)", group) for item in value}
            missing = {item for item in wanted if "$(" not in item} - set(required[key])
            if missing:
                raise ValueError(f"required-entitlements lacks {sorted(missing)} in {key}, which {name} asks for")
