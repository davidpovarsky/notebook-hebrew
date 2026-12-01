#!/usr/bin/env python3
"""Research-only portable artifact/persistence experiment.

This is a disposable contract model, not a second production store or SDK.
It uses synthetic counters on local Linux disk and executes no application code.
No Swift, WebKit, iCloud, WebDAV, cross-process locking, or cryptographic identity
assurance is claimed. The production owner remains Hanlin SDK + NoteDocument.
"""
from __future__ import annotations
import argparse, base64, copy, hashlib, json, os, pathlib, tempfile, uuid
from datetime import datetime, timezone

FORMAT = "org.hanlin.miniapp.document/v0-research"
CAP_BYTES = 1024 * 1024

def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def safe_path(root, name):
    if not isinstance(name, str) or not name or name.startswith("/") or "\\" in name or "\x00" in name:
        raise ValueError("invalid relative path")
    parts = name.split("/")
    if any(p in ("", ".", "..") or ":" in p for p in parts):
        raise ValueError("invalid path component")
    target = root
    for part in parts:
        target = target / part
        if target.is_symlink():
            raise ValueError("symbolic link")
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError("outside artifact root")
    return target

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".research-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

class Conflict(Exception):
    def __init__(self, candidate):
        self.candidate = candidate

class Prototype:
    """Single-process model with immutable revisions and compare-and-swap."""

    def __init__(self, root):
        self.root = root

    def instance(self, instance_id):
        uuid.UUID(instance_id)
        return safe_path(self.root, instance_id)

    def current(self, instance_id):
        ptr = self.instance(instance_id) / "current.json"
        return json.loads(ptr.read_text())["revision"] if ptr.exists() else None

    def read(self, instance_id, revision=None):
        revision = revision or self.current(instance_id)
        if not revision or len(revision) != 64 or any(c not in "0123456789abcdef" for c in revision):
            raise ValueError("invalid revision")
        data = (self.instance(instance_id) / "revisions" / (revision + ".json")).read_bytes()
        if digest(data) != revision:
            raise ValueError("state integrity mismatch")
        return json.loads(data)

    def commit(self, instance_id, expected, data, inject_failure=False):
        root = self.instance(instance_id)
        candidate = {"format": FORMAT, "instanceID": instance_id, "parentRevision": expected, "data": data}
        raw = encoded(candidate)
        if len(raw) > CAP_BYTES:
            raise ValueError("state quota")
        revision = digest(raw)
        if self.current(instance_id) != expected:
            atomic_write(root / "conflicts" / (revision + ".json"), raw)
            raise Conflict(revision)
        atomic_write(root / "revisions" / (revision + ".json"), raw)
        if inject_failure:
            raise RuntimeError("injected interruption before current-pointer publication")
        atomic_write(root / "current.json", encoded({"revision": revision}))
        return revision

def envelope(manifest, files):
    assert all(isinstance(data, bytes) for data in files.values())
    meta = copy.deepcopy(manifest)
    meta["files"] = {p: {"sha256": digest(b), "bytes": len(b)} for p, b in files.items()}
    return {"manifest": meta, "manifestSHA256": digest(encoded(meta)),
            "payloads": {p: base64.b64encode(b).decode() for p, b in files.items()}}

def import_envelope(value, root):
    manifest = value["manifest"]
    if digest(encoded(manifest)) != value["manifestSHA256"]:
        raise ValueError("manifest integrity mismatch")
    if manifest.get("format") != FORMAT:
        raise ValueError("unsupported format; preserve unopened artifact")
    if set(value["payloads"]) != set(manifest["files"]):
        raise ValueError("missing or surplus payload")
    staged = []
    total = 0
    for name, meta in manifest["files"].items():
        target = safe_path(root, name)
        data = base64.b64decode(value["payloads"][name], validate=True)
        total += len(data)
        if total > CAP_BYTES:
            raise ValueError("artifact quota")
        if len(data) != meta["bytes"] or digest(data) != meta["sha256"]:
            raise ValueError("payload integrity mismatch")
        staged.append((target, data))
    # Validation precedes all writes. This fixture does not model a multi-file
    # distributed transaction or concurrent filesystem attackers.
    for target, data in staged:
        atomic_write(target, data)
    atomic_write(root / "manifest.json", encoded(manifest))
    return manifest

