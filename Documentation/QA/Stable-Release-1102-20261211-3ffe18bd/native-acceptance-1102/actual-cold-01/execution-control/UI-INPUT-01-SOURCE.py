import pathlib,hashlib,json
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01"
UI_MODE="input"
UI_REQUEST=json.loads("{\"action\":\"selectNote\",\"observationName\":\"UI-OBSERVATION-01.json\",\"observationSHA256\":\"cffab2d84429a7634087ba83ab8e77e8c6d48d64fd8613c75f0766761f01a114\",\"windowNumber\":5993,\"path\":[0,0,0,0,0,0,0,9],\"noteTitle\":\"NBQ edd324e7 03 PDF\"}")
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="b0965e7c5b486db904f473b3b71693cb60b605c943cae70c43947f77ba9ef2f0"
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
