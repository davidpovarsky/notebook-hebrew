"""Notebook release identity derived from the exact checked-out source."""
import os
import pathlib
import re
import subprocess

SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[3]
RELEASE_ROOT = pathlib.Path(os.environ.get("NOTEBOOK_RELEASE_ROOT", "/Users/m1/builds/notebook-hebrew-release-20261127"))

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
