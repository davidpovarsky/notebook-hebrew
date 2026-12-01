#!/usr/bin/env python3
"""Check the source-only PDF bridge delta; never compile or sign a Shortcut."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "Tools/Shortcuts/cherri-webarchive-legacy-20261130/Notebook Notes Sync.cherri"
SOURCE = Path(__file__).with_name("Notebook Notes Sync.cherri")
FIXTURE = ROOT / "Packages/NotesSyncKit/Tests/NotesSyncKitTests/Fixtures/Captured-Exact-PDF-Note.webarchive"
PATTERN = re.compile(r'native.action\("([^"]+)", parameters: native.plist\(("(?:\\.|[^"\\])*")\)\)')
ARCHIVE_ID = "D9FF7EAD-A60F-549A-BB06-EFD492DAA14F"
IMAGE_ID = "9B84E830-5C21-5E4F-B14E-C2DBE9777056"
BASENAME_ID = "81EF88A0-9471-5CF7-8CA6-97347C6DDD8F"

def actions(path):
    lines = path.read_text().splitlines()
    result = []
    for line in lines[1:]:
        match = PATTERN.fullmatch(line)
        if not match:
            raise AssertionError("Unexpected source syntax in " + path.name)
        result.append((match[1], plistlib.loads(json.loads(match[2]).encode())))
    return lines[0], result

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check():
    before_header, before = actions(BASE)
    header, after = actions(SOURCE)
    checks = []

    def require(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append({"name": name, "status": "PASS"})

    require("workflow header preserved", header == before_header)
    before_ids = [params.get("UUID") for _, params in before]
    after_ids = [params.get("UUID") for _, params in after]
    require("three new unique actions", len(before) == 131 and len(after) == 134
            and len(set(value for value in after_ids if value)) == len([value for value in after_ids if value]))
    retained = [action for action in after if action[1].get("UUID") in set(before_ids)]
    require("existing import images outbound ACK and checkpoint actions unchanged",
            retained[1:] == before[1:] and retained[0][0] == before[0][0]
            and retained[0][1]["UUID"] == before[0][1]["UUID"])
    new = [action for action in after if action[1].get("UUID") not in set(before_ids)]
    require("source-only companion vocabulary",
            [name for name, _ in new] == ["is.workflow.actions.gettext",
                "is.workflow.actions.setitemname", "is.workflow.actions.appendvariable"])
    first, rename, append = [params for _, params in new]
    name = first["WFTextActionText"]["Value"]
    require("companion name uses reserved identity",
            name["string"] == "\ufffc.webarchive"
            and name["attachmentsByRange"]["{0, 1}"]["OutputUUID"] == BASENAME_ID)
    require("raw archive is named and forwarded to commit file collection",
            rename["WFInput"]["Value"]["OutputUUID"] == ARCHIVE_ID
            and rename["WFName"]["Value"]["attachmentsByRange"]["{0, 1}"]["OutputUUID"] == first["UUID"]
            and append["WFVariableName"] == "Batch files"
            and append["WFInput"]["Value"]["OutputUUID"] == rename["UUID"])
    archive_index = after_ids.index(ARCHIVE_ID)
    image_index = after_ids.index(IMAGE_ID)
    require("companion stays inside selected-note loop before image extraction",
            after[archive_index + 1:image_index] == new)
    require("no generated Shortcut artifact",
            not list(SOURCE.parent.glob("*.shortcut")))

    data = FIXTURE.read_bytes()
    resource = plistlib.loads(data)["WebSubresources"][0]
    require("exact captured synthetic resource provenance",
            len(data) == 6517
            and sha(data) == "d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58"
            and resource["WebResourceMIMEType"] == "application/pdf"
            and len(resource["WebResourceData"]) == 4502
            and sha(resource["WebResourceData"]) == "c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f")
    return {
        "scope": "Static source/fixture checks only; Swift and native Shortcuts execution NOT_RUN",
        "shippingAppSource": "1f796bd52ef0009b290f84b51b926ca783e4ea79",
        "source": str(SOURCE.relative_to(ROOT)), "sourceSHA256": sha(SOURCE.read_bytes()),
        "baselineSHA256": sha(BASE.read_bytes()), "fixtureSHA256": sha(data),
        "baselineActions": len(before), "candidateActions": len(after),
        "passed": len(checks), "failed": 0, "checks": checks
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    receipt = check()
    text = json.dumps(receipt, indent=2, ensure_ascii=False) + "\n"
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(text)
    print(text, end="")
