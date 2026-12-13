#!/usr/bin/env python3
"""Prepare the original dependencies selected by Notebook's app manifests."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def run(*command, capture=False):
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(command, check=True, text=True, env=environment,
                          stdout=subprocess.PIPE if capture else None).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-root", type=Path, default=HERE.parent.parent)
    parser.add_argument("--check", action="store_true",
                        help="Check existing app inputs without initializing or installing them.")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("The original Hanlin installer requires Python 3.11 or newer.")
    root = args.host_root.resolve(strict=True)

    # Match the two existing Swift manifests, including their explicit-root order.
    sdk = os.environ.get("NOTEBOOK_HANLIN_SDK_ROOT")
    documents = os.environ.get("NOTEBOOK_UNIFIED_DOCUMENTS_ROOT")
    if sdk is not None:
        selected_sdk = Path(sdk)
    elif documents is not None:
        selected_sdk = Path(documents) / "Dependencies/Hanlin"
    else:
        selected_sdk = root / "Vendor/HanlinSDK"
    if not selected_sdk.is_absolute():
        parser.error("An explicit original Hanlin SDK root must be absolute.")
    default_sdk = sdk is None and documents is None
    if default_sdk:
        sdk_host, destination = root, "Vendor/HanlinSDK"
    else:
        # The original CLI accepts only a relative destination within its host.
        # For an explicit read-only check, use the SDK's actual enclosing folder;
        # the committed Notebook lock still supplies the exact full20 profile.
        selected_sdk = selected_sdk.resolve(strict=True)
        sdk_host, destination = selected_sdk.parent, selected_sdk.name
    prepare = [sys.executable, str(HERE / "prepare.py"),
               "--host-root", str(sdk_host), "--destination", destination]
    if default_sdk and not args.check:
        run(*prepare)
    # Explicit validation roots are never installed over. An app build must
    # still pass the original complete lock/profile/inventory check.
    run(*prepare, "--check")

    if documents is not None:
        selected_documents = Path(documents)
        if not selected_documents.is_absolute():
            parser.error("NOTEBOOK_UNIFIED_DOCUMENTS_ROOT must be absolute.")
        expected_revision = None
    else:
        relative = "Vendor/UnifiedDocuments"
        selected_documents = root / relative
        entry = run("git", "-C", str(root), "ls-tree", "HEAD", "--", relative,
                    capture=True).strip().split()
        if len(entry) != 4 or entry[0] != "160000" or entry[1] != "commit":
            parser.error("The app requires its original UnifiedDocuments Git submodule.")
        expected_revision = entry[2]
        if not (selected_documents / ".git").exists():
            if args.check:
                parser.error("The original UnifiedDocuments submodule is not initialized.")
            run("git", "-C", str(root), "submodule", "update", "--init", "--", relative)
        actual_revision = run("git", "-C", str(selected_documents),
                              "rev-parse", "HEAD", capture=True).strip()
        if actual_revision != expected_revision:
            parser.error("The existing UnifiedDocuments checkout differs from the app's Git pin.")
        dirty = run("git", "-C", str(selected_documents), "status", "--porcelain",
                    capture=True).strip()
        if dirty:
            parser.error("The original UnifiedDocuments checkout has local changes; they were preserved.")
    package = selected_documents / "Modules/PinkhaKit/Package.swift"
    if not package.is_file():
        parser.error("The original PinkhaKit package is missing from UnifiedDocuments.")
    print(json.dumps({"originalAppDependencies": "CHECKED",
                      "hanlinSDK": str(selected_sdk),
                      "unifiedDocuments": str(selected_documents),
                      "unifiedDocumentsGitPin": expected_revision,
                      "appleCompilation": "NOT_RUN"}))


if __name__ == "__main__":
    main()
