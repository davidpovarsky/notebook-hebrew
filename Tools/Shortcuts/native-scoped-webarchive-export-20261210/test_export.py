import copy
import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_export as current
g = current.g


class ScopedRawExportTests(unittest.TestCase):
    def test_original_native_file_chain_follows_all_accepted_scope_guards(self):
        _, original = g.production()
        _, actual = current.build()
        by = {q.get("UUID"): (identifier, q) for identifier, q in original}
        self.assertEqual(actual[:41], g.preflight(original))
        ids = [q["UUID"] for _, q in actual]
        for uid in [current.CONVERTER, current.SET_NAME, current.APPEND_FILE]:
            self.assertEqual(actual[ids.index(uid)], by[uid])
            self.assertGreaterEqual(ids.index(uid), 41)
        self.assertEqual(actual[ids.index(current.CONVERTER)][1]["WFFileType"],
                         "com.apple.webarchive")
        title_token = actual[ids.index(current.NAME_TEXT)][1]["WFTextActionText"]["Value"]
        self.assertEqual(title_token["string"], "\ufffc.rich.webarchive")
        self.assertEqual(title_token["attachmentsByRange"]["{0, 1}"]["VariableName"],
                         "Repeat Item")
        self.assertEqual(len(set(current.EXPECTED_NAMES)), 3)

    def test_file_sink_requires_user_destination_and_never_overwrites(self):
        _, actual = current.build()
        saves = [q for identifier, q in actual
                 if identifier == "is.workflow.actions.documentpicker.save"]
        self.assertEqual(len(saves), 1)
        save = saves[0]
        self.assertTrue(save["WFAskWhereToSave"])
        self.assertFalse(save["WFSaveFileOverwrite"])
        self.assertEqual(save["WFInput"], g.p.attachment(g.p.var("Batch files")))
        self.assertNotIn("WFFolder", save)
        self.assertNotIn("WFFileDestinationPath", save)
        self.assertFalse(any("AppleNotesSyncIntent" in ident for ident, _ in actual))
        self.assertFalse(any(ident in {"is.workflow.actions.appendnote",
                                       "com.apple.mobilenotes.SharingExtension"}
                             for ident, _ in actual))
        ids = [q["UUID"] for _, q in actual]
        self.assertLess(ids.index(g.uid("Raw export must contain three File items end")),
                        ids.index(save["UUID"]))
        self.assertGreater(ids.index(g.uid("Save File must return three items end")),
                           ids.index(save["UUID"]))

    def test_actual_compiled_graph_keeps_file_object_bindings(self):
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
        # Text output is exclusively the final diagnostic receipt. The native
        # files have already been saved by a File-typed parameter.
        self.assertEqual(actual["WFWorkflowOutputContentItemClasses"],
                         ["WFStringContentItem"])
        self.assertEqual(len(pairs), 61)


if __name__ == "__main__":
    unittest.main(verbosity=2)