def main():
    args = argparse.ArgumentParser()
    args.add_argument("--receipt", required=True)
    args.add_argument("--example", required=True)
    options = args.parse_args()
    results = []

    def check(name, operation):
        try:
            operation()
            results.append({"name": name, "status": "PASS"})
        except Exception as error:
            results.append({"name": name, "status": "FAIL", "error": repr(error)})

    def require(condition):
        if not condition:
            raise AssertionError("condition false")

    a = "00000000-0000-4000-8000-000000000001"
    b = "00000000-0000-4000-8000-000000000002"
    note = (
        "# מחקר MiniApps\n\nפסקה לפני המונה הראשון.\n\n"
        f"[Counter A](.miniapps/{a}/snapshot.md)\n\n"
        "טקסט עברי ו-English בין שני מופעים.\n\n"
        f"[Counter B](.miniapps/{b}/snapshot.md)\n\nפסקה אחרונה.\n"
    )
    manifest = {
        "format": FORMAT, "documentID": "research-note-1",
        "appID": "org.hanlin.research.counter", "appVersion": "0.0.0-research",
        "runtime": "contract-fixture-only", "stateSchema": 1,
        "instances": [{"instanceID": a, "statePath": f".miniapps/{a}/state.json"},
                      {"instanceID": b, "statePath": f".miniapps/{b}/state.json"}],
        "capabilities": [], "extensions": {"future.example": {"unknown": "must survive"}},
        "fallback": {"mediaType": "text/markdown", "path": "note.md"},
        "disclaimer": "Synthetic data-format example. Not a renderable app or a production format."
    }
    files = {
        "note.md": note.encode(),
        f".miniapps/{a}/state.json": encoded({"count": 1}),
        f".miniapps/{b}/state.json": encoded({"count": 7}),
        f".miniapps/{a}/snapshot.md": "# Counter A\n\nCount: 1\n".encode(),
        f".miniapps/{b}/snapshot.md": "# Counter B\n\nCount: 7\n".encode(),
    }
    packed = envelope(manifest, files)
    with tempfile.TemporaryDirectory(prefix="notebook-research-") as tmp:
        root = pathlib.Path(tmp)
        store = Prototype(root / "state")
        rev_a = store.commit(a, None, {"count": 1, "extensions": {"future": [1, 2]}})
        rev_b = store.commit(b, None, {"count": 7})
        check("same app template has isolated instance state", lambda: require(store.read(a)["data"]["count"] == 1 and store.read(b)["data"]["count"] == 7))
        next_a = store.commit(a, rev_a, {"count": 2, "extensions": {"future": [1, 2]}})
        check("changing one inline instance preserves the other", lambda: require(store.current(b) == rev_b and store.read(b)["data"]["count"] == 7))

        def stale_write():
            try:
                store.commit(a, rev_a, {"count": 99})
            except Conflict as conflict:
                saved = json.loads((store.instance(a) / "conflicts" / (conflict.candidate + ".json")).read_text())
                require(saved["data"]["count"] == 99)
                require(store.current(a) == next_a and store.read(a)["data"]["count"] == 2)
            else:
                raise AssertionError("stale write accepted")
        check("offline stale writer is rejected and both candidates survive", stale_write)

        def interrupted():
            try:
                store.commit(a, next_a, {"count": 3}, inject_failure=True)
            except RuntimeError:
                pass
            else:
                raise AssertionError("failure injection did not run")
            require(store.current(a) == next_a and store.read(a)["data"]["count"] == 2)
        check("interruption before pointer publication keeps committed state", interrupted)

        def rollback():
            restored = store.commit(a, next_a, store.read(a, rev_a)["data"])
            require(store.read(a)["data"]["count"] == 1)
            require(store.read(a, next_a)["data"]["count"] == 2)
            require(restored not in (rev_a, next_a))
        check("restore produces a new revision and retains former data", rollback)
        check("unknown state extension survives restore", lambda: require(store.read(a)["data"]["extensions"] == {"future": [1, 2]}))

        imported = root / "imported"
        read_manifest = import_envelope(packed, imported)
        check("bundle round trip preserves manifest extension and note bytes", lambda: require(read_manifest["extensions"] == manifest["extensions"] and (imported / "note.md").read_bytes() == files["note.md"]))
        check("fallback text retains two links between original paragraphs", lambda: require(note.count("[Counter") == 2 and "טקסט עברי ו-English" in note and note.index("[Counter A]") < note.index("טקסט עברי ו-English") < note.index("[Counter B]")))
        check("bundle round trip preserves both instance snapshots", lambda: require(all((imported / path).read_bytes() == data for path, data in files.items())))

        def tamper():
            modified = copy.deepcopy(packed)
            modified["payloads"]["note.md"] = base64.b64encode(b"tampered").decode()
            try:
                import_envelope(modified, root / "bad-payload")
            except ValueError:
                require(not (root / "bad-payload" / "note.md").exists())
            else:
                raise AssertionError("tampered bytes accepted")
        check("altered payload rejects before any note is written", tamper)

        def manifest_tamper():
            modified = copy.deepcopy(packed)
            modified["manifest"]["appID"] = "unexpected"
            try:
                import_envelope(modified, root / "bad-manifest")
            except ValueError:
                pass
            else:
                raise AssertionError("tampered manifest accepted")
        check("manifest hash mismatch rejects", manifest_tamper)

        def traversal():
            for name in ("../outside", "/absolute", "a/../b", "a//b", "a\\b", "C:/x", "a/./b"):
                try:
                    safe_path(imported, name)
                except ValueError:
                    continue
                raise AssertionError(name)
            (imported / "escape").symlink_to(root, target_is_directory=True)
            try:
                safe_path(imported, "escape/outside")
            except ValueError:
                return
            raise AssertionError("symlink accepted")
        check("path traversal absolute paths and symlinks reject", traversal)

        def quota():
            before = store.current(b)
            try:
                store.commit(b, before, {"payload": "x" * CAP_BYTES})
            except ValueError:
                require(store.current(b) == before)
                return
            raise AssertionError("oversize state accepted")
        check("state quota failure preserves previous revision", quota)

        def migration():
            original = {"schema": 0, "counter": 8, "future": {"keep": True}}
            staged = copy.deepcopy(original)
            staged["value"] = staged.pop("counter")
            staged["schema"] = 1
            require(original["counter"] == 8 and staged["value"] == 8 and staged["future"] == original["future"])
        check("staged schema transformation retains rollback input and unknown fields", migration)

    pathlib.Path(options.example).write_text(json.dumps(packed, ensure_ascii=False, indent=2) + "\n")
    receipt = {
        "schemaVersion": 1, "at": datetime.now(timezone.utc).isoformat(),
        "purpose": "Research-only contract risk experiment; not production integration acceptance",
        "fixture": {"format": FORMAT, "instanceCount": 2, "payloadBytes": sum(map(len, files.values())),
                    "manifestSHA256": packed["manifestSHA256"], "data": "synthetic Hebrew/English counters"},
        "results": results, "passed": sum(x["status"] == "PASS" for x in results),
        "failed": sum(x["status"] == "FAIL" for x in results),
        "notRun": ["Hanlin SDK execution", "A2UI/OpenUI rendering", "Notebook editor insertion",
                   "WKWebView containment", "multi-process file locking", "actual process kill/power loss",
                   "iCloud/WebDAV ordering", "physical iPad acceptance", "author authenticity/signatures"],
        "limits": "Single-process model; hash integrity is not author authenticity; fault injected in-process before atomic pointer replacement."
    }
    pathlib.Path(options.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"receipt": options.receipt, "passed": receipt["passed"], "failed": receipt["failed"],
                      "exampleBytes": pathlib.Path(options.example).stat().st_size}))
    return int(bool(receipt["failed"]))

if __name__ == "__main__":
    raise SystemExit(main())
