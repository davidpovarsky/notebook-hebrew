"""Mac only. Run one Debug XCTest process and capture its first slow startup."""
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

products = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=False)
test = "NotebookKitTests.FolderTodosTests"
if os.environ.get("OL_CONTROL"):
    assert os.environ["OL_CONTROL"] in ("missing", "survey")
    test += "/testItListsTheFolderAndTheFoldersInItOnly"
tool = subprocess.check_output(["xcrun", "--find", "xctest"], text=True).strip()
env = dict(os.environ, OL_TRACE="1", DYLD_LIBRARY_PATH=str(products),
           DYLD_FRAMEWORK_PATH=f"{products}/PackageFrameworks:{products}",
           LLVM_PROFILE_FILE=str(out / "ol-%p.profraw"))
timers = []
sampled = threading.Event()


def stack(pid, delay):
    # Equivalent while BEGIN is outstanding: sample "$pid" 2 10 -file "$out/stack.txt"
    if delay == 12:
        sampled.set()
    print(f"OL sample pid={pid} after={delay}s", flush=True)
    with (out / f"sample-{delay}.log").open("wb") as log:
        result = subprocess.run(["/usr/bin/sample", pid, "2", "10", "-file",
                                 str(out / f"stack-{delay}.txt")],
                                stdout=log, stderr=subprocess.STDOUT)
    print(f"OL sample exit={result.returncode}", flush=True)


def cancel():
    for timer in timers:
        timer.cancel()
    timers.clear()


with (out / "class.log").open("w") as log, subprocess.Popen(
        [tool, "-XCTest", test, str(products / "NotebookKitTests.xctest")],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        errors="replace", cwd=out, env=env) as child:
    for line in child.stdout:
        log.write(line)
        if not line.startswith("OL "):
            continue
        log.flush()
        print(line, end="", flush=True)
        if " BEGIN " in line and not sampled.is_set():
            cancel()
            pid = re.search(r"pid=(\d+)", line).group(1)
            if int(pid) == child.pid:
                for delay in (2, 12):
                    timer = threading.Timer(delay, stack, (pid, delay))
                    timers.append(timer)
                    timer.start()
            else:
                print("OL sample skipped, unexpected child PID", flush=True)
        if " END " in line:
            cancel()
    cancel()
    sys.exit(child.wait())
