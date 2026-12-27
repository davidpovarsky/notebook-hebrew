"""Keep app preparation on the same reviewed private source as the SDK lock."""
import hashlib
import json
from pathlib import Path
import unittest


class InstallerMetadataTests(unittest.TestCase):
    def test_lock_matches_original_installer(self):
        here = Path(__file__).parent
        lock = json.loads((here / "HanlinSDK.lock.json").read_text())
        original = json.loads((here / "ORIGINAL-INSTALLER.json").read_text())
        self.assertEqual(original["revision"], lock["revision"])
        self.assertEqual(original["repository"], "https://github.com/" + lock["repository"])
        self.assertTrue(set(["HanlinHostContracts", "HanlinPlatformContracts", "HanlinAgentCore",
                             "HanlinApplication", "HanlinExternalBridge"]).issubset(lock["products"]))
        for name, entry in [("install-original.py", original)] + [
            (helper["path"], helper) for helper in original["originalHelpers"]
        ]:
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((here / name).read_bytes()).hexdigest(), entry["sha256"])


if __name__ == "__main__":
    unittest.main()
