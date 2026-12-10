import copy
import hashlib
import json
import os
import plistlib
import unittest
from pathlib import Path
import generate as g
import generate_probe as probe


class ScopedQAGraphTests(unittest.TestCase):
    def test_shipping_source_is_unchanged_and_derivatives_are_deterministic(self):
        self.assertEqual(hashlib.sha256((g.SOURCE / "Notebook Notes Sync.cherri").read_bytes()).hexdigest(), g.EXPECTED_SOURCE)
        for build in [g.inventory, g.manual, probe.build]:
            self.assertEqual(g.render(*build()), g.render(*build()))

    def test_predicate_carrier_is_bound_to_preserved_historical_artifact(self):
        evidence = json.loads((g.D / "native-filter-carrier.json").read_text())
        self.assertEqual(evidence["artifacts"][0]["sha256"], "ac5f2f4682aef1f104ec506192492ae41f21052c8edf43749a5b18bc9c327d0e")
        self.assertEqual(evidence["artifacts"][1]["sha256"], "e1dc7ac0b79234d591148173b1c6e7d26a90e944363e4f229559485dfab456e0")
        source = evidence["filters"][0]["WFWorkflowActionParameters"]["WFContentItemFilter"]
        for build, titles in [(g.inventory, g.TITLES), (g.manual, g.TITLES), (probe.build, (probe.TITLE,))]:
            _, actions = build()
            for identifier, params in actions:
                if identifier != "is.workflow.actions.filter.notes": continue
                expected = copy.deepcopy(source)
                prototype = expected["Value"]["WFActionParameterFilterTemplates"][0]
                expected["Value"]["WFActionParameterFilterTemplates"] = []
                for title in titles:
                    row = copy.deepcopy(prototype)
                    row["Values"]["String"] = title
                    expected["Value"]["WFActionParameterFilterTemplates"].append(row)
                self.assertEqual(params["WFContentItemFilter"], expected)
                self.assertEqual(params["AppIntentDescriptor"]["BundleIdentifier"], "com.apple.mobilenotes")
                self.assertNotIn("WFCompoundType", params)

    def test_native_scope_checks_precede_every_app_call(self):
        _, actions = g.manual()
        ids = [q.get("UUID") for _, q in actions]
        last_gate = ids.index(g.uid("Allowed title 2 must occur once end"))
        calls = [(i, ident, q) for i, (ident, q) in enumerate(actions) if ident.endswith(".AppleNotesSyncIntent")]
        self.assertTrue(calls)
        self.assertTrue(all(i > last_gate for i, _, _ in calls))
        self.assertEqual(calls[0][2]["action"], "checkpointSync")
        for _, ident, q in calls:
            self.assertEqual(ident, g.QA_BUNDLE + ".AppleNotesSyncIntent")
            self.assertEqual(q["AppIntentDescriptor"]["BundleIdentifier"], g.QA_BUNDLE)
        _, inventory = g.inventory()
        self.assertFalse(any("NotebookHebrew" in i for i, _ in inventory))

    def test_every_native_find_is_explicitly_scoped_and_malformed_filter_is_rejected(self):
        for build in [g.inventory, g.manual]:
            _, actions = build()
            finds = [q for ident, q in actions if ident == "is.workflow.actions.filter.notes"]
            self.assertTrue(finds)
            for q in finds:
                templates = q["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"]
                self.assertEqual([x["Values"]["String"] for x in templates], list(g.TITLES))
                self.assertNotIn("WFCompoundType", q)
                self.assertEqual(q["WFContentItemFilter"]["Value"]["WFActionParameterFilterPrefix"], 0)
                self.assertTrue(all(row["Operator"] == 99 and row["Values"]["Unit"] == 4 for row in templates))
            altered = copy.deepcopy(actions)
            next(q for i, q in altered if i.endswith(".filter.notes"))["WFContentItemFilter"]["Value"]["WFActionParameterFilterTemplates"] = []
            with self.assertRaises(AssertionError): g.validate(altered)

    def test_original_manual_payloads_and_ack_order_are_preserved(self):
        _, original = g.production()
        _, actions = g.manual()
        original_by_id = {q["UUID"]: (ident, q) for ident, q in original if "UUID" in q}
        allowed_filter = {"WFContentItemFilter", "WFCompoundType"}
        for ident, q in actions:
            action_id = q.get("UUID")
            if action_id not in original_by_id: continue
            old_ident, old_q = original_by_id[action_id]
            got, expected = copy.deepcopy(q), copy.deepcopy(old_q)
            if ident.endswith(".AppleNotesSyncIntent"):
                got["AppIntentDescriptor"]["BundleIdentifier"] = expected["AppIntentDescriptor"]["BundleIdentifier"]
                got["AppIntentDescriptor"]["Name"] = expected["AppIntentDescriptor"]["Name"]
            else: self.assertEqual(ident, old_ident)
            if ident.endswith(".filter.notes"):
                for key in allowed_filter: got.pop(key, None)
            self.assertEqual(got, expected, action_id)
        ids = [q.get("UUID") for _, q in actions]
        self.assertLess(ids.index(g.shipping.NAMED), ids.index(g.shipping.APPEND))
        self.assertLess(ids.index(g.shipping.APPEND), ids.index("5BFECD20-9D09-550B-96F8-3FE11184C97C"))
        self.assertLess(ids.index("5BFECD20-9D09-550B-96F8-3FE11184C97C"), ids.index("88AA76BF-99B6-5716-92F4-AD0CDCEBA2EA"))

    def test_inbound_manual_cannot_process_a_nonempty_outbox(self):
        _, actions = g.manual()
        ids = [q.get("UUID") for _, q in actions]
        gate = next(q for _, q in actions if q.get("UUID") == g.uid("Inbound QA requires empty outbox"))
        self.assertEqual(gate["WFCondition"], 5)
        self.assertEqual(gate["WFConditionalActionString"], "[]")
        stop_index = ids.index(g.uid("Inbound QA requires empty outbox stop"))
        self.assertEqual(actions[stop_index][0], "is.workflow.actions.output")
        for i, (ident, _) in enumerate(actions):
            if ident in ["com.apple.mobilenotes.SharingExtension", "is.workflow.actions.appendnote"]:
                self.assertGreater(i, stop_index)
        self.assertTrue(g.NOTIFICATION_ONLY.isdisjoint(ids))

    def test_probe_refuses_retry_and_appends_only_to_returned_native_note(self):
        _, actions = probe.build()
        probe.validate(actions)
        ids = [q.get("UUID") for _, q in actions]
        create = ids.index(g.uid("Create synthetic probe once"))
        append = ids.index(g.uid("Append once to created native note"))
        self.assertLess(ids.index(g.uid("Existing probe readback")), ids.index(g.uid("Stop existing probe")))
        self.assertLess(ids.index(g.uid("Stop existing probe")), create)
        self.assertLess(ids.index(g.uid("Before append append marker count verified end")), append)
        self.assertGreater(ids.index(g.uid("Final append marker count verified end")), append)
        self.assertEqual(actions[create][1]["folder"], g.p.attachment({"Type": "Ask"}))
        self.assertEqual(actions[append][1]["entity"], g.p.attachment(g.ref("Create synthetic probe once")))
        self.assertFalse(any("NotebookHebrew" in i for i, _ in actions))

    def test_actual_cherri_compiled_graphs_preserve_all_authored_native_payloads(self):
        compiled = Path(os.environ.get("NOTEBOOK_QA_COMPILED_ROOT", str(g.D / "artifacts/unsigned")))
        cases = [("Notebook QA edd324e7 inventory v2", g.inventory),
                 ("Notebook QA edd324e7 scoped manual v2", g.manual), (probe.NAME, probe.build)]
        for name, build in cases:
            _, authored = build()
            value = plistlib.loads((compiled / (name + ".shortcut")).read_bytes())
            actual = [(x["WFWorkflowActionIdentifier"], x["WFWorkflowActionParameters"]) for x in value["WFWorkflowActions"]]
            self.assertEqual(actual, authored, name)
            self.assertEqual(value["WFWorkflowName"], name)
            self.assertEqual(value["WFWorkflowTriggers"], [])
            self.assertEqual(value["WFWorkflowTypes"], [])
            self.assertFalse(value["WFWorkflowHasShortcutInputVariables"])


if __name__ == "__main__": unittest.main(verbosity=2)
