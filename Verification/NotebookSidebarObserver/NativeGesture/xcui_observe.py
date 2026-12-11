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

MAC1_BASE_SHA = "08331180ff0e4a63162596cc44bbd75529d8d613ace92fc719bd1bf204cc4db8"


class XCTestSidebarObserver(original.SidebarObserver):
    def prepare(self):
        # This is the already qualified host-bound observer, unchanged.
        assert original.digest(original.__file__) == MAC1_BASE_SHA
        super().prepare()
        entry = self.plan["xcuiDriver"]
        assert original.digest(__file__) == entry["adapterSHA256"]
        assert original.digest(HERE / "xcui_gesture.py") == entry["transportSHA256"]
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
        issued = time.time()
        expiry = min(issued + 5.5, self.driver["workDeadlineEpoch"],
                     issued + self.deadline - time.monotonic())
        assert issued < expiry
        request = {
            "schema": "NotebookSidebarXCTestRequest.v1", "nonce": self.driver["nonce"],
            "sequence": 1 if name == "native-wheel-away" else 2, "action": name,
            "appPID": self.pid, "appBirth": self.driver["appBirth"],
            "window": current["window"], "point": geometry["globalWheelPoint"],
            "lineAmount": amount, "pixelsPerLine": 32,
            "issuedAtEpoch": issued, "expiresAtEpoch": expiry,
        }
        path = self.attempt / (name + "-request.json")
        original.save_once(path, request)
        result = self.dispatch_once(name, lambda: self.run(
            ["/usr/bin/python3", str(HERE / "xcui_gesture.py"), "--config", str(self.driver_path),
             "--config-sha256", self.driver_hash, "--send", str(path)], timeout=6, check=False))
        assert result["rc"] == 0, "Native XCTest input failed; full partial receipt retained"
        return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    args = parser.parse_args()
    assert sys.platform == "darwin" and os.getuid() == 0
    assert HERE == original.ROOT / "runner/NativeGesture"
    observer = XCTestSidebarObserver(args.plan)
    try:
        return observer.execute()
    finally:
        # Cancellation is an instruction only to our finite driver. No PID is
        # signalled here; the original root controller owns physical cleanup.
        entry = observer.plan.get("xcuiDriver", {})
        path = Path(entry.get("configurationPath", "/invalid"))
        if path.parent == original.ROOT / ("xcui-%02d" % observer.plan["attempt"]):
            stop = path.parent / "STOP.json"
            if not stop.exists():
                original.save_once(stop, {"schema": "NotebookSidebarXCTestStop.v1",
                    "configurationSHA256": entry["configurationSHA256"],
                    "originalObserverFinished": True, "at": original.now()})


if __name__ == "__main__":
    sys.exit(main())
