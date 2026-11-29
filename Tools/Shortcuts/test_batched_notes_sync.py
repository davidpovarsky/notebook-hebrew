"""Data-boundary regression checks. These do not stand in for native Shortcuts QA."""
import copy
import json
import plistlib
import unittest

from build_batched_notes_sync import build, dispatcher, refs, validate_references, MAIN_NAME
from build_notes_sync import uid


class BridgeSafetyTests(unittest.TestCase):
    def params(self, workflow, label):
        return next(a["WFWorkflowActionParameters"] for a in workflow["WFWorkflowActions"]
                    if a["WFWorkflowActionParameters"]["UUID"] == uid(label))

    def position(self, workflow, label):
        return next(i for i, a in enumerate(workflow["WFWorkflowActions"])
                    if a["WFWorkflowActionParameters"]["UUID"] == uid(label))

    def test_exact_contract_and_names(self):
        w = build()
        self.assertEqual(w["WFWorkflowName"], MAIN_NAME)
        self.assertEqual(self.params(w, "Prepare next batch")["action"], "prepareSync")
        self.assertEqual(self.params(w, "Commit selected batch")["action"], "commitSync")
        self.assertEqual(self.params(w, "Continue after checkpoint")["action"], "continueSync")

    def test_no_note_body_is_converted_during_inventory(self):
        w = build("import")
        start, end = self.position(w, "Inventory metadata"), self.position(w, "Prepare next batch")
        identifiers = [a["WFWorkflowActionIdentifier"] for a in w["WFWorkflowActions"][start:end]]
        self.assertFalse(any("getmarkdown" in a or "detect.images" in a for a in identifiers))
        self.assertLess(self.position(w, "Prepare next batch"), self.position(w, "Selected Markdown"))
        self.assertLess(self.position(w, "Export selected entries"), self.position(w, "Selected Markdown"))
        self.assertLess(self.position(w, "Selected images"), self.position(w, "Export selected entries end"))

    def test_selection_uses_same_retained_inventory(self):
        w = build("import")
        p = self.params(w, "Selected Notes reference")
        self.assertEqual(set(refs(p["WFInput"])), {uid("Current Notes references")})
        self.assertEqual(set(refs(p["WFItemIndex"])), {uid("Selected index")})
        self.assertEqual(self.params(w, "Selected index")["WFDictionaryKey"], "index")
        self.assertEqual(self.params(w, "Selected entries")["WFDictionaryKey"], "selectedEntries")

    def test_commit_uses_exact_prepared_lease_envelope(self):
        w = build("import")
        self.assertEqual(set(refs(self.params(w, "Commit selected batch")["payload"])), {uid("Prepare next batch")})
        name_refs = set(refs(self.params(w, "Selected Markdown file")["WFName"]))
        self.assertEqual(name_refs, {uid("Selected export basename")})
        self.assertEqual(self.params(w, "Selected export basename")["WFDictionaryKey"], "exportBasename")

    def test_checkpoint_write_is_between_ack_and_continuation(self):
        w = build()
        self.assertLess(self.position(w, "Commit selected batch"), self.position(w, "Save acknowledged checkpoint"))
        self.assertLess(self.position(w, "Save acknowledged checkpoint"), self.position(w, "Continue after checkpoint"))
        self.assertEqual(set(refs(self.params(w, "Continue after checkpoint")["payload"])), {uid("Commit selected batch")})
        self.assertTrue(self.params(w, "Save acknowledged checkpoint")["WFSaveFileOverwrite"])
        self.assertFalse(self.params(w, "Read acknowledged checkpoint")["WFFileErrorIfNotFound"])

    def test_native_dictionary_escapes_transport_strings(self):
        w = build("import")
        fields = self.params(w, "Prepare transport")["WFItems"]["Value"]["WFDictionaryFieldValueItems"]
        keys = [x["WFKey"]["Value"]["string"] for x in fields]
        self.assertEqual(keys, ["schemaVersion", "manifestJSON", "checkpointJSON", "triggerJSON"])
        self.assertEqual(fields[0]["WFItemType"], 3)
        self.assertTrue(all(f["WFValue"]["WFSerializationType"] == "WFTextTokenString" for f in fields))
        self.assertNotIn("sourceID", json.dumps(self.params(w, "Metadata record")))

    def test_trigger_validation_precedes_outgoing_writes(self):
        w = build()
        self.assertLess(self.position(w, "Prepare next batch"), self.position(w, "Claim outgoing changes"))
        self.assertEqual(self.params(w, "Run accepted")["WFConditionalActionString"], "wait")
        self.assertLess(self.position(w, "Run accepted"), self.position(w, "Create queued note"))
        self.assertLess(self.position(w, "Append queued text"), self.position(w, "Run accepted end"))

    def test_ambiguous_marker_cannot_ack_or_write(self):
        w = build()
        self.assertEqual(self.params(w, "Already applied")["WFNumberValue"], 1)
        self.assertEqual(self.params(w, "No saved marker")["WFNumberValue"], 0)
        self.assertLess(self.position(w, "No saved marker"), self.position(w, "Create queued note"))
        self.assertLess(self.position(w, "Append queued text"), self.position(w, "No saved marker end"))
        self.assertLess(self.position(w, "Created note returned"), self.position(w, "New note confirmed"))
        self.assertLess(self.position(w, "Appended note returned"), self.position(w, "Appended note confirmed"))

    def test_no_unrequested_notes_mutations_or_timeout_retry(self):
        w = build()
        ids = [a["WFWorkflowActionIdentifier"] for a in w["WFWorkflowActions"]]
        self.assertFalse(any("delete" in i.lower() or "wait" in i.lower() for i in ids))
        self.assertFalse(any("url" in i.lower() for i in ids))
        modes = [a["WFWorkflowActionParameters"].get("action") for a in w["WFWorkflowActions"]]
        self.assertNotIn("reset", modes)
        self.assertNotIn("resumeSync", modes)

    def test_dispatcher_has_fixed_target_and_original_root(self):
        w = dispatcher()
        received = self.params(w, "Receive exact Notebook request")
        self.assertEqual(received["request"]["Value"], {"Type": "ExtensionInput"})
        self.assertEqual(received["operation"], "receive")
        self.assertTrue(received["removeNotification"])
        run = self.params(w, "Run fixed Notes sync")
        self.assertEqual(run["WFWorkflowName"], MAIN_NAME)
        self.assertEqual(run["WFInput"]["Value"]["Aggrandizements"][0]["PropertyUserInfo"], "json")
        done = self.params(w, "Complete exact Notebook request")
        self.assertEqual(done["operation"], "complete")
        self.assertEqual(set(refs(done["request"])), {uid("Receive exact Notebook request")})
        self.assertLess(self.position(w, "Run fixed Notes sync"), self.position(w, "Complete exact Notebook request"))

    def test_binary_plist_generation_is_deterministic(self):
        for make in [build, lambda: build("import"), dispatcher]:
            a, b = [plistlib.dumps(make(), fmt=plistlib.FMT_BINARY, sort_keys=False) for _ in range(2)]
            self.assertEqual(a, b)
            self.assertEqual(plistlib.loads(a), make())

    def test_reference_guard_rejects_missing_outputs(self):
        w = copy.deepcopy(build("import"))
        w["WFWorkflowActions"] = [a for a in w["WFWorkflowActions"]
                                  if a["WFWorkflowActionParameters"]["UUID"] != uid("Prepare next batch")]
        with self.assertRaises(ValueError):
            validate_references(w)


if __name__ == "__main__":
    unittest.main()
