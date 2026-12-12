import pathlib,json,os
E=pathlib.Path("/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02")
for n in ("PHASE-ADMISSION.json","LAUNCH-PROCESS.json","PHASE-RESULT.json"):
 p=E/n
 print(json.dumps({"name":n,"exists":p.exists(),"value":json.loads(p.read_text()) if p.exists() else None}))
print(json.dumps({"readPID":os.getpid(),"readPGID":os.getpgrp()}))
