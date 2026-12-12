import pathlib,hashlib,json,os
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-pdf-open-1102-02"
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="e5a84ce93c40028c25605dafffa49daf67c29af9e5f43591bcc6db18568ea775"
UI_MODE="input"
UI_REQUEST=json.loads("{\"action\":\"selectNote\",\"observationName\":\"UI-OBSERVATION-01.json\",\"observationSHA256\":\"ecb265e51b8268a7c90a1250b4b0da508d6be802ec1ffd9e09dd43fc0a331cb4\",\"windowNumber\":6033,\"path\":[0,0,0,0,0,0,0,9],\"noteTitle\":\"NBQ edd324e7 03 PDF\"}")
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
UI_MODE="observe";UI_REQUEST={"inspectPDF":True}
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
