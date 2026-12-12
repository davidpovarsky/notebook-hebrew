import os,json
print(json.dumps({'observedAppPID':82423,'observedAppPGID':os.getpgid(82423),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp()}))
import pathlib,hashlib
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-01"
UI_MODE="observe"
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="5e6996163a5a95a5819a665f8455ae4f13b437b475f76492d92e3e1e3b7f7a20"
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
