#!/usr/bin/env python3
"""Generate scoped QA adapters around the unchanged 172-action release.

All selected production actions use their stable original UUIDs. Only new scope
checks use a UUIDv5 namespace specific to this synthetic fixture. No offset-based
slices, unscoped Find Notes, default-folder writes or notification automation.
Compile the generated Cherri with approved source 174bddee, then inspect/import
natively. Generation and signing do not establish native execution acceptance.
"""
import copy
import hashlib
import importlib.util
import json
import plistlib
import re
import uuid
from pathlib import Path

D = Path(__file__).resolve().parent
SOURCE = D.parent / "cherri-webarchive-direct-handoff-20261206"
EXPECTED_SOURCE = "1b4ed7c2a3356e0e8a545d0e1f7d16faf11d85562e92970ab773cdc2e00a7707"
SCOPE = "edd324e7-2d29-453a-8f02-740d0aff92e7"
NS = uuid.UUID(SCOPE)
FOLDER = "Notebook Synthetic QA " + SCOPE
TITLES = ("NBQ edd324e7 01 English table", "NBQ edd324e7 02 עברית ותמונה", "NBQ edd324e7 03 PDF")
QA_BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"
QA_APP = "Notebook Synthetic QA d2f85ca0"
CHECKPOINT = "9395A055-C1D9-5DB5-90BE-FD7736A0C064"
INVENTORY = "25DCC958-DC51-53EB-B427-14981AF84EE6"
METADATA_START = "DCFF26FA-7BA6-5094-8E79-25A9660A849E"
FINAL_RESULT = "412A7B8F-0A00-517A-91B1-1A8DA1C75893"
OUTBOX_TEXT = "0DA7CE89-51CC-4FF0-943F-B927798385B8"
OUTBOX_FIND = "8C455735-9732-5D5F-87DF-B8CECC5340D5"
NOTIFICATION_ONLY = {
    "2CD609D4-0F14-531C-BAB1-2CDEA9BB5F56",
    "10F79224-6135-5B2D-B35B-B7981200966B",
    "AB734C2D-3D2A-521A-8388-53FC24C506D5",
    "FEE151FE-6AA9-5D80-8B45-9532C840F14F",
    "F9E81204-4A75-548C-9E82-739099BFD627",
    "10FC8A50-BF0E-55BA-8C41-025F9805401A",
}

spec = importlib.util.spec_from_file_location("shipping_handoff", SOURCE / "generate.py")
shipping = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shipping)
p = shipping.p


def uid(label):
    return str(uuid.uuid5(NS, label)).upper()


def act(identifier, label, **parameters):
    return ("is.workflow.actions." + identifier, {"UUID": uid(label), **parameters})


def ref(label):
    return p.ref(uid(label), label)


def condition(label, value, operator=4, **parameters):
    return act("conditional", label, GroupingIdentifier=uid(label + " group"),
               WFControlFlowMode=0, WFConditionalLegacyComparisonBehavior=True,
               WFCondition=operator,
               WFInput={"Type": "Variable", "Variable": p.attachment(value)},
               **parameters)


def end(label):
    return act("conditional", label + " end", GroupingIdentifier=uid(label + " group"), WFControlFlowMode=2)


def stop(label, message):
    return act("output", label, WFOutput=p.tokens(message))


def require_equal(label, value, expected):
    return [condition(label, value, 5, WFConditionalActionString=expected),
            stop(label + " stop", "QA_SCOPE_REJECTED: " + label), end(label)]


def production():
    raw = (SOURCE / "Notebook Notes Sync.cherri").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SOURCE
    header, actions = shipping.build()
    rebuilt = header + "\n" + "\n".join(p.render(*x) for x in actions) + "\n"
    assert rebuilt.encode() == raw and len(actions) == 172
    return header, copy.deepcopy(actions)


def header_for(header, name):
    match = re.fullmatch(r'native\.workflow\(native\.plist\((.*)\), exact: true\)', header)
    value = plistlib.loads(json.loads(match[1]).encode())
    value.update(WFWorkflowName=name, WFWorkflowTriggers=[], WFWorkflowTypes=[],
                 WFWorkflowInputContentItemClasses=[], WFWorkflowHasShortcutInputVariables=False,
                 WFWorkflowOutputContentItemClasses=["WFStringContentItem"])
    xml = plistlib.dumps(value, fmt=plistlib.FMT_XML, sort_keys=False).decode()
    return f"native.workflow(native.plist({json.dumps(xml, ensure_ascii=False)}), exact: true)"


