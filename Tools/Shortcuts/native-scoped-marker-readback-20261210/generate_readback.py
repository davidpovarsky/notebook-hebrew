#!/usr/bin/env python3
"""Read-only observation of the single new synthetic Create result.

No Notebook action, Create, Append, delete, save, settings or retry. Exact
count/title/folder metadata gates precede every body conversion. The returned
Markdown and Match results are observations, not normalized acceptance values.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
BASE = D.parent / "native-scoped-qa-v2-20261210"
sys.path.insert(0, str(BASE))
import generate as g
import generate_probe as probe
p = g.p
NAME = "Notebook QA edd324e7 marker readback v1"
V4_SOURCE_SHA256 = "73efa64fc82398b20641a16b54e2244c8234d7885e0ab01b0e344d001dd98865"
PREFIX = "Read-only marker diagnostic "


def label(value):
    return PREFIX + value


def ref(value):
    return g.ref(label(value))


def build():
    v4 = D.parent / "native-scoped-qa-v4-20261210" / "Notebook QA edd324e7 create append v4.cherri"
    assert hashlib.sha256(v4.read_bytes()).hexdigest() == V4_SOURCE_SHA256
    header, original = g.production()
    inventory = next(x for x in original if x[1].get("UUID") == g.INVENTORY)
    find = probe.find(label("Find exact-title candidate"), inventory)
    out = [
        g.act("comment", label("scope"), WFCommentActionText=(
            "READ ONLY. One existing synthetic note, scope " + g.SCOPE +
            ". Native Contains over the full unique title, then count1/exact title/exact folder "
            "before any body read. Preserve original v4 failure and its new Note. "
            "No Notes or Notebook mutation; no automatic retry; no PASS assertion.")),
        find,
        g.act("count", label("candidate count"),
              Input=p.attachment(ref("Find exact-title candidate")), WFCountType="Items"),
        g.act("gettext", label("candidate count text"),
              WFTextActionText=p.tokens(ref("candidate count"))),
        *g.require_equal(label("candidate count must be one"), ref("candidate count text"), "1"),
    ]
    loop = label("read qualified Note")
    out.append(g.act("repeat.each", loop, GroupingIdentifier=g.uid(loop + " group"),
                     WFControlFlowMode=0,
                     WFInput=p.attachment(ref("Find exact-title candidate"))))
    out += [
        probe.property_text(label("native title"), p.var("Repeat Item"), "Name", "title"),
        *g.require_equal(label("native title must match"), ref("native title"), probe.TITLE),
        probe.property_text(label("native folder"), p.var("Repeat Item"), "Folder", "folder"),
        *g.require_equal(label("native folder must match"), ref("native folder"), probe.FOLDER),
        g.act("getmarkdownfromrichtext", label("actual Make Markdown output"),
              WFInput=p.attachment(p.var("Repeat Item"))),
    ]
    body = ref("actual Make Markdown output")
    for key, marker in [("CREATE", probe.CREATE), ("APPEND", probe.APPEND)]:
        out += [
            g.act("text.match", label(key + " actual Match result"),
                  WFMatchTextPattern=marker, text=p.tokens(body),
                  WFMatchTextCaseSensitive=True),
            g.act("count", label(key + " actual Match count"),
                  Input=p.attachment(ref(key + " actual Match result")), WFCountType="Items"),
        ]
    out += [
        g.act("gettext", label("labelled observation"), WFTextActionText=p.tokens(
            "QA_READONLY_MARKER_DIAGNOSTIC scope=" + g.SCOPE +
            "\nNOT_A_CREATE_APPEND_PASS\nTITLE=", ref("native title"),
            "\nFOLDER=", ref("native folder"),
            "\nCREATE_PATTERN=" + probe.CREATE +
            "\nCREATE_MATCH_COUNT=", ref("CREATE actual Match count"),
            "\nCREATE_MATCH_RESULT_BEGIN_" + g.SCOPE + "\n", ref("CREATE actual Match result"),
            "\nCREATE_MATCH_RESULT_END_" + g.SCOPE +
            "\nAPPEND_PATTERN=" + probe.APPEND +
            "\nAPPEND_MATCH_COUNT=", ref("APPEND actual Match count"),
            "\nAPPEND_MATCH_RESULT_BEGIN_" + g.SCOPE + "\n", ref("APPEND actual Match result"),
            "\nAPPEND_MATCH_RESULT_END_" + g.SCOPE +
            "\nMARKDOWN_RESULT_BEGIN_" + g.SCOPE + "\n", body,
            "\nMARKDOWN_RESULT_END_" + g.SCOPE)),
        g.act("setvariable", label("retain observation"),
              WFInput=p.attachment(ref("labelled observation")),
              WFVariableName=label("result")),
        g.act("repeat.each", loop + " end", GroupingIdentifier=g.uid(loop + " group"),
              WFControlFlowMode=2),
        g.stop(label("return observation"), p.var(label("result"))),
    ]
    validate(out)
    return g.header_for(header, NAME), out


def validate(actions):
    g.shipping.base.validate(actions)
    allowed = {
        "is.workflow.actions.comment", "is.workflow.actions.filter.notes",
        "is.workflow.actions.count", "is.workflow.actions.gettext",
        "is.workflow.actions.conditional", "is.workflow.actions.output",
        "is.workflow.actions.repeat.each", "is.workflow.actions.getmarkdownfromrichtext",
        "is.workflow.actions.text.match", "is.workflow.actions.setvariable",
    }
    assert all(identifier in allowed for identifier, _ in actions)
    finds = [q for identifier, q in actions if identifier == "is.workflow.actions.filter.notes"]
    assert len(finds) == 1
    rows = finds[0]["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"]
    assert len(rows) == 1 and rows[0]["Values"]["String"] == probe.TITLE
    assert finds[0]["WFContentItemFilter"]["Value"]["WFActionParameterFilterPrefix"] == 0
    ids = [q["UUID"] for _, q in actions]
    assert ids.index(g.uid(label("native folder must match end"))) < ids.index(g.uid(label("actual Make Markdown output")))
    assert len(actions) == 25


if __name__ == "__main__":
    header, actions = build()
    data = g.render(header, actions).encode()
    (D / (NAME + ".cherri")).write_bytes(data)
    print(json.dumps({"name": NAME, "actions": len(actions),
                      "sourceSHA256": hashlib.sha256(data).hexdigest(),
                      "nativeExecution": "NOT_RUN",
                      "writesNotesOrNotebook": False}, ensure_ascii=False))
