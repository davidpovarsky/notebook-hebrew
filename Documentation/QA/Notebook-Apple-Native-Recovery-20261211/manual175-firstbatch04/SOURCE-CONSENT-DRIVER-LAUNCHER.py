import pathlib,hashlib,json,time,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-04')
p=E/'CONSENT-DRIVER.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='0f7a8b867ebf363948a9a04ab31d8460136dfe7e4a29bedab1f1240fb2ee4f73'
until=time.monotonic()+5
while not (E/'RUN-PROCESS.json').exists() and not (E/'RUN-RESULT.json').exists() and time.monotonic()<until:time.sleep(.1)
assert (E/'RUN-PROCESS.json').exists() and not (E/'RUN-RESULT.json').exists(),'No active native entry for observer'
print(json.dumps({'actualEntry':json.loads((E/'RUN-PROCESS.json').read_text())}),flush=True)
runpy.run_path(str(p),run_name='__main__')
