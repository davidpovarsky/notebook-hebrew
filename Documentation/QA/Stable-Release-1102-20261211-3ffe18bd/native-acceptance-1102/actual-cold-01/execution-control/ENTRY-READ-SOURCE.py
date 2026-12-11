import hashlib,json,os
from pathlib import Path
E=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01")
out={"metadataPID":os.getpid(),"metadataPGID":os.getpgrp(),"files":{}}
for n in ["PHASE-ADMISSION.json","LAUNCH-INTENT.json","LAUNCH-PROCESS.json","PHASE-RESULT.json"]:
 p=E/n
 if p.exists():
  raw=p.read_bytes();out["files"][n]={"sha256":hashlib.sha256(raw).hexdigest(),"value":json.loads(raw)}
print(json.dumps(out))