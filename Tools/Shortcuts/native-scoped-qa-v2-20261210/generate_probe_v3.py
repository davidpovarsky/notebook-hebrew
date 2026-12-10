#!/usr/bin/env python3
"""Narrow v3 probe: preexisting Contains matches expose metadata only.

Native Contains queries can produce a superset. Refuse any preexisting match
without reading its body; returned created/final notes still pass the existing
exact title/folder guards before Markdown readback. Preserve all v2 artifacts.
"""
import hashlib
import json
from pathlib import Path
import generate as g
import generate_probe as previous

D = Path(__file__).resolve().parent
NAME = "Notebook QA edd324e7 create append v3"
EXPECTED_V2_SOURCE_SHA256 = "29881f32db7c0b7ef7ea6c9e40ee57e28ddc5c0c01b91d0b37b425d0cd9f073a"


def build():
    header, actions = previous.build()
    assert hashlib.sha256(g.render(header, actions).encode()).hexdigest() == EXPECTED_V2_SOURCE_SHA256
    source = g.ref("Probe preflight Find Notes")
    def property_value(prop, info):
        return {**source, "Aggrandizements": [
            {"PropertyName": prop, "PropertyUserInfo": info, "Type": "WFPropertyVariableAggrandizement"}]}
    old_id = g.uid("Existing probe readback")
    indexes = [i for i, (_, q) in enumerate(actions) if q.get("UUID") == old_id]
    assert len(indexes) == 1
    i = indexes[0]
    assert actions[i][0] == "is.workflow.actions.getmarkdownfromrichtext"
    actions[i] = g.act("gettext", "Existing probe readback", WFTextActionText=g.p.tokens(
        "Matched note names: ", property_value("Name", "title"),
        "\nMatched note folders: ", property_value("Folder", "folder"),
        "\nNo note body was read; no create or append was performed."))
    previous.validate(actions)
    return g.header_for(header, NAME), actions


if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions), "sourceSHA256": hashlib.sha256(data).hexdigest(),
                      "change": "Metadata-only preexisting-target refusal; no body conversion before exact-scope guards.",
                      "nativeExecution": "NOT_RUN"}))
