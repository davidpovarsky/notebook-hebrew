import plistlib
import sys
import unittest
sys.dont_write_bytecode = True
import generate_zip as current

class ScopedRawZipTests(unittest.TestCase):
    def test_all_scope_conversion_and_three_file_guards_are_unchanged(self):
        _, prior = current.raw.build()
        _, actual = current.build()
        self.assertEqual(actual[:54], prior[:54])
        self.assertEqual(len(actual), 55)
        self.assertEqual(sum(i == "is.workflow.actions.filter.notes" for i, _ in actual), 1)
        self.assertFalse(any("AppleNotesSyncIntent" in i for i, _ in actual))
        self.assertFalse(any(i in {"is.workflow.actions.appendnote",
            "com.apple.mobilenotes.SharingExtension", "is.workflow.actions.runworkflow"}
            for i, _ in actual))

    def test_native_archive_consumes_whole_file_collection_without_content_coercion(self):
        _, actual = current.build()
        identifier, params = actual[-1]
        self.assertEqual(identifier, "is.workflow.actions.makezip")
        self.assertEqual(params["WFInput"], current.p.attachment(current.p.var("Batch files")))
        self.assertEqual(params["WFArchiveFormat"], "zip")
        self.assertEqual(params["WFZIPName"], current.ZIP_NAME)
        self.assertFalse(any(i in {"is.workflow.actions.documentpicker.save",
            "is.workflow.actions.base64encode", "is.workflow.actions.unzip"}
            for i, _ in actual))
        self.assertEqual(len(set(current.EXPECTED_NAMES)), 3)

    def test_actual_compiler_output_preserves_the_authored_file_graph(self):
        _, authored = current.build()
        file = current.D / "artifacts" / "unsigned" / (current.NAME + ".shortcut")
        output = plistlib.loads(file.read_bytes())
        self.assertEqual([(a["WFWorkflowActionIdentifier"], a["WFWorkflowActionParameters"])
                         for a in output["WFWorkflowActions"]], authored)
        self.assertEqual(output["WFWorkflowName"], current.NAME)
        self.assertEqual(output["WFWorkflowOutputContentItemClasses"], ["WFFileContentItem"])
        self.assertEqual(output["WFWorkflowTriggers"], [])
        self.assertEqual(output["WFWorkflowTypes"], [])
        self.assertFalse(output["WFWorkflowHasShortcutInputVariables"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
