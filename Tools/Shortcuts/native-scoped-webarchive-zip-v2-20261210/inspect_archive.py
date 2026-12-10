#!/usr/bin/env python3
"""Read one explicit new native ZIP without extracting or changing any bytes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import plistlib
import stat
import sys
import zipfile
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("raw_inspector", D.parent /
    "native-scoped-webarchive-export-20261210" / "inspect_exports.py")
raw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(raw)

def inspect(path):
    assert path.is_file() and not path.is_symlink(), "Explicit regular owned ZIP required"
    before = path.stat()
    assert 0 < before.st_size <= 64 * 1024 * 1024, "Unexpected ZIP size"
    digest = raw.sha(path.read_bytes())
    rows = []
    with zipfile.ZipFile(path) as container:
        members = container.infolist()
        assert len(members) == 3 and {x.filename for x in members} == set(raw.NAMES), "ZIP must contain exactly the three original named WebArchive files"
        assert sum(x.file_size for x in members) <= 192 * 1024 * 1024
        for name in raw.NAMES:
            member = container.getinfo(name)
            assert not member.is_dir() and not (member.flag_bits & 1), "Only unencrypted regular raw members"
            mode = member.external_attr >> 16
            assert not stat.S_ISLNK(mode), "Symlink member refused"
            assert 0 < member.file_size <= 64 * 1024 * 1024
            body = container.read(member)
            assert len(body) == member.file_size
            archive = plistlib.loads(body)
            assert isinstance(archive, dict)
            main = archive.get("WebMainResource")
            resources = [raw.resource(main, "main")]
            assert main.get("WebResourceMIMEType", "").lower() in {"text/html", "application/xhtml+xml"}
            subs = archive.get("WebSubresources", [])
            assert isinstance(subs, list)
            resources.extend(raw.resource(x, "subresource") for x in subs)
            html = main["WebResourceData"].decode(main.get("WebResourceTextEncodingName") or "utf-8", errors="strict")
            tags = raw.Tags(); tags.feed(html)
            rows.append({"filename": name, "bytes": len(body), "sha256": raw.sha(body),
                "zipCRC": member.CRC, "zipCompressionType": member.compress_type,
                "plistFormat": "binary" if body.startswith(b"bplist") else "xml",
                "topLevelKeys": sorted(archive), "resources": resources,
                "HTMLTagCounts": dict(sorted(tags.counts.items())),
                "subframeCount": len(archive.get("WebSubframeArchives", [])),
                "memberBytesUnmodifiedByInspector": True})
    after = path.stat()
    assert (before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns)
    assert raw.sha(path.read_bytes()) == digest, "ZIP changed while reading"
    return {"scope": raw.SCOPE, "zipPath": str(path), "zipBytes": before.st_size,
        "zipSHA256": digest, "regularRawMembers": 3, "members": rows,
        "formatInspection": "THREE_WEBARCHIVE_MEMBERS_VALIDATED",
        "rawZIPAndMembersUnmodifiedByInspector": True,
        "contentFidelityAcceptance": "REQUIRES_INDEPENDENT_TABLE_IMAGE_AND_PLACEHOLDER_READBACK",
        "PDFNoteHasKnownAttachment": False, "NotesOrNotebookMutationByInspector": False}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inspect(args.zip), ensure_ascii=False, indent=2))
