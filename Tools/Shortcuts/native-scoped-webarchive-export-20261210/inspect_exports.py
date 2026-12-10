#!/usr/bin/env python3
"""Read-only inspection of exactly the three synthetic raw native exports.

Does not create, rename, rewrite, normalize, unpack to disk, or delete a file.
No success is inferred from a shortcut exit code or a file extension alone.
"""
import argparse
import collections
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import plistlib

SCOPE = "edd324e7-2d29-453a-8f02-740d0aff92e7"
NAMES = (
    "NBQ edd324e7 01 English table.rich.webarchive",
    "NBQ edd324e7 02 עברית ותמונה.rich.webarchive",
    "NBQ edd324e7 03 PDF.rich.webarchive",
)


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.counts = collections.Counter()
    def handle_starttag(self, tag, attrs):
        self.counts[tag.lower()] += 1
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def resource(row, role):
    assert isinstance(row, dict), "WebArchive resource is not a dictionary"
    body = row.get("WebResourceData")
    assert isinstance(body, bytes), "WebArchive resource data is not bytes"
    return {"role": role, "bytes": len(body), "sha256": sha(body),
            "mimeType": row.get("WebResourceMIMEType"),
            "textEncoding": row.get("WebResourceTextEncodingName"),
            "resourceURLSHA256": sha(str(row.get("WebResourceURL", "")).encode())}


def inspect(directory):
    assert directory.is_dir() and not directory.is_symlink(), "Explicit owned directory required"
    entries = {p.name: p for p in directory.iterdir()}
    ignored = [".DS_Store"] if ".DS_Store" in entries else []
    assert set(entries) - set(ignored) == set(NAMES), "Missing or unexpected export files; do not retry automatically"
    results = []
    for name in NAMES:
        path = entries[name]
        assert path.is_file() and not path.is_symlink(), "Only regular raw export files are accepted"
        stat_before = path.stat()
        assert 0 < stat_before.st_size <= 64 * 1024 * 1024, "Unexpected raw export size"
        raw = path.read_bytes()
        archive = plistlib.loads(raw)
        assert isinstance(archive, dict), "Export is not a WebArchive dictionary"
        main = archive.get("WebMainResource")
        rows = [resource(main, "main")]
        assert main.get("WebResourceMIMEType", "").lower() in {"text/html", "application/xhtml+xml"}, "Unexpected main MIME"
        subresources = archive.get("WebSubresources", [])
        assert isinstance(subresources, list), "Unexpected subresource container"
        rows.extend(resource(row, "subresource") for row in subresources)
        encoding = main.get("WebResourceTextEncodingName") or "utf-8"
        html = main["WebResourceData"].decode(encoding, errors="strict")
        tags = Tags()
        tags.feed(html)
        stat_after = path.stat()
        assert (stat_before.st_ino, stat_before.st_size, stat_before.st_mtime_ns) == (
            stat_after.st_ino, stat_after.st_size, stat_after.st_mtime_ns), "Export changed during read"
        assert sha(path.read_bytes()) == sha(raw), "Raw bytes changed during inspection"
        results.append({"filename": name, "bytes": len(raw), "sha256": sha(raw),
                        "plistFormat": "binary" if raw.startswith(b"bplist") else "xml",
                        "topLevelKeys": sorted(archive),
                        "resources": rows, "HTMLTagCounts": dict(sorted(tags.counts.items())),
                        "subframeCount": len(archive.get("WebSubframeArchives", [])),
                        "rawBytesUnmodified": True})
    return {"scope": SCOPE, "directory": str(directory), "regularRawFiles": 3,
            "formatInspection": "THREE_NATIVE_WEBARCHIVE_FILES_VALIDATED",
            "ignoredFilesystemMetadata": ignored, "files": results,
            "contentFidelityAcceptance": "REQUIRES_INDEPENDENT_TABLE_IMAGE_AND_PLACEHOLDER_READBACK",
            "PDFNoteHasKnownAttachment": False,
            "NotesOrNotebookMutationByInspector": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inspect(args.directory), ensure_ascii=False, indent=2))
