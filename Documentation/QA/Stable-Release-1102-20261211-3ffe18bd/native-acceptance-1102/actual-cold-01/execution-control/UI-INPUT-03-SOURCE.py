import pathlib,hashlib,json
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01"
UI_MODE="input"
UI_REQUEST=json.loads("{\"action\":\"selectNote\",\"observationName\":\"UI-OBSERVATION-03.json\",\"observationSHA256\":\"19aadf284a1befacffa09905e78745ce27eb6116ba6f6c1c1359c110c1e39e67\",\"windowNumber\":5993,\"path\":[0,0,0,0,0,0,0,10],\"noteTitle\":\"NBQ edd324e7 02 עברית ותמונה\"}")
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="b0965e7c5b486db904f473b3b71693cb60b605c943cae70c43947f77ba9ef2f0"
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
