import pathlib,hashlib,runpy,sys
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import-01')
p=E/'RECOVERY-CONTROL-IMPORT.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='c87d509b19e233e54c0e1b801ec852601882e9306332cfc00e2b607cb111537f'
assert hashlib.sha256((E/'IMPORT-PLAN.json').read_bytes()).hexdigest()=='2f5e68b94fc4e5c040527b33605ebfb164c1d966f6ce1464bebf1569024fff16'
assert len(sys.argv)>=2
runpy.run_path(str(p),run_name='__main__')
