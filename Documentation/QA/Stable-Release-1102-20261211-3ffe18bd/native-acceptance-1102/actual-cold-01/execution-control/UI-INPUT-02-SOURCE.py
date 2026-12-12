import pathlib,hashlib,json
UI_EVIDENCE="/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-managed-notes-ui-1102-cold-01"
UI_MODE="input"
UI_REQUEST=json.loads("{\"action\":\"selectNote\",\"observationName\":\"UI-OBSERVATION-02.json\",\"observationSHA256\":\"f64330e8484cdd8c0b37d7037a0c27394c880e6dd08d27788154b1ae2d7ea4cf\",\"windowNumber\":5993,\"path\":[0,0,0,0,0,0,0,9],\"noteTitle\":\"NBQ edd324e7 01 English table\"}")
p=pathlib.Path(UI_EVIDENCE)/"UI-CALL.py"
assert hashlib.sha256(p.read_bytes()).hexdigest()=="b0965e7c5b486db904f473b3b71693cb60b605c943cae70c43947f77ba9ef2f0"
exec(compile(p.read_text(),str(p),"exec"),globals(),globals())