def historical_filter_carrier():
    raw = (D / "native-filter-carrier.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "ab352d7fe34d65671c585b31d66acd774119a22a54b8f7c577c338433c653692"
    evidence = json.loads(raw)
    actions = evidence["filters"]
    assert len(actions) == 2
    for action in actions:
        q = action["WFWorkflowActionParameters"]
        assert "WFCompoundType" not in q
        f = q["WFContentItemFilter"]
        assert f["WFSerializationType"] == "WFContentPredicateTableTemplate"
        assert f["Value"]["WFActionParameterFilterPrefix"] == 0
        rows = f["Value"]["WFActionParameterFilterTemplates"]
        assert len(rows) == 5
        assert all(row["Property"] == "Name" and row["Operator"] == 99
                   and row["Values"]["Unit"] == 4 and row["Values"]["String"]
                   for row in rows)
    assert actions[0]["WFWorkflowActionParameters"]["WFContentItemFilter"] == actions[1]["WFWorkflowActionParameters"]["WFContentItemFilter"]
    return copy.deepcopy(actions[0]["WFWorkflowActionParameters"]["WFContentItemFilter"])


def scope_find(action, titles=TITLES):
    identifier, q = copy.deepcopy(action)
    assert identifier == "is.workflow.actions.filter.notes"
    assert titles and len(set(titles)) == len(titles) and all(titles)
    # Preserve the exact historical carrier; change only the allowlisted title
    # strings and row count. Current native editor acceptance is still required.
    carrier = historical_filter_carrier()
    prototype = carrier["Value"]["WFActionParameterFilterTemplates"][0]
    rows = []
    for title in titles:
        row = copy.deepcopy(prototype)
        row["Values"]["String"] = title
        rows.append(row)
    carrier["Value"]["WFActionParameterFilterTemplates"] = rows
    q["WFContentItemFilter"] = carrier
    q.pop("WFCompoundType", None)
    q["WFContentItemLimitEnabled"] = False
    return identifier, q


def preflight(actions):
    by = {q.get("UUID"): (identifier, q) for identifier, q in actions}
    out = [act("comment", "Scope comment", WFCommentActionText=(
        "Synthetic QA only. Scope " + SCOPE + ". Native title allowlist, exact folder and exactly one of each title "
        "are required before any Notebook call. No notification transport; no outbox writes.")),
        scope_find(by[INVENTORY]),
        act("count", "Scoped inventory count", Input=p.attachment(p.ref(INVENTORY, "Scoped Find Notes")), WFCountType="Items"),
        act("gettext", "Scoped count text", WFTextActionText=p.tokens(ref("Scoped inventory count"))),
        *require_equal("Inventory must contain exactly three notes", ref("Scoped count text"), "3")]
    for n in range(3):
        out += [act("gettext", f"Initialize seen value {n}", WFTextActionText=p.tokens("0")),
                act("setvariable", f"Initialize seen {n}", WFInput=p.attachment(ref(f"Initialize seen value {n}")), WFVariableName=f"QA seen {n}")]
    loop = "Validate native inventory scope"
    out.append(act("repeat.each", loop, GroupingIdentifier=uid(loop + " group"), WFControlFlowMode=0,
                   WFInput=p.attachment(p.ref(INVENTORY, "Scoped Find Notes"))))
    for label, prop, info in [("Scoped note title", "Name", "title"), ("Scoped note folder", "Folder", "folder")]:
        value = {**p.var("Repeat Item"), "Aggrandizements": [
            {"PropertyName": prop, "PropertyUserInfo": info, "Type": "WFPropertyVariableAggrandizement"}]}
        out.append(act("gettext", label, WFTextActionText=p.tokens(value)))
    out += require_equal("Native note folder must match", ref("Scoped note folder"), FOLDER)
    for n, title in enumerate(TITLES):
        label = f"Mark allowed title {n}"
        out += [condition(label, ref("Scoped note title"), WFConditionalActionString=title),
                act("gettext", f"Seen value {n}", WFTextActionText=p.tokens("1")),
                act("setvariable", f"Mark seen {n}", WFInput=p.attachment(ref(f"Seen value {n}")), WFVariableName=f"QA seen {n}"), end(label)]
    out.append(act("repeat.each", loop + " end", GroupingIdentifier=uid(loop + " group"), WFControlFlowMode=2))
    # Count==3 plus all three distinct allowed titles present excludes duplicates
    # and any unknown title, even if the native predicate were not applied.
    for n in range(3):
        out += require_equal(f"Allowed title {n} must occur once", p.var(f"QA seen {n}"), "1")
    return out


def manual():
    header, original = production()
    by = {q.get("UUID"): (identifier, q) for identifier, q in original}
    ids = [q.get("UUID") for _, q in original]
    first, last = ids.index(METADATA_START), ids.index(FINAL_RESULT)
    assert first < last and NOTIFICATION_ONLY <= set(ids[first:last + 1])
    kept = copy.deepcopy([x for x in original[first:last + 1] if x[1].get("UUID") not in NOTIFICATION_ONLY])
    out = preflight(original)
    out += [act("gettext", "Empty manual request", WFTextActionText=p.tokens("")),
            act("setvariable", "Initialize manual request", WFInput=p.attachment(ref("Empty manual request")),
                WFVariableName="Notebook sync request JSON"), copy.deepcopy(by[CHECKPOINT])]
    for identifier, q in kept:
        if q.get("UUID") == OUTBOX_FIND:
            identifier, q = scope_find((identifier, q))
        out.append((identifier, q))
        if q.get("UUID") == OUTBOX_TEXT:
            out += require_equal("Inbound QA requires empty outbox", p.ref(OUTBOX_TEXT, "outgoingText"), "[]")
    for index, (identifier, q) in enumerate(out):
        if identifier.endswith(".AppleNotesSyncIntent"):
            q["AppIntentDescriptor"]["BundleIdentifier"] = QA_BUNDLE
            q["AppIntentDescriptor"]["Name"] = QA_APP
            out[index] = (QA_BUNDLE + ".AppleNotesSyncIntent", q)
    validate(out)
    return header_for(header, "Notebook QA edd324e7 scoped manual v2"), out


def inventory():
    header, original = production()
    out = preflight(original) + [stop("Inventory accepted", "QA_INVENTORY_SCOPE_PASS " + SCOPE + " count=3 distinctTitles=3 exactFolder=true")]
    validate(out)
    return header_for(header, "Notebook QA edd324e7 inventory v2"), out


def validate(actions):
    shipping.base.validate(actions)
    for identifier, q in actions:
        if identifier == "is.workflow.actions.filter.notes":
            templates = q["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"]
            assert [x["Values"]["String"] for x in templates] == list(TITLES)
            assert all(x["Property"] == "Name" and x["Operator"] == 99 and x["Values"]["Unit"] == 4 for x in templates)
            assert q["WFContentItemFilter"]["Value"]["WFActionParameterFilterPrefix"] == 0
            assert "WFCompoundType" not in q
        assert "AppleNotesNotificationIntent" not in identifier and "iTorahBridgeIntent" not in identifier
        assert q.get("action") != "finishNotification"
        if identifier.endswith(".AppleNotesSyncIntent"):
            assert identifier == QA_BUNDLE + ".AppleNotesSyncIntent"
            assert q["AppIntentDescriptor"]["BundleIdentifier"] == QA_BUNDLE


def render(header, actions):
    return header + "\n" + "\n".join(p.render(*x) for x in actions) + "\n"


if __name__ == "__main__":
    records = []
    for name, build in [("Notebook QA edd324e7 inventory v2", inventory), ("Notebook QA edd324e7 scoped manual v2", manual)]:
        header, actions = build()
        data = render(header, actions).encode()
        (D / (name + ".cherri")).write_bytes(data)
        records.append({"name": name, "actions": len(actions), "sourceSHA256": hashlib.sha256(data).hexdigest(), "nativeExecution": "NOT_RUN"})
    print(json.dumps({"scope": SCOPE, "original172Unchanged": True, "outputs": records}, ensure_ascii=False))
