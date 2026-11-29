#!/usr/bin/env python3
"""Sign a deterministic, content-free workflow through the established Cherri HubSign service.

Uses the public multipart protocol in Cherri signing.go. AEA1 and SHA-256 validation
are artifact checks; successful installation/execution needs native system evidence.
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import plistlib
from pathlib import Path
import urllib.request

SERVICE = "https://sign.shortcuty.app/api/v1/sign?response=json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sign(source, destination, receipt_path):
    unsigned = source.read_bytes()
    workflow = plistlib.loads(unsigned)
    if destination.exists() or receipt_path.exists():
        if destination.exists() and receipt_path.exists():
            old = json.loads(receipt_path.read_text())
            if old.get("unsignedPlistSha256") == sha(unsigned) and old.get("signedArtifactSha256") == sha(destination.read_bytes()):
                print(json.dumps({"reused": True, **old}))
                return
        raise SystemExit("Existing artifact/receipt does not match this input; choose a new output path.")
    name = workflow["WFWorkflowName"]
    if any(c in name for c in '\r\n"'):
        raise ValueError("Invalid multipart filename")
    xml = plistlib.dumps(workflow, fmt=plistlib.FMT_XML, sort_keys=False)
    boundary = "NotebookShortcut-" + sha(xml)[:24]
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}.shortcut\"\r\n"
            "Content-Type: application/x-apple-shortcut\r\n\r\n").encode() + xml + f"\r\n--{boundary}--\r\n".encode()
    request = urllib.request.Request(SERVICE, data=body, headers={
        "Content-Type": "multipart/form-data; boundary=" + boundary,
        "User-Agent": "Shortcuts/5114.0.8.3 NotebookShortcutGenerator/1.5 (Cherri HubSign protocol)",
    }, method="POST")
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(16 * 1024 * 1024)
        content_type = response.headers.get("Content-Type", "")
    service_hash = None
    if "json" in content_type.lower():
        response = json.loads(data)
        if not response.get("success"):
            raise RuntimeError("Signing service failed: " + str(response.get("error", {}).get("code", "unknown")))
        signed = base64.b64decode(response["file"]["content_base64"], validate=True)
        service_hash = response["file"].get("signed_sha256")
    else:
        signed = data
    if not signed.startswith(b"AEA1"):
        raise RuntimeError("Expected AEA1 signed artifact; no artifact was saved")
    digest = sha(signed)
    if service_hash and digest.lower() != service_hash.lower():
        raise RuntimeError("Signing service hash does not match returned artifact")
    record = {
        "schemaVersion": 2, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "generator": "build_batched_notes_sync.py", "signingMethod": "HUBSIGN_REMOTE_SERVICE",
        "serviceName": "Shortcuty Sign", "shortcutName": name,
        "unsignedFile": source.name, "unsignedPlistSha256": sha(unsigned), "uploadedXMLSha256": sha(xml),
        "unsignedByteSize": len(unsigned), "nativeActionCount": len(workflow["WFWorkflowActions"]),
        "signedFile": destination.name, "signedArtifactSha256": digest, "signedByteSize": len(signed),
        "headerMagic": "AEA1", "serviceHashVerified": bool(service_hash),
        "verificationTier": "SIGNED_ARTIFACT_HASH_AND_AEA1_ONLY", "nativeImportVerified": False,
        "nativeExecutionVerified": False,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".tmp")
    temp.write_bytes(signed)
    os.replace(temp, destination)
    receipt_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    sign(args.input, args.output, args.receipt)
