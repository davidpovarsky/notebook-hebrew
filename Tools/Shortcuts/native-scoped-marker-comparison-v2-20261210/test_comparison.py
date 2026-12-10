import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_comparison as current
g = current.g


class BodyProjectionComparisonTests(unittest.TestCase):
    def test_only_second_projection_and_labelled_observation_are_added(self):
        _, old = current.previous.build()
        _, actual = current.build()
        extra = {g.uid(label) for label in current.EXTRA_LABELS}
        receipt = g.uid(current.previous.label("labelled observation"))
        self.assertEqual([x for x in actual if x[1]["UUID"] not in extra | {receipt}],
                         [x for x in old if x[1]["UUID"] != receipt])
        self.assertEqual(len(actual), 30)

    def test_original_body_projection_and_both_exact_match_inputs_follow_scope(self):
        _, actual = current.build()
        ids = [q["UUID"] for _, q in actual]
        end = ids.index(g.uid(current.previous.label("native folder must match end")))
        markdown = [(i, q) for i, (identifier, q) in enumerate(actual)
                    if identifier == "is.workflow.actions.getmarkdownfromrichtext"]
        self.assertEqual(len(markdown), 2)
        self.assertTrue(all(i > end for i, _ in markdown))
        self.assertEqual(markdown[0][1]["WFInput"], g.p.attachment(g.p.var("Repeat Item")))
        self.assertEqual(markdown[1][1]["WFInput"], g.p.attachment(
            {**g.p.var("Repeat Item"), "Aggrandizements": current.projection()}))
        matches = [q for identifier, q in actual if identifier == "is.workflow.actions.text.match"]
        self.assertEqual([q["WFMatchTextPattern"] for q in matches],
                         [current.probe.CREATE, current.probe.APPEND] * 2)
        self.assertTrue(all(q["WFMatchTextCaseSensitive"] is True for q in matches))
        allowed = {identifier for identifier, _ in current.previous.build()[1]}
        self.assertTrue(all(identifier in allowed for identifier, _ in actual))

    def test_compiled_graph_preserves_exact_two_path_comparison(self):
        _, source = current.build()
        path = current.D / "artifacts" / "unsigned" / (current.NAME + ".shortcut")
        compiled = plistlib.loads(path.read_bytes())
        actual = [(a["WFWorkflowActionIdentifier"], a["WFWorkflowActionParameters"])
                  for a in compiled["WFWorkflowActions"]]
        self.assertEqual(actual, source)
        self.assertEqual(compiled["WFWorkflowName"], current.NAME)
        self.assertFalse(compiled["WFWorkflowHasShortcutInputVariables"])
        self.assertEqual(compiled["WFWorkflowTriggers"], [])
        self.assertEqual(len(actual), 30)


if __name__ == "__main__":
    unittest.main(verbosity=2)
