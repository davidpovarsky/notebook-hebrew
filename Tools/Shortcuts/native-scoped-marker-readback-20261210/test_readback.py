import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_readback as current
g = current.g
p = current.p


class ReadOnlyMarkerTests(unittest.TestCase):
    def test_complete_scope_guards_precede_single_body_read(self):
        _, actions = current.build()
        ids = [q["UUID"] for _, q in actions]
        body = ids.index(g.uid(current.label("actual Make Markdown output")))
        for guard in ["candidate count must be one", "native title must match", "native folder must match"]:
            self.assertLess(ids.index(g.uid(current.label(guard + " end"))), body)
        self.assertEqual(sum(i == "is.workflow.actions.getmarkdownfromrichtext" for i, _ in actions), 1)
        self.assertEqual(sum(i == "is.workflow.actions.filter.notes" for i, _ in actions), 1)
        current.validate(actions)

    def test_actual_marker_carrier_is_observed_without_rewriting_or_acceptance_gate(self):
        _, actions = current.build()
        matches = [q for i, q in actions if i == "is.workflow.actions.text.match"]
        self.assertEqual([q["WFMatchTextPattern"] for q in matches],
                         [current.probe.CREATE, current.probe.APPEND])
        for q in matches:
            self.assertEqual(q["text"], p.tokens(current.ref("actual Make Markdown output")))
            self.assertTrue(q["WFMatchTextCaseSensitive"])
        self.assertFalse(any(i in {"is.workflow.actions.appendnote",
                                    "com.apple.mobilenotes.SharingExtension",
                                    "is.workflow.actions.documentpicker.save"} for i, _ in actions))
        self.assertFalse(any("AppleNotesSyncIntent" in i for i, _ in actions))
        # A zero Match count is an observed diagnostic value, not a stop or a
        # reason to perform another write. Only metadata guards can reject.
        guards = [q for i, q in actions if i == "is.workflow.actions.conditional"
                  and q.get("WFControlFlowMode") == 0]
        self.assertEqual(len(guards), 3)

    def test_compiled_graph_preserves_read_only_bindings(self):
        _, source = current.build()
        path = current.D / "artifacts" / "unsigned" / (current.NAME + ".shortcut")
        compiled = plistlib.loads(path.read_bytes())
        actual = [(x["WFWorkflowActionIdentifier"], x["WFWorkflowActionParameters"])
                  for x in compiled["WFWorkflowActions"]]
        self.assertEqual(actual, source)
        self.assertEqual(compiled["WFWorkflowName"], current.NAME)
        self.assertEqual(compiled["WFWorkflowTriggers"], [])
        self.assertEqual(compiled["WFWorkflowTypes"], [])
        self.assertFalse(compiled["WFWorkflowHasShortcutInputVariables"])
        self.assertEqual(len(actual), 25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
