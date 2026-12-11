#!/usr/bin/env python3
"""Finite file transport to one original macOS XCTest case. No UI calls here."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from process_guard import process_identity

ROOT = Path("/Users/m1/builds/notebook-sidebar-observer-5d1c1ec6")
SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
APP = "/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-from-mac2-01/verified/Notebook.app"
APP_SHA = "9c784ffe3b37a40683cd7f5fd0a231e456d5f0a372cbc6bac6cd85c0b4fc1566"
BUNDLE = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"


def read_file(path):
    path = Path(path)
    info = path.lstat()
    assert path == path.resolve() and stat.S_ISREG(info.st_mode)
    assert info.st_uid in (0, 501) and info.st_size <= 16384
    return path.read_bytes()


def identity(pid, expected_birth, expected_group=None):
    assert type(pid) is int and pid > 1
    value = process_identity(pid)
    assert value is not None and value["birth"] == [
        expected_birth["seconds"], expected_birth["microseconds"]]
    if expected_group is not None:
        assert value["pgid"] == expected_group
    return value


def configuration(path, expected_hash):
    path = Path(path)
    wire = read_file(path)
    assert hashlib.sha256(wire).hexdigest() == expected_hash
    value = json.loads(wire)
    directory = Path(value["directory"])
    assert path.name == "CONFIG.json" and directory == path.parent
    assert directory.parent == ROOT and re.fullmatch(r"xcui-[0-9]{2}", directory.name)
    assert value["schema"] == "NotebookSidebarXCTestConfiguration.v1"
    assert str(uuid.UUID(value["nonce"])).lower() == value["nonce"].lower()
    assert value["sourceSHA"] == SOURCE and value["appPath"] == APP
    assert value["appBinarySHA256"] == APP_SHA and value["bundleIdentifier"] == BUNDLE
    started = value["startedAtEpoch"]
    assert value["workDeadlineEpoch"] == started + 300
    assert value["hardDeadlineEpoch"] == started + 330
    assert started <= time.time() < value["workDeadlineEpoch"]
    identity(value["controllerPID"], value["controllerBirth"])
    identity(value["appPID"], value["appBirth"])
    return value


def ready(config, expected_hash):
    value = json.loads(read_file(Path(config["directory"]) / "READY.json"))
    assert value["schema"] == "NotebookSidebarXCTestReady.v1"
    assert value["nonce"] == config["nonce"] and value["configurationSHA256"] == expected_hash
    assert value["sourceSHA"] == SOURCE and value["appPID"] == config["appPID"]
    assert value["nativeInputs"] == 0
    # The root owns the emitted exact runner PID/birth/group separately. This
    # helper never signals it or treats a shared group as exclusively owned.
    identity(value["driverPID"], value["driverBirth"], value["driverPGID"])
    return value


def publish_once(path, wire):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".request-", delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(wire)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--config-sha256", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ready", action="store_true")
    mode.add_argument("--send", type=Path)
    args = parser.parse_args()
    assert sys.platform == "darwin" and os.getuid() == 501
    start = time.monotonic()
    config = configuration(args.config, args.config_sha256)
    directory = Path(config["directory"])
    until = start + min(5.5, config["workDeadlineEpoch"] - time.time())
    while not (directory / "READY.json").is_file():
        assert time.monotonic() < until, "XCTest readiness expired inside original child budget"
        configuration(args.config, args.config_sha256)
        assert not (directory / "STOP.json").exists()
        time.sleep(0.025)
    driver = ready(config, args.config_sha256)
    if args.ready:
        print(json.dumps(dict(driver, status="READY")))
        return 0

    number = int(directory.name[-2:])
    request_path = args.send
    assert request_path.parent == ROOT / ("attempt-%02d" % number)
    assert request_path.name in ("native-wheel-away-request.json", "native-wheel-return-request.json")
    wire = read_file(request_path)
    request = json.loads(wire)
    sequence = 1 if request_path.name.startswith("native-wheel-away-") else 2
    assert request["schema"] == "NotebookSidebarXCTestRequest.v1"
    assert request["nonce"] == config["nonce"] and request["sequence"] == sequence
    assert request["appPID"] == config["appPID"] and request["appBirth"] == config["appBirth"]
    assert request["action"] == ("native-wheel-away" if sequence == 1 else "native-wheel-return")
    assert request["lineAmount"] == (8 if sequence == 1 else -8) and request["pixelsPerLine"] == 32
    assert request["window"]["id"] == config["windowID"] and request["window"]["title"] == "LOCAL-000990"
    current = time.time()
    assert request["issuedAtEpoch"] <= current < request["expiresAtEpoch"]
    assert 0 < request["expiresAtEpoch"] - request["issuedAtEpoch"] <= 5.5
    assert request["expiresAtEpoch"] <= config["workDeadlineEpoch"]
    until = min(until, time.monotonic() + request["expiresAtEpoch"] - current)
    request_hash = hashlib.sha256(wire).hexdigest()
    publish_once(directory / ("%02d.request.json" % sequence), wire)
    response = directory / ("%02d.response.json" % sequence)
    while not response.is_file():
        assert time.monotonic() < until, "Original unrenewed input budget expired; never replay"
        configuration(args.config, args.config_sha256)
        identity(driver["driverPID"], driver["driverBirth"], driver["driverPGID"])
        assert not (directory / "STOP.json").exists()
        time.sleep(0.025)
    result = json.loads(read_file(response))
    assert result["schema"] == "NotebookSidebarXCTestResponse.v1"
    assert result["nonce"] == config["nonce"] and result["sequence"] == sequence
    assert result["requestSHA256"] == request_hash
    print(json.dumps(result), flush=True)
    assert time.monotonic() < until, "Original input budget elapsed during response read"
    return 0 if result["status"] == "DISPATCH_RETURNED" and result["scrollCalled"] is True else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BaseException as error:
        if isinstance(error, SystemExit):
            raise
        print(json.dumps({"status": "REFUSED_OR_UNCERTAIN_NO_REPLAY", "error": repr(error),
                          "nativeAcceptanceClaim": False}), flush=True)
        sys.exit(1)
