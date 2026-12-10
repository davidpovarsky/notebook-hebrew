#!/usr/bin/env python3
"""Compare exactly two read-only native Markdown inputs in one scoped run."""
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "readback_v1", D.parent / "native-scoped-marker-readback-20261210" / "generate_readback.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
g, p, probe = previous.g, previous.p, previous.probe
NAME = "Notebook QA edd324e7 marker comparison v2"
V1_SOURCE_SHA256 = "0dbd3b131d7163814832b65d83d9524702909c2793bcb1dbb8a5addb6214a4f8"
SHIPPING_BODY_ACTION = "28ADEC2A-B2BE-5F42-81EB-B58224A8EAFE"
EXTRA_LABELS = (
    "Body comparison actual Make Markdown output",
    "Body comparison CREATE actual Match result",
    "Body comparison CREATE actual Match count",
    "Body comparison APPEND actual Match result",
    "Body comparison APPEND actual Match count",
)


def projection():
    _, shipping = g.production()
    action = next(x for x in shipping if x[1].get("UUID") == SHIPPING_BODY_ACTION)
    assert action[0] == "is.workflow.actions.getmarkdownfromrichtext"
    native_projection = action[1]["WFInput"]["Value"]["Aggrandizements"]
    assert native_projection == [{
        "PropertyName": "Body", "PropertyUserInfo": "body",
        "Type": "WFPropertyVariableAggrandizement"}]
    return copy.deepcopy(native_projection)


def build():
    header, original = previous.build()
    assert hashlib.sha256(g.render(header, original).encode()).hexdigest() == V1_SOURCE_SHA256
    out = copy.deepcopy(original)
    receipt_uuid = g.uid(previous.label("labelled observation"))
    index = next(i for i, (_, q) in enumerate(out) if q["UUID"] == receipt_uuid)
    body = g.ref(EXTRA_LABELS[0])
    extra = [
        g.act("getmarkdownfromrichtext", EXTRA_LABELS[0],
              WFInput=p.attachment({**p.var("Repeat Item"), "Aggrandizements": projection()})),
    ]
    for key, marker, match_label, count_label in [
        ("CREATE", probe.CREATE, EXTRA_LABELS[1], EXTRA_LABELS[2]),
        ("APPEND", probe.APPEND, EXTRA_LABELS[3], EXTRA_LABELS[4]),
    ]:
        extra += [
            g.act("text.match", match_label, WFMatchTextPattern=marker,
                  text=p.tokens(body), WFMatchTextCaseSensitive=True),
            g.act("count", count_label, Input=p.attachment(g.ref(match_label)), WFCountType="Items"),
        ]
    assert len(extra) == 5
    out[index:index] = extra
    receipt = out[index + len(extra)][1]
    assert receipt["UUID"] == receipt_uuid
    # Plain labelled observations: no normalization, unescaping, retries or
    # acceptance comparison. Both patterns and Match input carriers remain exact.
    values = [
        "QA_READONLY_MARKER_COMPARISON scope=" + g.SCOPE +
        "\nNOT_A_CREATE_APPEND_PASS\nTITLE=", previous.ref("native title"),
        "\nFOLDER=", previous.ref("native folder"),
        "\nCREATE_PATTERN=" + probe.CREATE + "\nAPPEND_PATTERN=" + probe.APPEND,
    ]
    for prefix, markdown, create_match, create_count, append_match, append_count in [
        ("WHOLE_NOTE", previous.ref("actual Make Markdown output"),
         previous.ref("CREATE actual Match result"), previous.ref("CREATE actual Match count"),
         previous.ref("APPEND actual Match result"), previous.ref("APPEND actual Match count")),
        ("BODY_PROPERTY", body, g.ref(EXTRA_LABELS[1]), g.ref(EXTRA_LABELS[2]),
         g.ref(EXTRA_LABELS[3]), g.ref(EXTRA_LABELS[4])),
    ]:
        values += [
            "\n" + prefix + "_CREATE_MATCH_COUNT=", create_count,
            "\n" + prefix + "_CREATE_MATCH_RESULT_BEGIN_" + g.SCOPE + "\n", create_match,
            "\n" + prefix + "_CREATE_MATCH_RESULT_END_" + g.SCOPE,
            "\n" + prefix + "_APPEND_MATCH_COUNT=", append_count,
            "\n" + prefix + "_APPEND_MATCH_RESULT_BEGIN_" + g.SCOPE + "\n", append_match,
            "\n" + prefix + "_APPEND_MATCH_RESULT_END_" + g.SCOPE,
            "\n" + prefix + "_MARKDOWN_BEGIN_" + g.SCOPE + "\n", markdown,
            "\n" + prefix + "_MARKDOWN_END_" + g.SCOPE,
        ]
    receipt["WFTextActionText"] = p.tokens(*values)
    g.shipping.base.validate(out)
    assert len(out) == 30
    assert all(i.startswith("is.workflow.actions.") for i, _ in out)
    assert sum(i == "is.workflow.actions.filter.notes" for i, _ in out) == 1
    assert sum(i == "is.workflow.actions.getmarkdownfromrichtext" for i, _ in out) == 2
    return g.header_for(header, NAME), out


if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions),
                      "sourceSHA256": hashlib.sha256(data).hexdigest(),
                      "nativeExecution": "NOT_RUN",
                      "writesNotesOrNotebook": False}, ensure_ascii=False))
