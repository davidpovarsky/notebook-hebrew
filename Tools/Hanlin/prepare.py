#!/usr/bin/env python3
"""Prepare Notebook's full original Hanlin SDK through its unchanged installer."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "install-original.py"
ORIGINAL_SHA256 = "5af797117070e63f31e8e7bca8b451d2f7e0f902e0775b31d160060cd5125301"
NATIVE_HELPER = HERE / "native_artifacts.py"
NATIVE_HELPER_SHA256 = "6ced288282196ffda1e9fd02ee9e089eedfd3d54d3ef6c9252c156156e3dcb6b"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-root", type=Path, default=HERE.parent.parent)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--destination", default="Vendor/HanlinSDK")
    parser.add_argument("--source-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("The original native helper requires Python 3.11 or newer.")
    if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
        parser.error("The original Hanlin installer differs from its reviewed source.")
    if hashlib.sha256(NATIVE_HELPER.read_bytes()).hexdigest() != NATIVE_HELPER_SHA256:
        parser.error("The original Hanlin native helper differs from its reviewed source.")
    lock_path = HERE / "HanlinSDK.lock.json"
    lock = json.loads(lock_path.read_text())
    products = lock["products"]
    if len(products) != 20 or len(set(products)) != 20:
        parser.error("Notebook requires its committed full20 original product profile.")
    root = args.host_root.resolve(strict=True)
    command = [
        sys.executable, str(ORIGINAL),
        "--host-root", str(root),
        "--lock", str(lock_path),
        "--destination", args.destination,
        "--cache", str(args.cache.resolve() if args.cache else root / ".build/hanlin-native-cache"),
    ]
    if args.source_cache:
        command.extend(["--source-cache", str(args.source_cache.resolve(strict=True))])
    if args.check:
        command.append("--check")
    # The original installer owns source selection, native catalog validation,
    # generated manifests and installation receipts. Never synthesize a marker.
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if args.check:
        environment["GIT_OPTIONAL_LOCKS"] = "0"
    return subprocess.call(command, env=environment)


if __name__ == "__main__":
    raise SystemExit(main())
