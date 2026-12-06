#!/usr/bin/env python3
"""Preserve the native request entity at each Complete call, not a generic named variable."""
import copy, importlib.util, json, plistlib
from pathlib import Path
DIRECTORY = Path(__file__).resolve().parent
BASE = DIRECTORY.parent / "cherri-webarchive-connection-20261206" / "generate.py"
SPEC = importlib.util.spec_from_file_location("connection", BASE)
connection = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(connection)
p = connection.p

def build():
    header, original = connection.build()
    actions = copy.deepcopy(original)
    receive = p.r("Receive Notebook sync notification")
    changed = []
    for ident, params in actions:
        if ident.endswith(".iTorahBridgeIntent") and params.get("operation") == "complete":
            # Native action output retains the TriggerRequestEntity type.
            # The named variable can be serialized as generic/text content by Shortcuts.
            assert params["request"]["Value"]["Type"] == "Variable"
            params["request"] = p.attachment(receive)
            changed.append(params["UUID"])
    assert len(changed) == 4, changed
    return header, actions

if __name__ == "__main__":
    header, actions = build()
    (DIRECTORY / "Notebook Notes Sync.cherri").write_text(
        header + "\n" + "\n".join(p.render(*a) for a in actions) + "\n", encoding="utf-8")
    print(json.dumps({"actions": len(actions), "nativeEntityCompleteCalls": 4}))
