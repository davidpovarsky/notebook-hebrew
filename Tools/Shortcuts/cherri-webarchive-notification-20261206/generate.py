#!/usr/bin/env python3
"""Add the native Notebook notification trigger to the existing WebArchive graph."""
import copy
import importlib.util
import json
import plistlib
import re
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
BASE = DIRECTORY.parent / "cherri-webarchive-first-20261204" / "generate.py"
SPEC = importlib.util.spec_from_file_location("archive_first", BASE)
archive_first = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(archive_first)
p = archive_first.p

BUNDLE = "com.davidpovarsky.NotebookHebrew"
TRIGGER = "WFNotificationTrigger"
ROUTE_VARIABLE = "Notebook sync request JSON"
REQUEST_VARIABLE = "Notebook notification request"
APP = "iTorahBridgeIntent"


def action_property(token, name, identifier=None):
    property_value = {"Type": "WFPropertyVariableAggrandizement", "PropertyName": name}
    if identifier is not None:
        property_value["PropertyUserInfo"] = identifier
    return {**token, "Aggrandizements": [property_value]}


def bridge(action_descriptor, label, operation, request, **extra):
    return (f"{BUNDLE}.{APP}", {
        "UUID": p.uid(label), "AppIntentDescriptor": action_descriptor,
        "OpenWhenRun": False, "operation": operation, "request": p.attachment(request), **extra
    })


def build():
    header, unchanged = archive_first.build()
    actions = copy.deepcopy(unchanged)
    match = re.fullmatch(r'native\.workflow\(native\.plist\((".*")\), exact: true\)', header)
    assert match
    workflow = plistlib.loads(json.loads(match[1]).encode())
    workflow["WFWorkflowTriggers"].append({
        "WFTriggerIdentifier": TRIGGER,
        "WFTriggerUUID": p.uid("Notebook notification trigger"),
        "WFTriggerSerializedParameters": {
            "SelectedApps": {"BundleIdentifier": BUNDLE},
        },
    })
    workflow_xml = plistlib.dumps(workflow, fmt=plistlib.FMT_XML, sort_keys=False).decode()
    header = f"native.workflow(native.plist({json.dumps(workflow_xml, ensure_ascii=False)}), exact: true)"

    notification = {"Type": "TriggerOutput", "TriggerIdentifier": TRIGGER}
    associated_content = action_property(notification, "Associated Content")
    descriptor = {**actions[2][1]["AppIntentDescriptor"], "AppIntentIdentifier": APP}
    receive_label = "Receive Notebook sync notification"
    route_label = "Read Notebook request JSON"
    received = p.r(receive_label)
    payload = action_property(received, "JSON / Dictionary", "json")
    manual = {"Type": "ExtensionInput"}
    actions[0][1]["WFCommentActionText"] += (
        " The Notebook Notification automation receives Associated Content directly. Manual runs use Shortcut Input."
    )

    prefix = [
        p.condition("Notebook notification available", notification),
        p.act("gettext", "Read Notebook notification title", WFTextActionText=p.tokens(action_property(notification, "Title"))),
        p.condition("Outside English Notebook sync title", p.r("Read Notebook notification title"), 5,
                    WFConditionalActionString="Notes sync"),
        p.condition("Outside Hebrew Notebook sync title", p.r("Read Notebook notification title"), 5,
                    WFConditionalActionString="סנכרון פתקים"),
        p.act("output", "Leave unrelated Notebook notifications untouched"),
        p.branch("Outside Hebrew Notebook sync title", 2),
        p.branch("Outside English Notebook sync title", 2),
        p.condition("Notebook linked content available", associated_content),
        bridge(descriptor, receive_label, "receive", associated_content, removeNotification=True),
        p.act("setvariable", "Keep Notebook notification request", WFInput=p.attachment(received),
              WFVariableName=REQUEST_VARIABLE),
        p.act("gettext", route_label, WFTextActionText=p.tokens(payload)),
        p.act("setvariable", "Keep Notebook notification JSON", WFInput=p.attachment(p.r(route_label)),
              WFVariableName=ROUTE_VARIABLE),
        p.branch("Notebook linked content available", 1),
        p.act("output", "Stop foreign notification"),
        p.branch("Notebook linked content available", 2),
        p.condition("Notebook request JSON available", p.var(ROUTE_VARIABLE)),
        p.branch("Notebook request JSON available", 1),
        p.act("output", "Stop notification without request JSON"),
        p.branch("Notebook request JSON available", 2),
        p.branch("Notebook notification available", 1),
        p.act("setvariable", "Keep manually supplied Notebook JSON", WFInput=p.attachment(manual),
              WFVariableName=ROUTE_VARIABLE),
        p.branch("Notebook notification available", 2),
    ]

    fields = actions[10][1]["WFItems"]["Value"]["WFDictionaryFieldValueItems"]
    trigger_json = next(field for field in fields if field["WFKey"] == p.tokens("triggerJSON"))
    assert trigger_json["WFValue"] == p.tokens(manual)
    trigger_json["WFValue"] = p.tokens(p.var(ROUTE_VARIABLE))

    def close_request(label):
        return [
            p.condition(label, p.var(REQUEST_VARIABLE)),
            bridge(descriptor, label + " transport acknowledgement", "complete", p.var(REQUEST_VARIABLE)),
            p.branch(label, 2),
        ]

    # On normal completion the existing continue action has already authorized the durable ACK.
    # A duplicate/blocked prepare stops before export and may close just its transport request.
    assert actions[17][0].endswith(".output")
    assert actions[-1][0].endswith(".getvariable")
    actions[17:17] = close_request("Finish idle Notebook notification")
    return header, [actions[0]] + prefix + actions[1:-1] + close_request("Finish committed Notebook notification") + actions[-1:]


if __name__ == "__main__":
    header, actions = build()
    target = DIRECTORY / "Notebook Notes Sync.cherri"
    target.write_text(header + "\n" + "\n".join(p.render(*action) for action in actions) + "\n", encoding="utf-8")
    print(json.dumps({"actions": len(actions), "trigger": TRIGGER}))
