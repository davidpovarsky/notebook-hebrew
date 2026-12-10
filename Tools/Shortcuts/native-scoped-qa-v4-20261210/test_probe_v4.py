import copy
import hashlib
import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_probe_v4 as current
g = current.g


class NativeCarrierProbeTests(unittest.TestCase):
    def test_only_native_cards_and_one_preceding_text_change(self):
        old_header, old = current.previous.build()
        header, actual = current.build()
        self.assertEqual(hashlib.sha256(g.render(old_header, old).encode()).hexdigest(),
                         current.EXPECTED_V3_SOURCE_SHA256)
        self.assertEqual(len(actual), 70)
        replaced = {g.uid(current.LABELS[1]), g.uid(current.LABELS[2])}
        added = g.uid(current.LABELS[0])
        retained_old = [x for x in old if x[1]["UUID"] not in replaced]
        retained_new = [x for x in actual if x[1]["UUID"] not in replaced | {added}]
        self.assertEqual(retained_new, retained_old)
        self.assertNotEqual(header, old_header)
        for label, native in zip(current.LABELS, current.native_cards()):
            expected = current.remap_card(native)
            self.assertEqual(next(x for x in actual if x[1]["UUID"] == g.uid(label)), expected)

    def test_append_targets_only_created_note_and_rejects_foreign_carrier_reference(self):
        _, actual = current.build()
        ids = [q["UUID"] for _, q in actual]
        create = actual[ids.index(g.uid(current.LABELS[1]))][1]
        append = actual[ids.index(g.uid(current.LABELS[2]))][1]
        self.assertEqual(create["folder"], g.p.attachment({"Type": "Ask"}))
        self.assertEqual(append["WFNote"]["Value"]["OutputUUID"], create["UUID"])
        self.assertEqual(append["WFInput"], current.constants.APPEND)
        self.assertLess(ids.index(g.uid("Stop existing probe")), ids.index(create["UUID"]))
        self.assertLess(ids.index(g.uid("Created native folder matches end")),
                        ids.index(g.uid("Created native body readback")))
        self.assertLess(ids.index(g.uid("Created native body readback")),
                        ids.index(append["UUID"]))
        foreign = copy.deepcopy(current.native_cards()[2])
        foreign["WFWorkflowActionParameters"]["WFNote"]["Value"]["OutputUUID"] = "FOREIGN-NOTE-OUTPUT"
        with self.assertRaisesRegex(AssertionError, "Foreign native output"):
            current.remap_card(foreign)

    def test_actual_compiled_graph_keeps_native_carriers_and_guards(self):
        _, authored = current.build()
        path = current.D / "artifacts" / "unsigned" / (current.NAME + ".shortcut")
        actual = plistlib.loads(path.read_bytes())
        pairs = [(x["WFWorkflowActionIdentifier"], x["WFWorkflowActionParameters"])
                 for x in actual["WFWorkflowActions"]]
        self.assertEqual(pairs, authored)
        self.assertEqual(actual["WFWorkflowName"], current.NAME)
        self.assertEqual(actual["WFWorkflowTriggers"], [])
        self.assertEqual(actual["WFWorkflowTypes"], [])
        self.assertFalse(actual["WFWorkflowHasShortcutInputVariables"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
