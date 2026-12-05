#!/usr/bin/env python3
"""Add an isolated connection check to the signed Notes notification workflow."""
import importlib.util
import json
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent
BASE = DIRECTORY.parent / "cherri-webarchive-notification-20261206" / "generate.py"
SPEC = importlib.util.spec_from_file_location("notification_sync", BASE)
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)
p = sync.p

PROBE_TITLES = ("Notebook connection check", "בדיקת חיבור למחברת")
SYNC_TITLES = ("Notes sync", "סנכרון פתקים")


def build():
    header, actions = sync.build()

    def index(label):
        return next(i for i, (_, params) in enumerate(actions) if params.get("UUID") == p.uid(label))

    title = p.r("Read Notebook notification title")
    title_guard = index("Outside English Notebook sync title")
    linked_content = index("Notebook linked content available")
    labels = [f"Outside allowed Notebook notification title {i}" for i in range(4)]
    actions[title_guard:linked_content] = [
        *(p.condition(label, title, 5, WFConditionalActionString=value)
          for label, value in zip(labels, (*SYNC_TITLES, *PROBE_TITLES))),
        p.act("output", "Ignore other Notebook notifications"),
        *(p.branch(label, 2) for label in reversed(labels)),
    ]

    receive = actions[index("Receive Notebook sync notification")][1]
    route = p.var(sync.ROUTE_VARIABLE)
    request = p.var(sync.REQUEST_VARIABLE)
    branches = []
    for i, accepted_title in enumerate(PROBE_TITLES):
        label = f"Notebook connection check {i}"
        branches.extend([
            p.condition(label, title, 4, WFConditionalActionString=accepted_title),
            sync.bridge(receive["AppIntentDescriptor"], label + " answer", "complete", request, json=p.tokens(route)),
            p.act("output", label + " stop before accessing Apple Notes"),
            p.branch(label, 2),
        ])
    route_set = index("Keep Notebook notification JSON") + 1
    actions[route_set:route_set] = branches
    return header, actions


if __name__ == "__main__":
    header, actions = build()
    (DIRECTORY / "Notebook Notes Sync.cherri").write_text(
        header + "\n" + "\n".join(p.render(*action) for action in actions) + "\n", encoding="utf-8")
    print(json.dumps({"actions": len(actions), "probeTitles": PROBE_TITLES}, ensure_ascii=False))
