"""Read-only admission for the frozen original Anytype Rich12 trigger.

No source, repository setting, token, or foreign run is changed. A discovered
original run or an uncertain API read retires this carrier's own work only.
"""
import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

REPOSITORY = "davidpovarsky/anytype-swift"
CONTROL = "f988149c523168442acfe8d7ea389fd6be235814"
BRANCH = "validate/notebook-rich-readonly12-daniel-20261213"
URL = ("https://api.github.com/repos/" + REPOSITORY +
       "/actions/runs?branch=validate%2Fnotebook-rich-readonly12-daniel-20261213" +
       "&event=push&head_sha=" + CONTROL + "&per_page=100")
_CURRENT = None


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


class OriginalRouteObserved(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError("API redirect refused")


def query_child():
    # Only this bounded metadata child receives the real workflow read token.
    # The token is never an argument, response field, receipt, or native-child input.
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("real workflow GH_TOKEN is required")
    request = urllib.request.Request(URL, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Notebook-original-rich-readonly12-carrier"})
    with urllib.request.build_opener(NoRedirect).open(request, timeout=6) as response:
        assert response.status == 200 and response.url == URL
        data = response.read(1024 * 1024 + 1)
    assert len(data) <= 1024 * 1024
    value = json.loads(data)
    assert isinstance(value, dict) and type(value.get("total_count")) is int
    assert isinstance(value.get("workflow_runs"), list)
    assert value["total_count"] == len(value["workflow_runs"]) <= 100
    for run in value["workflow_runs"]:
        assert run["head_sha"] == CONTROL and run["head_branch"] == BRANCH
        assert run["event"] == "push" and run["repository"]["full_name"] == REPOSITORY
    return {"at": utc(), "url": URL, "data": value}


class RouteGuard:
    def __init__(self, root, phase="run"):
        self.root = Path(root)
        self.out = self.root / "upstream-route-guard"
        self.out.mkdir(mode=0o700, exist_ok=True)
        assert phase in ("run", "close")
        self.phase = phase
        self.sequence = 0
        self.failure = None
        self._serial = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._active = False
        self._end = None
        self.pid = os.getpid()
        self.records = []

    def _save(self, name, data):
        with (self.out / name).open("x") as stream:
            stream.write(json.dumps(data, indent=2) + "\n")

    def require_clear(self, label):
        if self.failure is not None:
            raise OriginalRouteObserved("original route admission already retired")
        if not self._serial.acquire(timeout=12):
            self.failure = {"at": utc(), "label": label, "error": "metadata admission lock timeout"}
            raise OriginalRouteObserved("original route metadata read did not return")
        try:
            if self.failure is not None:
                raise OriginalRouteObserved("original route admission already retired")
            sequence = self.sequence
            self.sequence += 1
            record = {"at": utc(), "label": label, "parentPID": self.pid,
                      "repository": REPOSITORY, "control": CONTROL, "branch": BRANCH,
                      "metadataOnly": True, "foreignCancellation": False}
            child = None
            try:
                child = subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), "query"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                record["queryPID"] = child.pid
                stdout, stderr = child.communicate(timeout=10)
                record.update(exitCode=child.returncode, waited=True)
                assert child.returncode == 0, ("API metadata child failed", child.returncode, stderr)
                response = json.loads(stdout)
                record["response"] = response
                assert response["url"] == URL
                runs = response["data"]["workflow_runs"]
                record["originalRunCount"] = len(runs)
                if runs:
                    raise OriginalRouteObserved("original Rich12 Actions run registered")
                record["clear"] = True
            except BaseException as error:
                record.update(clear=False, errorType=type(error).__name__, error=str(error))
                self.failure = record
                raise
            finally:
                if child is not None:
                    if child.poll() is None:
                        # This Popen child is still unreaped and belongs to this call.
                        # Its only body is the read-only HTTPS query above; it spawns no child.
                        child.kill()
                        record["queryKilledAfterReadFailure"] = True
                    child.wait(timeout=2)
                    record.update(exitCode=child.returncode, waited=True)
                record["finishedAt"] = utc()
                self.records.append(record)
                self._save(self.phase + "-%03d.json" % sequence, record)
            return record
        finally:
            self._serial.release()

    def begin_work(self):
        assert self._thread is None and self.failure is None
        self._active = True
        self._thread = threading.Thread(target=self._monitor,
                                        name="original-rich12-route-observer", daemon=True)
        self._thread.start()

    def _monitor(self):
        while not self._stop.wait(20):
            try:
                self.require_clear("during-original-component")
            except BaseException:
                self._stop.set()
                if self._active:
                    # The dedicated signal reaches this carrier process only.
                    # Its handler is inactive during original cleanup.
                    os.kill(self.pid, signal.SIGUSR1)
                return

    def signal_observed(self, signum, frame):
        if self._active and self.failure is not None:
            raise OriginalRouteObserved("late original route registration or unavailable read")

    def end_work(self):
        # Never throw from the original component's finally/cleanup entry.
        if self._end is not None:
            return
        self._active = False
        self._stop.set()
        try:
            if self._thread is not None:
                self._thread.join(timeout=13)
        except BaseException as error:
            if self.failure is None:
                self.failure = {"at": utc(), "error": "observer join interrupted", "type": type(error).__name__}
        alive = bool(self._thread and self._thread.is_alive())
        if alive and self.failure is None:
            self.failure = {"at": utc(), "error": "route observer did not join"}
        self._end = {"at": utc(), "observerJoined": not alive, "failure": self.failure,
                     "requestCount": len(self.records), "foreignCancellation": False}
        try:
            self._save(self.phase + "-MONITOR-RETURN.json", self._end)
        except BaseException as error:
            if self.failure is None:
                self.failure = {"at": utc(), "error": "monitor receipt failed", "type": type(error).__name__}

    def summary(self):
        return {"repository": REPOSITORY, "control": CONTROL, "branch": BRANCH,
                "queryCount": len(self.records), "failure": self.failure,
                "observerJoined": bool(self._end and self._end["observerJoined"]),
                "atomicCrossRepositoryLock": False,
                "scope": "Observable admission and own cancellation; no distributed-lock claim"}


def install(root):
    global _CURRENT
    assert _CURRENT is None
    _CURRENT = RouteGuard(root)
    signal.signal(signal.SIGUSR1, _CURRENT.signal_observed)
    return _CURRENT


def require_clear(label):
    assert _CURRENT is not None
    return _CURRENT.require_clear(label)


def begin_work():
    assert _CURRENT is not None
    _CURRENT.begin_work()


def end_work():
    if _CURRENT is not None:
        _CURRENT.end_work()


if __name__ == "__main__":
    assert sys.argv[1:] == ["query"]
    try:
        print(json.dumps(query_child()))
    except BaseException as error:
        # Never include request headers or environment values in a failure stream.
        print(json.dumps({"errorType": type(error).__name__,
                          "httpStatus": getattr(error, "code", None)}), file=sys.stderr)
        sys.exit(1)
