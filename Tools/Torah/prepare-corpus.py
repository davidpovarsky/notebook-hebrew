#!/usr/bin/env python3
"""Prepare the sources that read the Torah library Maayanot installs, for a build of Notebook.

    eval "$(python3 Tools/Torah/prepare-corpus.py)"                         builds the search engine (needs Rust)
    eval "$(python3 Tools/Torah/prepare-corpus.py --xcframework PATH)"      takes one built before
    eval "$(python3 Tools/Torah/prepare-corpus.py --without-search)"        texts and links only

It checks out Maktabah at TorahCorpus.lock.json's revision, and TorahInspectorKit at the revision in
NotebookTorahIntegration's Package.swift, under .build/torah, and prints the variables the manifests read. Checkouts
are needed, not only pins: SwiftPM refuses two revisions of one package, and the vendored manifests name older ones,
while a local package stands in for all of them. Maktabah also takes the engine only from inside its own folder.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ENGINE = "Vendor/ZayitSearchPort/build/MaktabahZayitSearch.xcframework"
KIT = "https://github.com/davidpovarsky/TorahInspectorKit.git"


def run(*command, cwd=None):
    # Standard output is for the variables alone.
    subprocess.run([str(part) for part in command], cwd=cwd, check=True, stdout=sys.stderr)


def output(*command, cwd=None):
    return subprocess.run([str(part) for part in command], cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE).stdout.strip()


def checkout(folder, repository, revision):
    if not (folder / ".git").exists():
        folder.mkdir(parents=True, exist_ok=True)
        run("git", "init", "-q", cwd=folder)
        run("git", "remote", "add", "origin", repository, cwd=folder)
    elif output("git", "status", "--porcelain", "--untracked-files=no", cwd=folder):
        raise SystemExit(f"{folder} has changes of its own; they were left alone.")
    head = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=folder, text=True,
                          stdout=subprocess.PIPE).stdout.strip()
    if head != revision:
        run("git", "fetch", "-q", "--no-tags", "--depth=1", "--filter=blob:none", "origin", revision, cwd=folder)
        run("git", "checkout", "-q", "--detach", revision, cwd=folder)


def kit_revision(root):
    manifest = (root / "Packages/NotebookTorahIntegration/Package.swift").read_text(encoding="utf-8")
    found = re.search(r'TorahInspectorKit\.git",\s*revision: "([0-9a-f]{40})"', manifest)
    if not found:
        raise SystemExit("NotebookTorahIntegration's Package.swift names no TorahInspectorKit revision.")
    return found.group(1)


def require_schema(maktabah, kit, schema):
    """The index's schema is checked by the kit and by the engine. Either one a version behind refuses the library on
    the device, and nothing in the build would say so."""
    reader = (kit / "Sources/TorahInspectorCore/TorahCorpusManifestReader.swift").read_text(encoding="utf-8")
    if not re.search(rf"zayitIndexSchemaVersion = {schema}\b", reader):
        raise SystemExit(f"This TorahInspectorKit doesn't open index schema {schema}. It needs d2944ba or later.")
    engine = (maktabah / "Vendor/ZayitSearchPort/Rust/src/index_schema.rs").read_text(encoding="utf-8")
    if not re.search(rf"INDEX_SCHEMA_VERSION: u32 = {schema};", engine):
        raise SystemExit(f"This Maktabah's search engine doesn't open index schema {schema}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host-root", type=Path, default=HERE.parents[1])
    parser.add_argument("--xcframework", type=Path, help="an engine built from the locked revision")
    parser.add_argument("--without-search", action="store_true")
    args = parser.parse_args()
    root = args.host_root.resolve()
    lock = json.loads((HERE / "TorahCorpus.lock.json").read_text(encoding="utf-8"))

    # The folder names are the packages' identities.
    maktabah, kit = (root / ".build/torah" / name for name in ("Maktabah", "TorahInspectorKit"))
    checkout(maktabah, lock["repository"], lock["revision"])
    checkout(kit, KIT, kit_revision(root))
    require_schema(maktabah, kit, lock["indexSchemaVersion"])

    variables = {"OTZARIA_SHARED_CORPUS_ROOT": maktabah, "TORAH_INSPECTOR_KIT_ROOT": kit}
    if not args.without_search:
        engine = maktabah / ENGINE
        if args.xcframework:
            shutil.rmtree(engine, ignore_errors=True)
            shutil.copytree(args.xcframework.resolve(strict=True), engine, symlinks=True)
        elif not engine.exists():
            run("bash", "Vendor/ZayitSearchPort/Scripts/build-ios-xcframework.sh", cwd=maktabah)
        run("bash", "Scripts/CI/verify-xcframework.sh", ENGINE, "maktabah_zayit_search.h", cwd=maktabah)
        variables["OTZARIA_ORIGINAL_ZAYIT_XCFRAMEWORK"] = ENGINE
    for name, value in variables.items():
        print(f"export {name}={shlex.quote(str(value))}")


if __name__ == "__main__":
    main()
