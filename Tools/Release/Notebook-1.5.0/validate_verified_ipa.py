import sys,json,pathlib,subprocess,hashlib
r=pathlib.Path("/Users/m1/builds/notebook-hebrew-release-20261127")
sha=sys.argv[1]
d=r/"validation"/sha[:12]
v=json.loads((d/"ipa-verification.json").read_text())
assert v["sourceSHA"]==sha
ipa=pathlib.Path(v["ipaPath"])
assert hashlib.sha256(ipa.read_bytes()).hexdigest()==v["ipaSHA256"]
p=subprocess.check_output([sys.executable,str(r/"wave3-tools/observe_release_build.py"),sha],text=True)
observation=json.loads(p)
assert not observation["builds"], "This build is already registered; do not upload a duplicate"
assert not observation.get("uploads"), "An upload record already exists for this build; do not upload a duplicate"
print(p,flush=True)
subprocess.run([sys.executable,str(r/"wave3-tools/validate_and_upload.py"),sha],check=True)
