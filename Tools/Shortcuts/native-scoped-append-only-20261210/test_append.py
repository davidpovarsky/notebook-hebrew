import copy
import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_append as m

class AppendExistingTests(unittest.TestCase):
    def test_exact_preconditions_precede_the_only_write_and_fresh_query_follows(self):
        _, actions = m.build()
        ids = [q["UUID"] for _, q in actions]
        at = lambda s: ids.index(m.g.uid(m.label(s)))
        self.assertLess(at("Before title matches end"), at("Before Body Markdown"))
        self.assertLess(at("Before folder matches end"), at("Before Body Markdown"))
        self.assertLess(at("exact observed before Body matches end"), at("Append once to the qualified native Note"))
        self.assertLess(at("Before APPEND count verified end"), at("Append once to the qualified native Note"))
        self.assertLess(at("Append once to the qualified native Note"), at("Before exact candidate loop end"))
        self.assertLess(at("Before exact candidate loop end"), at("After Find candidate"))
        self.assertLess(at("After Find candidate"), at("After Body Markdown"))
        self.assertLess(at("After APPEND count verified end"), at("postflight observation"))
        self.assertEqual(sum(i == "is.workflow.actions.filter.notes" for i, _ in actions), 2)

    def test_only_observed_append_carrier_targets_the_qualified_native_entity(self):
        _, actions = m.build()
        append = [(i, q) for i, q in actions if i == "is.workflow.actions.appendnote"]
        self.assertEqual(append, [m.native_append()])
        self.assertEqual(append[0][1]["WFInput"], m.probe.APPEND)
        self.assertEqual(append[0][1]["WFNote"], m.p.attachment(m.ref("qualified native Note")))
        self.assertFalse(any(i == "com.apple.mobilenotes.SharingExtension" or
            "Notebook" in i or "delete" in i or "runworkflow" in i or "openurl" in i
            or "documentpicker" in i for i, _ in actions))
        for i, q in actions:
            if i == "is.workflow.actions.getmarkdownfromrichtext":
                self.assertEqual(q["WFInput"]["Value"]["Aggrandizements"], m.comparison.projection())
        proof, body = m.evidence()
        self.assertEqual(body, m.probe.CREATE + "\n")
        self.assertEqual(proof["rawHTMLBytes"], 121)

    def test_actual_compiled_graph_is_exact_and_has_no_other_workflow_entry(self):
        _, authored = m.build()
        file = m.D / "artifacts/unsigned" / (m.NAME + ".shortcut")
        actual = plistlib.loads(file.read_bytes())
        self.assertEqual([(a["WFWorkflowActionIdentifier"], a["WFWorkflowActionParameters"])
            for a in actual["WFWorkflowActions"]], authored)
        self.assertEqual(actual["WFWorkflowName"], m.NAME)
        self.assertEqual(actual["WFWorkflowTypes"], [])
        self.assertEqual(actual["WFWorkflowTriggers"], [])
        self.assertFalse(actual["WFWorkflowHasShortcutInputVariables"])
        self.assertEqual(actual["WFWorkflowOutputContentItemClasses"], ["WFStringContentItem"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
