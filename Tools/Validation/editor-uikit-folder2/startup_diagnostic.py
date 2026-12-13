"""One bounded diagnostic for the exact owned xcodebuild lifetime, outside its wait.

The native command, original run_owned and360-second deadline are unchanged.
A diagnostic exception is retained independently and never becomes a test result.
"""
import json
import os
import threading
import time

NO_OUTPUT_SECONDS = 180
WATCH_SECONDS = 700
SAMPLE_SECONDS = 1
SAMPLE_TIMEOUT_SECONDS = 15
JOIN_SECONDS = 40
POLL_SECONDS = 1


def qualified_target(m, record, expected_command, worker_pid):
    assert record["phase"] == "test" and record["runnerPID"] == worker_pid
    identity = record["identity"]
    assert identity["pid"] == identity["pgid"] and identity["ppid"] == worker_pid
    assert len(identity["birth"]) == 2 and all(isinstance(v, int) for v in identity["birth"])
    assert expected_command["sourceSHA"] == m.SOURCE_SHA
    assert record["command"] == expected_command["command"]
    command = record["command"]
    assert command[:2] == ["/usr/bin/xcodebuild", "test-without-building"]
    assert command[command.index("-resultBundlePath") + 1] == str(m.EV / "Tests.xcresult")
    assert [v.removeprefix("-only-testing:") for v in command if v.startswith("-only-testing:")] == expected_command["exactInvocations"]
    current = m.process_identity(identity["pid"])
    assert m.same_process(identity, current) and current["ppid"] == worker_pid
    return identity


def safe_save(m, name, value):
    try:
        m.save(name, value)
    except Exception:
        # An unavailable diagnostic receipt is not permission to interrupt XCTest.
        pass


class OwnedStartupDiagnostic:
    def __init__(self, m, env):
        self.m, self.env = m, env
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self.observe, name="owned-xcodebuild-startup-diagnostic", daemon=True)

    def start(self):
        self.thread.start()

    def observe(self):
        m = self.m
        result = {"sourceSHA": m.SOURCE_SHA, "workerPID": os.getpid(),
                  "status": "NOT_SAMPLED", "startedAt": m.utc(),
                  "noOutputThresholdSeconds": NO_OUTPUT_SECONDS, "watchDeadlineSeconds": WATCH_SECONDS,
                  "sampleDurationSeconds": SAMPLE_SECONDS, "sampleTimeoutSeconds": SAMPLE_TIMEOUT_SECONDS,
                  "nativeDeadlineChanged": False, "signalsToNativeTarget": [],
                  "acceptanceEffect": "none; native result is established only by original test/raw/xcresult"}
        first_seen = None
        until = time.monotonic() + WATCH_SECONDS
        try:
            while not self.stop_event.is_set() and time.monotonic() < until:
                log = m.EV / "test.log"
                if (m.EV / "OWNED-PHASE-EXIT-test.json").exists():
                    result["reason"] = "Original native phase has already exited"
                    return
                if log.exists() and log.stat().st_size:
                    result["reason"] = "Native command already produced output"
                    return
                path = m.EV / "PROCESS-test.json"
                if not path.exists():
                    self.stop_event.wait(POLL_SECONDS)
                    continue
                try:
                    record = json.loads(path.read_text())
                    expected = json.loads((m.EV / "TEST-COMMAND.json").read_text())
                except (FileNotFoundError, json.JSONDecodeError):
                    self.stop_event.wait(POLL_SECONDS)
                    continue
                if first_seen is None:
                    first_seen = time.monotonic()
                if time.monotonic() - first_seen < NO_OUTPUT_SECONDS:
                    self.stop_event.wait(POLL_SECONDS)
                    continue
                # Direct libproc birth identity only: no ps/launchctl observer callback.
                target = qualified_target(m, record, expected, os.getpid())
                if self.stop_event.is_set() or not log.exists() or log.stat().st_size:
                    result["reason"] = "Stopped or native output appeared before sampling"
                    return
                result.update(target=target, processReceiptSHA256=m.sha(path),
                              testCommandSHA256=m.sha(m.EV / "TEST-COMMAND.json"),
                              noOutputObservedSeconds=time.monotonic() - first_seen)
                output = m.EV / "xcodebuild-startup-sample.txt"
                command = ["/usr/bin/sample", str(target["pid"]), str(SAMPLE_SECONDS), "-file", str(output)]
                result["sampleCommand"] = command
                # Separate child uses ORIGINAL identity/lifecycle/TERM/KILL handling.
                # Its cleanup signals target its own sampler group, never XCTest.
                code, closure = m.run_owned(command, m.ROOT, self.env,
                                           SAMPLE_TIMEOUT_SECONDS, phase="diagnostic-sample")
                result.update(status="SAMPLE_RETURNED", exitCode=code, sampleClosure=closure)
                after = m.process_identity(target["pid"])
                result["targetIdentityAfter"] = after
                result["sameTargetLifetimeAfter"] = m.same_process(target, after)
                if output.is_file():
                    result["sampleBytes"] = output.stat().st_size
                    result["sampleSHA256"] = m.sha(output)
                return
            result["reason"] = "Native completion stop or finite watch deadline reached"
        except Exception as error:
            result.update(status="DIAGNOSTIC_ERROR", error=repr(error))
        finally:
            result["endedAt"] = m.utc()
            safe_save(m, "STARTUP-DIAGNOSTIC.json", result)

    def stop(self):
        self.stop_event.set()
        self.thread.join(JOIN_SECONDS)
        safe_save(self.m, "STARTUP-DIAGNOSTIC-JOIN.json",
                  {"sourceSHA": self.m.SOURCE_SHA, "at": self.m.utc(),
                   "workerPID": os.getpid(), "threadJoined": not self.thread.is_alive(),
                   "joinLimitSeconds": JOIN_SECONDS, "nativeDeadlineChanged": False,
                   "remainingChildClosure": "Original PROCESS/OWNED-PHASE-EXIT plus independent root closure"})


def start_diagnostic(m, env):
    try:
        observer = OwnedStartupDiagnostic(m, env)
        observer.start()
        return observer
    except Exception as error:
        safe_save(m, "STARTUP-DIAGNOSTIC-START-ERROR.json", {"at": m.utc(), "error": repr(error)})
        return None


def stop_diagnostic(observer):
    if observer is None:
        return
    try:
        observer.stop()
    except Exception as error:
        safe_save(observer.m, "STARTUP-DIAGNOSTIC-JOIN-ERROR.json",
                  {"at": observer.m.utc(), "error": repr(error), "nativeDeadlineChanged": False})
