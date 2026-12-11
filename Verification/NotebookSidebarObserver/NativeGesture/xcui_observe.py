#!/usr/bin/env python3
"""Use one finite original XCTest driver; inherit the original Sidebar assertions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import observe_sidebar as original
from xcui_gesture import configuration, read_file
from input_custody import DriverInputCustody

MAC1_BASE_SHA = "08331180ff0e4a63162596cc44bbd75529d8d613ace92fc719bd1bf204cc4db8"


class XCTestSidebarObserver(original.SidebarObserver):
    def bind_root_runtime(self, custody, started_monotonic, started_epoch):
        assert isinstance(custody, DriverInputCustody)
        assert started_epoch == self.plan["nativeBudgetStartedAtEpoch"]
        assert 0 <= time.monotonic() - started_monotonic < 300
        self.start = started_monotonic
        self.deadline = started_monotonic + 300
        self.hard_deadline = started_monotonic + 330
        self.input_custody = custody
        assert custody.abort is self.abort
        assert custody.work_deadline == self.deadline
        assert custody.hard_deadline == self.hard_deadline

    def run(self, args, timeout=6, check=True, safety=True):
        if hasattr(self, "input_custody"):
            self.input_custody.assert_native_child_allowed()
        return super().run(args, timeout=timeout, check=check, safety=safety)

    def prepare(self):
        # This is the already qualified host-bound observer, unchanged.
        assert original.digest(original.__file__) == MAC1_BASE_SHA
        super().prepare()
        entry = self.plan["xcuiDriver"]
        assert original.digest(__file__) == entry["adapterSHA256"]
        assert original.digest(HERE / "xcui_gesture.py") == entry["transportSHA256"]
        assert hasattr(self, "input_custody"), "Root must own actual native driver cancellation"
        assert original.digest(HERE / "input_custody.py") == entry["custodySHA256"]
        self.driver_path = Path(entry["configurationPath"])
        assert self.driver_path.parent == self.root / ("xcui-%02d" % self.plan["attempt"])
        self.driver_hash = entry["configurationSHA256"]
        self.driver = configuration(self.driver_path, self.driver_hash)
        assert self.driver["appPID"] == self.pid
        assert [self.driver["appBirth"]["seconds"], self.driver["appBirth"]["microseconds"]] == self.plan["processBirth"]
        assert self.driver["windowID"] == self.plan["window"]["id"]
        assert self.driver["startedAtEpoch"] == self.plan["nativeBudgetStartedAtEpoch"]
        result = self.run(["/usr/bin/python3", str(HERE / "xcui_gesture.py"),
                           "--config", str(self.driver_path), "--config-sha256", self.driver_hash,
                           "--ready"], timeout=6)
        original.save_once(self.attempt / "XCTEST-DRIVER-READY.json", json.loads(result["out"]))
        self.result["nativeGestureRoute"] = "Public original XCTest coordinate scroll"
        self.result["driverOwnsOnlyInput"] = True

    def wheel(self, name, geometry, amount):
        current = self.state()
        assert (name, amount) in (("native-wheel-away", 8), ("native-wheel-return", -8))
        started_monotonic = time.monotonic()
        issued = time.time()
        assert self.deadline - started_monotonic >= DriverInputCustody.HARD_SECONDS
        expiry = issued + DriverInputCustody.INPUT_SECONDS
        assert expiry < self.driver["workDeadlineEpoch"]
        request = {
            "schema": "NotebookSidebarXCTestRequest.v1", "nonce": self.driver["nonce"],
            "sequence": 1 if name == "native-wheel-away" else 2, "action": name,
            "appPID": self.pid, "appBirth": self.driver["appBirth"],
            "window": current["window"], "point": geometry["globalWheelPoint"],
            "lineAmount": amount, "pixelsPerLine": 32,
            "issuedAtEpoch": issued, "expiresAtEpoch": expiry,
            "inputHardDeadlineEpoch": issued + DriverInputCustody.HARD_SECONDS,
        }
        path = self.attempt / (name + "-request.json")
        original.save_once(path, request)
        try:
            self.input_custody.arm(request, path, started_monotonic)
            def original_bounded_transport():
                remaining = started_monotonic + 6 - time.monotonic()
                assert remaining > 0, "Original native request already expired before transport"
                return self.run(
                    ["/usr/bin/python3", str(HERE / "xcui_gesture.py"), "--config", str(self.driver_path),
                     "--config-sha256", self.driver_hash, "--send", str(path)],
                    timeout=remaining, check=False)
            result = self.dispatch_once(name, original_bounded_transport)
            assert result["rc"] == 0, "Native XCTest input failed; full partial receipt retained"
            response = json.loads(result["out"])
            self.input_custody.finish_success(request, response)
            return result
        except BaseException as error:
            # This blocks later original actions/diagnostic captures until the
            # separately executing driver is physically closed, or records a
            # strict enclosure failure. No late movement can turn it into PASS.
            if self.input_custody.has_pending_request():
                self.input_custody.fail_and_wait(repr(error))
            raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    args = parser.parse_args()
    assert sys.platform == "darwin" and os.getuid() == 0
    assert HERE == original.ROOT / "runner/NativeGesture"
    raise RuntimeError("Use the original root dispatcher with exact driver custody; standalone native entry refused")


if __name__ == "__main__":
    sys.exit(main())
