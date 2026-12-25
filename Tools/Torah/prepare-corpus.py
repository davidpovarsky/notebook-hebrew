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
import plistlib
import re
import shlex
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ENGINE = "Vendor/ZayitSearchPort/build/MaktabahZayitSearch.xcframework"
FRAMEWORK = "Vendor/ZayitSearchPort/build/framework/MaktabahZayitSearch.xcframework"
MINIMUM_IOS = "17.0"  # OtzariaSharedZayit's own. A framework above what links it is refused.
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


def package_as_framework(maktabah):
    """The engine as a dynamic framework, made from the original's own static libraries.

    Linked into the app itself it stops the link: "Too many personality routines for compact unwind to encode". An image
    holds three, and Swift, Objective-C and the C++ of the Hanlin SDK take them all before Rust's. -no_compact_unwind
    would link, but exceptions and crash reports of the whole app need what it leaves out."""
    static, dynamic = maktabah / ENGINE, maktabah / FRAMEWORK
    shutil.rmtree(dynamic.parent, ignore_errors=True)
    header = (maktabah / "Vendor/ZayitSearchPort/Rust/include/maktabah_zayit_search.h").read_text(encoding="utf-8")
    symbols = ["_" + name for name in re.findall(r"\b(mzayit_\w+)\(", header)]
    if not symbols:
        raise SystemExit("The search engine's header names no functions.")
    arguments = []
    for library in plistlib.loads((static / "Info.plist").read_bytes())["AvailableLibraries"]:
        simulator = library.get("SupportedPlatformVariant") == "simulator"
        framework = dynamic.parent / library["LibraryIdentifier"] / "MaktabahZayitSearch.framework"
        framework.mkdir(parents=True)
        slices = []
        for arch in library["SupportedArchitectures"]:
            slices.append(framework.parent / arch)
            run("xcrun", "--sdk", "iphonesimulator" if simulator else "iphoneos", "clang", "-dynamiclib",
                "-target", f"{arch}-apple-ios{MINIMUM_IOS}{'-simulator' if simulator else ''}",
                "-install_name", "@rpath/MaktabahZayitSearch.framework/MaktabahZayitSearch",
                # Only its own functions: the SQLite and zstd inside it stay apart from the app's.
                *(f"-Wl,-u,{name},-exported_symbol,{name}" for name in symbols), "-Wl,-dead_strip",
                static / library["LibraryIdentifier"] / library["LibraryPath"],
                "-framework", "CoreFoundation", "-o", slices[-1])
        binary = framework / "MaktabahZayitSearch"
        run("lipo", "-create", *slices, "-output", binary)
        for part in slices:
            part.unlink()
        exported = output("nm", "-gUj", "-arch", library["SupportedArchitectures"][0], binary).split()
        if sorted(exported) != sorted(symbols):
            raise SystemExit(f"The search engine's framework gives {exported}, not {symbols}.")
        (framework / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleIdentifier": "com.davidpovarsky.MaktabahZayitSearch", "CFBundleName": "MaktabahZayitSearch",
            "CFBundleExecutable": "MaktabahZayitSearch", "CFBundlePackageType": "FMWK",
            "CFBundleInfoDictionaryVersion": "6.0", "CFBundleVersion": "1", "CFBundleShortVersionString": "0.2.0",
            "CFBundleSupportedPlatforms": ["iPhoneSimulator" if simulator else "iPhoneOS"],
            "MinimumOSVersion": MINIMUM_IOS}))
        arguments += ["-framework", framework]
    run("xcodebuild", "-create-xcframework", *arguments, "-output", dynamic)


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
        package_as_framework(maktabah)
        variables["OTZARIA_ORIGINAL_ZAYIT_XCFRAMEWORK"] = FRAMEWORK
    for name, value in variables.items():
        print(f"export {name}={shlex.quote(str(value))}")


if __name__ == "__main__":
    main()
