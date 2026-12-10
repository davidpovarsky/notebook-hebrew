import copy
import hashlib
import json
import plistlib
import unittest
import generate_probe_v3 as current
import generate_probe as previous
import generate as g


class NativeProbeReadBoundaryTests(unittest.TestCase):
    def test_v3_changes_only_existing_target_body_read_and_workflow_name(self):
        old_header, old_actions = previous.build()
        header, actions = current.build()
        self.assertEqual(hashlib.sha256(g.render(old_header, old_actions).encode()).hexdigest(), current.EXPECTED_V2_SOURCE_SHA256)
        self.assertEqual(len(actions), 69)
        changes = [(old, new) for old, new in zip(old_actions, actions) if old != new]
        self.assertEqual(len(changes), 1)
        old, new = changes[0]
        self.assertEqual(old[1]["UUID"], g.uid("Existing probe readback"))
        self.assertEqual(new[1]["UUID"], old[1]["UUID"])
        self.assertEqual(old[0], "is.workflow.actions.getmarkdownfromrichtext")
        self.assertEqual(new[0], "is.workflow.actions.gettext")
        self.assertNotEqual(header, old_header)

    def test_only_exact_scoped_created_or_final_results_have_body_readback(self):
        _, actions = current.build()
        ids = [q.get("UUID") for _, q in actions]
        create = ids.index(g.uid("Create synthetic probe once"))
        append = ids.index(g.uid("Append once to created native note"))
        reads = [i for i, (ident, _) in enumerate(actions) if ident == "is.workflow.actions.getmarkdownfromrichtext"]
        self.assertEqual(reads, [ids.index(g.uid("Created native body readback")), ids.index(g.uid("Final native body"))])
        self.assertTrue(all(i > create for i in reads))
        self.assertLess(ids.index(g.uid("Created native title matches end")), reads[0])
        self.assertLess(ids.index(g.uid("Created native folder matches end")), reads[0])
        self.assertLess(reads[0], append)
        self.assertLess(ids.index(g.uid("Final native title matches end")), reads[1])
        self.assertLess(ids.index(g.uid("Final native folder matches end")), reads[1])
        metadata = actions[ids.index(g.uid("Existing probe readback"))][1]
        serialized = json.dumps(metadata)
        self.assertIn('"PropertyName": "Name"', serialized)
        self.assertIn('"PropertyName": "Folder"', serialized)
        self.assertNotIn('"PropertyName": "Body"', serialized)
        self.assertLess(ids.index(g.uid("Stop existing probe")), create)

    def test_actual_compiled_v3_preserves_narrow_authored_payload(self):
        _, authored = current.build()
        actual = plistlib.loads((g.D / "artifacts/unsigned" / (current.NAME + ".shortcut")).read_bytes())
        payloads = [(x["WFWorkflowActionIdentifier"], x["WFWorkflowActionParameters"]) for x in actual["WFWorkflowActions"]]
        self.assertEqual(payloads, authored)
        self.assertEqual(actual["WFWorkflowName"], current.NAME)
        self.assertEqual(actual["WFWorkflowTriggers"], [])
        self.assertEqual(actual["WFWorkflowTypes"], [])


if __name__ == "__main__": unittest.main(verbosity=2)
