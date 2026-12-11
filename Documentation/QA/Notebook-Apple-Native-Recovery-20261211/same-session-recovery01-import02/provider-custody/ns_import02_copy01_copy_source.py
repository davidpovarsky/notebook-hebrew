import pathlib,json,sys,datetime,hashlib
OLD=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01')
F=OLD.parent/'qa-session6d04-recovery-control-import02-copy01';p=OLD/'RECOVERY-CONTROL-IMPORT.py';s=p.read_text()
sys.argv=[str(p),'copy','de460f8cb4456764b47e64067d849fa7bac8bc05be38cdd5dd1fa7a993cb1f6a']
g={'__file__':str(p)};exec(s.split("\ntry:\n if MODE=='observe':")[0],g)
g['E']=F;g['deadline']=datetime.datetime.fromisoformat(json.loads((F/'ENTRY.json').read_text())['deadlineUTC']);g['counter']=100
assert g['left']()>=10 and not (F/'COPY-INTENT.json').exists() and not (OLD/'COPY-INTENT.json').exists()
start=s.index("\n else:\n  obs=json.loads((E/'EDITOR-OBSERVATION")+len("\n else:\n");end=s.index("\nexcept BaseException",start)
block=s[start:end]
try:exec('\n'.join(x[2:] if x.startswith('  ') else x for x in block.splitlines()),g)
except BaseException as ex:
 g['save']('COPY-FAILURE.json',{'atUTC':g['now'](),'error':repr(ex),'copyIntentExists':(F/'COPY-INTENT.json').exists(),'controllerPID':g['os'].getpid(),'controllerPGID':g['os'].getpgrp(),'remainingSeconds':g['left'](),'noRetry':True});raise
