import pathlib,hashlib,runpy,sys
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import-02')
p=E/'RECOVERY-CONTROL-IMPORT.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='40328de4d76f111f4dc99150e00094fbce78e7012baa997f888747eccb7fba05'
assert hashlib.sha256((E/'IMPORT-PLAN.json').read_bytes()).hexdigest()=='aaedd064741938f70b972dfb866b3fb0cbc4b154b695ed9487d74af670771095'
assert len(sys.argv)>=2
runpy.run_path(str(p),run_name='__main__')
