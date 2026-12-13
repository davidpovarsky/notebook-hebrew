# Adapted from original submit_gui_job.py SHA14a1b021 (current UID and owned CI paths only).
from pathlib import Path
import json, plistlib, re, subprocess, sys, os
from ci_support import context, DEVELOPER

root = Path(sys.argv[1]).resolve(strict=True)
c = context(root)
phase = sys.argv[2]
assert phase in ("build", "test")
d = root / "GUI"
d.mkdir(exist_ok=True)
name = c["runKey"] + "-" + phase
assert re.fullmatch(r"[a-z0-9-]+", name)
q = d / (name + ".plist")
assert not q.exists()
label = "com.notebook.qa.inline-adapter14." + name
program = [c["python"], "-B", str(Path(c["source"]) / "Tools/Validation/inline-adapter14" /
                                    (phase + "_only.py")), str(root)]
q.write_bytes(plistlib.dumps({
    "Label": label, "ProgramArguments": program, "RunAtLoad": True,
    "EnvironmentVariables": {"DEVELOPER_DIR": DEVELOPER, "PYTHONDONTWRITEBYTECODE": "1",
                             "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
                             "TMPDIR": str(root / "tmp") + "/",
                             "NOTEBOOK_HANLIN_BRIDGE_PACKAGE": c["producerSource"] + "/Packages/HanlinMiniAppsBridge",
                             "NOTEBOOK_HANLIN_PRESENTATION_PACKAGE": c["producerSource"] + "/Packages/HanlinPresentationSDK"},
    "StandardErrorPath": str(d / (name + ".stderr")),
    "StandardOutPath": str(d / (name + ".stdout"))}))
subprocess.run(["/bin/launchctl", "bootstrap", "gui/" + str(os.getuid()), str(q)],
               check=True, timeout=20)
print(label)
