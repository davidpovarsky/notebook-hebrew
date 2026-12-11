import pathlib,runpy,sys,hashlib
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01')
assert hashlib.sha256((E/'PHASE-ADMISSION.json').read_bytes()).hexdigest()=='364a6852a1e5d79fd8f3e58d98c27ac35850b2f753610b78ce2422ce24dad587'
assert not (E/'ENTRY.json').exists()
sys.argv=[str(E/'IMPORT-LAUNCHER.py'),'observe']
runpy.run_path(str(E/'IMPORT-LAUNCHER.py'),run_name='__main__')
