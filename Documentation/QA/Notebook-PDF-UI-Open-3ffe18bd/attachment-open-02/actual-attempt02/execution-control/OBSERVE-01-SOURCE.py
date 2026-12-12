import os,json
print(json.dumps({'observedAppPID':90296,'observedAppPGID':os.getpgid(90296),'operatorPID':os.getpid(),'operatorPGID':os.getpgrp()}))
import pathlib,hashlib
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02"
UI_MODE="observe"
UI_REQUEST={"inspectPDF":True}
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="e5a84ce93c40028c25605dafffa49daf67c29af9e5f43591bcc6db18568ea775"
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
