#!/usr/bin/env python3
"""Package unchanged signed workflows with the exact names used by their routes.

iOS derives an imported shortcut's name from the file name. Preserve spaces inside
the archive; use a portable archive name for links and downloads. Signing receipts
remain evidence of artifact integrity, separate from native execution receipts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

NAMES = ("Notebook Notes Sync", "Notebook Notes Import", "Notebook Notes Resume")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def package(signed_dir: Path, receipt_dir: Path, output: Path, guide: Path) -> dict:
    entries = []
    records = []
    for name in NAMES:
        origin = name.replace(" ", "-") + ".shortcut"
        receipt_name = name.replace(" ", "-") + ".signing.json"
        receipt = json.loads((receipt_dir / receipt_name).read_text())
        data = (signed_dir / origin).read_bytes()
        if receipt.get("shortcutName") != name or receipt.get("signedArtifactSha256") != sha(data):
            raise ValueError("Signing receipt does not match " + origin)
        if not data.startswith(b"AEA1"):
            raise ValueError("Expected signed AEA1 workflow: " + origin)
        install_name = name + ".shortcut"
        entries.append((install_name, data))
        records.append({"shortcutName": name, "installFilename": install_name,
                        "signedOrigin": origin, "signingReceipt": receipt_name,
                        "sha256": sha(data), "byteSize": len(data)})

    instructions = (
        "Notebook 1.5.0 / 2026112904\n\n"
        "הוראות התקנה בעברית נמצאות בקובץ Notebook-Notes-Setup.md שבחבילה.\n"
        "חלצו בקבצים, פתחו Notebook Notes Sync.shortcut והוסיפו אותו.\n"
        "שמרו על שמות הקבצים המקוריים עם הרווחים; אין צורך בשינוי שם.\n\n"
        "1. Extract this ZIP in Files. Keep the enclosed file names unchanged.\n"
        "2. Open Notebook Notes Sync.shortcut and tap Add Shortcut.\n"
        "3. In Notebook, choose the sync destination. Run the shortcut manually once\n"
        "   and grant the requested Notes, Notebook and Files permissions.\n"
        "4. For notification continuation, install Notebook Notes Resume.shortcut.\n"
        "   Pass Notification > Associated Content to it in the personal automation.\n"
        "5. For import only, keep the main shortcut and choose import-only in Notebook.\n"
        "   Notebook Notes Import.shortcut is an optional manual import alternative.\n\n"
        "Do not enable old and new sync automations together. The main shortcut's\n"
        "name must remain exactly Notebook Notes Sync. No manual rename is needed.\n"
        "Open Notebook-Notes-Setup.md in this archive for the full Hebrew setup guide.\n"
    ).encode("utf-8")
    entries.append(("README.txt", instructions))
    entries.append(("Notebook-Notes-Setup.md", guide.read_bytes()))
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    with zipfile.ZipFile(temporary) as archive:
        if archive.namelist() != [name for name, _ in entries]:
            raise ValueError("Unexpected delivery filenames")
        for name, data in entries:
            if archive.read(name) != data:
                raise ValueError("Packaging changed signed bytes: " + name)
    temporary.replace(output)
    manifest = {"schemaVersion": 1, "appVersion": "1.5.0", "appBuild": "2026112904",
                "archive": output.name, "archiveSha256": sha(output.read_bytes()),
                "exactFilenameRequired": True, "signedBytesUnchanged": True,
                "files": records}
    output.with_suffix(".delivery.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signed-dir", type=Path, default=Path("batched-1.5.0/signed"))
    parser.add_argument("--receipt-dir", type=Path, default=Path("batched-1.5.0"))
    parser.add_argument("--output", type=Path,
                        default=Path("batched-1.5.0/Notebook-Notes-Shortcuts-1.5.0.zip"))
    parser.add_argument("--guide", type=Path, default=Path(__file__).resolve().parents[2]
                        / "Documentation/Notebook-Sync-Shortcuts-v2.md")
    args = parser.parse_args()
    print(json.dumps(package(args.signed_dir, args.receipt_dir, args.output, args.guide), indent=2))
