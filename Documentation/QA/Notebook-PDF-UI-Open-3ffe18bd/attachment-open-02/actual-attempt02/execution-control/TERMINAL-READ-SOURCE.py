import hashlib,json,os
from pathlib import Path
E=Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02")
out={"metadataPID":os.getpid(),"metadataPGID":os.getpgrp(),"files":{}}
for n in ["PHASE-RESULT.json","NORMAL-TERMINATE.json","AFTER-NOTES-PRESERVATION.json"]:
 p=E/n
 if p.exists():
  raw=p.read_bytes();out["files"][n]={"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"value":json.loads(raw)}
print(json.dumps(out))