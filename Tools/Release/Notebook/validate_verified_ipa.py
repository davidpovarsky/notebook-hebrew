import sys,json,pathlib,subprocess,hashlib
from release_config import release_context
sha=sys.argv[1]
r, VERSION, BUILD = release_context(sha)
d=r/"validation"/sha[:12]
v=json.loads((d/"ipa-verification.json").read_text())
assert v["sourceSHA"]==sha
ipa=pathlib.Path(v["ipaPath"])
assert hashlib.sha256(ipa.read_bytes()).hexdigest()==v["ipaSHA256"]
p=subprocess.check_output([sys.executable,str(pathlib.Path(__file__).with_name("observe_release_build.py")),sha],text=True)
observation=json.loads(p)
assert not observation["builds"], "This build is already registered; do not upload a duplicate"
assert not observation.get("uploads"), "An upload record already exists for this build; do not upload a duplicate"
print(p,flush=True)
subprocess.run([sys.executable,str(pathlib.Path(__file__).with_name("validate_and_upload.py")),sha],check=True)
