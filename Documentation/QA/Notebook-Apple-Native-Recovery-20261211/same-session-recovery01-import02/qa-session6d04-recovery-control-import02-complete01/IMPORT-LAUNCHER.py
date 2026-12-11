import pathlib,hashlib,runpy,sys
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01')
p=E/'RECOVERY-CONTROL-IMPORT.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='760b3d8cae6584253b6d9fa62c23ce0b4df4c146b17eecdd564e5b2fed7136bd'
assert hashlib.sha256((E/'IMPORT-PLAN.json').read_bytes()).hexdigest()=='c71888ac220ae14de3f4841c562eb178f0f4bc1da3711cce437d1cb1876ca811'
assert len(sys.argv)>=2
runpy.run_path(str(p),run_name='__main__')
